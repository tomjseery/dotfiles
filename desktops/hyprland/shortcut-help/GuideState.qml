// Managed by dotfiles shortcut help.
pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Hyprland

QtObject {
    property bool shown: false
    property var targetScreen: null

    function toggle(screen) {
        if (shown) {
            shown = false;
            return;
        }
        targetScreen = screen || Quickshell.screens.find(s => s.name === Hyprland.focusedMonitor?.name)
            || Quickshell.screens[0];
        shown = true;
    }
}
