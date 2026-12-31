import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import theme
import "../components"

Flickable {
    id: root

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

        // Appearance card
        MD3Card {
            Layout.fillWidth: true
            variant: "low"
            padding: 20
            spacing: MD3.spaceMd

            RowLayout {
                Layout.fillWidth: true
                spacing: 10

                MD3Icon {
                    name: "contrast"
                    size: 20
                    color: MD3.primary
                }

                Text {
                    Layout.fillWidth: true
                    text: "Appearance"
                    color: MD3.textOnSurface
                    font.pixelSize: MD3.textTitle
                    font.weight: Font.DemiBold
                }
            }

            MD3SegmentedButton {
                Layout.fillWidth: true
                currentValue: settingsController.themeMode
                options: [
                    { value: "system", label: "System", icon: "contrast" },
                    { value: "light", label: "Light", icon: "sun" },
                    { value: "dark", label: "Dark", icon: "moon" }
                ]
                onSelected: function(val) {
                    settingsController.setThemeMode(val)
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 1
                color: MD3.outlineVariant
            }

            Text {
                text: "Color Theme"
                color: MD3.textOnSurfaceVariant
                font.pixelSize: MD3.textCaption
                font.weight: Font.Medium
            }

            Flow {
                Layout.fillWidth: true
                spacing: MD3.spaceSm

                Repeater {
                    model: themeManager.presets

                    ThemePresetCircle {
                        required property var modelData
                        label: modelData.name
                        topColor: modelData.primary
                        bottomLeftColor: modelData.secondaryContainer
                        bottomRightColor: modelData.tertiaryContainer
                        selected: themeManager.accentSource === "preset" && themeManager.accentPreset === modelData.id
                        onClicked: settingsController.setAccentPreset(modelData.id)
                    }
                }

                ThemePresetCircle {
                    visible: themeManager.hasCustomPalette
                    label: "Wallpaper"
                    topColor: themeManager.hasCustomPalette ? themeManager.customPalettePreview.primary : MD3.primary
                    bottomLeftColor: themeManager.hasCustomPalette ? themeManager.customPalettePreview.secondaryContainer : MD3.secondaryContainer
                    bottomRightColor: themeManager.hasCustomPalette ? themeManager.customPalettePreview.tertiaryContainer : MD3.tertiaryContainer
                    selected: themeManager.accentSource === "wallpaper"
                    onClicked: settingsController.useWallpaperTheme()
                }
            }
        }

        // Device connection card
        MD3Card {
            Layout.fillWidth: true
            variant: "low"
            padding: 20
            spacing: MD3.spaceMd

            RowLayout {
                Layout.fillWidth: true
                spacing: 10

                MD3Icon {
                    name: "wifi"
                    size: 20
                    color: MD3.primary
                }

                Text {
                    text: "Tapo L900 Connection"
                    color: MD3.textOnSurface
                    font.pixelSize: MD3.textTitle
                    font.weight: Font.DemiBold
                }
            }

            MD3Banner {
                Layout.fillWidth: true
                severity: "info"
                message: "In the Tapo mobile app, enable Me → Third-Party Services → Third-Party Compatibility before connecting."
            }

            MD3TextField {
                id: hostField
                Layout.fillWidth: true
                label: "Device IP Address"
                leadingIcon: "ip"
                placeholderText: "e.g. 192.168.1.42"
                text: settingsController.host
                onTextEdited: settingsController.resetTestStatus()
            }

            MD3TextField {
                id: userField
                Layout.fillWidth: true
                label: "Tapo Account Email"
                leadingIcon: "mail"
                placeholderText: "you@example.com"
                text: settingsController.username
                onTextEdited: settingsController.resetTestStatus()
            }

            MD3TextField {
                id: passField
                Layout.fillWidth: true
                label: "Tapo Account Password"
                leadingIcon: "lock"
                placeholderText: "Password"
                isPassword: true
                text: settingsController.password
                onTextEdited: settingsController.resetTestStatus()
            }

            MD3Banner {
                Layout.fillWidth: true
                visible: settingsController.testMessage.length > 0
                severity: settingsController.testing ? "info" : (settingsController.testOk ? "success" : "error")
                message: settingsController.testMessage
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: MD3.spaceSm

                MD3Button {
                    text: settingsController.testing ? "Testing…" : "Test Connection"
                    iconName: "wifi"
                    variant: "tonal"
                    enabled: !settingsController.testing
                    onClicked: settingsController.testConnection(
                        hostField.text,
                        userField.text,
                        passField.text
                    )
                }

                Item { Layout.fillWidth: true }

                MD3Button {
                    text: "Save"
                    iconName: "save"
                    variant: "filled"
                    enabled: !settingsController.testing
                    onClicked: settingsController.save(
                        hostField.text,
                        userField.text,
                        passField.text
                    )
                }
            }
        }

        // About card
        MD3Card {
            Layout.fillWidth: true
            variant: "low"
            padding: 20

            RowLayout {
                Layout.fillWidth: true
                spacing: MD3.spaceMd

                Image {
                    Layout.preferredWidth: 40
                    Layout.preferredHeight: 40
                    source: appIconUrl
                    sourceSize.width: 80
                    sourceSize.height: 80
                    fillMode: Image.PreserveAspectFit
                    smooth: true
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2

                    Text {
                        Layout.fillWidth: true
                        text: "lightctrl " + appVersion
                        color: MD3.textOnSurface
                        font.pixelSize: MD3.textTitle
                        font.weight: Font.DemiBold
                    }

                    Text {
                        Layout.fillWidth: true
                        text: "Tapo L900 RGB light strip controller"
                        color: MD3.textOnSurfaceVariant
                        font.pixelSize: MD3.textCaption
                    }
                }

                Rectangle {
                    radius: MD3.shapeFull
                    Layout.preferredHeight: 28
                    Layout.preferredWidth: matugenBadgeText.implicitWidth + 24
                    Layout.alignment: Qt.AlignRight | Qt.AlignVCenter
                    color: wallpaperController.matugenAvailable ? MD3.successContainer : MD3.warningContainer

                    Text {
                        id: matugenBadgeText
                        anchors.centerIn: parent
                        text: wallpaperController.matugenAvailable
                              ? (wallpaperController.matugenVersion.length > 0 ? wallpaperController.matugenVersion : "matugen ready")
                              : "matugen missing"
                        color: wallpaperController.matugenAvailable
                               ? MD3.textOnSuccessContainer
                               : MD3.textOnWarningContainer
                        font.pixelSize: 11
                        font.weight: Font.DemiBold
                    }
                }
            }
        }
    }
}
