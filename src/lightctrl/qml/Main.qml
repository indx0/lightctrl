import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import theme
import "components"
import "pages"

ApplicationWindow {
    id: window

    width: 980
    height: 700
    minimumWidth: 740
    minimumHeight: 540
    visible: true
    title: "lightctrl"
    color: MD3.surface

    property int currentPage: 0
    readonly property var pageTitles: ["Main", "Wallpaper", "Settings"]
    readonly property var navItems: [
        { label: "Main", icon: "lightbulb", activeIcon: "lightbulb_filled" },
        { label: "Wallpaper", icon: "palette", activeIcon: "palette_filled" },
        { label: "Settings", icon: "settings", activeIcon: "settings_filled" }
    ]

    Behavior on color { ColorAnimation { duration: 180 } }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        // Material Design 3 Navigation Rail
        Rectangle {
            Layout.fillHeight: true
            Layout.preferredWidth: 88
            color: MD3.surfaceContainerLow

            Behavior on color { ColorAnimation { duration: 160 } }

            ColumnLayout {
                anchors.fill: parent
                anchors.topMargin: 18
                anchors.bottomMargin: 18
                spacing: 10

                // Brand app icon mark
                Image {
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredWidth: 46
                    Layout.preferredHeight: 46
                    source: appIconUrl
                    sourceSize.width: 96
                    sourceSize.height: 96
                    fillMode: Image.PreserveAspectFit
                    smooth: true
                }

                Item { Layout.preferredHeight: 10 }

                Repeater {
                    model: window.navItems

                    Item {
                        required property var modelData
                        required property int index

                        readonly property bool active: window.currentPage === index

                        Layout.fillWidth: true
                        Layout.preferredHeight: 62

                        Column {
                            anchors.centerIn: parent
                            spacing: 5

                            Rectangle {
                                width: 58
                                height: 32
                                radius: 16
                                anchors.horizontalCenter: parent.horizontalCenter
                                color: active ? MD3.secondaryContainer : (navArea.containsMouse ? MD3.surfaceContainerHigh : "transparent")

                                Behavior on color { ColorAnimation { duration: 140 } }

                                MD3Icon {
                                    anchors.centerIn: parent
                                    name: active ? modelData.activeIcon : modelData.icon
                                    size: 21
                                    color: active ? MD3.textOnSecondaryContainer : MD3.textOnSurfaceVariant
                                }
                            }

                            Text {
                                anchors.horizontalCenter: parent.horizontalCenter
                                text: modelData.label
                                font.pixelSize: MD3.textCaption
                                font.weight: active ? Font.DemiBold : Font.Medium
                                color: active ? MD3.textOnSurface : MD3.textOnSurfaceVariant
                            }
                        }

                        MouseArea {
                            id: navArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: window.currentPage = index
                        }
                    }
                }

                Item { Layout.fillHeight: true }

                // Quick theme cycle button at bottom of rail
                Rectangle {
                    Layout.alignment: Qt.AlignHCenter
                    width: 44
                    height: 44
                    radius: 22
                    color: themeBtnArea.containsMouse ? MD3.surfaceContainerHigh : "transparent"
                    border.width: 1
                    border.color: MD3.outlineVariant

                    Behavior on color { ColorAnimation { duration: 120 } }

                    MD3Icon {
                        anchors.centerIn: parent
                        name: {
                            if (settingsController.themeMode === "light") return "sun"
                            if (settingsController.themeMode === "dark") return "moon"
                            return "contrast"
                        }
                        size: 20
                        color: MD3.textOnSurfaceVariant
                    }

                    MouseArea {
                        id: themeBtnArea
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            const order = ["system", "light", "dark"]
                            const next = order[(order.indexOf(settingsController.themeMode) + 1) % order.length]
                            settingsController.setThemeMode(next)
                        }
                    }

                    ToolTip.visible: themeBtnArea.containsMouse
                    ToolTip.delay: 400
                    ToolTip.text: "Theme: " + settingsController.themeMode
                }
            }

            Rectangle {
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.bottom: parent.bottom
                width: 1
                color: MD3.cardBorder
            }
        }

        // Content area
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0

            // Top bar
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 68
                color: MD3.surface

                Behavior on color { ColorAnimation { duration: 160 } }

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: MD3.spaceXl + 4
                    anchors.rightMargin: MD3.spaceXl + 4
                    spacing: MD3.spaceMd

                    Text {
                        text: window.pageTitles[window.currentPage]
                        color: MD3.textOnSurface
                        font.pixelSize: MD3.textHeadline
                        font.weight: Font.DemiBold
                        Layout.fillWidth: true
                    }

                    // Connection status pill
                    Rectangle {
                        radius: MD3.shapeFull
                        Layout.preferredHeight: 36
                        Layout.preferredWidth: statusRow.implicitWidth + 28
                        Layout.alignment: Qt.AlignRight | Qt.AlignVCenter
                        color: lightController.connected
                               ? MD3.successContainer
                               : (lightController.configured ? MD3.surfaceContainerHigh : MD3.warningContainer)
                        border.width: 1
                        border.color: lightController.connected
                                      ? "transparent"
                                      : (lightController.configured ? MD3.outlineVariant : "transparent")

                        RowLayout {
                            id: statusRow
                            anchors.centerIn: parent
                            spacing: 8

                            MD3Icon {
                                name: lightController.connected ? "wifi" : (lightController.configured ? "wifi_off" : "warning")
                                size: 16
                                color: lightController.connected
                                       ? MD3.textOnSuccessContainer
                                       : (lightController.configured ? MD3.textOnSurfaceVariant : MD3.textOnWarningContainer)
                            }

                            Text {
                                text: {
                                    if (lightController.busy) return "Syncing…"
                                    if (lightController.connected) return lightController.alias
                                    if (lightController.configured) return "Offline"
                                    return "Not configured"
                                }
                                color: lightController.connected
                                       ? MD3.textOnSuccessContainer
                                       : (lightController.configured ? MD3.textOnSurfaceVariant : MD3.textOnWarningContainer)
                                font.pixelSize: MD3.textCaption
                                font.weight: Font.DemiBold
                            }
                        }

                        MouseArea {
                            anchors.fill: parent
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                if (!lightController.configured) window.currentPage = 2
                                else lightController.refresh()
                            }
                        }
                    }
                }
            }

            // Pages
            StackLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                currentIndex: window.currentPage

                MainPage {
                    onOpenSettings: window.currentPage = 2
                }

                WallpaperPage {
                    onOpenSettings: window.currentPage = 2
                }

                SettingsPage {}
            }
        }
    }
}
