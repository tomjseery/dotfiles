// Managed by dotfiles shortcut help.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import qs.modules.common
import qs.modules.common.widgets
import qs.modules.ii.shortcutGuide

RippleButton {
    id: root
    property color contentColor: Appearance.colors.colOnLayer0
    property bool contentColorOverridden: false
    property bool vertical: false
    implicitWidth: labelRow.implicitWidth + 20
    implicitHeight: 30
    buttonRadius: Appearance.rounding.full
    colBackground: GuideState.shown ? Appearance.colors.colPrimaryContainer : Appearance.colors.colLayer1
    colBackgroundHover: Appearance.colors.colLayer1Hover
    onClicked: GuideState.toggle(root.QsWindow.window?.screen)

    RowLayout {
        id: labelRow
        anchors.centerIn: parent
        spacing: 5
        MaterialSymbol {
            text: "keyboard"
            iconSize: 18
            color: root.contentColor
        }
        StyledText {
            text: "Shortcuts"
            color: root.contentColor
            font.pixelSize: Appearance.font.pixelSize.normal
            font.weight: Font.Medium
        }
    }
    ToolTip.visible: hovered
    ToolTip.delay: 350
    ToolTip.text: "Shortcut Guide · Win+/"
    Accessible.name: "Shortcut Guide"
}
