import QtQuick
import QtQuick.Controls.Basic
import theme

Row {
    id: root

    property bool maximized: false
    property bool windowActive: true
    property int buttonSize: 28
    property int iconSize: 16

    signal minimizeRequested()
    signal toggleMaximizeRequested()
    signal closeRequested()

    spacing: 6

    // Minimize
    Rectangle {
        id: minBtn
        width: root.buttonSize
        height: root.buttonSize
        radius: width / 2
        color: minArea.pressed
               ? MD3.outlineVariant
               : (minArea.containsMouse ? MD3.surfaceContainerHighest : "transparent")

        Behavior on color { ColorAnimation { duration: 120 } }

        MD3Icon {
            anchors.centerIn: parent
            name: "window_minimize"
            size: root.iconSize
            color: MD3.textOnSurfaceVariant
            opacity: (root.windowActive || minArea.containsMouse) ? 1.0 : 0.55

            Behavior on opacity { NumberAnimation { duration: 140 } }
        }

        MouseArea {
            id: minArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.minimizeRequested()
        }

        ToolTip.visible: minArea.containsMouse
        ToolTip.delay: 450
        ToolTip.text: "Minimize"
    }

    // Maximize / Restore
    Rectangle {
        id: maxBtn
        width: root.buttonSize
        height: root.buttonSize
        radius: width / 2
        color: maxArea.pressed
               ? MD3.outlineVariant
               : (maxArea.containsMouse ? MD3.surfaceContainerHighest : "transparent")

        Behavior on color { ColorAnimation { duration: 120 } }

        MD3Icon {
            anchors.centerIn: parent
            name: root.maximized ? "window_restore" : "window_maximize"
            size: root.iconSize
            color: MD3.textOnSurfaceVariant
            opacity: (root.windowActive || maxArea.containsMouse) ? 1.0 : 0.55

            Behavior on opacity { NumberAnimation { duration: 140 } }
        }

        MouseArea {
            id: maxArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.toggleMaximizeRequested()
        }

        ToolTip.visible: maxArea.containsMouse
        ToolTip.delay: 450
        ToolTip.text: root.maximized ? "Restore" : "Maximize"
    }

    // Close
    Rectangle {
        id: closeBtn
        width: root.buttonSize
        height: root.buttonSize
        radius: width / 2
        color: closeArea.pressed
               ? MD3.error
               : (closeArea.containsMouse ? MD3.errorContainer : "transparent")

        Behavior on color { ColorAnimation { duration: 120 } }

        MD3Icon {
            anchors.centerIn: parent
            name: "window_close"
            size: root.iconSize
            color: closeArea.pressed
                   ? MD3.textOnError
                   : (closeArea.containsMouse ? MD3.textOnErrorContainer : MD3.textOnSurfaceVariant)
            opacity: (root.windowActive || closeArea.containsMouse) ? 1.0 : 0.55

            Behavior on opacity { NumberAnimation { duration: 140 } }
        }

        MouseArea {
            id: closeArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.closeRequested()
        }

        ToolTip.visible: closeArea.containsMouse
        ToolTip.delay: 450
        ToolTip.text: "Close"
    }
}
