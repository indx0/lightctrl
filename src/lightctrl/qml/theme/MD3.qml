pragma Singleton
import QtQuick

QtObject {
    id: root

    // Driven by the Python ThemeManager context property (light / dark / system + Material You palette).
    readonly property bool isDark: (typeof themeManager !== "undefined" && themeManager) ? themeManager.isDark : true
    readonly property var pal: (typeof themeManager !== "undefined" && themeManager && themeManager.palette) ? themeManager.palette : ({})

    function pick(key, darkFallback, lightFallback) {
        const val = pal[key]
        if (val !== undefined && val !== null && val !== "") return val
        return isDark ? darkFallback : lightFallback
    }

    // Material Design 3 tonal color roles.
    // IMPORTANT: Never name properties "on<Prop>" in QML because they collide
    // with QML's property-change signal-handler lookup and evaluate to invalid QColor (#000000).
    readonly property color primary: pick("primary", "#acc7ff", "#345b9b")
    readonly property color textOnPrimary: pick("textOnPrimary", "#0d2f5f", "#ffffff")
    readonly property color primaryContainer: pick("primaryContainer", "#294677", "#d7e2ff")
    readonly property color textOnPrimaryContainer: pick("textOnPrimaryContainer", "#d7e2ff", "#001a40")

    readonly property color secondary: pick("secondary", "#bec6dc", "#565e71")
    readonly property color textOnSecondary: pick("textOnSecondary", "#283041", "#ffffff")
    readonly property color secondaryContainer: pick("secondaryContainer", "#3f4759", "#dae2f9")
    readonly property color textOnSecondaryContainer: pick("textOnSecondaryContainer", "#dae2f9", "#131c2b")

    readonly property color tertiary: pick("tertiary", "#ddbce0", "#705575")
    readonly property color textOnTertiary: pick("textOnTertiary", "#3f2844", "#ffffff")
    readonly property color tertiaryContainer: pick("tertiaryContainer", "#573e5b", "#fad7fc")
    readonly property color textOnTertiaryContainer: pick("textOnTertiaryContainer", "#fad7fc", "#28132e")

    readonly property color surface: pick("surface", "#111318", "#f9f9ff")
    readonly property color surfaceContainerLowest: pick("surfaceContainerLowest", "#0c0e13", "#ffffff")
    readonly property color surfaceContainerLow: pick("surfaceContainerLow", "#1a1c20", "#f3f3fa")
    readonly property color surfaceContainer: pick("surfaceContainer", "#1e2025", "#ededf4")
    readonly property color surfaceContainerHigh: pick("surfaceContainerHigh", "#282a2f", "#e7e8ee")
    readonly property color surfaceContainerHighest: pick("surfaceContainerHighest", "#33353a", "#e2e2e9")

    readonly property color textOnSurface: pick("textOnSurface", "#e2e2e9", "#1a1c20")
    readonly property color textOnSurfaceVariant: pick("textOnSurfaceVariant", "#c4c6d0", "#44474e")

    readonly property color outline: pick("outline", "#8e9099", "#74777f")
    readonly property color outlineVariant: pick("outlineVariant", "#44474e", "#c4c6d0")
    readonly property color cardBorder: pick("cardBorder", "#353840", "#d4d7e0")

    readonly property color error: pick("error", "#ffb4ab", "#ba1a1a")
    readonly property color textOnError: pick("textOnError", "#690005", "#ffffff")
    readonly property color errorContainer: pick("errorContainer", "#93000a", "#ffdad6")
    readonly property color textOnErrorContainer: pick("textOnErrorContainer", "#ffdad6", "#410002")

    // Semantic status hues kept recognizable across all accent themes.
    readonly property color success: isDark ? "#6ee7a8" : "#13733e"
    readonly property color successContainer: isDark ? "#123826" : "#cef3dc"
    readonly property color textOnSuccessContainer: isDark ? "#c6f6d9" : "#002611"

    readonly property color warning: isDark ? "#f7c96d" : "#805700"
    readonly property color warningContainer: isDark ? "#3b2c0c" : "#ffe6ad"
    readonly property color textOnWarningContainer: isDark ? "#ffe4ab" : "#2d1d00"

    // Shape scale
    readonly property int shapeXs: 4
    readonly property int shapeSm: 8
    readonly property int shapeMd: 12
    readonly property int shapeLg: 16
    readonly property int shapeCard: 20
    readonly property int shapeXl: 24
    readonly property int shapeFull: 9999

    // Spacing scale
    readonly property int spaceXs: 4
    readonly property int spaceSm: 8
    readonly property int spaceMd: 12
    readonly property int spaceLg: 16
    readonly property int spaceXl: 24

    // Typography scale
    readonly property int textDisplay: 28
    readonly property int textHeadline: 24
    readonly property int textTitle: 16
    readonly property int textSubtitle: 14
    readonly property int textBody: 14
    readonly property int textLabel: 13
    readonly property int textCaption: 12
}
