// Managed by dotfiles shortcut help.
pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Hyprland
import Quickshell.Wayland
import qs.services
import qs.modules.common
import qs.modules.common.widgets
import "GuideBindings.js" as Bindings

Scope {
    id: root
    property var bindings: []
    property string readError: ""
    property string category: "Essentials"
    readonly property var entries: Bindings.entries(bindings, HyprlandKeybinds.keybinds)

    function refresh() {
        if (!readBindings.running) readBindings.running = true;
    }

    Connections {
        target: GuideState
        function onShownChanged() {
            if (GuideState.shown) {
                root.category = "Essentials";
                root.refresh();
            }
        }
    }
    Connections {
        target: Hyprland
        function onRawEvent(event) {
            if (GuideState.shown && event.name === "configreloaded") root.refresh();
        }
    }
    Process {
        id: readBindings
        command: ["hyprctl", "-j", "binds"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const parsed = JSON.parse(text);
                    if (!Array.isArray(parsed)) throw new Error("Expected a binding list");
                    root.bindings = parsed;
                    root.readError = "";
                } catch (error) {
                    root.bindings = [];
                    root.readError = "Could not read Hyprland shortcuts. Try Refresh.";
                }
            }
        }
        onExited: (code, status) => {
            if (code !== 0) {
                root.bindings = [];
                root.readError = "Hyprland is unavailable. Try Refresh when it is running.";
            }
        }
    }
    CompositorGlobalShortcut {
        name: "cheatsheetToggle"
        description: "Toggle the Shortcut Guide"
        onPressed: GuideState.toggle(null)
    }
    IpcHandler {
        target: "cheatsheet"
        function toggle(): void { GuideState.toggle(null); }
        function open(): void { if (!GuideState.shown) GuideState.toggle(null); }
        function close(): void { GuideState.shown = false; }
        function count(): string { return String(root.bindings.length); }
        function visible(): string { return String(GuideState.shown); }
    }

    Loader {
        active: GuideState.shown
        sourceComponent: PanelWindow {
            id: window
            screen: GuideState.targetScreen
            visible: true
            anchors { top: true; bottom: true; left: true; right: true }
            exclusionMode: ExclusionMode.Ignore
            exclusiveZone: 0
            color: "transparent"
            WlrLayershell.namespace: "quickshell:shortcutGuide"
            WlrLayershell.layer: WlrLayer.Overlay
            WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive

            MouseArea {
                anchors.fill: parent
                acceptedButtons: Qt.AllButtons
                onPressed: GuideState.shown = false
                onWheel: event => { event.accepted = true; }
            }

            Rectangle {
                id: card
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.rightMargin: Math.min(12, window.width / 4)
                anchors.topMargin: Math.min(Appearance.sizes.barHeight + 12, window.height / 4)
                width: Math.max(1, Math.min(560, window.width - anchors.rightMargin * 2))
                height: Math.max(1, Math.min(650, window.height - anchors.topMargin - 12))
                radius: Appearance.rounding.normal
                color: Appearance.colors.colLayer0
                border.width: 1
                border.color: Appearance.colors.colLayer1
                clip: true

                MouseArea {
                    anchors.fill: parent
                    acceptedButtons: Qt.AllButtons
                    onPressed: event => { event.accepted = true; }
                }

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 16
                    spacing: 10
                    Keys.onEscapePressed: event => {
                        GuideState.shown = false;
                        event.accepted = true;
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        MaterialSymbol { text: "keyboard"; iconSize: 24; color: Appearance.colors.colPrimary }
                        StyledText {
                            text: "Shortcut Guide"
                            font.pixelSize: Appearance.font.pixelSize.large
                            font.weight: Font.DemiBold
                            Layout.fillWidth: true
                        }
                        RippleButton {
                            implicitWidth: 32
                            implicitHeight: 32
                            colBackground: Appearance.colors.colLayer1
                            contentItem: MaterialSymbol { text: "refresh"; iconSize: 18; color: Appearance.colors.colOnLayer0; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                            onClicked: root.refresh()
                            ToolTip.visible: hovered
                            ToolTip.text: "Refresh shortcuts"
                            Accessible.name: "Refresh shortcuts"
                        }
                        RippleButton {
                            implicitWidth: 32
                            implicitHeight: 32
                            colBackground: Appearance.colors.colLayer1
                            contentItem: MaterialSymbol { text: "close"; iconSize: 18; color: Appearance.colors.colOnLayer0; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                            onClicked: GuideState.shown = false
                            Accessible.name: "Close Shortcut Guide"
                        }
                    }
                    StyledText {
                        Layout.fillWidth: true
                        text: "Super = Windows-logo key · Esc closes this panel"
                        font.pixelSize: Appearance.font.pixelSize.small
                        color: Appearance.colors.colOnSurfaceVariant
                        wrapMode: Text.WordWrap
                    }
                    TextField {
                        id: search
                        Layout.fillWidth: true
                        placeholderText: "Search an action or shortcut…"
                        color: Appearance.colors.colOnLayer0
                        placeholderTextColor: Appearance.colors.colOnSurfaceVariant
                        font.pixelSize: Appearance.font.pixelSize.normal
                        padding: 10
                        background: Rectangle {
                            color: Appearance.colors.colLayer1
                            radius: 8
                            border.width: 1
                            border.color: search.activeFocus ? Appearance.colors.colPrimary : Appearance.colors.colLayer1
                        }
                        Component.onCompleted: forceActiveFocus()
                        Keys.onEscapePressed: event => {
                            GuideState.shown = false;
                            event.accepted = true;
                        }
                        Keys.onDownPressed: list.forceActiveFocus()
                    }
                    Flow {
                        Layout.fillWidth: true
                        spacing: 4
                        Repeater {
                            model: ["Essentials", "All", "Windows", "Workspaces", "Applications", "Screenshots", "Media", "Desktop", "Session"]
                            delegate: RippleButton {
                                required property string modelData
                                implicitWidth: chipLabel.implicitWidth + 16
                                implicitHeight: 30
                                toggled: root.category === modelData
                                colBackground: Appearance.colors.colLayer1
                                onClicked: root.category = modelData
                                contentItem: StyledText {
                                    id: chipLabel
                                    text: modelData
                                    font.pixelSize: Appearance.font.pixelSize.small
                                    horizontalAlignment: Text.AlignHCenter
                                    verticalAlignment: Text.AlignVCenter
                                    color: parent.toggled ? Appearance.colors.colOnPrimary : Appearance.colors.colOnLayer0
                                }
                            }
                        }
                    }
                    StyledText {
                        Layout.fillWidth: true
                        text: root.readError || (list.count + " shown · " + root.bindings.length + " configured shortcuts")
                        color: Appearance.colors.colOnSurfaceVariant
                        font.pixelSize: Appearance.font.pixelSize.small
                        wrapMode: Text.WordWrap
                    }
                    ListView {
                        id: list
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        spacing: 6
                        boundsBehavior: Flickable.StopAtBounds
                        model: Bindings.filtered(root.entries, root.category, search.text)
                        ScrollBar.vertical: ScrollBar {}
                        Keys.onEscapePressed: GuideState.shown = false
                        delegate: Rectangle {
                            id: row
                            required property var modelData
                            width: list.width
                            implicitHeight: entry.implicitHeight + 16
                            radius: 8
                            color: Appearance.colors.colLayer1
                            ColumnLayout {
                                id: entry
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.top: parent.top
                                anchors.margins: 8
                                spacing: 3
                                StyledText {
                                    Layout.fillWidth: true
                                    text: row.modelData.description
                                    wrapMode: Text.WordWrap
                                    font.pixelSize: Appearance.font.pixelSize.small
                                }
                                StyledText {
                                    Layout.fillWidth: true
                                    text: row.modelData.shortcut
                                    wrapMode: Text.WrapAnywhere
                                    color: Appearance.colors.colPrimary
                                    font.weight: Font.DemiBold
                                    font.pixelSize: Appearance.font.pixelSize.small
                                }
                                StyledText {
                                    Layout.fillWidth: true
                                    visible: row.modelData.context.length > 0
                                    text: row.modelData.context
                                    wrapMode: Text.WordWrap
                                    color: Appearance.colors.colOnSurfaceVariant
                                    font.pixelSize: Appearance.font.pixelSize.smaller
                                }
                            }
                        }
                        StyledText {
                            anchors.centerIn: parent
                            visible: list.count === 0 && !readBindings.running
                            text: root.readError ? "" : "No shortcuts match. Try All or another search."
                            width: parent.width - 24
                            horizontalAlignment: Text.AlignHCenter
                            wrapMode: Text.WordWrap
                            color: Appearance.colors.colOnSurfaceVariant
                        }
                    }
                }
            }
        }
    }
}
