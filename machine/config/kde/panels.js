// Panel layout, run inside plasmashell by the panels step, which sets MODE to
// "check" or "build". Screen 0 is the primary monitor. Edit PANELS to change the
// layout. Screens that are not connected and applications that are not installed
// are ignored.
var PANELS = [
    {
        screen: 0,
        widgets: ["kickoff", "pager", "icontasks", "marginsseparator", "systemtray", "digitalclock", "showdesktop"],
        launchers: ["preferred://filemanager", "applications:com.spotify.Client.desktop", "applications:google-chrome.desktop"]
    },
    {
        screen: 1, // same, without the Fedora button
        widgets: ["pager", "icontasks", "marginsseparator", "systemtray", "digitalclock", "showdesktop"],
        launchers: ["applications:systemsettings.desktop", "applications:org.kde.discover.desktop", "preferred://filemanager", "applications:google-chrome.desktop"]
    }
];
var HEIGHT = 40;
var TASKS = {
    groupingStrategy: 0,          // one entry per window
    showOnlyCurrentScreen: true   // only windows on this monitor
};
var PREFIX = "org.kde.plasma.";

function installed(launcher) {
    return launcher.indexOf("applications:") !== 0 || applicationExists(launcher.slice("applications:".length));
}

function panelsOn(screen) {
    return panels().filter(function (p) { return p.screen === screen; });
}

function difference(want) {
    var found = panelsOn(want.screen);
    if (found.length !== 1) return found.length + " panels on screen " + want.screen;
    var p = found[0];
    var types = p.widgets()
        .sort(function (a, b) { return a.index - b.index; })
        .map(function (w) { return w.type.replace(PREFIX, ""); });
    if (types.join() !== want.widgets.join()) return "widgets on screen " + want.screen;
    if (p.height !== HEIGHT || p.floating || p.location !== "bottom") return "geometry on screen " + want.screen;
    var tasks = p.widgets(PREFIX + "icontasks")[0];
    tasks.currentConfigGroup = ["General"];
    if (String(tasks.readConfig("launchers")) !== want.launchers.join()) return "pinned apps on screen " + want.screen;
    for (var key in TASKS)
        if (String(tasks.readConfig(key)) !== String(TASKS[key])) return key + " on screen " + want.screen;
    return "";
}

function build(want) {
    panelsOn(want.screen).forEach(function (p) { p.remove(); });
    var p = new Panel;
    p.screen = want.screen;
    p.location = "bottom";
    p.height = HEIGHT;
    p.floating = false;
    want.widgets.forEach(function (name) {
        var w = p.addWidget(PREFIX + name);
        if (name !== "icontasks") return;
        w.currentConfigGroup = ["General"];
        w.writeConfig("launchers", want.launchers); // must be a list, not a joined string
        for (var key in TASKS) w.writeConfig(key, TASKS[key]);
        w.reloadConfig();
    });
}

var wanted = PANELS.filter(function (w) { return w.screen < screenCount; });
wanted.forEach(function (w) { w.launchers = w.launchers.filter(installed); });
var drift = wanted.filter(function (w) { return difference(w) !== ""; });
if (MODE === "check")
    print(drift.length ? "different: " + drift.map(difference).join(", ") : "same");
else
    drift.forEach(build);
