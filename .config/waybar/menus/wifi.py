"""Waybar Wi-Fi popover for Hyprland. Run with the system Python."""

import getpass
import ipaddress
import sys
import re
import subprocess
import uuid
from pathlib import Path

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
gi.require_version("NM", "1.0")
from gi.repository import Gdk, Gio, GLib, Gtk, GtkLayerShell as Layer, NM, Pango

Security = getattr(NM, "80211ApSecurityFlags")
Privacy = getattr(NM, "80211ApFlags").PRIVACY
VERTICAL = Gtk.Orientation.VERTICAL


def security(ap):
    flags = ap.get_rsn_flags() | ap.get_wpa_flags()
    if flags & Security.KEY_MGMT_PSK:
        return "wpa-psk"
    if flags & Security.KEY_MGMT_SAE:
        return "sae"
    if flags & (Security.KEY_MGMT_OWE | Security.KEY_MGMT_OWE_TM):
        return "owe"
    if flags or ap.get_flags() & Privacy:
        return "advanced"
    return "open"


def name(ap):
    return NM.utils_ssid_to_utf8(ap.get_ssid().get_data()) or "Hidden network"


def profile(ap, password, auto):
    """Build a user-specific connection without passing secrets to a shell."""
    conn = NM.SimpleConnection.new()
    base = NM.SettingConnection.new()
    base.set_properties(id=name(ap), uuid=str(uuid.uuid4()),
                        type=NM.SETTING_WIRELESS_SETTING_NAME, autoconnect=auto)
    base.add_permission("user", getpass.getuser(), None)
    conn.add_setting(base)
    wifi = NM.SettingWireless.new()
    wifi.set_properties(ssid=ap.get_ssid(), mode="infrastructure")
    conn.add_setting(wifi)
    kind = security(ap)
    if kind == "advanced":
        raise ValueError("Use Network Settings for this security type.")
    if kind != "open":
        sec = NM.SettingWirelessSecurity.new()
        sec.props.key_mgmt = kind
        if kind != "owe":
            length = len(password.encode())
            if kind == "wpa-psk" and not (8 <= length <= 63 or re.fullmatch("[0-9a-fA-F]{64}", password)):
                raise ValueError("Enter 8–63 bytes or a 64-digit hexadecimal key.")
            if kind == "sae" and not 1 <= length <= 63:
                raise ValueError("Enter a WPA3 password of up to 63 bytes.")
            sec.props.psk = password
        conn.add_setting(sec)
    conn.verify()
    return conn


def networks(device):
    """Show the active access point or the strongest one per SSID and security type."""
    current = device.get_active_access_point()
    seen = set()
    for ap in sorted(device.get_access_points(),
                     key=lambda a: (a != current, -a.get_strength())):
        if not ap.get_ssid() or not ap.get_ssid().get_size():
            continue
        key = (ap.get_ssid().get_data(), security(ap))
        if key not in seen:
            seen.add(key)
            yield ap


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


def parse_dns(text):
    if not text.strip():
        return ""
    return ",".join(str(ipaddress.IPv4Address(x.strip())) for x in text.split(","))


