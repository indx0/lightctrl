import QtQuick
import theme

Item {
    id: root

    property string name: ""
    property int size: 20
    property color color: MD3.textOnSurface

    readonly property string hexRgb: {
        const s = root.color.toString()
        // Qt color.toString() returns #rrggbb or #aarrggbb.
        if (s.length === 9) return s.substring(3, 9)
        if (s.length === 7) return s.substring(1, 7)
        return "ffffff"
    }

    implicitWidth: size
    implicitHeight: size
    width: size
    height: size

    Image {
        anchors.fill: parent
        source: root.name.length > 0 ? ("image://md3icon/" + root.name + "/" + root.hexRgb) : ""
        sourceSize.width: Math.max(24, root.size * 2)
        sourceSize.height: Math.max(24, root.size * 2)
        fillMode: Image.PreserveAspectFit
        smooth: true
        cache: true
    }
}
