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
    readonly property var categories: [
        {key: "Essentials", label: "Start here", icon: "star", hint: "Everyday controls worth learning first"},
        {key: "Windows", label: "Move & resize", icon: "open_with", hint: "Arrange windows and switch between them"},
        {key: "Workspaces", label: "Workspaces", icon: "view_carousel", hint: "Separate desktops for different tasks"},
        {key: "Applications", label: "Open apps", icon: "apps", hint: "Find apps and open your usual tools"},
        {key: "Screenshots", label: "Screen capture", icon: "screenshot_region", hint: "Screenshots, recordings and screen tools"},
        {key: "Media", label: "Sound & media", icon: "volume_up", hint: "Sound, microphone and playback controls"},
        {key: "Desktop", label: "Desktop tools", icon: "desktop_windows", hint: "Panels, appearance and desktop helpers"},
        {key: "Session", label: "Lock & power", icon: "lock", hint: "Lock, sleep and session controls"},
        {key: "All", label: "All shortcuts", icon: "keyboard", hint: "Every configured binding, grouped into notes"}
    ]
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
            Shortcut {
                sequence: "Escape"
                context: Qt.ApplicationShortcut
                onActivated: GuideState.shown = false
            }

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
                anchors.rightMargin: Math.min(16, window.width / 4)
                anchors.topMargin: Math.min(Appearance.sizes.barHeight + 16, window.height / 4)
                width: Math.max(1, Math.min(1000, window.width - anchors.rightMargin * 2))
                height: Math.max(1, Math.min(1000, window.height - anchors.topMargin - 16))
                radius: 20
                color: Qt.rgba(Appearance.colors.colLayer0.r, Appearance.colors.colLayer0.g, Appearance.colors.colLayer0.b, 1)
                border.width: 1
                border.color: Appearance.colors.colPrimaryContainer
                clip: true

                MouseArea {
                    anchors.fill: parent
                    acceptedButtons: Qt.AllButtons
                    onPressed: event => { event.accepted = true; }
                }

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 24
                    spacing: 16
                    Keys.onEscapePressed: event => {
                        GuideState.shown = false;
                        event.accepted = true;
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 12
                        MaterialSymbol { text: "keyboard"; iconSize: 32; color: Appearance.colors.colPrimary }
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 4
                            StyledText {
                                text: "Shortcut Guide"
                                font.pixelSize: 26
                                font.weight: Font.DemiBold
                            }
                            StyledText {
                                text: "Find a shortcut by what you want to do."
                                font.pixelSize: 17
                                color: Appearance.colors.colOnLayer0
                                opacity: 0.85
                            }
                        }
                        RippleButton {
                            implicitWidth: 40
                            implicitHeight: 40
                            colBackground: Appearance.colors.colLayer1
                            contentItem: MaterialSymbol { text: "refresh"; iconSize: 22; color: Appearance.colors.colOnLayer0; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                            onClicked: root.refresh()
                            ToolTip.visible: hovered
                            ToolTip.text: "Refresh shortcuts"
                            Accessible.name: "Refresh shortcuts"
                        }
                        RippleButton {
                            implicitWidth: 40
                            implicitHeight: 40
                            colBackground: Appearance.colors.colLayer1
                            contentItem: MaterialSymbol { text: "close"; iconSize: 22; color: Appearance.colors.colOnLayer0; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                            onClicked: GuideState.shown = false
                            Accessible.name: "Close Shortcut Guide"
                        }
                    }
                    StyledText {
                        Layout.fillWidth: true
                        text: "Win is the Windows-logo key. Hold keys joined by + together. Esc closes these notes."
                        font.pixelSize: 16
                        color: Appearance.colors.colOnLayer0
                        wrapMode: Text.WordWrap
                    }
                    TextField {
                        id: search
                        focus: true
                        Layout.fillWidth: true
                        placeholderText: "Try “move a window”, “take a screenshot”, or “volume”…"
                        color: Appearance.colors.colOnLayer0
                        placeholderTextColor: Appearance.colors.colOnSurfaceVariant
                        font.pixelSize: 18
                        padding: 14
                        background: Rectangle {
                            color: Appearance.colors.colLayer1
                            radius: 10
                            border.width: 1
                            border.color: search.activeFocus ? Appearance.colors.colPrimary : Appearance.colors.colPrimaryContainer
                        }
                        Component.onCompleted: forceActiveFocus()
                        Keys.onEscapePressed: event => { GuideState.shown = false; event.accepted = true; }
                        Keys.onDownPressed: list.forceActiveFocus()
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        spacing: 18
                        Rectangle {
                            Layout.preferredWidth: Math.min(196, card.width * 0.25)
                            Layout.fillHeight: true
                            color: Appearance.colors.colLayer1
                            radius: 12
                            ListView {
                                anchors.fill: parent
                                anchors.margins: 8
                                spacing: 6
                                clip: true
                                model: root.categories
                                delegate: RippleButton {
                                    id: categoryButton
                                    required property var modelData
                                    objectName: "shortcutCategory_" + modelData.key
                                    width: ListView.view.width
                                    implicitHeight: Math.max(48, categoryLabel.implicitHeight + 18)
                                    toggled: root.category === modelData.key
                                    colBackground: "transparent"
                                    onClicked: { root.category = modelData.key; search.text = ""; }
                                    Accessible.name: modelData.label
                                    contentItem: RowLayout {
                                        spacing: 8
                                        MaterialSymbol {
                                            text: categoryButton.modelData.icon
                                            iconSize: 22
                                            color: categoryButton.toggled ? Appearance.colors.colOnPrimary : Appearance.colors.colOnLayer0
                                        }
                                        StyledText {
                                            id: categoryLabel
                                            Layout.fillWidth: true
                                            text: categoryButton.modelData.label
                                            font.pixelSize: 17
                                            font.weight: categoryButton.toggled ? Font.DemiBold : Font.Normal
                                            color: categoryButton.toggled ? Appearance.colors.colOnPrimary : Appearance.colors.colOnLayer0
                                            wrapMode: Text.WordWrap
                                        }
                                    }
                                }
                                ScrollBar.vertical: ScrollBar {}
                            }
                        }
                        ColumnLayout {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            spacing: 10
                            StyledText {
                                Layout.fillWidth: true
                                text: root.readError || (search.text.trim().length ? "Search results across every category" : root.categories.find(item => item.key === root.category)?.hint || "")
                                font.pixelSize: 17
                                color: Appearance.colors.colOnLayer0
                                wrapMode: Text.WordWrap
                            }
                            StyledText {
                                text: list.count + " actions · " + root.bindings.length + " configured bindings"
                                font.pixelSize: 14
                                color: Appearance.colors.colOnLayer0
                                opacity: 0.75
                            }
                            ListView {
                                id: list
                                objectName: "shortcutNotes"
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                clip: true
                                spacing: 14
                                boundsBehavior: Flickable.StopAtBounds
                                model: Bindings.notes(root.entries, root.category, search.text)
                                onModelChanged: positionViewAtBeginning()
                                ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                                Keys.onEscapePressed: GuideState.shown = false
                                delegate: Rectangle {
                                    id: note
                                    required property var modelData
                                    property bool showAlternatives: false
                                    width: list.width - 12
                                    implicitHeight: content.implicitHeight + 32
                                    radius: 14
                                    color: Appearance.colors.colLayer1
                                    border.width: 1
                                    border.color: Appearance.colors.colPrimaryContainer
                                    ColumnLayout {
                                        id: content
                                        anchors.left: parent.left
                                        anchors.right: parent.right
                                        anchors.top: parent.top
                                        anchors.margins: 16
                                        spacing: 10
                                        Item {
                                            Layout.fillWidth: true
                                            Layout.preferredHeight: 110
                                            ShortcutDiagram {
                                                anchors.centerIn: parent
                                                width: Math.min(parent.width, 340)
                                                height: 110
                                                kind: note.modelData.kind
                                                direction: note.modelData.direction
                                                symbol: note.modelData.symbol
                                                targetWorkspace: note.modelData.workspace
                                            }
                                        }
                                        StyledText {
                                            Layout.fillWidth: true
                                            text: note.modelData.title
                                            wrapMode: Text.WordWrap
                                            font.pixelSize: 21
                                            font.weight: Font.DemiBold
                                            color: Appearance.colors.colOnLayer0
                                        }
                                        Flow {
                                            Layout.fillWidth: true
                                            spacing: 8
                                            Repeater {
                                                model: note.showAlternatives ? note.modelData.alternatives : note.modelData.alternatives.slice(0, 1)
                                                delegate: Row {
                                                    id: alternative
                                                    required property var modelData
                                                    required property int index
                                                    spacing: 5
                                                    StyledText {
                                                        text: "or"
                                                        visible: alternative.index > 0
                                                        font.pixelSize: 16
                                                        color: Appearance.colors.colOnLayer0
                                                        y: (parent.height - height) / 2
                                                    }
                                                    Repeater {
                                                        model: alternative.modelData.keyParts
                                                        delegate: Row {
                                                            id: part
                                                            required property string modelData
                                                            required property int index
                                                            spacing: 5
                                                            StyledText {
                                                                visible: part.index > 0
                                                                text: "+"
                                                                font.pixelSize: 17
                                                                color: Appearance.colors.colOnLayer0
                                                                y: (parent.height - height) / 2
                                                            }
                                                            Rectangle {
                                                                height: 34
                                                                width: keyLabel.implicitWidth + 18
                                                                color: Appearance.colors.colLayer0
                                                                radius: 6
                                                                border.width: 1
                                                                border.color: Appearance.colors.colPrimary
                                                                StyledText {
                                                                    id: keyLabel
                                                                    anchors.centerIn: parent
                                                                    text: ({Left: "←", Right: "→", Up: "↑", Down: "↓"})[part.modelData] || part.modelData
                                                                    color: Appearance.colors.colPrimary
                                                                    font.pixelSize: 18
                                                                    font.weight: Font.DemiBold
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                        RippleButton {
                                            visible: note.modelData.alternatives.length > 1
                                            implicitHeight: visible ? 30 : 0
                                            implicitWidth: alternativeLabel.implicitWidth + 12
                                            onClicked: note.showAlternatives = !note.showAlternatives
                                            contentItem: StyledText {
                                                id: alternativeLabel
                                                text: note.showAlternatives ? "Hide other shortcuts" : "Show " + (note.modelData.alternatives.length - 1) + " other shortcuts"
                                                color: Appearance.colors.colPrimary
                                                font.pixelSize: 16
                                            }
                                        }
                                        StyledText {
                                            Layout.fillWidth: true
                                            visible: text.length > 0
                                            text: note.modelData.detail
                                            wrapMode: Text.WordWrap
                                            font.pixelSize: 18
                                            color: Appearance.colors.colOnLayer0
                                        }
                                        StyledText {
                                            Layout.fillWidth: true
                                            visible: text.length > 0
                                            text: note.modelData.context.replace("on release", "Release the keys to activate").replace("hold to repeat", "Hold the keys to repeat").replace("hold and drag", "Hold the mouse button and drag")
                                            wrapMode: Text.WordWrap
                                            color: Appearance.colors.colOnLayer0
                                            opacity: 0.8
                                            font.pixelSize: 15
                                        }
                                    }
                                }
                                StyledText {
                                    anchors.centerIn: parent
                                    visible: list.count === 0 && !readBindings.running
                                    text: root.readError ? "" : "No matching shortcuts. Try another action or choose All shortcuts."
                                    width: parent.width - 24
                                    horizontalAlignment: Text.AlignHCenter
                                    wrapMode: Text.WordWrap
                                    font.pixelSize: 18
                                    color: Appearance.colors.colOnLayer0
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
