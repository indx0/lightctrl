import QtQuick
import theme

Rectangle {
    id: root

    property color swatchColor: "#ffffff"
    property string label: ""
    property string sublabel: ""
    property bool selected: false
    readonly property bool isPaletteCard: sublabel.length > 0

    signal clicked()

    implicitHeight: isPaletteCard ? 88 : 38
    implicitWidth: isPaletteCard ? 132 : (label.length > 0 ? presetRow.implicitWidth + 22 : 38)
    radius: isPaletteCard ? MD3.shapeMd : MD3.shapeFull
    color: root.selected ? MD3.secondaryContainer : (area.containsMouse ? MD3.surfaceContainerHigh : MD3.surfaceContainer)
    border.width: root.selected ? 2 : 1
    border.color: root.selected ? MD3.primary : MD3.outlineVariant

    Behavior on color { ColorAnimation { duration: 120 } }
    Behavior on border.color { ColorAnimation { duration: 120 } }

    // Adaptive compact preset pill layout
    Row {
        id: presetRow
        visible: !root.isPaletteCard
        anchors.verticalCenter: parent.verticalCenter
        anchors.left: parent.left
        anchors.leftMargin: 8
        spacing: 7

        Rectangle {
            width: 22
            height: 22
            radius: 11
            color: root.swatchColor
            border.width: 1
            border.color: "#33000000"
            anchors.verticalCenter: parent.verticalCenter
        }

        Text {
            visible: root.label.length > 0
            text: root.label
            color: root.selected ? MD3.textOnSecondaryContainer : MD3.textOnSurface
            font.pixelSize: MD3.textCaption
            font.weight: root.selected ? Font.DemiBold : Font.Medium
            anchors.verticalCenter: parent.verticalCenter
        }
    }

    // Rich palette swatch card layout
    Item {
        visible: root.isPaletteCard
        anchors.fill: parent
        anchors.margins: 8

        Rectangle {
            id: preview
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            height: 36
            radius: MD3.shapeSm
            color: root.swatchColor
            border.width: 1
            border.color: "#33000000"

            Rectangle {
                visible: root.selected
                width: 20
                height: 20
                radius: 10
                color: MD3.primary
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 5

                MD3Icon {
                    anchors.centerIn: parent
                    name: "check"
                    size: 13
                    color: MD3.textOnPrimary
                }
            }
        }

        Column {
            anchors.top: preview.bottom
            anchors.topMargin: 6
            anchors.left: parent.left
            anchors.right: parent.right
            spacing: 1

            Text {
                width: parent.width
                text: root.label
                color: root.selected ? MD3.textOnSecondaryContainer : MD3.textOnSurface
                font.pixelSize: MD3.textCaption
                font.weight: Font.Medium
                elide: Text.ElideRight
            }

            Text {
                width: parent.width
                text: root.sublabel
                color: MD3.textOnSurfaceVariant
                font.pixelSize: 11
                elide: Text.ElideRight
            }
        }
    }

    MouseArea {
        id: area
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: root.clicked()
    }
}
