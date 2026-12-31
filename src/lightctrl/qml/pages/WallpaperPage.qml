import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs
import QtQuick.Layouts
import QtQuick.Effects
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
        y: MD3.spaceLg
        spacing: MD3.spaceLg

        // Missing matugen hero state
        MD3Card {
            Layout.fillWidth: true
            visible: !wallpaperController.matugenAvailable
            variant: "low"
            padding: 22
            spacing: 10

            Item {
                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: 76
                Layout.preferredHeight: 76

                Rectangle {
                    anchors.fill: parent
                    radius: width / 2
                    color: MD3.primaryContainer
                    opacity: 0.45
                }

                Rectangle {
                    anchors.centerIn: parent
                    width: 58
                    height: 58
                    radius: width / 2
                    color: MD3.primaryContainer
                    border.width: 1
                    border.color: MD3.primary

                    MD3Icon {
                        anchors.centerIn: parent
                        name: "palette"
                        size: 28
                        color: MD3.textOnPrimaryContainer
                    }
                }

                // Small sparkle badge on top-right of icon orb
                Rectangle {
                    width: 24
                    height: 24
                    radius: 12
                    anchors.right: parent.right
                    anchors.top: parent.top
                    color: MD3.secondaryContainer
                    border.width: 2
                    border.color: MD3.surfaceContainerLow

                    MD3Icon {
                        anchors.centerIn: parent
                        name: "sparkle"
                        size: 13
                        color: MD3.textOnSecondaryContainer
                    }
                }
            }

            // Optional status pill
            Rectangle {
                Layout.alignment: Qt.AlignHCenter
                radius: MD3.shapeFull
                implicitHeight: 26
                implicitWidth: missingBadgeRow.implicitWidth + 20
                color: MD3.warningContainer

                RowLayout {
                    id: missingBadgeRow
                    anchors.centerIn: parent
                    spacing: 6

                    MD3Icon {
                        name: "warning"
                        size: 14
                        color: MD3.textOnWarningContainer
                    }

                    Text {
                        text: "matugen not found in PATH"
                        color: MD3.textOnWarningContainer
                        font.pixelSize: MD3.textCaption
                        font.weight: Font.DemiBold
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                text: "Wallpaper themes unavailable"
                color: MD3.textOnSurface
                font.pixelSize: 22
                font.weight: Font.DemiBold
            }

            Text {
                id: missingSubtitle
                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: Math.min(parent.width, 520)
                horizontalAlignment: Text.AlignHCenter
                text: "Install matugen (optional) to extract Material Design 3 color palettes from your wallpaper and apply them to both your light strip and app theme."
                color: MD3.textOnSurfaceVariant
                font.pixelSize: MD3.textBody
                wrapMode: Text.WordWrap
                lineHeight: 1.3
            }

            Item { Layout.preferredHeight: 4 }

            RowLayout {
                Layout.alignment: Qt.AlignHCenter
                spacing: MD3.spaceSm

                MD3Button {
                    text: "Check Again"
                    iconName: "refresh"
                    variant: "filled"
                    onClicked: wallpaperController.checkMatugen()
                }

                MD3Button {
                    text: "View on GitHub"
                    iconName: "open_in_new"
                    variant: "tonal"
                    onClicked: Qt.openUrlExternally("https://github.com/InioX/matugen")
                }
            }
        }

        // Copyable install commands card
        MD3Card {
            Layout.fillWidth: true
            visible: !wallpaperController.matugenAvailable
            variant: "low"
            padding: 18
            spacing: 10

            RowLayout {
                Layout.fillWidth: true
                spacing: 10

                MD3Icon {
                    name: "terminal"
                    size: 20
                    color: MD3.primary
                }

                Text {
                    Layout.fillWidth: true
                    text: "Install matugen"
                    color: MD3.textOnSurface
                    font.pixelSize: MD3.textTitle
                    font.weight: Font.DemiBold
                }

                Text {
                    text: "Click to copy"
                    color: MD3.textOnSurfaceVariant
                    font.pixelSize: MD3.textCaption
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6

                Repeater {
                    model: wallpaperController.installMethods

                    Rectangle {
                        id: cmdRow
                        required property var modelData
                        property bool copied: false

                        Layout.fillWidth: true
                        implicitHeight: Math.max(48, cmdContent.implicitHeight + 14)
                        radius: MD3.shapeMd
                        color: cmdCopyArea.containsMouse ? MD3.surfaceContainerHigh : MD3.surfaceContainer
                        border.width: 1
                        border.color: cmdRow.copied ? MD3.success : MD3.outlineVariant

                        Behavior on color { ColorAnimation { duration: 120 } }
                        Behavior on border.color { ColorAnimation { duration: 140 } }

                        Timer {
                            id: copiedTimer
                            interval: 1500
                            onTriggered: cmdRow.copied = false
                        }

                        RowLayout {
                            id: cmdContent
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 12
                            spacing: 12

                            Rectangle {
                                Layout.preferredWidth: 34
                                Layout.preferredHeight: 34
                                radius: 10
                                color: MD3.secondaryContainer

                                MD3Icon {
                                    anchors.centerIn: parent
                                    name: cmdRow.modelData.icon || "terminal"
                                    size: 18
                                    color: MD3.textOnSecondaryContainer
                                }
                            }

                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 2

                                RowLayout {
                                    Layout.fillWidth: true
                                    spacing: 8

                                    Text {
                                        text: cmdRow.modelData.label
                                        color: MD3.textOnSurface
                                        font.pixelSize: MD3.textLabel
                                        font.weight: Font.DemiBold
                                    }

                                    Text {
                                        visible: (cmdRow.modelData.hint || "").length > 0
                                        text: cmdRow.modelData.hint || ""
                                        color: MD3.textOnSurfaceVariant
                                        font.pixelSize: MD3.textCaption
                                    }
                                }

                                Text {
                                    Layout.fillWidth: true
                                    text: cmdRow.modelData.command
                                    color: MD3.textOnSurfaceVariant
                                    font.family: "monospace"
                                    font.pixelSize: 12
                                    elide: Text.ElideRight
                                }
                            }

                            Rectangle {
                                Layout.preferredWidth: 32
                                Layout.preferredHeight: 32
                                radius: 16
                                color: cmdRow.copied
                                       ? MD3.successContainer
                                       : (cmdCopyArea.containsMouse ? MD3.surfaceContainerHighest : "transparent")

                                Behavior on color { ColorAnimation { duration: 120 } }

                                MD3Icon {
                                    anchors.centerIn: parent
                                    name: cmdRow.copied ? "check" : "copy"
                                    size: 16
                                    color: cmdRow.copied ? MD3.textOnSuccessContainer : MD3.textOnSurfaceVariant
                                }
                            }
                        }

                        MouseArea {
                            id: cmdCopyArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                wallpaperController.copyToClipboard(cmdRow.modelData.command)
                                cmdRow.copied = true
                                copiedTimer.restart()
                            }
                        }

                        ToolTip.visible: cmdCopyArea.containsMouse
                        ToolTip.delay: 400
                        ToolTip.text: cmdRow.copied ? "Copied!" : "Copy command"
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 8

                MD3Icon {
                    name: "info"
                    size: 15
                    color: MD3.textOnSurfaceVariant
                }

                Text {
                    Layout.fillWidth: true
                    text: "After installing, click Check Again above (or restart lightctrl if you updated your PATH)."
                    color: MD3.textOnSurfaceVariant
                    font.pixelSize: MD3.textCaption
                    wrapMode: Text.WordWrap
                }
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
