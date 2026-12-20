#!/usr/bin/env python3
"""DrOS Update: one place to keep DrOS, Arch packages, Flatpak apps and drivers up to date.

Checking runs as you (checkupdates uses a private copy of the package database, so it never
touches the system). Installing runs one helper as root through pkexec, which asks for your
password the way Windows asks for an administrator's OK.

    dros-update            open the window
    dros-update --notify   check quietly; show a notification if updates are ready
"""
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPLY = "/usr/lib/dros-update/dros-update-apply"
# An update to any of these only takes effect after a restart.
RESTART = re.compile(r"^(linux|linux-lts|linux-zen|linux-firmware.*|nvidia.*|mesa|lib32-mesa|systemd|glibc|"
                     r"amd-ucode|intel-ucode|plasma-workspace|kwin|sddm|dbus.*|pipewire|wireplumber)$")
DROS_PREFIXES = ("dros-", "dro-")


def check_pacman():
    """[(name, old, new)] from checkupdates; raises RuntimeError with a readable reason."""
    if not shutil.which("checkupdates"):
        raise RuntimeError("checkupdates is missing (install pacman-contrib).")
    r = subprocess.run(["checkupdates", "--nocolor"], capture_output=True, text=True, timeout=300)
    if r.returncode == 2:  # no updates
        return []
    if r.returncode != 0:
        msg = (r.stderr or r.stdout).strip().splitlines()
        raise RuntimeError(msg[-1] if msg else "Couldn't reach the update servers.")
    out = []
    for line in r.stdout.splitlines():
        m = re.match(r"(\S+) (\S+) -> (\S+)", line.strip())
        if m:
            out.append(m.groups())
    return out


def check_flatpak():
    """[(app id, '', '')] for Flatpak apps with updates, system and per-user."""
    if not shutil.which("flatpak"):
        return []
    found = []
    for scope in ("--system", "--user"):
        r = subprocess.run(["flatpak", "remote-ls", "--updates", scope, "--columns=application"],
                           capture_output=True, text=True, timeout=120)
        found += [(a.strip(), "", "") for a in r.stdout.splitlines() if a.strip()]
    return found


def check_drivers():
    if not shutil.which("dros-drivers"):
        return {"status": "none"}
    r = subprocess.run(["dros-drivers", "check"], capture_output=True, text=True, timeout=30)
    info = dict(line.split("=", 1) for line in r.stdout.splitlines() if "=" in line)
    # "AD107M [GeForce RTX 4060 Max-Q / Mobile]" -> "GeForce RTX 4060 Max-Q / Mobile"
    m = re.search(r"\[([^\]]+)\]", info.get("gpu", ""))
    if m:
        info["gpu"] = m.group(1)
    return info


def notify():
    """Background check (systemd user timer): a notification only if there's something to do."""
    try:
        n = len(check_pacman()) + len(check_flatpak())
    except Exception:
        return 0
    drivers = check_drivers().get("status") == "available"
    if not n and not drivers:
        return 0
    if n:
        title = "Updates are ready"
        body = f"{n} update{'s' if n != 1 else ''} for DrOS and your apps."
    else:
        title = "A graphics driver is available"
        body = "Install it from DrOS Update for better gaming performance."
    if shutil.which("notify-send"):
        r = subprocess.run(["notify-send", "-a", "DrOS Update", "-i", "dros-update", "-w",
                            "-A", "open=Open DrOS Update", title, body], capture_output=True, text=True)
        if r.stdout.strip() == "open":
            subprocess.Popen([sys.executable, __file__], start_new_session=True)
    return 0


