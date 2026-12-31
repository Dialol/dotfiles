"""Waybar Bluetooth popover using GTK 3 and the BlueZ system bus."""

import sys
from pathlib import Path

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gdk, Gio, GLib, Gtk, GtkLayerShell as Layer, Pango

VERTICAL = Gtk.Orientation.VERTICAL
BLUEZ = "org.bluez"
ADAPTER = BLUEZ + ".Adapter1"
DEVICE = BLUEZ + ".Device1"
BATTERY = BLUEZ + ".Battery1"
PROPS = "org.freedesktop.DBus.Properties"
OBJECTS = "org.freedesktop.DBus.ObjectManager"
MANAGER = BLUEZ + ".AgentManager1"
AGENT = "/local/waybar/BluetoothAgent"
V = GLib.Variant

# Register only for our own pairing requests. Never become the default agent.
METHODS = {
    "Release": ("", ""), "Cancel": ("", ""),
    "RequestConfirmation": ("ou", ""), "RequestAuthorization": ("o", ""),
    "RequestPinCode": ("o", "s"), "RequestPasskey": ("o", "u"),
    "DisplayPinCode": ("os", ""), "DisplayPasskey": ("ouq", ""),
    "AuthorizeService": ("os", ""),
}


def agent_info():
    xml = '<node><interface name="org.bluez.Agent1">'
    for method, (inputs, outputs) in METHODS.items():
        xml += f'<method name="{method}">'
        xml += "".join(f'<arg type="{t}" direction="in"/>' for t in inputs)
        xml += "".join(f'<arg type="{t}" direction="out"/>' for t in outputs)
        xml += "</method>"
    return Gio.DBusNodeInfo.new_for_xml(xml + "</interface></node>").interfaces[0]


def style(widget, css):
    widget.get_style_context().add_class(css)
    return widget


def label(text, css="text", wrap=False):
    item = style(Gtk.Label(label=text, xalign=0), css)
    if wrap:
        item.set_line_wrap(True)
        item.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        item.set_max_width_chars(32)
    else:
        item.set_ellipsize(Pango.EllipsizeMode.END)
    return item


def icon(symbol):
    return Gtk.Image.new_from_icon_name(symbol + "-symbolic", Gtk.IconSize.MENU)


def button(text, action, css="plain", symbol=None):
    item = style(Gtk.Button(), css)
    if symbol:
        item.add(icon(symbol))
        item.set_tooltip_text(text)
        item.get_accessible().set_name(text)
    else:
        item.set_label(text)
    item.connect("clicked", lambda *_: action())
    return item


def row(*items):
    box = Gtk.Box(spacing=8)
    for item in items:
        box.pack_start(item, isinstance(item, Gtk.Label) and not item.get_style_context().has_class("small"), True, 0)
    return box


def known(dev):
    return any(dev.get(k) for k in ("Paired", "Bonded", "Trusted"))


def title(dev):
    return dev.get("Alias") or dev.get("Name") or dev.get("Address") or "Unknown device"


def device_icon(dev):
    kind = dev.get("Icon", "")
    if kind.startswith("audio-") or kind.startswith("input-") or kind in ("computer", "phone"):
        if Gtk.IconTheme.get_default().has_icon(kind + "-symbolic"):
            return kind
    return "bluetooth"


