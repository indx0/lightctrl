import QtQuick
import QtQuick.Controls.Basic
import theme

Switch {
    id: root

    implicitWidth: 56
    implicitHeight: 34
    hoverEnabled: true

    indicator: Rectangle {
        implicitWidth: 56
        implicitHeight: 34
        x: root.leftPadding
        y: (root.height - height) / 2
        radius: 17
        color: {
            if (!root.enabled) return MD3.surfaceContainerHighest
            return root.checked ? MD3.primary : MD3.surfaceContainerHighest
        }
        border.width: root.checked ? 0 : 2
        border.color: root.enabled ? MD3.outline : MD3.outlineVariant

        Behavior on color { ColorAnimation { duration: 150 } }

        Rectangle {
            id: thumb
            width: root.checked ? 26 : 16
            height: root.checked ? 26 : 16
            radius: width / 2
            y: (parent.height - height) / 2
            x: root.checked ? (parent.width - width - 4) : 8
            color: {
                if (!root.enabled) return MD3.outline
                return root.checked ? MD3.textOnPrimary : MD3.textOnSurfaceVariant
            }

            Behavior on x { NumberAnimation { duration: 170; easing.type: Easing.OutCubic } }
            Behavior on width { NumberAnimation { duration: 140 } }
            Behavior on height { NumberAnimation { duration: 140 } }
            Behavior on color { ColorAnimation { duration: 140 } }

            MD3Icon {
                anchors.centerIn: parent
                visible: root.checked
                name: "check"
                size: 16
                color: MD3.primary
            }
        }
    }
}