def main():
    if "--notify" in sys.argv:
        return notify()

    from PySide6.QtCore import QObject, QProcess, QThread, Property, Signal, Slot
    from PySide6.QtGui import QFontDatabase, QGuiApplication, QIcon
    from PySide6.QtQml import QQmlApplicationEngine
    from PySide6.QtCore import QUrl

    class Checker(QThread):
        done = Signal(list, list, dict, str)

        def run(self):
            err = ""
            try:
                pkgs = check_pacman()
            except Exception as e:  # noqa: BLE001 - shown to the user
                pkgs, err = [], str(e)
            try:
                flat = check_flatpak()
            except Exception:
                flat = []
            self.done.emit(pkgs, flat, check_drivers(), err)

    class Updater(QObject):
        changed = Signal()
        logChanged = Signal()

        def __init__(self):
            super().__init__()
            self._state = "checking"   # checking | uptodate | available | installing | done | restart | error
            self._groups = []
            self._count = 0
            self._error = ""
            self._log = ""
            self._drivers = {"status": "none"}
            self._checked = ""
            self._restart_needed = False
            self._proc = None
            self._checker = None

        # ---- properties for QML ----
        state = Property(str, lambda s: s._state, notify=changed)
        groups = Property("QVariantList", lambda s: s._groups, notify=changed)
        count = Property(int, lambda s: s._count, notify=changed)
        error = Property(str, lambda s: s._error, notify=changed)
        log = Property(str, lambda s: s._log, notify=logChanged)
        driverStatus = Property(str, lambda s: s._drivers.get("status", "none"), notify=changed)
        driverGpu = Property(str, lambda s: s._drivers.get("gpu", ""), notify=changed)
        lastChecked = Property(str, lambda s: s._checked, notify=changed)

        def _set(self, state, error=""):
            self._state, self._error = state, error
            self.changed.emit()

        @Slot()
        def check(self):
            if self._state == "installing":
                return
            self._set("checking")
            self._checker = Checker()
            self._checker.done.connect(self._checked_done)
            self._checker.start()

        def _checked_done(self, pkgs, flat, drivers, err):
            self._drivers = drivers
            self._checked = time.strftime("%-I:%M %p")
            dros = [p for p in pkgs if p[0].startswith(DROS_PREFIXES)]
            system = [p for p in pkgs if not p[0].startswith(DROS_PREFIXES)]
            self._restart_needed = any(RESTART.match(p[0]) for p in pkgs)
            self._groups = [
                {"title": title, "items": [f"{n}  {o} → {v}" if o else n for n, o, v in items]}
                for title, items in (("DrOS", dros), ("System and apps", system), ("Flatpak apps", flat))
                if items
            ]
            self._count = len(pkgs) + len(flat)
            if err:
                self._set("error", err)
            else:
                self._set("available" if self._count else "uptodate")

        @Slot()
        def install(self):
            self._run([])

        @Slot()
        def installDriver(self):
            self._run(["--driver"])

        def _run(self, extra):
            self._log = ""
            self.logChanged.emit()
            self._set("installing")
            self._proc = QProcess(self)
            self._proc.setProcessChannelMode(QProcess.MergedChannels)
            self._proc.readyReadStandardOutput.connect(self._read)
            self._proc.finished.connect(lambda code, _status: self._finished(code, extra))
            self._proc.start("pkexec", [APPLY] + extra)

        def _read(self):
            text = bytes(self._proc.readAllStandardOutput()).decode(errors="replace")
            self._log = (self._log + text)[-60000:]
            self.logChanged.emit()

        def _finished(self, code, extra):
            if code == 126 or code == 127:  # pkexec: dismissed, or not authorized
                self._set("available" if self._count else "uptodate")
                return
            if code != 0:
                self._set("error", "Some updates didn't install. Open the details below, or try again.")
                return
            if extra == ["--driver"]:
                self._drivers = {"status": "installed"}
            if extra == ["--driver"] or self._restart_needed:
                self._set("restart")
            else:
                self._set("done")

        @Slot()
        def restart(self):
            subprocess.Popen(["qdbus6", "org.kde.Shutdown", "/Shutdown", "org.kde.Shutdown.logoutAndReboot"],
                             start_new_session=True)

        @Slot()
        def openTerminal(self):
            subprocess.Popen(["konsole", "--hold", "-e", "sudo", "pacman", "-Syu"], start_new_session=True)

    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
    app = QGuiApplication(sys.argv)
    app.setApplicationName("dros-update")
    app.setApplicationDisplayName("DrOS Update")
    app.setDesktopFileName("dros-update")
    app.setWindowIcon(QIcon.fromTheme("dros-update", QIcon.fromTheme("system-software-update")))
    QFontDatabase.addApplicationFont(str(HERE / "Outfit-Bold.ttf"))
    engine = QQmlApplicationEngine()
    updater = Updater()
    engine.rootContext().setContextProperty("updater", updater)
    engine.rootContext().setContextProperty("assets", QUrl.fromLocalFile(str(HERE) + "/"))
    engine.load(QUrl.fromLocalFile(str(HERE / "main.qml")))
    if not engine.rootObjects():
        return 1
    updater.check()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
