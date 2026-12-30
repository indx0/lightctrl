import QtQuick
import theme

Item {
    id: root

    property string label: ""
    property color topColor: "#4f8cff"
    property color bottomLeftColor: "#3f4759"
    property color bottomRightColor: "#573e5b"
    property bool selected: false

    signal clicked()

    implicitWidth: 68
    implicitHeight: 74

    onTopColorChanged: pieCanvas.requestPaint()
    onBottomLeftColorChanged: pieCanvas.requestPaint()
    onBottomRightColorChanged: pieCanvas.requestPaint()

    // Active outer selection ring (Android Pixel style)
    Rectangle {
        id: ring
        width: 52
        height: 52
        radius: 26
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        color: area.containsMouse && !root.selected ? MD3.surfaceContainerHigh : "transparent"
        border.width: root.selected ? 2.5 : 1
        border.color: root.selected ? MD3.primary : MD3.outlineVariant

        Behavior on border.color { ColorAnimation { duration: 140 } }

        Canvas {
            id: pieCanvas
            width: 40
            height: 40
            anchors.centerIn: parent
            renderTarget: Canvas.Image

            onPaint: {
                const ctx = getContext("2d")
                ctx.clearRect(0, 0, width, height)
                const cx = width / 2
                const cy = height / 2
                const r = width / 2 - 0.5

                // Top semicircle: primary
                ctx.beginPath()
                ctx.moveTo(cx, cy)
                ctx.arc(cx, cy, r, Math.PI, Math.PI * 2, false)
                ctx.closePath()
                ctx.fillStyle = root.topColor.toString()
                ctx.fill()

                // Bottom-left quarter: secondaryContainer
                ctx.beginPath()
                ctx.moveTo(cx, cy)
                ctx.arc(cx, cy, r, Math.PI * 0.5, Math.PI, false)
                ctx.closePath()
                ctx.fillStyle = root.bottomLeftColor.toString()
                ctx.fill()

                // Bottom-right quarter: tertiaryContainer
                ctx.beginPath()
                ctx.moveTo(cx, cy)
                ctx.arc(cx, cy, r, 0, Math.PI * 0.5, false)
                ctx.closePath()
                ctx.fillStyle = root.bottomRightColor.toString()
                ctx.fill()
            }

            Component.onCompleted: requestPaint()
        }

        // Centered check badge when selected
        Rectangle {
            visible: root.selected
            width: 22
            height: 22
            radius: 11
            anchors.centerIn: parent
            color: MD3.primary
            border.width: 2
            border.color: MD3.surfaceContainerLow

            MD3Icon {
                anchors.centerIn: parent
                name: "check"
                size: 14
                color: MD3.textOnPrimary
            }
        }
    }

    Text {
        anchors.top: ring.bottom
        anchors.topMargin: 6
        anchors.horizontalCenter: parent.horizontalCenter
        width: parent.width
        horizontalAlignment: Text.AlignHCenter
        text: root.label
        color: root.selected ? MD3.textOnSurface : MD3.textOnSurfaceVariant
        font.pixelSize: 11
        font.weight: root.selected ? Font.DemiBold : Font.Medium
        elide: Text.ElideRight
    }

    MouseArea {
        id: area
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: root.clicked()
    }
}
