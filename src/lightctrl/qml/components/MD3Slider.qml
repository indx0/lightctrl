import QtQuick
import QtQuick.Controls.Basic
import theme

Slider {
    id: root

    implicitHeight: 40
    hoverEnabled: true

    background: Item {
        x: root.leftPadding
        y: root.topPadding + (root.availableHeight - height) / 2
        width: root.availableWidth
        height: 16

        // Inactive track
        Rectangle {
            anchors.fill: parent
            radius: 8
            color: MD3.surfaceContainerHighest
        }

        // Active track
        Rectangle {
            width: Math.max(16, root.visualPosition * parent.width)
            height: parent.height
            radius: 8
            color: root.enabled ? MD3.primary : MD3.outline
        }

        // Subtle end dot on inactive track
        Rectangle {
            width: 5
            height: 5
            radius: 2.5
            anchors.right: parent.right
            anchors.rightMargin: 6
            anchors.verticalCenter: parent.verticalCenter
            color: MD3.outline
            opacity: root.visualPosition < 0.92 ? 0.65 : 0
        }
    }

    handle: Item {
        x: root.leftPadding + root.visualPosition * (root.availableWidth - width)
        y: root.topPadding + (root.availableHeight - height) / 2
        implicitWidth: 22
        implicitHeight: 34

        Rectangle {
            anchors.centerIn: parent
            width: 34
            height: 34
            radius: 17
            color: MD3.primary
            opacity: root.pressed ? 0.18 : (root.hovered ? 0.10 : 0)
            Behavior on opacity { NumberAnimation { duration: 120 } }
        }

        Rectangle {
            anchors.centerIn: parent
            width: 6
            height: 30
            radius: 3
            color: root.enabled ? MD3.primary : MD3.outline
            border.width: 0
        }
    }
}
