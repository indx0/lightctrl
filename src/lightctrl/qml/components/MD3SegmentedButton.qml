import QtQuick
import QtQuick.Layouts
import theme

Rectangle {
    id: root

    // Array of { value: "...", label: "...", icon?: "..." }
    property var options: []
    property string currentValue: ""
    signal selected(string value)

    implicitHeight: 42
    radius: 21
    color: MD3.surfaceContainerLowest
    border.width: 1
    border.color: MD3.outlineVariant

    RowLayout {
        anchors.fill: parent
        anchors.margins: 1
        spacing: 0

        Repeater {
            model: root.options

            Rectangle {
                required property var modelData
                required property int index

                readonly property bool isFirst: index === 0
                readonly property bool isLast: index === root.options.length - 1
                readonly property bool active: root.currentValue === modelData.value
                readonly property string optIcon: modelData.icon ? modelData.icon : ""
                readonly property color fg: active ? MD3.textOnSecondaryContainer : MD3.textOnSurfaceVariant

                Layout.fillWidth: true
                Layout.fillHeight: true
                topLeftRadius: isFirst ? root.radius - 1 : 0
                bottomLeftRadius: isFirst ? root.radius - 1 : 0
                topRightRadius: isLast ? root.radius - 1 : 0
                bottomRightRadius: isLast ? root.radius - 1 : 0
                color: active ? MD3.secondaryContainer : (area.containsMouse ? MD3.surfaceContainerHigh : "transparent")

                Behavior on color { ColorAnimation { duration: 130 } }

                Rectangle {
                    visible: index > 0
                    width: 1
                    anchors.left: parent.left
                    anchors.top: parent.top
                    anchors.bottom: parent.bottom
                    color: MD3.outlineVariant
                }

                RowLayout {
                    anchors.centerIn: parent
                    spacing: 6

                    MD3Icon {
                        visible: active && optIcon.length === 0
                        name: "check"
                        size: 16
                        color: fg
                    }

                    MD3Icon {
                        visible: optIcon.length > 0
                        name: optIcon
                        size: 17
                        color: fg
                    }

                    Text {
                        text: modelData.label
                        color: fg
                        font.pixelSize: MD3.textLabel
                        font.weight: active ? Font.DemiBold : Font.Medium
                    }
                }

                MouseArea {
                    id: area
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.selected(modelData.value)
                }
            }
        }
    }
}
