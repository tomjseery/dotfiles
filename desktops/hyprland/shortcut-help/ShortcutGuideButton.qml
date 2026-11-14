// Managed by dotfiles shortcut help.
import QtQuick
import QtQuick.Controls
import Quickshell
import qs.modules.common
import qs.modules.common.widgets
import qs.modules.ii.shortcutGuide

RippleButton {
    id: root
    property color contentColor: Appearance.colors.colOnLayer0
    property bool contentColorOverridden: false
    property bool vertical: false
    implicitWidth: 30
    implicitHeight: 30
    buttonRadius: Appearance.rounding.full
    colBackground: GuideState.shown ? Appearance.colors.colPrimaryContainer : "transparent"
    colBackgroundHover: Appearance.colors.colLayer1Hover
    onClicked: GuideState.toggle(root.QsWindow.window?.screen)

    MaterialSymbol {
        anchors.centerIn: parent
        text: "keyboard"
        iconSize: 20
        color: root.contentColor
    }
    ToolTip.visible: hovered
    ToolTip.delay: 350
    ToolTip.text: "Shortcut Guide · Win+/"
    Accessible.name: "Shortcut Guide"
}
