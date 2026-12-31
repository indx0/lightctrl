import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import theme

Rectangle {
    id: root

    required property Window targetWindow
    property string title: ""
    property int topLeftCornerRadius: 0
    property int topRightCornerRadius: 0
    default property alias trailingItems: trailingSlot.data

    readonly property bool isMaximized: root.targetWindow.visibility === Window.Maximized

    function toggleMaximize() {
        if (root.isMaximized) root.targetWindow.showNormal()
        else root.targetWindow.showMaximized()
    }

    implicitHeight: 48
    color: MD3.surface
    topLeftRadius: root.topLeftCornerRadius
    topRightRadius: root.topRightCornerRadius
    bottomLeftRadius: 0
    bottomRightRadius: 0

    Behavior on color { ColorAnimation { duration: 160 } }

    // Drag & double-click zone covering the headerbar except trailing interactive controls.
    Item {
        id: dragZone
        anchors.left: parent.left
        anchors.right: trailingRow.left
        anchors.rightMargin: 8
        anchors.top: parent.top
        anchors.bottom: parent.bottom

        DragHandler {
            target: null
            acceptedButtons: Qt.LeftButton
            onActiveChanged: {
                if (active) root.targetWindow.startSystemMove()
            }
        }

        TapHandler {
            acceptedButtons: Qt.LeftButton
            onDoubleTapped: root.toggleMaximize()
        }
    }

    // Current page title aligned with content cards below.
    Text {
        anchors.left: parent.left
        anchors.leftMargin: MD3.spaceXl + 4
        anchors.right: trailingRow.left
        anchors.rightMargin: 12
        anchors.verticalCenter: parent.verticalCenter
        text: root.title
        color: root.targetWindow.active ? MD3.textOnSurface : MD3.textOnSurfaceVariant
        font.pixelSize: 18
        font.weight: Font.DemiBold
        elide: Text.ElideRight

        Behavior on color { ColorAnimation { duration: 140 } }
    }

    RowLayout {
        id: trailingRow
        anchors.right: parent.right
        anchors.rightMargin: 10
        anchors.verticalCenter: parent.verticalCenter
        spacing: 10

        Row {
            id: trailingSlot
            spacing: 8
            Layout.alignment: Qt.AlignVCenter
        }

        Rectangle {
            visible: trailingSlot.children.length > 0
            Layout.preferredWidth: 1
            Layout.preferredHeight: 18
            Layout.alignment: Qt.AlignVCenter
            color: MD3.outlineVariant

            Behavior on color { ColorAnimation { duration: 140 } }
        }

        WindowControls {
            Layout.alignment: Qt.AlignVCenter
            buttonSize: 28
            maximized: root.isMaximized
            windowActive: root.targetWindow.active
            onMinimizeRequested: root.targetWindow.showMinimized()
            onToggleMaximizeRequested: root.toggleMaximize()
            onCloseRequested: root.targetWindow.close()
        }
    }

    // Bottom hairline divider
    Rectangle {
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: 1
        color: MD3.cardBorder

        Behavior on color { ColorAnimation { duration: 160 } }
    }
}
