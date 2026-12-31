"""Session actions for Hyprland. Only execute after explicit confirmation."""

import shutil
import subprocess
from pathlib import Path

from panel import Gtk, Panel, button, label, row, run, style


class PowerMenu(Panel):
    def __init__(self, app):
        super().__init__(app, "power")
        self.locker = shutil.which("hyprlock") or shutil.which("swaylock")
        self.home()

    def home(self):
        self.clear()
        minutes = int(float(Path("/proc/uptime").read_text().split()[0]) // 60)
        uptime = f"Up {minutes // 60}h {minutes % 60}m"
        self.body.add(style(row(label("Power", "title"), Gtk.Label(label=uptime)), "heading"))
        lock = self.item("Lock Screen", "system-lock-screen", self.lock)
        if not self.locker:
            lock.set_sensitive(False)
            lock.set_tooltip_text("Install hyprlock or swaylock to lock the screen.")
            lock.get_child().pack_end(style(Gtk.Label(label="Needs hyprlock"), "small"), False, False, 0)
        self.item("Sleep", "weather-clear-night", lambda: self.confirm(
            "Sleep", ["systemctl", "suspend"],
            "Suspend this computer? This menu does not lock the screen."))
        self.item("Log Out", "system-log-out", lambda: self.confirm(
            "Log Out", ["hyprctl", "dispatch", "exit"], "End your Hyprland session?"))
        self.body.add(Gtk.Separator())
        self.item("Restart", "system-reboot", lambda: self.confirm(
            "Restart", ["systemctl", "reboot"], "Restart this computer?"))
        self.item("Shut Down", "system-shutdown", lambda: self.confirm(
            "Shut Down", ["systemctl", "poweroff"], "Turn off this computer?"), "destructive")
        self.body.show_all()

    def lock(self):
        if self.locker:
            self.execute([self.locker])

    def confirm(self, title, command, question):
        self.clear()
        self.body.add(label(title, "title"))
        self.body.add(label(question, "hint", True))
        if title != "Sleep":
            self.body.add(label("Save your work before continuing.", "small", True))
        cancel = button("Cancel", self.home)
        submit = button(title, lambda: self.execute(command), "danger")
        submit.set_hexpand(True)
        self.body.add(row(cancel, submit))
        self.body.show_all()
        cancel.grab_focus()

    def execute(self, command):
        try:
            if command[0] == self.locker:
                subprocess.Popen(command, start_new_session=True)
            else:
                subprocess.run(command, timeout=5, check=True, capture_output=True)
            self.close()
        except (OSError, subprocess.SubprocessError):
            self.message("Action unavailable. Check your session and permissions.")


if __name__ == "__main__":
    run(PowerMenu)
