import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs
import QtQuick.Layouts
import theme
import "../components"

Flickable {
    id: root

    signal openSettings()

    clip: true
    contentWidth: width
    contentHeight: contentColumn.implicitHeight + MD3.spaceXl * 2
    boundsBehavior: Flickable.StopAtBounds

    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

    FileDialog {
        id: fileDialog
        title: "Choose a wallpaper image"
        fileMode: FileDialog.OpenFile
        nameFilters: ["Images (*.png *.jpg *.jpeg *.webp *.bmp)", "All files (*)"]
        onAccepted: wallpaperController.selectImage(selectedFile.toString())
    }

    ColumnLayout {
        id: contentColumn
        width: Math.min(root.width - MD3.spaceXl * 2 - 8, 780)
        x: (root.width - width) / 2
        y: MD3.spaceXs
        spacing: MD3.spaceLg

        // Missing matugen state
        MD3Card {
            Layout.fillWidth: true
            visible: !wallpaperController.matugenAvailable
            variant: "low"
            padding: 20
            spacing: MD3.spaceMd

            MD3Banner {
                Layout.fillWidth: true
                severity: "warning"
                message: "matugen is not installed or not found in your PATH. Install it to extract colors from wallpaper images."
            }

            Rectangle {
                Layout.fillWidth: true
                implicitHeight: installText.implicitHeight + 24
                radius: MD3.shapeMd
                color: MD3.surfaceContainer
                border.width: 1
                border.color: MD3.outlineVariant

                Text {
                    id: installText
                    anchors.fill: parent
                    anchors.margins: 12
                    text: wallpaperController.installInstructions
                    color: MD3.textOnSurface
                    font.pixelSize: MD3.textBody
                    wrapMode: Text.WordWrap
                    lineHeight: 1.4
                }
            }

            RowLayout {
                Layout.fillWidth: true

                MD3Button {
                    text: "Check Again"
                    iconName: "refresh"
                    variant: "filled"
                    onClicked: wallpaperController.checkMatugen()
                }
                Item { Layout.fillWidth: true }
            }
        }

        MD3Banner {
            Layout.fillWidth: true
            visible: wallpaperController.matugenAvailable && wallpaperController.errorMessage.length > 0
            severity: "error"
            message: wallpaperController.errorMessage
        }

        // Image picker & preview card
        MD3Card {
            Layout.fillWidth: true
            visible: wallpaperController.matugenAvailable
            variant: "low"
            padding: 20
            spacing: MD3.spaceMd

            RowLayout {
                Layout.fillWidth: true
                spacing: MD3.spaceMd

                MD3Icon {
                    name: "image"
                    size: 20
                    color: MD3.primary
                }

                Text {
                    Layout.fillWidth: true
                    text: "Wallpaper Image"
                    color: MD3.textOnSurface
                    font.pixelSize: MD3.textTitle
                    font.weight: Font.DemiBold
                }

                MD3Button {
                    text: "Re-extract"
                    iconName: "refresh"
                    variant: "tonal"
                    enabled: !wallpaperController.busy && wallpaperController.imagePath.length > 0
                    onClicked: wallpaperController.extract()
                }

                MD3Button {
                    text: "Choose Image"
                    iconName: "image"
                    variant: "filled"
                    enabled: !wallpaperController.busy
                    onClicked: fileDialog.open()
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 200
                radius: MD3.shapeLg
                color: MD3.surfaceContainer
                border.width: 1
                border.color: MD3.outlineVariant
                clip: true

                Image {
                    anchors.fill: parent
                    source: wallpaperController.imageUrl
                    fillMode: Image.PreserveAspectCrop
                    asynchronous: true
                    visible: wallpaperController.imageUrl.length > 0 && status === Image.Ready
                }

                ColumnLayout {
                    anchors.centerIn: parent
                    visible: wallpaperController.imageUrl.length === 0
                    spacing: MD3.spaceSm

                    Rectangle {
                        Layout.alignment: Qt.AlignHCenter
                        width: 48
                        height: 48
                        radius: 24
                        color: MD3.surfaceContainerHigh

                        MD3Icon {
                            anchors.centerIn: parent
                            name: "image"
                            size: 24
                            color: MD3.textOnSurfaceVariant
                        }
                    }

                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: "No image selected"
                        color: MD3.textOnSurface
                        font.pixelSize: MD3.textBody
                        font.weight: Font.Medium
                    }

                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: "Choose a PNG, JPG, or WebP wallpaper to generate a palette"
                        color: MD3.textOnSurfaceVariant
                        font.pixelSize: MD3.textCaption
                    }
                }

                Rectangle {
                    visible: wallpaperController.imagePath.length > 0
                    anchors.left: parent.left
                    anchors.bottom: parent.bottom
                    anchors.margins: 10
                    width: Math.min(pathPillText.implicitWidth + 24, parent.width - 20)
                    height: 28
                    radius: MD3.shapeFull
                    color: "#aa0c0e13"

                    Text {
                        id: pathPillText
                        anchors.centerIn: parent
                        width: parent.width - 18
                        text: wallpaperController.imagePath
                        color: "#ffffff"
                        font.pixelSize: 11
                        elide: Text.ElideMiddle
                        horizontalAlignment: Text.AlignHCenter
                    }
                }
            }
        }

        // Extraction options card
        MD3Card {
            Layout.fillWidth: true
            visible: wallpaperController.matugenAvailable
            variant: "low"
            padding: 20
            spacing: MD3.spaceMd

            RowLayout {
                Layout.fillWidth: true
                spacing: 10

                MD3Icon {
                    name: "sliders"
                    size: 20
                    color: MD3.primary
                }

                Text {
                    text: "Extraction Options"
                    color: MD3.textOnSurface
                    font.pixelSize: MD3.textTitle
                    font.weight: Font.DemiBold
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: MD3.spaceLg

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 6

                    Text {
                        text: "Color Scheme"
                        color: MD3.textOnSurfaceVariant
                        font.pixelSize: MD3.textCaption
                        font.weight: Font.Medium
                    }

                    MD3ComboBox {
                        Layout.fillWidth: true
                        model: wallpaperController.schemeTypes
                        currentIndex: Math.max(0, wallpaperController.schemeTypes.indexOf(wallpaperController.schemeType))
                        onActivated: function(idx) {
                            wallpaperController.setSchemeType(wallpaperController.schemeTypes[idx])
                        }
                    }
                }

                ColumnLayout {
                    Layout.preferredWidth: 210
                    spacing: 6

                    Text {
                        text: "Dominant Color Index (0–4)"
                        color: MD3.textOnSurfaceVariant
                        font.pixelSize: MD3.textCaption
                        font.weight: Font.Medium
                    }

                    MD3SegmentedButton {
                        Layout.fillWidth: true
                        currentValue: String(wallpaperController.sourceColorIndex)
                        options: [
                            { value: "0", label: "0" },
                            { value: "1", label: "1" },
                            { value: "2", label: "2" },
                            { value: "3", label: "3" },
                            { value: "4", label: "4" }
                        ]
                        onSelected: function(val) {
                            wallpaperController.setSourceColorIndex(parseInt(val, 10))
                        }
                    }
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6

                Text {
                    text: "Palette Mode"
                    color: MD3.textOnSurfaceVariant
                    font.pixelSize: MD3.textCaption
                    font.weight: Font.Medium
                }

                MD3SegmentedButton {
                    Layout.fillWidth: true
                    currentValue: wallpaperController.paletteMode
                    options: [
                        { value: "match", label: "Match Theme", icon: "contrast" },
                        { value: "dark", label: "Dark", icon: "moon" },
                        { value: "light", label: "Light", icon: "sun" }
                    ]
                    onSelected: function(val) {
                        wallpaperController.setPaletteMode(val)
                    }
                }
            }
        }

        // Extracted swatches card
        MD3Card {
            Layout.fillWidth: true
            visible: wallpaperController.matugenAvailable
            variant: "low"
            padding: 20
            spacing: MD3.spaceMd

            RowLayout {
                Layout.fillWidth: true
                spacing: 10

                MD3Icon {
                    name: "sparkle"
                    size: 20
                    color: MD3.primary
                }

                Text {
                    text: "Extracted Palette"
                    color: MD3.textOnSurface
                    font.pixelSize: MD3.textTitle
                    font.weight: Font.DemiBold
                    Layout.fillWidth: true
                }

                Text {
                    text: wallpaperController.busy ? "Extracting…" : wallpaperController.statusMessage
                    color: MD3.textOnSurfaceVariant
                    font.pixelSize: MD3.textCaption
                }
            }

            Flow {
                Layout.fillWidth: true
                visible: wallpaperController.swatches.length > 0
                spacing: MD3.spaceSm

                Repeater {
                    model: wallpaperController.swatches

                    SwatchChip {
                        required property var modelData
                        width: 136
                        swatchColor: modelData.hex
                        label: modelData.label
                        sublabel: modelData.hex.toUpperCase()
                        selected: wallpaperController.selectedRole === modelData.role
                        onClicked: wallpaperController.selectSwatch(modelData.role, modelData.hex)
                    }
                }
            }

            Text {
                visible: wallpaperController.swatches.length === 0 && !wallpaperController.busy
                text: "No palette extracted yet. Choose an image above."
                color: MD3.textOnSurfaceVariant
                font.pixelSize: MD3.textBody
            }

            Rectangle {
                visible: wallpaperController.selectedHex.length > 0
                Layout.fillWidth: true
                Layout.preferredHeight: 1
                color: MD3.outlineVariant
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: MD3.spaceMd
                visible: wallpaperController.selectedHex.length > 0

                Rectangle {
                    width: 38
                    height: 38
                    radius: MD3.shapeSm
                    color: wallpaperController.selectedHex
                    border.width: 1
                    border.color: MD3.outlineVariant
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 1

                    Text {
                        text: {
                            const match = wallpaperController.swatches.find(s => s.role === wallpaperController.selectedRole)
                            return match ? match.label : "Selected Color"
                        }
                        color: MD3.textOnSurfaceVariant
                        font.pixelSize: MD3.textCaption
                    }

                    Text {
                        text: wallpaperController.selectedHex.toUpperCase()
                        color: MD3.textOnSurface
                        font.pixelSize: MD3.textBody
                        font.weight: Font.DemiBold
                    }
                }

                MD3Button {
                    text: "Use as App Theme"
                    iconName: "palette"
                    variant: "tonal"
                    enabled: !wallpaperController.busy && wallpaperController.swatches.length > 0
                    onClicked: wallpaperController.applyToAppTheme()
                }

                MD3Button {
                    text: "Apply to Strip"
                    iconName: "sparkle"
                    variant: "filled"
                    enabled: wallpaperController.selectedHex.length > 0
                    onClicked: wallpaperController.applySelectedToStrip()
                }
            }
        }
    }
}