class Menu:
    def __init__(self, app, settings=False):
        self.open_settings = settings
        self.client = self.device = self.pending = None
        self.busy = False
        self.timeout = None
        self.page = "list"
        self.signature = None
        self.window = win = Gtk.ApplicationWindow(application=app)
        win.set_name("wifi-overlay")
        win.set_decorated(False)
        win.set_visual(win.get_screen().get_rgba_visual())
        Layer.init_for_window(win)
        Layer.set_namespace(win, "waybar-wifi")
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
        self.notice = label("Loading networks…", "notice", True)
        self.card.add(self.notice)
        self.body = Gtk.Box(orientation=VERTICAL, spacing=8)
        self.card.add(self.body)
        self.footer = Gtk.Box(orientation=VERTICAL, spacing=8)
        self.footer.add(Gtk.Separator())
        self.footer.add(button("Network Settings…", self.settings, "settings"))
        self.card.add(self.footer)
        win.connect("key-press-event", self.key)
        win.connect("delete-event", lambda *_: self.close())
        self.present()
        NM.Client.new_async(None, self.ready)

    def present(self):
        # A layer surface follows the output with the pointer on first map.
        self.window.show_all()
        self.footer.set_visible(self.page == "list")
        self.notice.set_visible(bool(self.notice.get_text()))
        self.window.present()

    def close(self):
        if self.busy:
            self.window.hide()
        else:
            self.window.get_application().quit()
        return True

    def key(self, win, event):
        if event.keyval == Gdk.KEY_Escape:
            return self.close()
        return False

    def settings(self):
        if self.busy:
            return
        if not self.client:
            self.open_settings = True
            return
        device = self.device
        ac = device and device.get_active_connection()
        ap = device and device.get_active_access_point()
        saved = ac and ac.get_connection()
        if not ap or not ap.get_ssid() or not saved or ac.get_state() != NM.ActiveConnectionState.ACTIVATED:
            self.home("Connect to Wi-Fi to view its settings.")
            return

        self.clear("settings")
        self.header(ap)
        self.editing = ac
        base = saved.get_setting_connection()
        ip = ac.get_ip4_config()
        ipv4 = saved.get_setting_ip4_config()
        channel = NM.utils_wifi_freq_to_channel(ap.get_frequency())
        summary = f"Connected  ·  {ap.get_strength()}%  ·  {ap.get_frequency()} MHz  ·  Ch {channel}"
        self.body.add(label(summary, "small"))
        info = style(Gtk.Box(orientation=VERTICAL, spacing=8), "group")
        self.body.add(info)

        def field(title, text):
            value = label(text or "—", "value")
            value.set_xalign(1)
            value.set_selectable(True)
            value.set_tooltip_text(text or "")
            key = Gtk.Label(label=title, xalign=0)
            style(key, "key")
            line = Gtk.Box(spacing=8)
            line.pack_start(key, False, False, 0)
            line.pack_end(value, True, True, 0)
            info.add(line)

        field("Interface", device.get_iface())
        field("IPv4", ", ".join(a.get_address() for a in ip.get_addresses()) if ip else "")
        field("Router", ip.get_gateway() if ip else "")
        field("IPv4 DNS", ", ".join(ip.get_nameservers()) if ip else "")
        field("Access point", ap.get_bssid())

        options = style(Gtk.Box(orientation=VERTICAL, spacing=9), "group")
        self.body.add(options)
        auto = Gtk.Switch(active=base.get_autoconnect(), valign=Gtk.Align.CENTER)
        options.add(row(label("Connect automatically"), auto))
        modes = ("Auto", "Yes", "No")
        original_mode = int(base.get_metered())
        if original_mode not in range(3):
            original_mode = 0
        mode = button(modes[original_mode], lambda: cycle(), "choice")

        def cycle():
            mode.set_label(modes[(modes.index(mode.get_label()) + 1) % 3])

        mode.set_tooltip_text("Cycle between automatic, metered and unmetered")
        options.add(row(label("Metered connection"), mode))
        dns = None
        original_dns = ""
        if ipv4 and ipv4.get_method() == "auto":
            original_dns = ", ".join(ipv4.get_dns(i) for i in range(ipv4.get_num_dns()))
            dns = Gtk.Entry(text=original_dns, placeholder_text="Automatic (DHCP)")
            options.add(label("IPv4 DNS servers", "key"))
            options.add(dns)
            options.add(label("Separate addresses with commas. Clear for DHCP.", "small", True))
        self.body.add(label("DNS changes take effect on reconnect.", "small", True))

        def apply():
            if not self.active_profile(ac):
                self.home("The active network changed. Reopen settings.")
                return
            changes = {}
            if auto.get_active() != base.get_autoconnect():
                changes["connection.autoconnect"] = "yes" if auto.get_active() else "no"
            selected = modes.index(mode.get_label())
            if selected != original_mode:
                changes["connection.metered"] = ("unknown", "yes", "no")[selected]
            if dns is not None and dns.get_text().strip() != original_dns:
                try:
                    addresses = parse_dns(dns.get_text())
                except ValueError:
                    self.message("Enter IPv4 addresses, for example 1.1.1.1, 9.9.9.9.")
                    dns.grab_focus()
                    return
                changes["ipv4.dns"] = addresses
                changes["ipv4.ignore-auto-dns"] = "yes" if addresses else "no"
            if changes:
                self.save_settings(saved.get_uuid(), changes)
            else:
                self.home()

        save = button("Save", apply, "primary")
        save.set_hexpand(True)
        writable = not base.get_read_only() and not saved.get_unsaved()
        options.set_sensitive(writable)
        save.set_sensitive(writable)
        if not writable:
            self.message("This profile is temporary or read-only.")
        self.body.add(row(button("Cancel", self.home), save))
        self.body.add(Gtk.Separator())
        self.body.add(row(button("Disconnect", lambda: self.disconnect(ap)),
                          button("Forget Network…", lambda: self.confirm(ap, saved), "danger")))
        self.body.show_all()

    def active_profile(self, connection):
        return (self.device.get_active_connection() == connection
                and connection.get_state() == NM.ActiveConnectionState.ACTIVATED)

    def save_settings(self, profile_id, changes):
        # Modify only requested fields by UUID. Never fetch or resubmit saved secrets.
        argv = ["/usr/bin/nmcli", "--wait", "12", "connection", "modify", "uuid", profile_id]
        for field, value in changes.items():
            argv.extend([field, value])
        self.start("Saving settings…")
        try:
            flags = Gio.SubprocessFlags.STDOUT_SILENCE | Gio.SubprocessFlags.STDERR_SILENCE
            proc = Gio.Subprocess.new(argv, flags)
            proc.wait_check_async(None, self.settings_saved)
        except GLib.Error:
            self.finish("Could not start nmcli.")

    def settings_saved(self, proc, result, *_):
        try:
            proc.wait_check_finish(result)
            self.finish("Settings saved.")
        except GLib.Error:
            self.finish("Settings could not be saved. Check permissions and values.")

    def system_editor(self):
        try:
            subprocess.Popen(["nm-connection-editor"])
            self.close()
        except OSError:
            self.message("Install nm-connection-editor for advanced settings.")

    def message(self, text=""):
        self.notice.set_text(text)
        self.notice.set_visible(bool(text))

    def clear(self, page):
        self.page = page
        self.scroll = None
        self.footer.set_visible(page == "list")
        self.signature = None
        for child in self.body.get_children():
            child.destroy()
        self.message()

    def ready(self, source, result, *_):
        try:
            self.client = NM.Client.new_finish(result)
        except GLib.Error:
            self.message("Cannot access NetworkManager.")
            return
        self.home()
        if self.open_settings:
            self.open_settings = False
            self.settings()
        GLib.timeout_add(850, self.refresh)
        if self.device and self.client.wireless_get_enabled():
            self.scan(quiet=True)

    def home(self, text=""):
        self.clear("list")
        self.refresh()
        self.message(text)

    def refresh(self):
        if self.page == "settings" and not self.active_profile(self.editing):
            self.home("The active network changed.")
            return True
        if self.page != "list" or self.busy:
            return True
        c = self.client
        devices = [d for d in c.get_devices() if isinstance(d, NM.DeviceWifi)]
        dev = next((d for d in devices if d.get_active_access_point()), next(iter(devices), None))
        enabled = c.wireless_get_enabled()
        hardware = c.wireless_hardware_get_enabled()
        aps = list(networks(dev)) if dev and enabled and hardware else []
        active = dev.get_active_access_point() if dev else None
        saved = dev.get_available_connections() if dev else []
        items = [(ap, next((p for p in saved if ap.connection_valid(p)), None)) for ap in aps]
        sig = (c.get_nm_running(), dev, enabled, hardware, active, dev and dev.get_state(),
               [(a.get_path(), a.get_strength() if a == active else a.get_strength() // 25, p) for a, p in items])
        if sig == self.signature:
            return True
        self.signature = sig
        self.device = dev
        offset = getattr(self, "scroll", None)
        pos = offset.get_vadjustment().get_value() if offset else 0
        self.scroll = None
        for child in self.body.get_children():
            child.destroy()
        toggle = Gtk.Switch(active=enabled, valign=Gtk.Align.CENTER)
        toggle.set_sensitive(bool(dev and hardware))
        toggle.connect("state-set", self.toggle)
        self.body.add(style(row(label("Wi-Fi", "title"), toggle), "heading"))
        if not c.get_nm_running():
            self.body.add(label("NetworkManager is not running.", "hint"))
        elif not dev:
            self.body.add(label("No Wi-Fi adapter found.", "hint"))
        elif not hardware:
            self.body.add(label("Wi-Fi is blocked by hardware.", "hint"))
        elif not enabled:
            self.body.add(label("Wi-Fi is off.", "hint"))
        elif not dev.get_managed():
            self.body.add(label("NetworkManager does not manage this adapter.", "hint", True))
        else:
            if active and active.get_ssid():
                ac = dev.get_active_connection()
                self.body.add(self.network_row(active, ac and ac.get_connection(), True))
            self.body.add(row(label("Other Networks" if active else "Networks", "subtitle"),
                              button("Refresh", self.scan, "tool", "view-refresh")))
            others = [(a, p) for a, p in items if a != active]
            if others:
                listing = Gtk.Box(orientation=VERTICAL, spacing=2)
                for ap, saved_profile in others:
                    listing.add(self.network_row(ap, saved_profile, False))
                self.scroll = scroll = Gtk.ScrolledWindow()
                scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
                scroll.set_max_content_height(296)
                scroll.set_propagate_natural_height(True)
                scroll.add(listing)
                listing.show_all()
                scroll.set_min_content_height(min(296, listing.get_preferred_height()[1]))
                self.body.add(scroll)
                if pos:
                    GLib.idle_add(self.restore_scroll, scroll, pos)
            else:
                self.body.add(label("No other networks in range.", "hint"))
        self.body.show_all()
        return True

    def restore_scroll(self, scroll, pos):
        if scroll == self.scroll:
            scroll.get_vadjustment().set_value(pos)
        return False

    def network_row(self, ap, saved, active):
        level = ("weak", "ok", "good", "excellent")[min(3, ap.get_strength() // 25)]
        signal = icon("network-wireless-signal-" + level)
        signal.set_tooltip_text(f"{ap.get_strength()}%")
        title = label(name(ap))
        title.set_tooltip_text(name(ap))
        if active:
            lines = Gtk.Box(orientation=VERTICAL, spacing=1, hexpand=True)
            lines.add(title)
            status = "Connected" if self.device.get_state() == NM.DeviceState.ACTIVATED else "Connecting…"
            lines.add(label(f"{status}  ·  {ap.get_strength()}%", "small"))
            title = lines
        contents = [signal, title]
        if security(ap) not in ("open", "owe"):
            contents.append(icon("network-wireless-encrypted"))
        if active:
            contents.append(icon("object-select"))
        elif saved:
            contents.append(label("Saved", "small"))
            contents[-1].set_ellipsize(Pango.EllipsizeMode.NONE)
        item = style(Gtk.Button(), "current" if active else "network")
        item.add(row(*contents))
        item.connect("clicked", lambda *_: self.select(ap, saved, active))
        if active or saved:
            tools = button("Connection options", lambda: self.details(ap, saved, active),
                           "tool", "view-more-horizontal")
            item.set_hexpand(True)
            return row(item, tools)
        return item

    def select(self, ap, saved, active):
        if active:
            self.details(ap, saved, True)
        elif saved:
            self.join(ap, saved)
        else:
            self.form(ap)

    def header(self, ap):
        self.body.add(row(button("Back", self.home, "tool", "go-previous"),
                          label(name(ap), "title")))

    def details(self, ap, saved, active):
        if active:
            self.settings()
            return
        self.clear("details")
        self.header(ap)
        state = "Saved"
        self.body.add(label(f"{state}  ·  {ap.get_strength()}%  ·  {ap.get_frequency()} MHz", "hint"))
        if saved:
            self.body.add(button("Connect", lambda: self.join(ap, saved), "primary"))
            self.body.add(button("Forget Network…", lambda: self.confirm(ap, saved), "danger"))
        self.body.show_all()

    def confirm(self, ap, saved):
        self.clear("confirm")
        self.header(ap)
        self.body.add(label("Remove the saved profile and password? This can disconnect Wi-Fi.", "hint", True))
        self.body.add(row(button("Cancel", self.home),
                          button("Forget", lambda: self.forget(saved), "danger")))
        self.body.show_all()

    def form(self, ap):
        self.clear("join")
        self.header(ap)
        kind = security(ap)
        if kind == "advanced":
            self.body.add(label("Enterprise and legacy security require the system editor.", "hint", True))
            self.body.add(button("Open System Editor…", self.system_editor))
            self.body.show_all()
            return
        entry = Gtk.Entry(visibility=False, placeholder_text="Password")
        if kind in ("wpa-psk", "sae"):
            entry.set_input_purpose(Gtk.InputPurpose.PASSWORD)
            entry.set_icon_from_icon_name(Gtk.EntryIconPosition.SECONDARY, "view-reveal-symbolic")
            entry.connect("icon-release", self.reveal)
            self.body.add(entry)
        else:
            self.body.add(label("Open network" if kind == "open" else "Enhanced Open", "hint"))
        auto = Gtk.CheckButton(label="Connect automatically", active=True)
        self.body.add(auto)

        def submit(*_):
            self.join(ap, None, entry.get_text(), auto.get_active())

        entry.connect("activate", submit)
        connect = button("Connect", submit, "primary")
        connect.set_hexpand(True)
        self.body.add(row(button("Cancel", self.home), connect))
        self.body.show_all()
        if entry.get_visible():
            entry.grab_focus()

    def reveal(self, entry, position, event):
        entry.set_visibility(not entry.get_visibility())
        symbol = "view-conceal" if entry.get_visibility() else "view-reveal"
        entry.set_icon_from_icon_name(position, symbol + "-symbolic")

    def scan(self, quiet=False):
        if not quiet:
            self.message("Refreshing networks…")
        def done(device, result, *_):
            try:
                device.request_scan_finish(result)
                if self.page == "list" and not quiet:
                    self.message()
            except GLib.Error:
                if self.page == "list" and not quiet:
                    self.message("Scan unavailable. Try again in a few seconds.")
        self.device.request_scan_async(None, done)

    def toggle(self, switch, state):
        if not self.busy and state != self.client.wireless_get_enabled():
            self.start("Updating Wi-Fi…")
            self.client.dbus_set_property(
                NM.DBUS_PATH, NM.DBUS_INTERFACE, "WirelessEnabled",
                GLib.Variant("b", state), 5000, None, self.complete, "dbus_set_property")
        return True

    def start(self, text):
        self.busy = True
        self.clear("working")
        self.body.add(label(text, "hint", True))
        spinner = Gtk.Spinner()
        spinner.start()
        self.body.add(spinner)
        self.body.show_all()
        self.timeout = GLib.timeout_add_seconds(55, self.timed_out)

    def timed_out(self):
        self.timeout = None
        self.finish("NetworkManager is taking too long. Check the connection.")
        return False

    def finish(self, text=""):
        if self.timeout:
            GLib.source_remove(self.timeout)
        self.timeout = self.pending = None
        self.busy = False
        if not self.window.get_visible():
            self.close()
        else:
            self.home(text)

    def disconnect(self, ap):
        if self.device.get_active_access_point() != ap:
            self.home("The active network changed.")
            return
        self.start("Disconnecting…")
        self.device.disconnect_async(None, self.complete, "disconnect")

    def forget(self, saved):
        self.start("Removing profile…")
        saved.delete_async(None, self.complete, "delete")

    def complete(self, source, result, method):
        try:
            getattr(source, method + "_finish")(result)
            self.finish()
        except GLib.Error:
            self.finish("NetworkManager could not apply the change. Check permissions.")

    def join(self, ap, saved, password="", auto=True):
        if ap not in self.device.get_access_points():
            self.home("Network no longer in range.")
            return
        if saved:
            self.start("Connecting…")
            self.client.activate_connection_async(saved, self.device, ap.get_path(),
                                                  None, self.activated, False)
            return
        try:
            conn = profile(ap, password, auto)
        except (ValueError, GLib.Error) as err:
            self.message(str(err) if isinstance(err, ValueError) else "Check your password and network settings.")
            return
        self.start("Connecting…")
        # A failed attempt must not leave a profile with an incorrect key.
        options = GLib.Variant("a{sv}", {"persist": GLib.Variant("s", "volatile")})
        self.client.add_and_activate_connection2(conn, self.device, ap.get_path(),
                                                 options, None, self.activated, True)

    def activated(self, client, result, new):
        try:
            if new:
                active, _ = client.add_and_activate_connection2_finish(result)
            else:
                active = client.activate_connection_finish(result)
        except GLib.Error:
            self.finish("Unable to connect. Check the network and your permissions.")
            return
        if not self.busy:
            return
        self.pending = active
        active.connect("state-changed", self.state_changed, new)
        self.state_changed(active, active.get_state(), active.get_state_reason(), new)

    def state_changed(self, active, state, reason, new):
        if active != self.pending:
            return
        if state == NM.ActiveConnectionState.ACTIVATED:
            self.pending = None
            if new and active.get_connection():
                active.get_connection().save_async(None, self.saved)
            else:
                self.finish()
        elif state == NM.ActiveConnectionState.DEACTIVATED:
            reasons = NM.ActiveConnectionStateReason
            if reason == reasons.IP_CONFIG_INVALID:
                self.finish("Could not obtain an IP address.")
            elif new:
                self.finish("Connection failed. Check the password and try again.")
            else:
                self.finish("Connection failed. Check the saved password in Network Settings.")

    def saved(self, connection, result, *_):
        try:
            connection.save_finish(result)
            self.finish()
        except GLib.Error:
            self.finish("Connected, but the profile could not be saved.")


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
    app = Gtk.Application(application_id="local.waybar.WifiMenu",
                          flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
    app.connect("command-line", command_line)
    app.run(sys.argv)
