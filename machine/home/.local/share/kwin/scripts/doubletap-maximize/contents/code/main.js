var last = 0;
registerShortcut("DoubleTapMaximize", "Super+Up: tile top, double-tap to maximize", "Meta+Up", function () {
    var w = workspace.activeWindow;
    if (!w || !w.normalWindow) return;
    var now = Date.now();
    if (now - last < 600) {
        w.setMaximize(true, true);
        last = 0;
    } else {
        workspace.slotWindowQuickTileTop();
        last = now;
    }
});
