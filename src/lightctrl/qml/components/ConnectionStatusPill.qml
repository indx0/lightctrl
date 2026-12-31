import QtQuick
import QtQuick.Layouts
import theme

Rectangle {
    id: root

    property bool connected: false
    property bool configured: false
    property bool busy: false
    property string alias: ""

    signal clicked()

    readonly property color fgColor: root.connected
                                     ? MD3.textOnSuccessContainer
                                     : (root.configured ? MD3.textOnSurfaceVariant : MD3.textOnWarningContainer)

    implicitHeight: 30
    implicitWidth: statusRow.implicitWidth + 24
    radius: MD3.shapeFull
    color: root.connected
           ? MD3.successContainer
           : (root.configured ? MD3.surfaceContainerHigh : MD3.warningContainer)
    border.width: 1
    border.color: root.connected
                  ? "transparent"
                  : (root.configured ? MD3.outlineVariant : "transparent")

    Behavior on color { ColorAnimation { duration: 140 } }

    Rectangle {
        anchors.fill: parent
        radius: root.radius
        color: root.fgColor
        opacity: pillArea.pressed ? 0.14 : (pillArea.containsMouse ? 0.08 : 0)

        Behavior on opacity { NumberAnimation { duration: 120 } }
    }

    RowLayout {
        id: statusRow
        anchors.centerIn: parent
        spacing: 7

        MD3Icon {
            name: root.connected ? "wifi" : (root.configured ? "wifi_off" : "warning")
            size: 15
            color: root.fgColor
        }

        Text {
            text: {
                if (root.busy) return "Syncing…"
                if (root.connected) return root.alias
                if (root.configured) return "Offline"
                return "Not configured"
            }
            color: root.fgColor
            font.pixelSize: MD3.textCaption
            font.weight: Font.DemiBold
        }
    }

    MouseArea {
        id: pillArea
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: root.clicked()
    }
}
