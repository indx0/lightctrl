import QtQuick
import QtQuick.Controls.Basic
import theme

ComboBox {
    id: root

    implicitHeight: 42
    implicitWidth: 200

    delegate: ItemDelegate {
        width: root.width - 12
        height: 36
        highlighted: root.highlightedIndex === index

        contentItem: Text {
            text: modelData
            color: highlighted ? MD3.textOnSecondaryContainer : MD3.textOnSurface
            font.pixelSize: MD3.textBody
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
            leftPadding: 10
        }

        background: Rectangle {
            color: highlighted ? MD3.secondaryContainer : (hovered ? MD3.surfaceContainerHighest : "transparent")
            radius: MD3.shapeSm
        }
    }

    indicator: MD3Icon {
        x: root.width - width - 12
        y: (root.height - height) / 2
        name: "chevron_down"
        size: 18
        color: MD3.textOnSurfaceVariant
    }

    contentItem: Text {
        leftPadding: 14
        rightPadding: 34
        text: root.displayText
        color: MD3.textOnSurface
        font.pixelSize: MD3.textBody
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }

    background: Rectangle {
        radius: MD3.shapeMd
        color: MD3.surfaceContainerLowest
        border.width: root.activeFocus || root.popup.visible ? 2 : 1
        border.color: root.activeFocus || root.popup.visible ? MD3.primary : MD3.outlineVariant
    }

    popup: Popup {
        y: root.height + 6
        width: root.width
        implicitHeight: Math.min(contentItem.implicitHeight + 12, 260)
        padding: 6

        contentItem: ListView {
            clip: true
            implicitHeight: contentHeight
            model: root.popup.visible ? root.delegateModel : null
            currentIndex: root.highlightedIndex
            ScrollIndicator.vertical: ScrollIndicator {}
        }

        background: Rectangle {
            radius: MD3.shapeMd
            color: MD3.surfaceContainerHigh
            border.width: 1
            border.color: MD3.outlineVariant
        }
    }
}
