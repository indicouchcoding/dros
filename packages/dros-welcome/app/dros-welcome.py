#!/usr/bin/env python3
"""Welcome to DrOS: a first-login tour with one-click shortcuts.

Shows on login until "Show at login" is turned off (KDE autostart reads that from
~/.config/dros-welcomerc). Every action opens a normal app or web page; nothing runs
as root except the DrOS installer on the live ISO, which asks through sudo as usual.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QObject, QSettings, QUrl, Property, Signal, Slot
from PySide6.QtGui import QDesktopServices, QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickImageProvider

HERE = Path(__file__).resolve().parent
CLAUDE_CODE = Path.home() / ".local" / "bin" / "claude"
# Anthropic's official Claude Code installer for Linux (installs per user into ~/.local).
CLAUDE_CODE_INSTALL = "curl -fsSL https://claude.ai/install.sh | bash"


class IconProvider(QQuickImageProvider):
    """image://icon/<name> -> the current icon theme's icon."""

    def __init__(self):
        super().__init__(QQuickImageProvider.ImageType.Pixmap)

    def requestPixmap(self, name, size, requested):
        px = max(requested.width(), 64)
        icon = QIcon()
        for candidate in name.split("|") + ["application-x-executable"]:  # "a|b": first that exists
            icon = QIcon.fromTheme(candidate)
            if not icon.isNull():
                break
        return icon.pixmap(px, px)


def spawn(*cmd):
    subprocess.Popen(cmd, start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def terminal(script):
    """Run a shell script in Konsole and keep the window open afterwards."""
    if shutil.which("konsole"):
        spawn("konsole", "--hold", "-e", "bash", "-lc", script)
    else:
        spawn("xterm", "-hold", "-e", "bash", "-lc", script)


class Welcome(QObject):
    changed = Signal()

    def __init__(self):
        super().__init__()
        self._settings = QSettings(str(Path.home() / ".config" / "dros-welcomerc"), QSettings.IniFormat)

    # --- state the page reads ---
    @Property(bool, notify=changed)
    def live(self):
        return Path("/usr/bin/dros-install").exists()

    @Property(bool, notify=changed)
    def hasClaudeCode(self):
        return CLAUDE_CODE.exists() or shutil.which("claude") is not None

    @Property(bool, notify=changed)
    def showAtLogin(self):
        return str(self._settings.value("ShowAtLogin", "true")).lower() == "true"

    @showAtLogin.setter
    def showAtLogin(self, value):
        self._settings.setValue("ShowAtLogin", "true" if value else "false")
        self._settings.sync()
        self.changed.emit()

    # --- actions ---
    @Slot()
    def installDrOS(self):
        spawn("dros-install")

    @Slot()
    def updates(self):
        # Discover has no pacman backend here (it handles Flatpaks), so system updates
        # run pacman in a terminal: one update for Arch and DrOS packages alike.
        spawn("konsole", "--hold", "-e", "sudo", "pacman", "-Syu")

    @Slot()
    def apps(self):
        spawn("plasma-discover")

    @Slot()
    def personalize(self):
        spawn("systemsettings", "kcm_lookandfeel")

    @Slot()
    def droBS(self):
        spawn("dro-bs")

    @Slot()
    def claudeChat(self):
        QDesktopServices.openUrl(QUrl("https://claude.ai"))

    @Slot()
    def claudeCode(self):
        if self.hasClaudeCode:
            terminal('cd ~ && exec "${HOME}/.local/bin/claude" || exec claude')
        else:
            terminal(
                "echo 'Installing Claude Code with Anthropic'\"'\"'s official installer...'; echo;"
                f" {CLAUDE_CODE_INSTALL} && {{ echo; echo 'Done. Type  claude  in a new terminal to start,"
                " or click Claude Code in Welcome to DrOS again.'; }}"
            )
            self.changed.emit()

    @Slot()
    def help(self):
        QDesktopServices.openUrl(QUrl("https://github.com/indicouchcoding/dros/issues"))

    @Slot()
    def refresh(self):
        self.changed.emit()


def main():
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
    app = QGuiApplication(sys.argv)
    app.setApplicationName("dros-welcome")
    app.setApplicationDisplayName("Welcome to DrOS")
    app.setDesktopFileName("dros-welcome")
    app.setWindowIcon(QIcon.fromTheme("dros"))
    engine = QQmlApplicationEngine()
    engine.addImageProvider("icon", IconProvider())
    welcome = Welcome()
    engine.rootContext().setContextProperty("welcome", welcome)
    engine.rootContext().setContextProperty("assets", QUrl.fromLocalFile(str(HERE) + "/"))
    engine.load(QUrl.fromLocalFile(str(HERE / "main.qml")))
    if not engine.rootObjects():
        sys.exit(1)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
