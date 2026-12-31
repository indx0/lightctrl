import QtQuick
import QtQuick.Window

Item {
    id: root

    required property Window targetWindow
    property int edgeSize: 5
    property int cornerSize: 10

    // Top edge
    MouseArea {
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.leftMargin: root.cornerSize
        anchors.rightMargin: root.cornerSize
        height: root.edgeSize
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.SizeVerCursor
        onPressed: function(mouse) {
            if (mouse.button === Qt.LeftButton) root.targetWindow.startSystemResize(Qt.TopEdge)
        }
    }

    // Bottom edge
    MouseArea {
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.leftMargin: root.cornerSize
        anchors.rightMargin: root.cornerSize
        height: root.edgeSize
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.SizeVerCursor
        onPressed: function(mouse) {
            if (mouse.button === Qt.LeftButton) root.targetWindow.startSystemResize(Qt.BottomEdge)
        }
    }

    // Left edge
    MouseArea {
        anchors.left: parent.left
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.topMargin: root.cornerSize
        anchors.bottomMargin: root.cornerSize
        width: root.edgeSize
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.SizeHorCursor
        onPressed: function(mouse) {
            if (mouse.button === Qt.LeftButton) root.targetWindow.startSystemResize(Qt.LeftEdge)
        }
    }

    // Right edge
    MouseArea {
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.topMargin: root.cornerSize
        anchors.bottomMargin: root.cornerSize
        width: root.edgeSize
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.SizeHorCursor
        onPressed: function(mouse) {
            if (mouse.button === Qt.LeftButton) root.targetWindow.startSystemResize(Qt.RightEdge)
        }
    }

    // Top-left corner
    MouseArea {
        anchors.top: parent.top
        anchors.left: parent.left
        width: root.cornerSize
        height: root.cornerSize
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.SizeFDiagCursor
        onPressed: function(mouse) {
            if (mouse.button === Qt.LeftButton) root.targetWindow.startSystemResize(Qt.TopEdge | Qt.LeftEdge)
        }
    }

    // Top-right corner
    MouseArea {
        anchors.top: parent.top
        anchors.right: parent.right
        width: root.cornerSize
        height: root.cornerSize
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.SizeBDiagCursor
        onPressed: function(mouse) {
            if (mouse.button === Qt.LeftButton) root.targetWindow.startSystemResize(Qt.TopEdge | Qt.RightEdge)
        }
    }

    // Bottom-left corner
    MouseArea {
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        width: root.cornerSize
        height: root.cornerSize
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.SizeBDiagCursor
        onPressed: function(mouse) {
            if (mouse.button === Qt.LeftButton) root.targetWindow.startSystemResize(Qt.BottomEdge | Qt.LeftEdge)
        }
    }

    // Bottom-right corner
    MouseArea {
        anchors.bottom: parent.bottom
        anchors.right: parent.right
        width: root.cornerSize
        height: root.cornerSize
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.SizeFDiagCursor
        onPressed: function(mouse) {
            if (mouse.button === Qt.LeftButton) root.targetWindow.startSystemResize(Qt.BottomEdge | Qt.RightEdge)
        }
    }
}
