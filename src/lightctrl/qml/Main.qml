import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import QtQuick.Window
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
    flags: Qt.Window
           | Qt.FramelessWindowHint
           | Qt.WindowMinimizeButtonHint
           | Qt.WindowMaximizeButtonHint
           | Qt.WindowSystemMenuHint
    color: "transparent"

    readonly property bool isMaximizedOrFullscreen: window.visibility === Window.Maximized
                                                    || window.visibility === Window.FullScreen
    readonly property int cornerRadius: window.isMaximizedOrFullscreen ? 0 : MD3.shapeSm

    property int currentPage: 0
    readonly property var pageTitles: ["Main", "Wallpaper", "Settings"]
    readonly property var navItems: [
        { label: "Main", icon: "lightbulb", activeIcon: "lightbulb_filled" },
        { label: "Wallpaper", icon: "palette", activeIcon: "palette_filled" },
        { label: "Settings", icon: "settings", activeIcon: "settings_filled" }
    ]

    function toggleMaximize() {
        if (window.visibility === Window.Maximized) window.showNormal()
        else window.showMaximized()
    }

    Rectangle {
        id: windowFrame
        anchors.fill: parent
        radius: window.cornerRadius
        color: MD3.surface

        Behavior on color { ColorAnimation { duration: 180 } }

        RowLayout {
            anchors.fill: parent
            spacing: 0

            // Material Design 3 Navigation Rail
            Rectangle {
                Layout.fillHeight: true
                Layout.preferredWidth: 88
                color: MD3.surfaceContainerLow
                topLeftRadius: window.cornerRadius
                topRightRadius: 0
                bottomLeftRadius: window.cornerRadius
                bottomRightRadius: 0

                Behavior on color { ColorAnimation { duration: 160 } }

                ColumnLayout {
                    anchors.fill: parent
                    anchors.bottomMargin: 18
                    spacing: 10

                    // Top 48px draggable band aligned with the headerbar, holding the app icon.
                    Item {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 48

                        DragHandler {
                            target: null
                            acceptedButtons: Qt.LeftButton
                            onActiveChanged: {
                                if (active) window.startSystemMove()
                            }
                        }

                        TapHandler {
                            acceptedButtons: Qt.LeftButton
                            onDoubleTapped: window.toggleMaximize()
                        }

                        Image {
                            anchors.centerIn: parent
                            width: 28
                            height: 28
                            source: appIconUrl
                            sourceSize.width: 64
                            sourceSize.height: 64
                            fillMode: Image.PreserveAspectFit
                            smooth: true
                            opacity: window.active ? 1.0 : 0.72

                            Behavior on opacity { NumberAnimation { duration: 140 } }
                        }
                    }

                    Item { Layout.preferredHeight: 4 }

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

                // Merged CSD HeaderBar (page title + connection status + window controls)
                WindowTitleBar {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 48
                    targetWindow: window
                    title: window.pageTitles[window.currentPage]
                    topLeftCornerRadius: 0
                    topRightCornerRadius: window.cornerRadius

                    ConnectionStatusPill {
                        connected: lightController.connected
                        configured: lightController.configured
                        busy: lightController.busy
                        alias: lightController.alias
                        onClicked: {
                            if (!lightController.configured) window.currentPage = 2
                            else lightController.refresh()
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

    // Crisp outer hairline border for frameless rounded window contrast on any desktop background.
    Rectangle {
        anchors.fill: parent
        z: 50
        color: "transparent"
        radius: window.cornerRadius
        border.width: window.isMaximizedOrFullscreen ? 0 : 1
        border.color: window.active ? MD3.cardBorder : MD3.outlineVariant
        visible: !window.isMaximizedOrFullscreen

        Behavior on border.color { ColorAnimation { duration: 140 } }
    }

    // Invisible 8-zone resize grips disabled while maximized or fullscreen.
    ResizeEdges {
        anchors.fill: parent
        z: 100
        enabled: !window.isMaximizedOrFullscreen
        visible: !window.isMaximizedOrFullscreen
        targetWindow: window
    }
}
