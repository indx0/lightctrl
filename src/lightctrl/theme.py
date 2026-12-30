"""DE-independent theme manager supporting system/light/dark modes and Material You palettes."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import Property, QObject, Qt, Signal, Slot
from PySide6.QtGui import QGuiApplication

from lightctrl.palettes import (
    DEFAULT_PRESET_ID,
    PRESET_BY_ID,
    THEME_PRESETS,
    preview_from_palette,
    validate_palette,
)


def resolve_is_dark(mode: str, system_scheme: Qt.ColorScheme) -> bool:
    if mode == "dark":
        return True
    if mode == "light":
        return False
    return system_scheme == Qt.ColorScheme.Dark


class ThemeManager(QObject):
    modeChanged = Signal()
    isDarkChanged = Signal()
    paletteChanged = Signal()

    def __init__(
        self,
        initial_mode: str = "system",
        *,
        accent_source: str = "preset",
        accent_preset: str = DEFAULT_PRESET_ID,
        custom_palette: dict[str, dict[str, str]] | None = None,
        custom_palette_source: str = "",
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._mode = initial_mode if initial_mode in ("system", "light", "dark") else "system"
        self._system_scheme = self._read_system_scheme()
        self._is_dark = resolve_is_dark(self._mode, self._system_scheme)

        self._accent_preset = accent_preset if accent_preset in PRESET_BY_ID else DEFAULT_PRESET_ID
        self._custom_palette = validate_palette(custom_palette)
        self._custom_source = custom_palette_source
        if accent_source == "wallpaper" and self._custom_palette is not None:
            self._accent_source = "wallpaper"
        else:
            self._accent_source = "preset"

        app = QGuiApplication.instance()
        if app is not None:
            hints = app.styleHints()
            hints.colorSchemeChanged.connect(self._on_system_scheme_changed)

    def _read_system_scheme(self) -> Qt.ColorScheme:
        app = QGuiApplication.instance()
        if app is None:
            return Qt.ColorScheme.Dark
        return app.styleHints().colorScheme()

    def _on_system_scheme_changed(self, scheme: Qt.ColorScheme) -> None:
        self._system_scheme = scheme
        self._update_is_dark()

    def _update_is_dark(self) -> None:
        new_value = resolve_is_dark(self._mode, self._system_scheme)
        if new_value != self._is_dark:
            self._is_dark = new_value
            self.isDarkChanged.emit()
            self.paletteChanged.emit()

    @Property(str, notify=modeChanged)
    def mode(self) -> str:
        return self._mode

    @Slot(str)
    def setMode(self, mode: str) -> None:
        cleaned = mode.strip().lower()
        if cleaned not in ("system", "light", "dark") or cleaned == self._mode:
            return
        self._mode = cleaned
        self.modeChanged.emit()
        self._update_is_dark()

    @Property(bool, notify=isDarkChanged)
    def isDark(self) -> bool:
        return self._is_dark

    @Property(str, notify=paletteChanged)
    def accentSource(self) -> str:
        return self._accent_source

    @Property(str, notify=paletteChanged)
    def accentPreset(self) -> str:
        return self._accent_preset

    @Property(bool, notify=paletteChanged)
    def hasCustomPalette(self) -> bool:
        return self._custom_palette is not None

    @Property("QVariantMap", notify=paletteChanged)
    def customPalette(self) -> dict[str, Any]:
        return dict(self._custom_palette) if self._custom_palette is not None else {}

    @Property(str, notify=paletteChanged)
    def customPaletteSource(self) -> str:
        return self._custom_source

    @Property("QVariantMap", notify=paletteChanged)
    def customPalettePreview(self) -> dict[str, str]:
        if self._custom_palette is None:
            return {}
        return preview_from_palette(self._custom_palette, self._is_dark, "Wallpaper")

    @Property("QVariantList", notify=isDarkChanged)
    def presets(self) -> list[dict[str, str]]:
        return [preset.preview(self._is_dark) for preset in THEME_PRESETS]

    @Property("QVariantMap", notify=paletteChanged)
    def palette(self) -> dict[str, str]:
        mode_key = "dark" if self._is_dark else "light"
        if self._accent_source == "wallpaper" and self._custom_palette is not None:
            return dict(self._custom_palette[mode_key])
        preset = PRESET_BY_ID.get(self._accent_preset) or PRESET_BY_ID[DEFAULT_PRESET_ID]
        return dict(preset.dark if self._is_dark else preset.light)

    @Slot(str)
    def setPreset(self, preset_id: str) -> None:
        if preset_id not in PRESET_BY_ID:
            return
        if self._accent_source == "preset" and self._accent_preset == preset_id:
            return
        self._accent_source = "preset"
        self._accent_preset = preset_id
        self.paletteChanged.emit()

    @Slot()
    def useCustomPalette(self) -> None:
        if self._custom_palette is None or self._accent_source == "wallpaper":
            return
        self._accent_source = "wallpaper"
        self.paletteChanged.emit()

    def apply_custom_palette(self, palette: dict[str, dict[str, str]], source_label: str = "") -> bool:
        validated = validate_palette(palette)
        if validated is None:
            return False
        self._custom_palette = validated
        self._custom_source = source_label
        self._accent_source = "wallpaper"
        self.paletteChanged.emit()
        return True
