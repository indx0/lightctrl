"""Application bootstrap for lightctrl."""

from __future__ import annotations

import os
from pathlib import Path
import sys

from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from lightctrl import __version__
from lightctrl.bridge import LightController, SettingsController, WallpaperController
from lightctrl.config import load_config
from lightctrl.icons import Md3IconProvider
from lightctrl.theme import ThemeManager
from lightctrl.worker import AsyncWorker


def qml_root() -> Path:
    return Path(__file__).resolve().parent / "qml"


def assets_root() -> Path:
    return Path(__file__).resolve().parent / "assets"


def _enable_xdg_portal_theme() -> None:
    """Use the XDG Desktop Portal platform theme on Linux for native DE file choosers."""
    if not sys.platform.startswith("linux"):
        return
    if "QT_QPA_PLATFORMTHEME" in os.environ:
        return
    if os.environ.get("QT_QPA_PLATFORM") == "offscreen":
        return
    if os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY"):
        os.environ["QT_QPA_PLATFORMTHEME"] = "xdgdesktopportal"


def create_app(argv: list[str] | None = None) -> tuple[QGuiApplication, QQmlApplicationEngine]:
    _enable_xdg_portal_theme()
    # Force Basic style so desktop Qt themes never override our MD3 visuals.
    QQuickStyle.setStyle("Basic")

    app = QGuiApplication.instance()
    if app is None:
        app = QGuiApplication(argv if argv is not None else sys.argv)
    assert isinstance(app, QGuiApplication)
    app.setApplicationName("lightctrl")
    app.setApplicationDisplayName("lightctrl")
    app.setOrganizationName("lightctrl")
    app.setDesktopFileName("lightctrl")

    icon_path = assets_root() / "lightctrl.svg"
    if icon_path.is_file():
        app.setWindowIcon(QIcon(str(icon_path)))

    config = load_config()
    worker = AsyncWorker()
    theme_manager = ThemeManager(
        initial_mode=config.theme_mode,
        accent_source=config.accent_source,
        accent_preset=config.accent_preset,
        custom_palette=config.custom_palette,
        custom_palette_source=config.custom_palette_source,
        parent=app,
    )
    light_controller = LightController(config, worker, parent=app)
    wallpaper_controller = WallpaperController(config, theme_manager, light_controller, parent=app)
    settings_controller = SettingsController(config, theme_manager, light_controller, worker, parent=app)

    engine = QQmlApplicationEngine()

    # Keep strong references on the engine so Python does not GC them while QML is alive.
    engine._lightctrl_refs = (  # type: ignore[attr-defined]
        worker,
        theme_manager,
        light_controller,
        wallpaper_controller,
        settings_controller,
    )

    root_dir = qml_root()
    engine.addImportPath(str(root_dir))
    engine.addImageProvider("md3icon", Md3IconProvider(root_dir / "assets" / "icons"))

    ctx = engine.rootContext()
    ctx.setContextProperty("themeManager", theme_manager)
    ctx.setContextProperty("lightController", light_controller)
    ctx.setContextProperty("wallpaperController", wallpaper_controller)
    ctx.setContextProperty("settingsController", settings_controller)
    ctx.setContextProperty("appVersion", __version__)
    ctx.setContextProperty("appIconUrl", icon_path.as_uri() if icon_path.is_file() else "")

    engine.load(str(root_dir / "Main.qml"))
    app.aboutToQuit.connect(worker.stop)

    if light_controller.configured:
        light_controller.refresh()

    return app, engine


def run() -> int:
    app, engine = create_app(sys.argv)
    if not engine.rootObjects():
        engine._lightctrl_refs[0].stop()  # type: ignore[attr-defined]
        return 1
    try:
        return app.exec()
    finally:
        engine._lightctrl_refs[0].stop()  # type: ignore[attr-defined]
        del engine
