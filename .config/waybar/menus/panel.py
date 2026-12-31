"""Shared GTK layer surface for the sound and power menus."""

import sys
from pathlib import Path

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gdk, Gio, GLib, Gtk, GtkLayerShell as Layer, Pango

VERTICAL = Gtk.Orientation.VERTICAL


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


class Panel:
    def __init__(self, app, name):
        self.app = app
        self.window = win = Gtk.ApplicationWindow(application=app)
        win.set_name("panel-overlay")
        win.set_decorated(False)
        win.set_visual(win.get_screen().get_rgba_visual())
        Layer.init_for_window(win)
        Layer.set_namespace(win, "waybar-" + name)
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
        self.notice = label("", "notice", True)
        self.card.add(self.notice)
        self.body = Gtk.Box(orientation=VERTICAL, spacing=8)
        self.card.add(self.body)
        win.connect("key-press-event", self.key)
        win.connect("delete-event", lambda *_: self.close())

    def close(self):
        self.app.quit()
        return True

    def key(self, win, event):
        return self.close() if event.keyval == Gdk.KEY_Escape else False

    def clear(self):
        self.message("")
        for widget in self.body.get_children():
            widget.destroy()

    def message(self, text):
        self.notice.set_text(text)
        self.notice.set_visible(bool(text))

    def show(self):
        self.window.show_all()
        self.notice.set_visible(bool(self.notice.get_text()))
        self.window.present()

    def item(self, text, symbol, action, css="network", selected=False):
        btn = style(Gtk.Button(), css)
        parts = [icon(symbol), label(text)]
        if selected:
            parts.append(icon("object-select"))
        btn.add(row(*parts))
        btn.set_tooltip_text(text)
        btn.connect("clicked", lambda *_: action())
        self.body.add(btn)
        return btn


def run(menu):
    def activate(app):
        if hasattr(app, "panel"):
            app.panel.close()
            return
        css = Gtk.CssProvider()
        css.load_from_path(str(Path(__file__).with_name("style.css")))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        app.panel = menu(app)
        app.panel.show()

    app = Gtk.Application(application_id="local.waybar." + menu.__name__)
    app.connect("activate", activate)
    app.run(sys.argv)
