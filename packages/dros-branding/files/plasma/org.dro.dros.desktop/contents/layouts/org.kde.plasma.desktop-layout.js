// DrOS default desktop: Plasma's standard panel, the DrOS wallpaper,
// the Crystal Orbit logo on the start button, and the DRO apps pinned to the taskbar.
loadTemplate("org.kde.plasma.desktop.defaultPanel");

var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    allDesktops[i].wallpaperPlugin = "org.kde.image";
    allDesktops[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    allDesktops[i].writeConfig("Image", "file:///usr/share/wallpapers/DrOS/");
}

var allPanels = panels();
for (var p = 0; p < allPanels.length; p++) {
    var launchers = allPanels[p].widgets("org.kde.plasma.kickoff");
    for (var w = 0; w < launchers.length; w++) {
        launchers[w].currentConfigGroup = ["General"];
        launchers[w].writeConfig("icon", "dros");
    }
}

// Taskbar pins: file manager, browser, then the DRO apps that are installed.
var pins = "preferred://filemanager,preferred://browser";
var apps = ["steam.desktop", "discord.desktop", "studio.indicouch.dro-bs.desktop"];
try {
    for (var a = 0; a < apps.length; a++) {
        if (applicationExists(apps[a])) {
            pins += ",applications:" + apps[a];
        }
    }
} catch (e) { }
// On the live ISO, "Install DrOS" goes first.
try {
    if (applicationExists("dros-install.desktop")) {
        pins = "applications:dros-install.desktop," + pins;
    }
} catch (e) { }
for (var q = 0; q < allPanels.length; q++) {
    var taskbars = allPanels[q].widgets("org.kde.plasma.icontasks");
    for (var t = 0; t < taskbars.length; t++) {
        taskbars[t].currentConfigGroup = ["General"];
        taskbars[t].writeConfig("launchers", pins);
    }
}
