"""PipeWire/PulseAudio controls. All pactl calls run outside the GTK thread."""

import json
import subprocess
from concurrent.futures import ThreadPoolExecutor

from panel import GLib, Gtk, Panel, VERTICAL, button, icon, label, row, run, style


def pactl(*args):
    return subprocess.check_output(["/usr/bin/pactl", *args], timeout=3,
                                   stderr=subprocess.PIPE)


def snapshot(extended=False):
    def read(*args):
        return json.loads(pactl("-f", "json", *args))

    info = read("info")
    sinks = read("list", "sinks")
    sources = [d for d in read("list", "sources")
               if not d["name"].endswith(".monitor")
               and d.get("properties", {}).get("device.class") != "monitor"]
    streams = read("list", "sink-inputs")
    return {"cards": read("list", "cards") if extended else [],
            "source-output": read("list", "source-outputs") if extended else [],
            "sink": sinks, "source": sources, "sink-input": streams,
            "sink_default": info.get("default_sink_name"),
            "source_default": info.get("default_source_name")}


def channels(device):
    return [v["value"] for v in device.get("volume", {}).values()]


def display_name(device):
    props = device.get("properties", {})
    return (device.get("description") or props.get("application.name")
            or props.get("media.name") or "Stream " + str(device["index"]))


def card_name(card):
    props = card.get("properties", {})
    for key in ("device.description", "device.nick", "bluez5.alias", "device.product.name"):
        if props.get(key) and props[key] != "(null)":
            return props[key]
    if card["name"].startswith("bluez"):
        return "Bluetooth Audio"
    return "Sound card " + str(card["index"])


def balance_text(position):
    if not position:
        return "Balance"
    return f"Balance · {'L' if position < 0 else 'R'} {abs(position)}%"


def device_icon(dev, kind):
    if kind == "source":
        return "audio-input-microphone"
    text = (display_name(dev) + " " + str(dev.get("active_port"))).lower()
    if "head" in text:
        return "audio-headphones"
    if "hdmi" in text:
        return "video-display"
    return "audio-speakers"


