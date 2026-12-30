import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import theme

Button {
    id: root

    // "filled", "tonal", "outlined", "text"
    property string variant: "filled"
    property string iconName: ""
    property int iconSize: 18
    property int cornerRadius: MD3.shapeFull
    property int horizontalPaddingCustom: 18

    implicitHeight: 40
    implicitWidth: Math.max(44, contentRow.implicitWidth + horizontalPaddingCustom * 2)
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus

    readonly property color bgColor: {
        if (!enabled) return (variant === "text" || variant === "outlined") ? "transparent" : MD3.surfaceContainerHighest
        if (variant === "filled") return MD3.primary
        if (variant === "tonal") return MD3.secondaryContainer
        return "transparent"
    }
    readonly property color fgColor: {
        if (!enabled) return MD3.outline
        if (variant === "filled") return MD3.textOnPrimary
        if (variant === "tonal") return MD3.textOnSecondaryContainer
        return MD3.primary
    }

    background: Rectangle {
        radius: root.cornerRadius
        color: root.bgColor
        border.width: root.variant === "outlined" ? 1 : 0
        border.color: root.enabled ? MD3.outline : MD3.outlineVariant

        Behavior on color { ColorAnimation { duration: 140 } }

        Rectangle {
            anchors.fill: parent
            radius: root.cornerRadius
            color: root.fgColor
            opacity: root.down ? 0.16 : (root.hovered ? 0.08 : 0)
            Behavior on opacity { NumberAnimation { duration: 120 } }
        }
    }

    contentItem: Item {
        implicitWidth: contentRow.implicitWidth
        implicitHeight: contentRow.implicitHeight

        RowLayout {
            id: contentRow
            anchors.centerIn: parent
            spacing: 8

            MD3Icon {
                visible: root.iconName.length > 0
                name: root.iconName
                size: root.iconSize
                color: root.fgColor
            }

            Text {
                visible: root.text.length > 0
                text: root.text
                color: root.fgColor
                font.pixelSize: MD3.textLabel
                font.weight: Font.DemiBold
                elide: Text.ElideRight
            }
        }
    }
}
