import QtQuick
import theme

Item {
    id: root

    property real hue: 0          // 0..359
    property real saturation: 0   // 0..100
    property bool dragging: false
    property bool dimmed: false

    signal colorPicked(int hue, int saturation)

    implicitWidth: 224
    implicitHeight: 224

    onHueChanged: if (!dragging) updateMarkerFromHS()
    onSaturationChanged: if (!dragging) updateMarkerFromHS()
    onWidthChanged: {
        wheelCanvas.requestPaint()
        updateMarkerFromHS()
    }
    onHeightChanged: {
        wheelCanvas.requestPaint()
        updateMarkerFromHS()
    }

    readonly property real radius: Math.min(width, height) / 2 - 8
    readonly property real cx: width / 2
    readonly property real cy: height / 2

    function updateMarkerFromHS() {
        const angle = (root.hue * Math.PI) / 180.0
        const dist = (root.saturation / 100.0) * root.radius
        marker.x = root.cx + Math.cos(angle) * dist - marker.width / 2
        marker.y = root.cy + Math.sin(angle) * dist - marker.height / 2
    }

    function pickAt(px, py) {
        const dx = px - root.cx
        const dy = py - root.cy
        let dist = Math.sqrt(dx * dx + dy * dy)
        if (dist > root.radius) dist = root.radius
        let angle = (Math.atan2(dy, dx) * 180.0) / Math.PI
        if (angle < 0) angle += 360.0
        const h = Math.round(angle) % 360
        const s = Math.round((dist / root.radius) * 100.0)

        marker.x = root.cx + Math.cos((angle * Math.PI) / 180.0) * dist - marker.width / 2
        marker.y = root.cy + Math.sin((angle * Math.PI) / 180.0) * dist - marker.height / 2
        root.colorPicked(h, s)
    }

    Canvas {
        id: wheelCanvas
        anchors.fill: parent
        renderTarget: Canvas.Image
        opacity: root.dimmed ? 0.55 : 1.0
        Behavior on opacity { NumberAnimation { duration: 180 } }

        onPaint: {
            const ctx = getContext("2d")
            ctx.clearRect(0, 0, width, height)
            const r = root.radius
            const cx = root.cx
            const cy = root.cy
            if (r <= 1) return

            for (let angle = 0; angle < 360; angle += 1) {
                const start = ((angle - 0.8) * Math.PI) / 180.0
                const end = ((angle + 0.8) * Math.PI) / 180.0
                ctx.beginPath()
                ctx.moveTo(cx, cy)
                ctx.arc(cx, cy, r, start, end, false)
                ctx.closePath()
                ctx.fillStyle = "hsl(" + angle + ", 100%, 50%)"
                ctx.fill()
            }

            const satGrad = ctx.createRadialGradient(cx, cy, 0, cx, cy, r)
            satGrad.addColorStop(0, "rgba(255, 255, 255, 1)")
            satGrad.addColorStop(1, "rgba(255, 255, 255, 0)")
            ctx.beginPath()
            ctx.arc(cx, cy, r, 0, Math.PI * 2, false)
            ctx.fillStyle = satGrad
            ctx.fill()
        }

        Component.onCompleted: {
            requestPaint()
            root.updateMarkerFromHS()
        }
    }

    Rectangle {
        anchors.centerIn: parent
        width: root.radius * 2 + 2
        height: root.radius * 2 + 2
        radius: width / 2
        color: "transparent"
        border.width: 2
        border.color: MD3.outlineVariant
    }

    Rectangle {
        id: marker
        width: 24
        height: 24
        radius: 12
        color: Qt.hsva((root.hue % 360) / 360.0, root.saturation / 100.0, 1.0, 1.0)
        border.width: 3
        border.color: "#ffffff"

        Rectangle {
            anchors.fill: parent
            anchors.margins: -1
            radius: width / 2
            color: "transparent"
            border.width: 1
            border.color: "#66000000"
        }
    }

    MouseArea {
        anchors.fill: parent
        cursorShape: Qt.CrossCursor
        onPressed: function(mouse) {
            root.dragging = true
            root.pickAt(mouse.x, mouse.y)
        }
        onPositionChanged: function(mouse) {
            if (pressed) root.pickAt(mouse.x, mouse.y)
        }
        onReleased: root.dragging = false
        onCanceled: root.dragging = false
    }
}
