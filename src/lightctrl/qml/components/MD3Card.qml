import QtQuick
import QtQuick.Layouts
import theme

Rectangle {
    id: root

    property string variant: "low" // "low", "default", "high", "outlined"
    property int padding: 20
    property int spacing: MD3.spaceMd
    default property alias contentData: innerColumn.data

    radius: MD3.shapeCard
    color: {
        if (variant === "high") return MD3.surfaceContainerHigh
        if (variant === "default") return MD3.surfaceContainer
        if (variant === "outlined") return MD3.surfaceContainerLowest
        return MD3.surfaceContainerLow
    }
    border.width: 1
    border.color: variant === "outlined" ? MD3.outlineVariant : MD3.cardBorder

    implicitHeight: innerColumn.implicitHeight + root.padding * 2
    implicitWidth: innerColumn.implicitWidth + root.padding * 2

    Behavior on color { ColorAnimation { duration: 150 } }
    Behavior on border.color { ColorAnimation { duration: 150 } }

    ColumnLayout {
        id: innerColumn
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: root.padding
        spacing: root.spacing
    }
}
