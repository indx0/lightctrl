import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import theme
import "../components"

Flickable {
    id: root

    signal openSettings()

    clip: true
    contentWidth: width
    contentHeight: contentColumn.implicitHeight + MD3.spaceLg + MD3.spaceXl
    boundsBehavior: Flickable.StopAtBounds

    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

    ColumnLayout {
        id: contentColumn
        width: Math.min(root.width - MD3.spaceXl * 2 - 8, 780)
        x: (root.width - width) / 2
        y: MD3.spaceLg
        spacing: MD3.spaceLg

        MD3Banner {
            Layout.fillWidth: true
            visible: !lightController.configured
            severity: "warning"
            message: "Set your Tapo L900 IP address and account credentials in Settings to start controlling your strip."
            actionText: "Open Settings"
            onActionClicked: root.openSettings()
        }

        MD3Banner {
            Layout.fillWidth: true
            visible: lightController.configured && lightController.errorMessage.length > 0
            severity: "error"
            message: lightController.errorMessage
            actionText: "Retry"
            onActionClicked: lightController.refresh()
        }

        // Hero power & device card
        MD3Card {
            Layout.fillWidth: true
            variant: "low"
            padding: 20

            RowLayout {
                Layout.fillWidth: true
                spacing: MD3.spaceLg

                // Interactive glowing power button orb
                Item {
                    Layout.preferredWidth: 58
                    Layout.preferredHeight: 58

                    Rectangle {
                        anchors.centerIn: parent
                        width: 58
                        height: 58
                        radius: 29
                        color: lightController.isOn ? lightController.hexColor : MD3.textOnSurface
                        opacity: lightController.isOn
                                 ? (powerArea.containsMouse ? 0.38 : 0.26)
                                 : (powerArea.containsMouse && lightController.configured ? 0.10 : 0)
                        Behavior on opacity { NumberAnimation { duration: 160 } }
                        Behavior on color { ColorAnimation { duration: 180 } }
                    }

                    Rectangle {
                        anchors.centerIn: parent
                        width: 46
                        height: 46
                        radius: 23
                        color: lightController.isOn ? lightController.hexColor : MD3.surfaceContainerHighest
                        border.width: powerArea.containsMouse && lightController.configured ? 2 : 1
                        border.color: lightController.isOn
                                      ? "#66ffffff"
                                      : (powerArea.containsMouse && lightController.configured ? MD3.primary : MD3.outlineVariant)
                        scale: powerArea.pressed ? 0.92 : 1.0

                        Behavior on color { ColorAnimation { duration: 180 } }
                        Behavior on scale { NumberAnimation { duration: 90 } }

                        MD3Icon {
                            anchors.centerIn: parent
                            name: "power"
                            size: 22
                            color: lightController.isOn ? "#111318" : MD3.textOnSurfaceVariant
                        }
                    }

                    MouseArea {
                        id: powerArea
                        anchors.fill: parent
                        enabled: lightController.configured
                        hoverEnabled: true
                        cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
                        onClicked: lightController.setPower(!lightController.isOn)
                    }

                    ToolTip.visible: powerArea.containsMouse && lightController.configured
                    ToolTip.delay: 400
                    ToolTip.text: lightController.isOn ? "Turn off" : "Turn on"
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 3

                    Text {
                        Layout.fillWidth: true
                        text: lightController.alias
                        color: MD3.textOnSurface
                        font.pixelSize: 18
                        font.weight: Font.DemiBold
                        elide: Text.ElideRight
                    }

                    Text {
                        Layout.fillWidth: true
                        text: {
                            const modelText = lightController.model.length > 0 ? lightController.model + " · " : ""
                            if (lightController.statusMessage.length > 0) return modelText + lightController.statusMessage
                            return modelText + (lightController.isOn ? "On · " + lightController.brightness + "%" : "Off")
                        }
                        color: MD3.textOnSurfaceVariant
                        font.pixelSize: MD3.textCaption
                        elide: Text.ElideRight
                    }
                }

                MD3Button {
                    text: "Refresh"
                    iconName: "refresh"
                    variant: "tonal"
                    Layout.alignment: Qt.AlignRight | Qt.AlignVCenter
                    enabled: !lightController.busy
                    onClicked: lightController.refresh()
                }
            }
        }

        // Brightness card
        MD3Card {
            Layout.fillWidth: true
            variant: "low"
            padding: 20
            spacing: MD3.spaceMd

            RowLayout {
                Layout.fillWidth: true
                spacing: 10

                MD3Icon {
                    name: "sun"
                    size: 20
                    color: MD3.primary
                }

                Text {
                    text: "Brightness"
                    color: MD3.textOnSurface
                    font.pixelSize: MD3.textTitle
                    font.weight: Font.DemiBold
                    Layout.fillWidth: true
                }

                Rectangle {
                    radius: MD3.shapeFull
                    color: MD3.primaryContainer
                    implicitWidth: briText.implicitWidth + 22
                    implicitHeight: 28

                    Text {
                        id: briText
                        anchors.centerIn: parent
                        text: lightController.brightness + "%"
                        color: MD3.textOnPrimaryContainer
                        font.pixelSize: MD3.textCaption
                        font.weight: Font.Bold
                    }
                }
            }

            MD3Slider {
                Layout.fillWidth: true
                from: 1
                to: 100
                stepSize: 1
                value: lightController.brightness
                enabled: lightController.configured
                onMoved: lightController.setBrightness(Math.round(value))
            }
        }

        // Color card
        MD3Card {
            Layout.fillWidth: true
            variant: "low"
            padding: 20
            spacing: MD3.spaceLg

            RowLayout {
                Layout.fillWidth: true
                spacing: 10

                MD3Icon {
                    name: "palette"
                    size: 20
                    color: MD3.primary
                }

                Text {
                    text: "Color"
                    color: MD3.textOnSurface
                    font.pixelSize: MD3.textTitle
                    font.weight: Font.DemiBold
                    Layout.fillWidth: true
                }

                // Compact HSV readout pills
                Rectangle {
                    radius: MD3.shapeFull
                    color: MD3.surfaceContainer
                    implicitWidth: hueLabel.implicitWidth + 18
                    implicitHeight: 26

                    Text {
                        id: hueLabel
                        anchors.centerIn: parent
                        text: "H " + lightController.hue + "°"
                        color: MD3.textOnSurfaceVariant
                        font.pixelSize: MD3.textCaption
                        font.weight: Font.Medium
                    }
                }

                Rectangle {
                    radius: MD3.shapeFull
                    color: MD3.surfaceContainer
                    implicitWidth: satLabel.implicitWidth + 18
                    implicitHeight: 26

                    Text {
                        id: satLabel
                        anchors.centerIn: parent
                        text: "S " + lightController.saturation + "%"
                        color: MD3.textOnSurfaceVariant
                        font.pixelSize: MD3.textCaption
                        font.weight: Font.Medium
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: MD3.spaceXl

                ColorWheel {
                    Layout.preferredWidth: 224
                    Layout.preferredHeight: 224
                    hue: lightController.hue
                    saturation: lightController.saturation
                    dimmed: !lightController.isOn
                    onColorPicked: function(h, s) {
                        lightController.setColorHsv(h, s)
                    }
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.alignment: Qt.AlignVCenter
                    spacing: MD3.spaceMd

                    // Rich preview bar with copy hex button
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 68
                        radius: MD3.shapeLg
                        color: lightController.hexColor
                        border.width: 1
                        border.color: "#33000000"

                        Behavior on color { ColorAnimation { duration: 120 } }

                        Rectangle {
                            anchors.right: parent.right
                            anchors.bottom: parent.bottom
                            anchors.margins: 10
                            radius: MD3.shapeFull
                            height: 28
                            implicitWidth: copyRow.implicitWidth + 18
                            color: copyArea.containsMouse ? "#aa000000" : "#77000000"

                            RowLayout {
                                id: copyRow
                                anchors.centerIn: parent
                                spacing: 5

                                MD3Icon {
                                    name: "copy"
                                    size: 13
                                    color: "#ffffff"
                                }

                                Text {
                                    text: lightController.hexColor.toUpperCase()
                                    color: "#ffffff"
                                    font.pixelSize: 11
                                    font.weight: Font.DemiBold
                                }
                            }

                            MouseArea {
                                id: copyArea
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: lightController.copyToClipboard(lightController.hexColor.toUpperCase())
                            }
                        }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: MD3.spaceSm

                        MD3TextField {
                            id: hexField
                            Layout.fillWidth: true
                            label: "Hex Color"
                            placeholderText: "#rrggbb"
                            text: lightController.hexColor
                            onAccepted: lightController.applyHexImmediate(text)
                        }

                        MD3Button {
                            text: "Apply"
                            iconName: "check"
                            variant: "filled"
                            Layout.alignment: Qt.AlignBottom
                            Layout.bottomMargin: 4
                            enabled: lightController.configured
                            onClicked: lightController.applyHexImmediate(hexField.text)
                        }
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 1
                color: MD3.outlineVariant
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: MD3.spaceSm

                Text {
                    text: "Quick Presets"
                    color: MD3.textOnSurfaceVariant
                    font.pixelSize: MD3.textLabel
                    font.weight: Font.Medium
                }

                Flow {
                    Layout.fillWidth: true
                    spacing: MD3.spaceSm

                    Repeater {
                        model: lightController.presets

                        SwatchChip {
                            required property var modelData
                            swatchColor: modelData.hex
                            label: modelData.name
                            selected: lightController.hexColor.toLowerCase() === modelData.hex.toLowerCase()
                            onClicked: lightController.applyPreset(modelData.hex)
                        }
                    }
                }
            }
        }
    }

    Connections {
        target: lightController
        function onStateChanged() {
            if (!hexField.activeFocusField) {
                hexField.text = lightController.hexColor
            }
        }
    }
}
