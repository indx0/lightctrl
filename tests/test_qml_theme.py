"""Verify MD3 QML color tokens never collide with signal handlers and MD3Card measures height."""

from __future__ import annotations

import os
from pathlib import Path
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QUrl
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine, QQmlComponent
from PySide6.QtQuickControls2 import QQuickStyle

from lightctrl.app import qml_root
from lightctrl.theme import ThemeManager

COLOR_PROPS = [
    "primary",
    "textOnPrimary",
    "primaryContainer",
    "textOnPrimaryContainer",
    "secondary",
    "textOnSecondary",
    "secondaryContainer",
    "textOnSecondaryContainer",
    "tertiary",
    "textOnTertiary",
    "tertiaryContainer",
    "textOnTertiaryContainer",
    "surface",
    "surfaceContainerLowest",
    "surfaceContainerLow",
    "surfaceContainer",
    "surfaceContainerHigh",
    "surfaceContainerHighest",
    "textOnSurface",
    "textOnSurfaceVariant",
    "outline",
    "outlineVariant",
    "cardBorder",
    "error",
    "textOnError",
    "errorContainer",
    "textOnErrorContainer",
    "success",
    "successContainer",
    "textOnSuccessContainer",
    "warning",
    "warningContainer",
    "textOnWarningContainer",
]


class QmlThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        QQuickStyle.setStyle("Basic")
        cls.app = QGuiApplication.instance() or QGuiApplication([])

    def _create_engine(self, mode: str) -> tuple[QQmlApplicationEngine, ThemeManager]:
        engine = QQmlApplicationEngine()
        engine.addImportPath(str(qml_root()))
        theme = ThemeManager(initial_mode=mode)
        engine.rootContext().setContextProperty("themeManager", theme)
        return engine, theme

    def test_all_md3_colors_valid_in_dark_and_light(self) -> None:
        for mode, expected_dark in (("dark", True), ("light", False)):
            engine, _theme = self._create_engine(mode)
            props_qml = "\n".join(f"    property color c_{p}: MD3.{p}" for p in COLOR_PROPS)
            comp = QQmlComponent(engine)
            comp.setData(
                f"import QtQuick\nimport theme\nQtObject {{\n    property bool isDark: MD3.isDark\n{props_qml}\n}}\n".encode(),
                QUrl(),
            )
            obj = comp.create()
            self.assertFalse(comp.isError(), f"QML errors in {mode}: {comp.errors()}")
            self.assertIsNotNone(obj)
            self.assertEqual(obj.property("isDark"), expected_dark)
            for p in COLOR_PROPS:
                val = obj.property(f"c_{p}")
                self.assertIsInstance(val, QColor, f"{mode}: MD3.{p} is not a QColor ({val!r})")
                self.assertTrue(val.isValid(), f"{mode}: MD3.{p} evaluated to invalid QColor!")
            # Verify foreground and background contrast clearly in dark/light mode.
            self.assertNotEqual(obj.property("c_textOnSurface"), obj.property("c_surfaceContainerLowest"))
            self.assertNotEqual(obj.property("c_textOnSurface"), QColor("#000000"))
            del obj, comp, engine

    def test_every_preset_updates_md3_primary_color(self) -> None:
        from lightctrl.palettes import THEME_PRESETS

        engine, theme = self._create_engine("dark")
        comp = QQmlComponent(engine)
        comp.setData(b"import QtQuick\nimport theme\nQtObject { property color p: MD3.primary }\n", QUrl())
        obj = comp.create()
        self.assertFalse(comp.isError())
        for mode in ("dark", "light"):
            theme.setMode(mode)
            for preset in THEME_PRESETS:
                theme.setPreset(preset.id)
                expected = QColor((preset.dark if mode == "dark" else preset.light)["primary"])
                self.assertEqual(obj.property("p"), expected, f"{preset.id}/{mode} primary mismatch")
        del obj, comp, engine

    def test_md3_card_expands_to_content_height(self) -> None:
        engine, _theme = self._create_engine("dark")
        comp = QQmlComponent(engine)
        comp.setData(
            b"""
import QtQuick
import QtQuick.Layouts
import "components"
MD3Card {
    width: 400
    Text { text: "Heading"; Layout.fillWidth: true }
    Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 120 }
}
""",
            QUrl.fromLocalFile(str(qml_root() / "Main.qml")),
        )
        obj = comp.create()
        self.assertFalse(comp.isError(), f"MD3Card QML error: {comp.errors()}")
        self.assertIsNotNone(obj)
        height = float(obj.property("implicitHeight"))
        self.assertGreater(height, 160.0, f"MD3Card collapsed to {height}px")
        del obj, comp, engine

    def test_all_bundled_icons_exist(self) -> None:
        icons_dir = qml_root() / "assets" / "icons"
        required = {
            "lightbulb",
            "lightbulb_filled",
            "palette",
            "palette_filled",
            "settings",
            "settings_filled",
            "power",
            "refresh",
            "sun",
            "moon",
            "contrast",
            "sliders",
            "save",
            "check",
            "chevron_down",
            "copy",
            "sparkle",
            "image",
            "visibility",
            "visibility_off",
            "warning",
            "error",
            "info",
            "check_circle",
            "wifi",
            "wifi_off",
            "ip",
            "mail",
            "lock",
            "window_minimize",
            "window_maximize",
            "window_restore",
            "window_close",
            "terminal",
            "open_in_new",
            "distro_fedora",
            "distro_arch",
            "distro_ubuntu",
            "distro_nix",
        }
        present = {p.stem for p in icons_dir.glob("*.svg")}
        missing = required - present
        self.assertFalse(missing, f"Missing bundled MD3 icons: {sorted(missing)}")

    def test_window_controls_instantiate(self) -> None:
        from lightctrl.icons import Md3IconProvider

        for mode in ("dark", "light"):
            engine, _theme = self._create_engine(mode)
            engine.addImageProvider("md3icon", Md3IconProvider(qml_root() / "assets" / "icons"))
            comp = QQmlComponent(engine)
            comp.setData(
                b"""
import QtQuick
import "components"
WindowControls {
    maximized: false
    windowActive: true
}
""",
                QUrl.fromLocalFile(str(qml_root() / "Main.qml")),
            )
            obj = comp.create()
            self.assertFalse(comp.isError(), f"WindowControls QML error ({mode}): {comp.errors()}")
            self.assertIsNotNone(obj)
            obj.setProperty("maximized", True)
            obj.setProperty("windowActive", False)
            self.assertTrue(obj.property("maximized"))
            self.assertFalse(obj.property("windowActive"))
            self.assertGreater(float(obj.property("implicitWidth")), 80.0)
            del obj, comp, engine

    def test_titlebar_and_resize_edges_instantiate(self) -> None:
        from lightctrl.icons import Md3IconProvider

        engine, _theme = self._create_engine("dark")
        engine.addImageProvider("md3icon", Md3IconProvider(qml_root() / "assets" / "icons"))
        comp = QQmlComponent(engine)
        comp.setData(
            b"""
import QtQuick
import QtQuick.Window
import "components"
Window {
    id: win
    width: 800
    height: 600
    visible: false
    flags: Qt.Window | Qt.FramelessWindowHint

    WindowTitleBar {
        id: bar
        width: win.width
        targetWindow: win
        title: "Main"
        topLeftCornerRadius: 0
        topRightCornerRadius: 12

        ConnectionStatusPill {
            connected: true
            configured: true
            busy: false
            alias: "Desk Strip"
        }
    }

    ResizeEdges {
        id: edges
        anchors.fill: parent
        targetWindow: win
    }
}
""",
            QUrl.fromLocalFile(str(qml_root() / "Main.qml")),
        )
        obj = comp.create()
        self.assertFalse(comp.isError(), f"WindowTitleBar/ResizeEdges QML error: {comp.errors()}")
        self.assertIsNotNone(obj)
        del obj, comp, engine

    def test_main_qml_loads_without_errors(self) -> None:
        from PySide6.QtCore import Qt
        from lightctrl.app import create_app

        _app, engine = create_app([])
        roots = engine.rootObjects()
        self.assertEqual(len(roots), 1, "Main.qml failed to produce a root ApplicationWindow")
        win = roots[0]
        flags = win.flags()
        self.assertTrue(bool(flags & Qt.WindowType.FramelessWindowHint), "Expected FramelessWindowHint on Main window")
        self.assertEqual(win.property("color").alpha(), 0, "Expected transparent ApplicationWindow background for rounded CSD corners")
        worker = engine._lightctrl_refs[0]  # type: ignore[attr-defined]
        worker.stop()
        win.close()
        del win, roots, engine


if __name__ == "__main__":
    unittest.main()