class SoundMenu(Panel):
    def __init__(self, app):
        super().__init__(app, "sound")
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.data = self.signature = None
        self.pending = {}
        self.reading = self.closed = self.updating = False
        self.controls = {}
        self.page = "devices"
        self.version = 0
        self.message("Loading audio devices…")
        self.refresh()
        GLib.timeout_add(1400, self.refresh)

    def close(self):
        self.closed = True
        self.flush()
        self.pool.shutdown(wait=False)
        return super().close()

    def refresh(self):
        if not self.closed and not self.reading and not self.pending:
            self.reading = True
            version = self.version
            future = self.pool.submit(snapshot, self.page not in ("devices", "apps"))
            future.add_done_callback(lambda f: GLib.idle_add(self.loaded, f, version))
        return not self.closed

    def loaded(self, future, version):
        self.reading = False
        if self.closed:
            return False
        if version != self.version:
            self.refresh()
            return False
        if future.exception():
            self.message("Cannot read devices. Check PipeWire and pactl.")
            return False
        self.data = future.result()
        self.message("")
        signature = tuple((k, self.data.get(k + "_default"),
                           [(d["index"], display_name(d), d.get("name"), d.get("active_port"),
                             d.get("sink"), d.get("source"), d.get("ports")) for d in self.data[k]])
                          for k in ("sink", "source", "sink-input", "source-output"))
        signature += (self.data["cards"],)
        if self.signature != signature:
            self.signature = signature
            self.render()
        self.updating = True
        for kind in ("sink", "source", "sink-input"):
            for device in self.data[kind]:
                balance = self.balances.get((kind, device["index"]))
                if balance:
                    scale, reading = balance
                    levels = device["volume"]
                    peak = max(channels(device), default=0)
                    delta = levels["front-right"]["value"] - levels["front-left"]["value"]
                    pos = round(100 * delta / peak) if peak else 0
                    scale.set_sensitive(peak > 0)
                    scale.set_value(pos)
                    reading.set_text(balance_text(pos))
                control = self.controls.get((kind, device["index"]))
                if control:
                    scale, value, mute = control
                    volume = round(max(channels(device), default=0) * 100 / 65536)
                    scale.set_value(min(volume, 100))
                    value.set_text(f"{volume}%")
                    symbol = "microphone-sensitivity" if kind == "source" else "audio-volume"
                    mute.set_image(icon(symbol + ("-muted" if device.get("mute") else "-high")))
                    mute.set_tooltip_text("Unmute" if device.get("mute") else "Mute")
        self.updating = False
        return False

    def send(self, *args):
        self.version += 1
        future = self.pool.submit(pactl, *args)
        future.add_done_callback(lambda f: GLib.idle_add(self.sent, f))

    def sent(self, future):
        if not self.closed:
            if future.exception():
                self.message("Audio change failed. Check the selected device.")
            else:
                self.refresh()
        return False

    def flush(self):
        for command in self.pending.values():
            self.send(*command)
        self.pending.clear()
        return False

    def volume(self, scale, kind, device, value):
        if self.updating:
            return
        percent = round(scale.get_value())
        value.set_text(f"{percent}%")
        values = channels(device)
        peak = max(values, default=0)
        # Keep the existing left/right balance when the volume is adjusted.
        targets = [str(round(65536 * percent / 100 * (v / peak if peak else 1))) for v in values]
        self.queue_volume(kind, device["index"], targets)

    def queue_volume(self, kind, index, targets):
        if not self.pending:
            GLib.timeout_add(55, self.flush)
        self.version += 1
        key = (kind, index)
        self.pending[key] = (f"set-{kind}-volume", str(index), *targets)

    def control(self, kind, device, name):
        box = style(Gtk.Box(orientation=VERTICAL, spacing=3), "group")
        text = label(name)
        text.set_tooltip_text(name)
        value = style(Gtk.Label(), "level")
        mute = button("Mute", lambda: self.send(f"set-{kind}-mute", str(device["index"]), "toggle"),
                      "tool", "audio-volume-high")
        box.add(row(text, value, mute))
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        scale.set_draw_value(False)
        scale.set_sensitive(bool(channels(device)) and device.get("volume_writable", True))
        scale.connect("value-changed", self.volume, kind, device, value)
        box.add(scale)
        self.controls[kind, device["index"]] = (scale, value, mute)
        return box

    def switch_page(self, page):
        self.page = page
        self.version += 1
        self.signature = None
        self.flush()
        self.refresh()

    def render(self):
        self.clear()
        self.controls = {}
        self.balances = {}
        pages = {
            "advanced": ("Audio Settings", "devices", self.advanced),
            "ports": ("Audio Ports", "advanced", self.ports),
            "profiles": ("Card Profile", "advanced", self.profiles),
            "confirm": ("Change Profile?", "profiles", self.confirm_profile),
            "routing": ("App Routing", "advanced", self.routing),
            "route": ("Choose Device", "routing", self.route),
            "apps": ("App Volume", "devices", None),
        }
        listing = Gtk.Box(orientation=VERTICAL, spacing=5)
        if self.page in pages:
            title, parent, populate = pages[self.page]
            back = button("Back", lambda: self.switch_page(parent), "tool", "go-previous")
            self.body.add(row(back, label(title, "title")))
        else:
            self.body.add(row(label("Sound", "title"),
                              button("App Volume", lambda: self.switch_page("apps"), "choice")))
        if self.page not in ("devices", "apps"):
            populate(listing)
        elif self.page == "apps":
            for stream in self.data["sink-input"]:
                listing.add(self.control("sink-input", stream, display_name(stream)))
            if not self.data["sink-input"]:
                listing.add(label("No apps are playing audio.", "hint"))
        else:
            for kind, title in (("sink", "Output"), ("source", "Input")):
                devices = self.data[kind]
                current = self.data[kind + "_default"]
                active = next((d for d in devices if d["name"] == current), None)
                if active:
                    listing.add(self.control(kind, active, title))
                else:
                    listing.add(label(title + " · No default device", "hint"))
                for d in devices:
                    selected = d == active
                    btn = style(Gtk.Button(), "current" if selected else "network")
                    text = display_name(d)
                    parts = [icon(device_icon(d, kind)), label(text)]
                    if selected:
                        parts.append(icon("object-select"))
                    btn.add(row(*parts))
                    btn.set_tooltip_text(text)
                    btn.connect("clicked", lambda _, k=kind, n=d["name"]: self.send("set-default-" + k, n))
                    listing.add(btn)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.add(listing)
        self.body.add(scroll)
        listing.show_all()
        limit = 620 if self.page == "advanced" else 520
        scroll.set_min_content_height(min(limit, listing.get_preferred_height()[1]))
        if self.page in ("devices", "apps"):
            self.body.add(Gtk.Separator())
            self.body.add(button("Advanced Audio Settings…", lambda: self.switch_page("advanced"), "settings"))
        self.body.show_all()

    def choice(self, listing, title, detail, action, selected=False, enabled=True):
        btn = style(Gtk.Button(), "current" if selected else "network")
        text = Gtk.Box(orientation=VERTICAL, spacing=2, hexpand=True)
        text.add(label(title))
        if detail:
            text.add(label(detail, "small"))
        btn.add(row(text, icon("object-select" if selected else "go-next")))
        btn.set_tooltip_text(title + ("\n" + detail if detail else ""))
        btn.set_sensitive(enabled)
        btn.connect("clicked", lambda *_: action())
        listing.add(btn)

    def advanced(self, listing):
        for kind, title in (("sink", "Output"), ("source", "Input")):
            dev = next((d for d in self.data[kind] if d["name"] == self.data[kind + "_default"]), None)
            if not dev:
                continue
            box = style(Gtk.Box(orientation=VERTICAL, spacing=4), "group")
            box.add(label(title, "key"))
            text = label(display_name(dev))
            text.set_tooltip_text(display_name(dev))
            box.add(text)
            if set(dev.get("volume", {})) == {"front-left", "front-right"}:
                scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, -100, 100, 1)
                scale.set_draw_value(False)
                scale.set_has_origin(False)
                scale.add_mark(0, Gtk.PositionType.BOTTOM, None)
                reset = button("Center", lambda s=scale: s.set_value(0), "choice")
                reading = label("Balance")
                box.add(row(reading, reset))
                box.add(scale)
                scale.connect("value-changed", self.balance, kind, dev["index"], reading)
                self.balances[kind, dev["index"]] = scale, reading
            listing.add(box)
        self.choice(listing, "Audio Ports", "Output and input connectors",
                    lambda: self.switch_page("ports"))
        self.choice(listing, "App Routing", "Playback and recording devices",
                    lambda: self.switch_page("routing"))
        listing.add(label("Sound Cards", "subtitle"))
        for card in self.data["cards"]:
            active = card.get("active_profile")
            desc = card["profiles"].get(active, {}).get("description", active)
            self.choice(listing, card_name(card), desc,
                        lambda c=card: self.choose("profiles", c["index"]))

    def balance(self, scale, kind, index, reading):
        position = round(scale.get_value())
        reading.set_text(balance_text(position))
        if self.updating:
            return
        dev = next((d for d in self.data[kind] if d["index"] == index), None)
        if not dev:
            return
        peak = max(channels(dev), default=0)
        if peak == 0:
            return
        levels = {"front-left": 100 - max(position, 0), "front-right": 100 + min(position, 0)}
        args = [str(round(peak * levels[k] / 100)) for k in dev["volume"]]
        self.queue_volume(kind, index, args)

    def choose(self, page, key):
        self.selection = key
        self.switch_page(page)

    def ports(self, listing):
        for kind, title in (("sink", "Output"), ("source", "Input")):
            listing.add(label(title, "subtitle"))
            for dev in self.data[kind]:
                listing.add(label(display_name(dev), "key", True))
                for port in dev.get("ports") or []:
                    active = dev.get("active_port") == port["name"]
                    available = port.get("availability") not in ("not available", "no")
                    def change(k=kind, d=dev["name"], p=port["name"]):
                        self.send("set-" + k + "-port", d, p)
                    self.choice(listing, port.get("description") or port["name"],
                                "" if available else "Unavailable", change, active, available)
                if not dev.get("ports"):
                    listing.add(label("No selectable ports", "small"))

    def profiles(self, listing):
        card = next((c for c in self.data["cards"] if c["index"] == self.selection), None)
        if not card:
            listing.add(label("Sound card disconnected.", "hint"))
            return
        listing.add(label(card_name(card), "subtitle", True))
        for key, profile in card["profiles"].items():
            active = key == card["active_profile"]
            if not active and profile.get("available") is False:
                continue
            def confirm(k=key):
                self.profile = k
                self.switch_page("confirm")
            self.choice(listing, profile.get("description", key),
                        f'{profile["sinks"]} outputs · {profile["sources"]} inputs',
                        confirm if not active else lambda: None, active)

    def confirm_profile(self, listing):
        card = next((c for c in self.data["cards"] if c["index"] == self.selection), None)
        if not card or self.profile not in card["profiles"]:
            listing.add(label("Profile unavailable.", "hint"))
            return
        listing.add(label(card_name(card), "key", True))
        listing.add(label(card["profiles"][self.profile]["description"], "text", True))
        listing.add(label("Changing profiles can interrupt audio and remove active devices.", "hint", True))
        def apply():
            self.send("set-card-profile", card["name"], self.profile)
            self.switch_page("profiles")
        listing.add(row(button("Cancel", lambda: self.switch_page("profiles")),
                        button("Apply", apply, "primary")))

    def routing(self, listing):
        for stream, kind, title in (("sink-input", "sink", "Playback"),
                                    ("source-output", "source", "Recording")):
            listing.add(label(title, "subtitle"))
            if not self.data[stream]:
                listing.add(label("No active streams", "hint"))
            for app in self.data[stream]:
                current = next((d for d in self.data[kind] if str(d["index"]) == str(app.get(kind))), None)
                self.choice(listing, display_name(app), display_name(current) if current else "Other device",
                            lambda s=stream, k=kind, i=app["index"]: self.choose("route", (s, k, i)))

    def route(self, listing):
        stream, kind, index = self.selection
        app = next((a for a in self.data[stream] if a["index"] == index), None)
        if not app:
            listing.add(label("This stream has ended.", "hint"))
            return
        listing.add(label(display_name(app), "subtitle", True))
        if kind == "source":
            listing.add(label("Choosing a microphone changes what this app records.", "hint", True))
        for dev in self.data[kind]:
            def change(name=dev["name"]):
                self.send("move-" + stream, str(index), name)
                self.switch_page("routing")
            self.choice(listing, display_name(dev), "", change, str(dev["index"]) == str(app.get(kind)))


if __name__ == "__main__":
    run(SoundMenu)
