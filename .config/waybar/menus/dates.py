"""Read-only monthly calendar for the Waybar clock."""

from datetime import date
import json
import subprocess

from panel import Gdk, GLib, Gtk, Panel, button, label, row, run, style


CARD_WIDTH = 308


def calendar_margin(cursor, monitors):
    # Hyprland uses global logical coordinates; GTK margins are output-local.
    for monitor in monitors:
        width, height = monitor["width"], monitor["height"]
        if monitor["transform"] % 2:
            width, height = height, width
        width = round(width / monitor["scale"])
        height = round(height / monitor["scale"])
        x = cursor["x"] - monitor["x"]
        y = cursor["y"] - monitor["y"]
        if 0 <= x < width and 0 <= y < height:
            return max(16, min(width - CARD_WIDTH - 16, width - x - CARD_WIDTH // 2))
    return 16


def clock_margin():
    def query(command):
        return json.loads(subprocess.check_output(
            ["hyprctl", "-j", command], timeout=0.4, stderr=subprocess.DEVNULL))
    try:
        return calendar_margin(query("cursorpos"), query("monitors"))
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, ZeroDivisionError):
        return 16


class CalendarMenu(Panel):
    def __init__(self, app):
        super().__init__(app, "calendar")
        self.card.set_size_request(CARD_WIDTH, -1)
        self.card.get_parent().set_margin_end(clock_margin())
        self.scroll_delta = 0
        self.title = label("", "month-title")
        self.prev = button("Previous month", lambda: self.move(-1), "tool", "go-previous")
        self.next = button("Next month", lambda: self.move(1), "tool", "go-next")
        self.body.add(row(self.title, self.prev, self.next))

        grid = Gtk.Grid(column_homogeneous=True, row_spacing=3, hexpand=True)
        self.body.add(grid)
        for col, day in enumerate(("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")):
            heading = style(Gtk.Label(label=day), "weekday")
            if col >= 5:
                style(heading, "weekend")
            grid.attach(heading, col, 0, 1, 1)
        self.cells = []
        for i in range(42):
            cell = style(Gtk.Label(), "date-cell")
            if i % 7 >= 5:
                style(cell, "weekend")
            grid.attach(cell, i % 7, 1 + i // 7, 1, 1)
            self.cells.append(cell)

        self.body.add(Gtk.Separator())
        self.caption = label("", "key")
        self.body.add(row(self.caption, button("Today", self.today, "choice")))
        self.window.add_events(Gdk.EventMask.SCROLL_MASK | Gdk.EventMask.SMOOTH_SCROLL_MASK)
        self.window.connect("scroll-event", self.scroll)
        self.today()
        GLib.timeout_add_seconds(15, self.check_date)

    def today(self):
        self.now = date.today()
        self.month = self.now.replace(day=1)
        self.draw_month()

    def check_date(self):
        if date.today() != self.now:
            if self.month == self.now.replace(day=1):
                self.today()
            else:
                self.now = date.today()
                self.draw_month()
        return True

    def move(self, step):
        year, month = divmod(self.month.year * 12 + self.month.month - 1 + step, 12)
        if 1 <= year <= 9999:
            self.month = date(year, month + 1, 1)
            self.draw_month()

    def draw_month(self):
        self.title.set_text(self.month.strftime("%B %Y").capitalize())
        self.caption.set_text(self.now.strftime("%a, %d %b %Y").title())
        self.prev.set_sensitive(self.month != date.min)
        self.next.set_sensitive(self.month != date(9999, 12, 1))
        start = self.month.toordinal() - self.month.weekday()
        for i, cell in enumerate(self.cells):
            ordinal = start + i
            day = date.fromordinal(ordinal) if 1 <= ordinal <= date.max.toordinal() else None
            cell.set_text(str(day.day) if day else "")
            context = cell.get_style_context()
            for css, active in (("outside", day and day.month != self.month.month),
                                ("today", day == self.now)):
                if active:
                    context.add_class(css)
                else:
                    context.remove_class(css)

    def scroll(self, widget, event):
        if event.direction == Gdk.ScrollDirection.SMOOTH:
            self.scroll_delta += event.get_scroll_deltas()[2]
            if abs(self.scroll_delta) < 1:
                return True
            step = 1 if self.scroll_delta > 0 else -1
            self.scroll_delta = 0
        else:
            step = -1 if event.direction in (Gdk.ScrollDirection.UP, Gdk.ScrollDirection.LEFT) else 1
        self.move(step)
        return True

    def key(self, win, event):
        if event.keyval in (Gdk.KEY_Left, Gdk.KEY_Page_Up):
            self.move(-1)
        elif event.keyval in (Gdk.KEY_Right, Gdk.KEY_Page_Down):
            self.move(1)
        elif event.keyval == Gdk.KEY_Home:
            self.today()
        else:
            return super().key(win, event)
        return True


if __name__ == "__main__":
    run(CalendarMenu)
