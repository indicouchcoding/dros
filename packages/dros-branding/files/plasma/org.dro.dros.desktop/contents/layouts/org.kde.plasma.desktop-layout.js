// DrOS default desktop: Plasma's standard panel, the DrOS wallpaper,
// and the Crystal Orbit logo on the start button.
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
