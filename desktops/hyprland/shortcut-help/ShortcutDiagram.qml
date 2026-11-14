// Managed by dotfiles shortcut help.
import QtQuick
import qs.modules.common
import qs.modules.common.widgets

Item {
    id: root
    implicitWidth: 320
    implicitHeight: 110
    property string kind: "generic"
    property string direction: ""
    property string symbol: "keyboard"
    property int targetWorkspace: 0
    readonly property color accent: Appearance.colors.colPrimary
    readonly property color ink: Appearance.colors.colOnLayer0
    readonly property color paper: Appearance.colors.colLayer0

    onKindChanged: drawing.requestPaint()
    onDirectionChanged: drawing.requestPaint()
    onTargetWorkspaceChanged: drawing.requestPaint()
    onAccentChanged: drawing.requestPaint()
    onInkChanged: drawing.requestPaint()
    onPaperChanged: drawing.requestPaint()

    Canvas {
        id: drawing
        anchors.fill: parent
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        onPaint: {
            const c = getContext("2d");
            c.reset();
            const scale = Math.min(width / 320, height / 110);
            c.translate((width - 320 * scale) / 2, (height - 110 * scale) / 2);
            c.scale(scale, scale);
            c.lineWidth = 2;
            c.lineCap = "round";
            c.lineJoin = "round";

            function rect(x, y, w, h, active, filled) {
                c.beginPath();
                c.moveTo(x + 6, y);
                c.lineTo(x + w - 6, y);
                c.quadraticCurveTo(x + w, y, x + w, y + 6);
                c.lineTo(x + w, y + h - 6);
                c.quadraticCurveTo(x + w, y + h, x + w - 6, y + h);
                c.lineTo(x + 6, y + h);
                c.quadraticCurveTo(x, y + h, x, y + h - 6);
                c.lineTo(x, y + 6);
                c.quadraticCurveTo(x, y, x + 6, y);
                if (filled) {
                    c.globalAlpha = 0.19;
                    c.fillStyle = root.accent;
                    c.fill();
                }
                c.globalAlpha = active ? 1 : 0.42;
                c.strokeStyle = active ? root.accent : root.ink;
                c.stroke();
                c.globalAlpha = 1;
            }
            function line(x1, y1, x2, y2, active) {
                c.strokeStyle = active ? root.accent : root.ink;
                c.globalAlpha = active ? 1 : 0.4;
                c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke();
                c.globalAlpha = 1;
            }
            function arrow(x1, y1, x2, y2) {
                line(x1, y1, x2, y2, true);
                const angle = Math.atan2(y2 - y1, x2 - x1);
                line(x2, y2, x2 - 7 * Math.cos(angle - 0.5), y2 - 7 * Math.sin(angle - 0.5), true);
                line(x2, y2, x2 - 7 * Math.cos(angle + 0.5), y2 - 7 * Math.sin(angle + 0.5), true);
            }
            function windowBox(x, y, w, h, active, filled) {
                rect(x, y, w, h, active, filled);
                line(x + 1, y + 10, x + w - 1, y + 10, active);
            }
            function monitor(x, y, w, h) {
                rect(x, y, w, h, false, false);
                line(x + w / 2, y + h, x + w / 2, y + h + 7, false);
                line(x + w / 2 - 14, y + h + 8, x + w / 2 + 14, y + h + 8, false);
            }
            function transition() { arrow(144, 52, 175, 52); }

            if (root.kind === "snap") {
                monitor(12, 12, 118, 76);
                monitor(190, 12, 118, 76);
                windowBox(47, 32, 49, 36, false, false);
                const left = root.direction !== "right";
                windowBox(left ? 194 : 250, 16, 54, 68, true, true);
                transition();
            } else if (root.kind === "focus") {
                const vertical = root.direction === "up" || root.direction === "down";
                const targetFirst = root.direction === "left" || root.direction === "up";
                if (vertical) {
                    windowBox(18, 8, 106, 36, !targetFirst, !targetFirst);
                    windowBox(18, 62, 106, 36, targetFirst, targetFirst);
                    windowBox(196, 8, 106, 36, targetFirst, targetFirst);
                    windowBox(196, 62, 106, 36, !targetFirst, !targetFirst);
                } else {
                    windowBox(10, 23, 54, 60, !targetFirst, !targetFirst);
                    windowBox(76, 23, 54, 60, targetFirst, targetFirst);
                    windowBox(190, 23, 54, 60, targetFirst, targetFirst);
                    windowBox(256, 23, 54, 60, !targetFirst, !targetFirst);
                }
                transition();
            } else if (root.kind === "move") {
                monitor(12, 12, 118, 76); monitor(190, 12, 118, 76);
                windowBox(47, 32, 44, 34, false, false);
                const dx = root.direction === "left" ? -22 : root.direction === "right" ? 22 : 16;
                const dy = root.direction === "up" ? -14 : root.direction === "down" ? 14 : -9;
                windowBox(225 + dx, 32 + dy, 44, 34, true, true);
                transition();
            } else if (root.kind === "resize" || root.kind === "fullscreen") {
                monitor(12, 12, 118, 76); monitor(190, 12, 118, 76);
                windowBox(48, 35, 45, 32, false, false);
                windowBox(root.kind === "fullscreen" ? 194 : 207, root.kind === "fullscreen" ? 16 : 24,
                          root.kind === "fullscreen" ? 110 : 88, root.kind === "fullscreen" ? 68 : 58, true, true);
                transition();
            } else if (root.kind === "workspace" || root.kind === "workspaceMove") {
                const target = root.targetWorkspace || 2;
                const numbers = [target === 1 ? 2 : 1, target, target < 9 ? target + 1 : 3];
                c.font = "600 16px sans-serif";
                c.textAlign = "center";
                for (let side = 0; side < 2; side++) {
                    for (let i = 0; i < 3; i++) {
                        const x = (side === 0 ? 10 : 190) + i * 41;
                        const selected = i === (side === 0 ? 0 : 1);
                        rect(x, 24, 36, 52, selected, selected);
                        c.fillStyle = selected ? root.accent : root.ink;
                        c.fillText(String(numbers[i]), x + 18, 47);
                        if (root.kind === "workspaceMove" && selected) windowBox(x + 8, 55, 21, 13, true, true);
                    }
                }
                transition();
            } else if (root.kind === "capture") {
                monitor(71, 10, 178, 84);
                c.globalAlpha = 0.18; c.fillStyle = root.accent; c.fillRect(113, 29, 94, 45); c.globalAlpha = 1;
                for (const corner of [[113,29,1,1],[207,29,-1,1],[113,74,1,-1],[207,74,-1,-1]]) {
                    line(corner[0], corner[1], corner[0] + 14 * corner[2], corner[1], true);
                    line(corner[0], corner[1], corner[0], corner[1] + 14 * corner[3], true);
                }
            } else if (root.kind === "clipboard") {
                rect(61, 15, 65, 77, false, false);
                line(73, 36, 112, 36, false); line(73, 47, 112, 47, false); line(73, 58, 102, 58, false);
                arrow(145, 53, 175, 53);
                rect(193, 22, 65, 70, true, true); rect(209, 15, 33, 15, true, false);
                line(207, 46, 244, 46, true); line(207, 57, 244, 57, true); line(207, 68, 234, 68, true);
            } else if (root.kind === "media") {
                for (let i = 0; i < 5; i++) {
                    const h = 15 + i * 10;
                    rect(180 + i * 20, 83 - h, 12, h, i < 4, i < 4);
                }
            } else {
                windowBox(91, 11, 138, 83, true, false);
            }
        }
    }
    MaterialSymbol {
        visible: ["app", "media", "lock", "generic"].includes(root.kind)
        anchors.verticalCenter: parent.verticalCenter
        x: (root.kind === "media" ? parent.width * 0.32 : parent.width / 2) - width / 2
        text: root.symbol || "keyboard"
        iconSize: 36
        color: root.accent
    }
}
