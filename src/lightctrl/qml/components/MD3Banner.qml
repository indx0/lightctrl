import QtQuick
import QtQuick.Layouts
import theme

Rectangle {
    id: root

    // "info", "success", "warning", "error"
    property string severity: "info"
    property string message: ""
    property string actionText: ""
    signal actionClicked()

    readonly property color bg: {
        if (severity === "error") return MD3.errorContainer
        if (severity === "warning") return MD3.warningContainer
        if (severity === "success") return MD3.successContainer
        return MD3.secondaryContainer
    }
    readonly property color fg: {
        if (severity === "error") return MD3.textOnErrorContainer
        if (severity === "warning") return MD3.textOnWarningContainer
        if (severity === "success") return MD3.textOnSuccessContainer
        return MD3.textOnSecondaryContainer
    }
    readonly property string iconName: {
        if (severity === "error") return "error"
        if (severity === "warning") return "warning"
        if (severity === "success") return "check_circle"
        return "info"
    }

    visible: message.length > 0
    radius: MD3.shapeLg
    color: bg
    implicitHeight: layout.implicitHeight + 28

    RowLayout {
        id: layout
        anchors.fill: parent
        anchors.leftMargin: 16
        anchors.rightMargin: 12
        anchors.topMargin: 14
        anchors.bottomMargin: 14
        spacing: 12

        MD3Icon {
            name: root.iconName
            size: 20
            color: root.fg
            Layout.alignment: Qt.AlignVCenter
        }

        Text {
            Layout.fillWidth: true
            text: root.message
            color: root.fg
            font.pixelSize: MD3.textBody
            wrapMode: Text.WordWrap
            lineHeight: 1.25
        }

        MD3Button {
            visible: root.actionText.length > 0
            text: root.actionText
            variant: "text"
            onClicked: root.actionClicked()
        }
    }
}