class Menu:
    def __init__(self, app, settings=False):
        self.open_settings = settings
        self.bus = self.adapter = self.owner = self.target = self.request = None
        self.scanning = self.registered = self.loading = False
        self.scan_timer = None
        self.connecting = None
        self.page = "loading"
        self.data = {}
        self.signature = self.scroll = None
        self.window = win = Gtk.ApplicationWindow(application=app)
        win.set_name("bluetooth-overlay")
        win.set_decorated(False)
        win.set_visual(win.get_screen().get_rgba_visual())
        Layer.init_for_window(win)
        Layer.set_namespace(win, "waybar-bluetooth")
        Layer.set_layer(win, Layer.Layer.OVERLAY)
        Layer.set_exclusive_zone(win, -1)
        Layer.set_keyboard_mode(win, Layer.KeyboardMode.EXCLUSIVE)
        for edge in (Layer.Edge.TOP, Layer.Edge.RIGHT, Layer.Edge.BOTTOM, Layer.Edge.LEFT):
            Layer.set_anchor(win, edge, True)

        overlay = Gtk.Overlay()
        win.add(overlay)
        outside = Gtk.EventBox()
        outside.set_visible_window(False)
        outside.connect("button-press-event", lambda *_: self.close())
        overlay.add(outside)
        surface = Gtk.EventBox(halign=Gtk.Align.END, valign=Gtk.Align.START)
        surface.set_visible_window(False)
        surface.set_margin_top(38)
        surface.set_margin_end(16)
        overlay.add_overlay(surface)
        self.card = style(Gtk.Box(orientation=VERTICAL, spacing=8), "card")
        self.card.set_size_request(350, -1)
        surface.add(self.card)
        self.notice = label("Loading Bluetooth…", "notice", True)
        self.card.add(self.notice)
        self.body = Gtk.Box(orientation=VERTICAL, spacing=8)
        self.card.add(self.body)
        self.footer = Gtk.Box(orientation=VERTICAL, spacing=8)
        self.footer.add(Gtk.Separator())
        self.footer.add(button("Bluetooth Settings…", self.settings, "settings"))
        self.card.add(self.footer)
        win.connect("key-press-event", self.key)
        win.connect("delete-event", lambda *_: self.close())
        self.present()
        Gio.bus_get(Gio.BusType.SYSTEM, None, self.ready)

    def present(self):
        # A layer surface follows the output with the pointer on first map.
        self.window.show_all()
        self.footer.set_visible(self.page == "list")
        self.notice.set_visible(bool(self.notice.get_text()))
        self.window.present()

    def close(self):
        self.cancel_pair()
        self.stop_scan()
        self.window.get_application().quit()
        return True

    def key(self, win, event):
        return self.close() if event.keyval == Gdk.KEY_Escape else False

    def message(self, text=""):
        self.notice.set_text(text)
        self.notice.set_visible(bool(text))

    def clear(self, page):
        self.page = page
        self.signature = self.scroll = None
        self.footer.set_visible(page == "list")
        for child in self.body.get_children():
            child.destroy()
        self.message()

    def ready(self, source, result, *_):
        try:
            self.bus = Gio.bus_get_finish(result)
            self.bus.register_object(AGENT, agent_info(), self.agent_call, None, None)
        except GLib.Error:
            self.message("Cannot access the system bus.")
            return
        Gio.bus_watch_name_on_connection(self.bus, BLUEZ, Gio.BusNameWatcherFlags.NONE,
                                         self.appeared, self.vanished)
        GLib.timeout_add(1300, self.refresh)

    def appeared(self, bus, name, owner):
        self.owner = owner
        self.refresh()

    def vanished(self, *_):
        self.owner = self.target = self.request = self.connecting = None
        self.scanning = self.registered = self.loading = False
        self.data = {}
        self.clear("offline")
        self.message("Bluetooth service unavailable. Check bluetooth.service.")

    def call(self, path, interface, method, args=None, callback=None, timeout=12000):
        owner = self.owner
        def completed(bus, result, *_):
            try:
                reply = bus.call_finish(result)
                error = None
            except GLib.Error as exc:
                reply = None
                error = Gio.DBusError.get_remote_error(exc) or "Timeout"
            if owner == self.owner and callback:
                callback(reply, error)
        self.bus.call(owner, path, interface, method, args, None,
                      Gio.DBusCallFlags.NO_AUTO_START, timeout, None, completed)

    def refresh(self):
        if self.owner and not self.loading:
            self.loading = True
            self.call("/", OBJECTS, "GetManagedObjects", callback=self.loaded)
        return True

    def loaded(self, reply, error):
        self.loading = False
        if error:
            self.message("Could not read Bluetooth devices.")
            return
        self.data = reply.unpack()[0]
        adapters = [p for p, obj in self.data.items() if ADAPTER in obj]
        if self.adapter not in adapters:
            self.adapter = next((p for p in adapters if self.data[p][ADAPTER].get("Powered")),
                                next(iter(adapters), None))
            self.scanning = False
        if not self.adapter:
            self.clear("offline")
            self.message("No Bluetooth adapter found.")
            return
        if self.page in ("loading", "offline"):
            if self.open_settings:
                self.open_settings = False
                self.settings()
            else:
                self.home()
        elif self.page == "list":
            self.render()
        elif self.page == "device" and self.selected not in self.data:
            self.home("This device is no longer available.")

    def devices(self):
        items = [(p, obj[DEVICE]) for p, obj in self.data.items()
                 if DEVICE in obj and obj[DEVICE].get("Adapter") == self.adapter]
        return sorted(items, key=lambda pair: (not pair[1].get("Connected"), not known(pair[1]),
                                                title(pair[1]).casefold()))

    def battery(self, path):
        percent = self.data.get(path, {}).get(BATTERY, {}).get("Percentage")
        return f"{percent}%" if percent is not None else ""

    def home(self, text=""):
        self.clear("list")
        self.render()
        self.message(text)

    def render(self):
        adapter = self.data.get(self.adapter, {}).get(ADAPTER, {})
        power = adapter.get("Powered", False)
        devices = self.devices() if power else []
        signature = (power, self.scanning, [(p, title(d), known(d), d.get("Connected"),
                                           d.get("Icon"), self.battery(p)) for p, d in devices])
        if signature == self.signature:
            return
        offset = self.scroll.get_vadjustment().get_value() if self.scroll else 0
        self.clear("list")
        self.signature = signature
        toggle = Gtk.Switch(active=power, valign=Gtk.Align.CENTER)
        toggle.connect("state-set", self.power)
        self.body.add(style(row(label("Bluetooth", "title"), toggle), "heading"))
        if not power:
            self.body.add(label("Bluetooth is off.", "hint"))
        else:
            scan = button("Stop" if self.scanning else "Scan", self.toggle_scan, "choice")
            self.body.add(row(label("Searching…" if self.scanning else "Devices", "subtitle"), scan))
            listing = Gtk.Box(orientation=VERTICAL, spacing=3)
            group = None
            for path, dev in devices:
                section = "Connected" if dev.get("Connected") else "My Devices" if known(dev) else "Nearby"
                if section != group:
                    listing.add(label(section, "subtitle"))
                    group = section
                listing.add(self.device_row(path, dev))
            if devices:
                self.scroll = scroll = Gtk.ScrolledWindow()
                scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
                scroll.add(listing)
                listing.show_all()
                scroll.set_min_content_height(min(350, listing.get_preferred_height()[1]))
                self.body.add(scroll)
                if offset:
                    GLib.idle_add(self.restore_offset, scroll, offset)
            else:
                self.body.add(label("Put your device in pairing mode." if self.scanning else
                                    "Click Scan to find nearby devices.", "hint", True))
        self.body.show_all()

    def restore_offset(self, scroll, offset):
        if scroll == self.scroll:
            scroll.get_vadjustment().set_value(offset)
        return False

    def device_row(self, path, dev):
        active = dev.get("Connected")
        main = style(Gtk.Button(hexpand=True), "current" if active else "network")
        text = label(title(dev))
        text.set_tooltip_text(dev.get("Address"))
        parts = [icon(device_icon(dev)), text]
        if active:
            if self.battery(path):
                parts.append(Gtk.Label(label=self.battery(path)))
            parts.append(icon("object-select"))
        main.add(row(*parts))
        def choose(*_):
            if active or not known(dev):
                self.details(path)
            else:
                self.connect_device(path)
        main.connect("clicked", choose)
        more = button("Device settings", lambda: self.details(path), "tool", "view-more-horizontal")
        return row(main, more)

    def power(self, switch, state):
        if state != self.data[self.adapter][ADAPTER].get("Powered"):
            self.stop_scan()
            self.set_value(self.adapter, ADAPTER, "Powered", state)
        return True

    def toggle_scan(self):
        if self.scanning:
            self.stop_scan()
            self.render()
            return
        self.wait("Starting discovery…")
        self.call(self.adapter, ADAPTER, "StartDiscovery", callback=self.started)

    def started(self, reply, error):
        if error:
            self.failed(error)
            return
        self.scanning = True
        self.scan_timer = GLib.timeout_add_seconds(25, self.expire)
        self.home()

    def expire(self):
        self.scan_timer = None
        self.stop_scan()
        if self.page == "list":
            self.render()
        return False

    def stop_scan(self):
        if self.scan_timer:
            GLib.source_remove(self.scan_timer)
            self.scan_timer = None
        if self.scanning and self.owner and self.adapter:
            self.call(self.adapter, ADAPTER, "StopDiscovery")
        self.scanning = False

    def settings(self):
        if not self.adapter or self.adapter not in self.data:
            self.open_settings = True
            return
        if self.target or self.connecting or self.page == "busy":
            return
        active = [(p, d) for p, d in self.devices() if d.get("Connected")]
        if len(active) == 1:
            self.details(active[0][0])
        else:
            self.adapter_settings()

    def header(self, text):
        self.body.add(row(button("Back", self.home, "tool", "go-previous"), label(text, "title")))

    def adapter_settings(self):
        self.clear("adapter")
        self.header("Bluetooth Settings")
        adapter = self.data[self.adapter][ADAPTER]
        self.body.add(label(title(adapter), "hint", True))
        self.body.add(label(adapter.get("Address", ""), "small"))
        switch = Gtk.Switch(active=adapter.get("Powered", False), valign=Gtk.Align.CENTER)
        switch.connect("state-set", self.power)
        self.body.add(row(label("Bluetooth"), switch))
        if adapter.get("Powered"):
            visible = adapter.get("Discoverable", False)
            limit = adapter.get("DiscoverableTimeout", 0)
            if visible or limit:
                action = "Stop sharing visibility" if visible else f"Make visible for {limit} seconds"
                self.body.add(button(action, lambda: self.set_value(
                    self.adapter, ADAPTER, "Discoverable", not visible)))
            for path, dev in self.devices():
                if dev.get("Connected"):
                    self.body.add(self.device_row(path, dev))
        self.body.show_all()

    def details(self, path):
        dev = self.data.get(path, {}).get(DEVICE)
        if not dev:
            self.home("This device is no longer available.")
            return
        self.clear("device")
        self.selected = path
        self.header(title(dev))
        active = dev.get("Connected")
        status = "Connected" if active else "Not connected"
        if active and self.battery(path):
            status += "  ·  Battery " + self.battery(path)
        self.body.add(label(status, "hint"))
        self.body.add(label(dev.get("Address", ""), "small"))
        if active:
            self.body.add(button("Disconnect", lambda: self.action(path, "Disconnect", "Disconnecting…")))
        elif dev.get("Paired") or dev.get("Bonded"):
            self.body.add(button("Connect", lambda: self.connect_device(path), "primary"))
        else:
            self.body.add(button("Pair & Connect", lambda: self.pair(path), "primary"))
            if dev.get("Trusted"):
                self.body.add(button("Connect without pairing", lambda: self.connect_device(path)))
        if known(dev) or active:
            box = style(Gtk.Box(orientation=VERTICAL, spacing=8), "group")
            trusted = Gtk.Switch(active=dev.get("Trusted", False), valign=Gtk.Align.CENTER)
            alias = Gtk.Entry(text=title(dev), max_length=248)
            box.add(label("Device name", "key"))
            box.add(alias)
            box.add(row(label("Trusted device"), trusted))
            box.add(label("Trust allows this device to connect without asking each time.", "small", True))
            self.body.add(box)
            def apply():
                changes = []
                text = alias.get_text().strip()
                if not text or len(text.encode()) > 248:
                    self.message("Enter a name of up to 248 bytes.")
                    return
                if text != title(dev):
                    changes.append(("Alias", text))
                if trusted.get_active() != dev.get("Trusted", False):
                    changes.append(("Trusted", trusted.get_active()))
                self.save_device(path, changes)
            self.body.add(button("Save", apply, "primary"))
            self.body.add(button("Forget Device…", lambda: self.confirm(path), "danger"))
        self.body.add(button("Adapter Settings", self.adapter_settings, "settings"))
        self.body.show_all()

    def confirm(self, path):
        dev = self.data.get(path, {}).get(DEVICE)
        if not dev:
            self.home()
            return
        self.clear("confirm")
        self.header(title(dev))
        self.body.add(label("Disconnect and remove this device? You may need to pair again.", "hint", True))
        def remove():
            self.wait("Removing device…")
            self.call(self.adapter, ADAPTER, "RemoveDevice", V("(o)", (path,)), self.done)
        self.body.add(row(button("Cancel", self.home), button("Forget", remove, "danger")))
        self.body.show_all()

    def set_value(self, path, interface, key, value, callback=None):
        self.wait("Saving settings…")
        arg = V("b", value) if isinstance(value, bool) else V("s", value)
        self.call(path, PROPS, "Set", V("(ssv)", (interface, key, arg)), callback or self.done)

    def save_device(self, path, changes):
        if not changes:
            self.done(None, None)
            return
        key, value = changes[0]
        def next_change(reply, error):
            if error:
                self.failed(error)
            else:
                self.save_device(path, changes[1:])
        self.set_value(path, DEVICE, key, value, next_change)

    def wait(self, text):
        self.clear("busy")
        self.body.add(label(text, "hint", True))
        spinner = Gtk.Spinner()
        spinner.start()
        self.body.add(spinner)
        if self.target:
            self.body.add(button("Cancel", self.cancel_pair))
        self.body.show_all()

    def failed(self, error):
        messages = {
            "NotReady": "Bluetooth is not ready. Check the adapter and airplane mode.",
            "NotAuthorized": "Bluetooth access was denied.",
            "AccessDenied": "Bluetooth access was denied.",
            "AuthenticationFailed": "Pairing failed. Check the code and try again.",
            "AuthenticationCanceled": "Pairing canceled.",
            "AuthenticationRejected": "Pairing rejected by the device.",
            "AuthenticationTimeout": "Pairing timed out. Check pairing mode.",
            "InProgress": "Another Bluetooth operation is in progress.",
            "Timeout": "Bluetooth timed out. Check the device and try again.",
        }
        code = error.split(".")[-1]
        self.home(messages.get(code, f"Bluetooth: {code}. Check the device and try again."))

    def done(self, reply, error):
        self.target = self.connecting = None
        self.reject()
        if error:
            self.failed(error)
        else:
            self.clear("loading")
            self.message("Updating devices…")
        self.refresh()

    def action(self, path, method, text):
        self.stop_scan()
        self.wait(text)
        self.call(path, DEVICE, method, callback=self.done, timeout=45000)

    def connect_device(self, path):
        self.connecting = path
        self.action(path, "Connect", "Connecting…")

    def pair(self, path):
        self.stop_scan()
        self.target = path
        self.wait("Pairing…")
        def registered(reply, error):
            if not error:
                self.registered = True
            if self.target != path:
                return
            if error:
                self.done(None, error)
                return
            def paired(result, issue):
                if self.target != path:
                    return
                self.reject()
                self.target = None
                if issue:
                    self.done(None, issue)
                elif self.data.get(path, {}).get(DEVICE, {}).get("Connected"):
                    self.done(None, None)
                else:
                    self.connect_device(path)
            self.call(path, DEVICE, "Pair", callback=paired, timeout=95000)
        if self.registered:
            registered(None, None)
        else:
            self.call("/org/bluez", MANAGER, "RegisterAgent",
                      V("(os)", (AGENT, "KeyboardDisplay")), registered)

    def reject(self):
        if self.request:
            self.request.return_dbus_error(BLUEZ + ".Error.Rejected", "Pairing rejected")
            self.request = None

    def cancel_pair(self):
        if self.connecting:
            self.reject()
            self.wait("Canceling…")
        if self.target:
            target, self.target = self.target, None
            self.reject()
            self.call(target, DEVICE, "CancelPairing")
            self.home("Pairing canceled.")

    def agent_call(self, bus, sender, path, interface, method, params, invocation):
        args = params.unpack()
        if sender != self.owner or (args and args[0] != (self.target or self.connecting)):
            invocation.return_dbus_error(BLUEZ + ".Error.Rejected", "Unexpected pairing request")
            return
        if method in ("Cancel", "Release"):
            self.reject()
            if method == "Release":
                self.registered = False
            if self.target or self.connecting:
                self.wait("Waiting for device…")
            invocation.return_value(None)
            return
        self.reject()
        self.clear("pair")
        dev = self.data.get(args[0], {}).get(DEVICE, {})
        self.body.add(label(title(dev), "title"))
        self.body.add(label(dev.get("Address", ""), "small"))
        if method.startswith("Display"):
            code = str(args[1]).zfill(6) if method == "DisplayPasskey" else args[1]
            self.body.add(label("Enter this code on the other device.", "hint", True))
            self.body.add(label(code, "title"))
            invocation.return_value(None)
            self.body.add(button("Cancel", self.cancel_pair))
        else:
            self.request = invocation
            entry = None
            if method in ("RequestPasskey", "RequestPinCode"):
                entry = Gtk.Entry(placeholder_text="Pairing code", max_length=16)
                self.body.add(entry)
            elif method == "RequestConfirmation":
                self.body.add(label("Do the codes on both devices match?", "hint", True))
                self.body.add(label(f"{args[1]:06d}", "title"))
            elif method == "AuthorizeService":
                self.body.add(label("Allow service " + args[1] + "?", "hint", True))
            else:
                self.body.add(label("Allow pairing with this device?", "hint", True))

            def accept(*_):
                result = None
                if entry:
                    code = entry.get_text()
                    if method == "RequestPasskey":
                        if not code.isascii() or not code.isdigit() or len(code) > 6:
                            self.message("Enter up to six digits.")
                            return
                        result = V("(u)", (int(code),))
                    elif not 1 <= len(code.encode()) <= 16:
                        self.message("Enter a PIN of 1–16 bytes.")
                        return
                    else:
                        result = V("(s)", (code,))
                self.request = None
                invocation.return_value(result)
                self.wait("Completing pairing…")

            if entry:
                entry.connect("activate", accept)
            self.body.add(row(button("Cancel", self.cancel_pair), button("Confirm", accept, "primary")))
        self.body.show_all()


def activate(app, settings=False):
    if hasattr(app, "menu"):
        if settings:
            app.menu.settings()
            app.menu.present()
            return
        if app.menu.window.get_visible():
            app.menu.close()
        else:
            app.menu.present()
        return
    css = Gtk.CssProvider()
    css.load_from_path(str(Path(__file__).with_name("style.css")))
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    app.menu = Menu(app, settings)


def command_line(app, command):
    activate(app, "settings" in command.get_arguments()[1:])
    return 0


if __name__ == "__main__":
    app = Gtk.Application(application_id="local.waybar.BluetoothMenu",
                          flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
    app.connect("command-line", command_line)
    app.run(sys.argv)
