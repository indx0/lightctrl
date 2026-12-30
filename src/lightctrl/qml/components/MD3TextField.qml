import QtQuick
import QtQuick.Controls.Basic
import theme

Item {
    id: root

    property string label: ""
    property string leadingIcon: ""
    property alias text: field.text
    property alias placeholderText: field.placeholderText
    property bool isPassword: false
    property bool showPassword: false
    property alias acceptableInput: field.acceptableInput
    property alias validator: field.validator
    property alias activeFocusField: field.activeFocus

    signal accepted()
    signal textEdited()

    implicitHeight: (label.length > 0 ? 22 : 0) + 48
    implicitWidth: 260

    Text {
        visible: root.label.length > 0
        text: root.label
        color: field.activeFocus ? MD3.primary : MD3.textOnSurfaceVariant
        font.pixelSize: MD3.textCaption
        font.weight: Font.Medium
        anchors.top: parent.top
        anchors.left: parent.left
    }

    TextField {
        id: field
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: 48
        leftPadding: root.leadingIcon.length > 0 ? 44 : 14
        rightPadding: root.isPassword ? 46 : 14
        verticalAlignment: TextInput.AlignVCenter
        color: MD3.textOnSurface
        placeholderTextColor: MD3.outline
        selectionColor: MD3.primaryContainer
        selectedTextColor: MD3.textOnPrimaryContainer
        font.pixelSize: MD3.textBody
        echoMode: (root.isPassword && !root.showPassword) ? TextInput.Password : TextInput.Normal

        onAccepted: root.accepted()
        onTextEdited: root.textEdited()

        background: Rectangle {
            radius: MD3.shapeMd
            color: MD3.surfaceContainerLowest
            border.width: field.activeFocus ? 2 : 1
            border.color: field.activeFocus ? MD3.primary : MD3.outlineVariant

            Behavior on border.color { ColorAnimation { duration: 120 } }
        }
    }

    MD3Icon {
        visible: root.leadingIcon.length > 0
        name: root.leadingIcon
        size: 19
        color: field.activeFocus ? MD3.primary : MD3.textOnSurfaceVariant
        anchors.left: field.left
        anchors.leftMargin: 14
        anchors.verticalCenter: field.verticalCenter
    }

    Rectangle {
        visible: root.isPassword
        anchors.right: field.right
        anchors.rightMargin: 6
        anchors.verticalCenter: field.verticalCenter
        width: 34
        height: 34
        radius: 17
        color: toggleArea.containsMouse ? MD3.surfaceContainerHigh : "transparent"

        MD3Icon {
            anchors.centerIn: parent
            name: root.showPassword ? "visibility_off" : "visibility"
            size: 19
            color: MD3.textOnSurfaceVariant
        }

        MouseArea {
            id: toggleArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.showPassword = !root.showPassword
        }
    }
}
