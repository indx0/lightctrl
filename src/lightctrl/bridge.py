"""QObject controllers bridging core services and QML pages."""

from __future__ import annotations

from pathlib import Path
import threading
from typing import Any

from PySide6.QtCore import Property, QObject, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QGuiApplication

from lightctrl.config import (
    Config,
    default_config_path,
    effective_credentials,
    is_device_configured,
    save_config,
)
from lightctrl.device import (
    DeviceState,
    TapoError,
    apply_state,
    fetch_state,
    hex_to_hsv,
    hsv_to_hex,
)
from lightctrl.matugen import (
    INSTALL_INSTRUCTIONS,
    INSTALL_METHODS,
    SCHEME_TYPES,
    MatugenError,
    MatugenNotInstalledError,
    MatugenPalette,
    extract_palette,
    extract_palette_from_hex,
    get_matugen_version,
    is_matugen_installed,
)
from lightctrl.theme import ThemeManager
from lightctrl.worker import AsyncWorker

DEFAULT_PRESETS: list[dict[str, str]] = [
    {"name": "Warm White", "hex": "#ffd8a8"},
    {"name": "Soft Coral", "hex": "#ff7f6e"},
    {"name": "Sunset", "hex": "#ff9e44"},
    {"name": "Emerald", "hex": "#34d399"},
    {"name": "Cyan", "hex": "#22d3ee"},
    {"name": "Royal Blue", "hex": "#4f8cff"},
    {"name": "Lavender", "hex": "#b794f4"},
    {"name": "Magenta", "hex": "#f472b6"},
]


class LightController(QObject):
    stateChanged = Signal()
    busyChanged = Signal()
    messageChanged = Signal()
    configuredChanged = Signal()

    # Internal signals to marshal worker results onto the Qt main thread.
    _deviceResult = Signal(object, bool)  # (DeviceState, is_refresh)
    _deviceError = Signal(str)

    def __init__(
        self,
        config: Config,
        worker: AsyncWorker,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._config = config
        self._worker = worker

        self._is_on = False
        self._brightness = 80
        self._hue = 215
        self._saturation = 70
        self._connected = False
        self._busy = False
        self._alias = "Tapo L900"
        self._model = ""
        self._status_message = ""
        self._error_message = ""
        self._apply_generation = 0

        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(120)
        self._debounce.timeout.connect(self._flush_pending_state)

        self._deviceResult.connect(self._on_device_result)
        self._deviceError.connect(self._on_device_error)

    @Property(bool, notify=stateChanged)
    def isOn(self) -> bool:
        return self._is_on

    @Property(int, notify=stateChanged)
    def brightness(self) -> int:
        return self._brightness

    @Property(int, notify=stateChanged)
    def hue(self) -> int:
        return self._hue

    @Property(int, notify=stateChanged)
    def saturation(self) -> int:
        return self._saturation

    @Property(str, notify=stateChanged)
    def hexColor(self) -> str:
        return hsv_to_hex(self._hue, self._saturation, 100)

    @Property(bool, notify=stateChanged)
    def connected(self) -> bool:
        return self._connected

    @Property(str, notify=stateChanged)
    def alias(self) -> str:
        return self._alias

    @Property(str, notify=stateChanged)
    def model(self) -> str:
        return self._model

    @Property(bool, notify=busyChanged)
    def busy(self) -> bool:
        return self._busy

    @Property(str, notify=messageChanged)
    def statusMessage(self) -> str:
        return self._status_message

    @Property(str, notify=messageChanged)
    def errorMessage(self) -> str:
        return self._error_message

    @Property(bool, notify=configuredChanged)
    def configured(self) -> bool:
        return is_device_configured(self._config)

    @Property("QVariantList", constant=True)
    def presets(self) -> list[dict[str, str]]:
        return DEFAULT_PRESETS

    def notify_config_updated(self) -> None:
        self.configuredChanged.emit()

    def _set_busy(self, busy: bool) -> None:
        if self._busy != busy:
            self._busy = busy
            self.busyChanged.emit()

    def _set_messages(self, *, status: str = "", error: str = "") -> None:
        if self._status_message != status or self._error_message != error:
            self._status_message = status
            self._error_message = error
            self.messageChanged.emit()

    def _on_device_result(self, state: object, is_refresh: bool) -> None:
        assert isinstance(state, DeviceState)
        self._is_on = state.is_on
        self._brightness = state.brightness
        self._hue = state.hue
        self._saturation = state.saturation
        self._alias = state.alias
        self._model = state.model
        self._connected = True
        self._set_busy(False)
        status = (
            f"Connected to {state.alias}"
            if is_refresh
            else f"Updated ({'On' if state.is_on else 'Off'}, {state.brightness}%)"
        )
        self._set_messages(status=status, error="")
        self.stateChanged.emit()

    def _on_device_error(self, message: str) -> None:
        self._connected = False
        self._set_busy(False)
        self._set_messages(status="", error=message)
        self.stateChanged.emit()

    @Slot()
    def refresh(self) -> None:
        if not is_device_configured(self._config):
            self._connected = False
            self._set_messages(
                status="",
                error="Configure your Tapo L900 IP and account credentials in Settings.",
            )
            self.stateChanged.emit()
            return
        host = self._config.host
        username, password = effective_credentials(self._config)
        self._set_busy(True)
        self._set_messages(status="Connecting...", error="")

        async def _run() -> DeviceState:
            return await fetch_state(host, username, password)

        future = self._worker.submit(_run())

        def _done(fut: Any) -> None:
            try:
                state = fut.result()
            except TapoError as err:
                self._deviceError.emit(str(err))
            except Exception as err:
                self._deviceError.emit(f"Unexpected error ({type(err).__name__}).")
            else:
                self._deviceResult.emit(state, True)

        future.add_done_callback(_done)

    def _schedule_apply(self) -> None:
        if not is_device_configured(self._config):
            self._set_messages(
                status="",
                error="Configure your Tapo L900 IP and account credentials in Settings.",
            )
            return
        self._debounce.start()

    def _flush_pending_state(self) -> None:
        if not is_device_configured(self._config):
            return
        self._apply_generation += 1
        generation = self._apply_generation
        host = self._config.host
        username, password = effective_credentials(self._config)
        target_on = self._is_on
        target_hue = self._hue
        target_sat = self._saturation
        target_bri = self._brightness

        self._set_busy(True)

        async def _run() -> DeviceState:
            return await apply_state(
                host,
                username,
                password,
                light_on=target_on,
                hue=target_hue,
                saturation=target_sat,
                brightness=target_bri,
            )

        future = self._worker.submit(_run())

        def _done(fut: Any) -> None:
            if generation != self._apply_generation:
                return
            try:
                state = fut.result()
            except TapoError as err:
                self._deviceError.emit(str(err))
            except Exception as err:
                self._deviceError.emit(f"Unexpected error ({type(err).__name__}).")
            else:
                self._deviceResult.emit(state, False)

        future.add_done_callback(_done)

    @Slot(bool)
    def setPower(self, on: bool) -> None:
        target = bool(on)
        if self._is_on == target:
            return
        self._is_on = target
        self.stateChanged.emit()
        self._flush_pending_state()

    @Slot(int)
    def setBrightness(self, value: int) -> None:
        clamped = max(1, min(100, int(value)))
        if self._brightness == clamped:
            return
        self._brightness = clamped
        self.stateChanged.emit()
        self._schedule_apply()

    @Slot(int, int)
    def setColorHsv(self, hue: int, saturation: int) -> None:
        h = int(hue) % 360
        s = max(0, min(100, int(saturation)))
        if self._hue == h and self._saturation == s:
            return
        self._hue = h
        self._saturation = s
        self.stateChanged.emit()
        self._schedule_apply()

    @Slot(str)
    def setColorHex(self, hex_color: str) -> None:
        try:
            h, s = hex_to_hsv(hex_color)
        except ValueError:
            self._set_messages(status="", error=f"Invalid hex color: {hex_color}")
            return
        self._hue = h
        self._saturation = s
        self.stateChanged.emit()
        self._schedule_apply()

    @Slot(str)
    def applyPreset(self, hex_color: str) -> None:
        self.setColorHex(hex_color)

    @Slot(str)
    def applyHexImmediate(self, hex_color: str) -> None:
        try:
            h, s = hex_to_hsv(hex_color)
        except ValueError:
            self._set_messages(status="", error=f"Invalid hex color: {hex_color}")
            return
        self._hue = h
        self._saturation = s
        self.stateChanged.emit()
        self._debounce.stop()
        self._flush_pending_state()

    @Slot(str)
    def copyToClipboard(self, text: str) -> None:
        clipboard = QGuiApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(text)
            self._set_messages(status=f"Copied {text} to clipboard", error="")


class WallpaperController(QObject):
    matugenChanged = Signal()
    imageChanged = Signal()
    optionsChanged = Signal()
    paletteChanged = Signal()
    busyChanged = Signal()
    messageChanged = Signal()

    _extractResult = Signal(object)
    _extractError = Signal(str, bool)  # (message, is_missing)
    _themeResult = Signal(object, str)  # (dual_mode_palette, source_label)
    _themeError = Signal(str)

    def __init__(
        self,
        config: Config,
        theme_manager: ThemeManager,
        light_controller: LightController,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._config = config
        self._theme = theme_manager
        self._light = light_controller

        self._matugen_available = is_matugen_installed()
        self._matugen_version = get_matugen_version() or ""
        self._image_path = config.last_wallpaper
        self._scheme_type = config.matugen_scheme if config.matugen_scheme in SCHEME_TYPES else "scheme-tonal-spot"
        self._source_index = max(0, min(4, config.matugen_source_index))
        self._palette_mode = config.matugen_mode if config.matugen_mode in ("match", "dark", "light") else "match"
        self._swatches: list[dict[str, Any]] = []
        self._app_theme: dict[str, dict[str, str]] | None = None
        self._selected_role = ""
        self._selected_hex = ""
        self._busy = False
        self._error_message = ""
        self._status_message = ""

        self._extractResult.connect(self._on_extract_result)
        self._extractError.connect(self._on_extract_error)
        self._themeResult.connect(self._on_theme_result)
        self._themeError.connect(self._on_theme_error)

    @Property(bool, notify=matugenChanged)
    def matugenAvailable(self) -> bool:
        return self._matugen_available

    @Property(str, notify=matugenChanged)
    def matugenVersion(self) -> str:
        return self._matugen_version

    @Property(str, constant=True)
    def installInstructions(self) -> str:
        return INSTALL_INSTRUCTIONS

    @Property("QVariantList", constant=True)
    def installMethods(self) -> list[dict[str, str]]:
        return [dict(item) for item in INSTALL_METHODS]

    @Property(str, notify=imageChanged)
    def imagePath(self) -> str:
        return self._image_path

    @Property(str, notify=imageChanged)
    def imageUrl(self) -> str:
        if not self._image_path:
            return ""
        return QUrl.fromLocalFile(self._image_path).toString()

    @Property(str, notify=optionsChanged)
    def schemeType(self) -> str:
        return self._scheme_type

    @Property("QStringList", constant=True)
    def schemeTypes(self) -> list[str]:
        return list(SCHEME_TYPES)

    @Property(int, notify=optionsChanged)
    def sourceColorIndex(self) -> int:
        return self._source_index

    @Property(str, notify=optionsChanged)
    def paletteMode(self) -> str:
        return self._palette_mode

    @Property("QVariantList", notify=paletteChanged)
    def swatches(self) -> list[dict[str, Any]]:
        return self._swatches

    @Property(str, notify=paletteChanged)
    def selectedRole(self) -> str:
        return self._selected_role

    @Property(str, notify=paletteChanged)
    def selectedHex(self) -> str:
        return self._selected_hex

    @Property(bool, notify=busyChanged)
    def busy(self) -> bool:
        return self._busy

    @Property(str, notify=messageChanged)
    def errorMessage(self) -> str:
        return self._error_message

    @Property(str, notify=messageChanged)
    def statusMessage(self) -> str:
        return self._status_message

    def _set_busy(self, busy: bool) -> None:
        if self._busy != busy:
            self._busy = busy
            self.busyChanged.emit()

    def _set_messages(self, *, status: str = "", error: str = "") -> None:
        if self._status_message != status or self._error_message != error:
            self._status_message = status
            self._error_message = error
            self.messageChanged.emit()

    def _persist(self) -> None:
        self._config.last_wallpaper = self._image_path
        self._config.matugen_scheme = self._scheme_type
        self._config.matugen_source_index = self._source_index
        self._config.matugen_mode = self._palette_mode  # type: ignore[assignment]
        save_config(self._config)

    @Slot()
    def checkMatugen(self) -> None:
        available = is_matugen_installed()
        version = get_matugen_version() or "" if available else ""
        changed = available != self._matugen_available or version != self._matugen_version
        self._matugen_available = available
        self._matugen_version = version
        if changed:
            self.matugenChanged.emit()
        if available and self._image_path and Path(self._image_path).is_file():
            self.extract()

    @Slot(str)
    def copyToClipboard(self, text: str) -> None:
        clipboard = QGuiApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(text)

    @Slot(str)
    def selectImage(self, url_or_path: str) -> None:
        url = QUrl(url_or_path)
        path = url.toLocalFile() if url.isLocalFile() else url_or_path.strip()
        if not path:
            return
        self._image_path = path
        self._persist()
        self.imageChanged.emit()
        if self._matugen_available:
            self.extract()

    @Slot(str)
    def setSchemeType(self, scheme_type: str) -> None:
        if scheme_type not in SCHEME_TYPES or scheme_type == self._scheme_type:
            return
        self._scheme_type = scheme_type
        self._persist()
        self.optionsChanged.emit()
        if self._matugen_available and self._image_path:
            self.extract()

    @Slot(int)
    def setSourceColorIndex(self, index: int) -> None:
        clamped = max(0, min(4, int(index)))
        if clamped == self._source_index:
            return
        self._source_index = clamped
        self._persist()
        self.optionsChanged.emit()
        if self._matugen_available and self._image_path:
            self.extract()

    @Slot(str)
    def setPaletteMode(self, mode: str) -> None:
        if mode not in ("match", "dark", "light") or mode == self._palette_mode:
            return
        self._palette_mode = mode
        self._persist()
        self.optionsChanged.emit()
        if self._matugen_available and self._image_path:
            self.extract()

    def _resolved_matugen_mode(self) -> str:
        if self._palette_mode in ("dark", "light"):
            return self._palette_mode
        return "dark" if self._theme.isDark else "light"

    def _on_extract_result(self, palette: object) -> None:
        assert isinstance(palette, MatugenPalette)
        self._swatches = [swatch.to_dict() for swatch in palette.swatches]
        self._app_theme = palette.app_theme
        preferred = next((s for s in self._swatches if s["role"] == "primary"), None)
        chosen = preferred or (self._swatches[0] if self._swatches else None)
        self._selected_role = chosen["role"] if chosen else ""
        self._selected_hex = chosen["hex"] if chosen else ""
        self._set_busy(False)
        self._set_messages(status=f"Extracted {len(self._swatches)} colors ({palette.mode}).", error="")
        self.paletteChanged.emit()

    def _on_theme_result(self, palette: object, source_label: str) -> None:
        self._set_busy(False)
        if not isinstance(palette, dict) or not self._theme.apply_custom_palette(palette, source_label):
            self._set_messages(status="", error="Could not apply wallpaper theme palette.")
            return
        self._config.accent_source = "wallpaper"
        self._config.custom_palette = palette
        self._config.custom_palette_source = source_label
        save_config(self._config)
        self._set_messages(status="Applied wallpaper colors to app theme.", error="")

    def _on_theme_error(self, message: str) -> None:
        self._set_busy(False)
        self._set_messages(status="", error=message)

    def _on_extract_error(self, message: str, is_missing: bool) -> None:
        self._set_busy(False)
        if is_missing and self._matugen_available:
            self._matugen_available = False
            self._matugen_version = ""
            self.matugenChanged.emit()
        self._set_messages(status="", error=message)

    @Slot()
    def extract(self) -> None:
        if not self._image_path:
            self._set_messages(status="", error="Choose an image first.")
            return
        if not is_matugen_installed():
            self._on_extract_error(
                "matugen is not installed or not in PATH. Install it to extract colors from wallpapers.",
                True,
            )
            return
        image_path = self._image_path
        mode = self._resolved_matugen_mode()
        scheme = self._scheme_type
        index = self._source_index

        self._set_busy(True)
        self._set_messages(status="Extracting palette with matugen...", error="")

        def _worker() -> None:
            try:
                palette = extract_palette(
                    image_path,
                    mode=mode,
                    scheme_type=scheme,
                    source_color_index=index,
                )
            except MatugenNotInstalledError as err:
                self._extractError.emit(str(err), True)
            except MatugenError as err:
                self._extractError.emit(str(err), False)
            except Exception as err:
                self._extractError.emit(f"Unexpected error ({type(err).__name__}).", False)
            else:
                self._extractResult.emit(palette)

        threading.Thread(target=_worker, name="lightctrl-matugen", daemon=True).start()

    @Slot(str, str)
    def selectSwatch(self, role: str, hex_color: str) -> None:
        if not hex_color or (role == self._selected_role and hex_color == self._selected_hex):
            return
        self._selected_role = role
        self._selected_hex = hex_color
        self.paletteChanged.emit()

    @Slot()
    def applySelectedToStrip(self) -> None:
        if not self._selected_hex:
            self._set_messages(status="", error="Select a color swatch first.")
            return
        self._light.applyHexImmediate(self._selected_hex)
        if self._light.configured:
            self._set_messages(status=f"Sending {self._selected_hex.upper()} to strip...", error="")
        else:
            self._set_messages(
                status="",
                error="Configure your Tapo L900 IP and account credentials in Settings.",
            )

    @Slot()
    def applyToAppTheme(self) -> None:
        if not self._swatches and self._app_theme is None:
            self._set_messages(status="", error="Extract a palette from an image first.")
            return
        # When primary/source_color is selected (or no matugen binary is available for re-deriving),
        # apply the already-extracted dual-mode wallpaper palette directly (never re-reads the image).
        use_direct = self._selected_role in ("", "primary", "source_color") or not is_matugen_installed()
        if use_direct and self._app_theme is not None:
            self._on_theme_result(self._app_theme, self._selected_hex or "wallpaper")
            return
        if not self._selected_hex:
            self._set_messages(status="", error="Select a color swatch first.")
            return
        seed = self._selected_hex
        scheme = self._scheme_type
        fallback = self._app_theme
        self._set_busy(True)
        self._set_messages(status="Generating app theme palette...", error="")

        def _worker() -> None:
            try:
                dual = extract_palette_from_hex(seed, scheme_type=scheme)
            except (MatugenError, ValueError) as err:
                if fallback is not None:
                    self._themeResult.emit(fallback, seed)
                else:
                    self._themeError.emit(str(err))
            else:
                self._themeResult.emit(dual, seed)

        threading.Thread(target=_worker, name="lightctrl-theme", daemon=True).start()


class SettingsController(QObject):
    settingsChanged = Signal()
    testChanged = Signal()

    _testResult = Signal(bool, str)

    def __init__(
        self,
        config: Config,
        theme_manager: ThemeManager,
        light_controller: LightController,
        worker: AsyncWorker,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._config = config
        self._theme = theme_manager
        self._light = light_controller
        self._worker = worker

        self._testing = False
        self._test_ok = False
        self._test_message = ""
        self._config_path = str(default_config_path())

        self._testResult.connect(self._on_test_result)
        self._theme.modeChanged.connect(self.settingsChanged)

    @Property(str, notify=settingsChanged)
    def host(self) -> str:
        return self._config.host

    @Property(str, notify=settingsChanged)
    def username(self) -> str:
        return self._config.username

    @Property(str, notify=settingsChanged)
    def password(self) -> str:
        return self._config.password

    @Property(str, notify=settingsChanged)
    def themeMode(self) -> str:
        return self._theme.mode

    @Property(str, constant=True)
    def configPath(self) -> str:
        return self._config_path

    @Property(bool, notify=testChanged)
    def testing(self) -> bool:
        return self._testing

    @Property(bool, notify=testChanged)
    def testOk(self) -> bool:
        return self._test_ok

    @Property(str, notify=testChanged)
    def testMessage(self) -> str:
        return self._test_message

    def _on_test_result(self, ok: bool, message: str) -> None:
        self._testing = False
        self._test_ok = ok
        self._test_message = message
        self.testChanged.emit()

    @Slot(str)
    def setThemeMode(self, mode: str) -> None:
        self._theme.setMode(mode)
        self._config.theme_mode = self._theme.mode  # type: ignore[assignment]
        save_config(self._config)
        self.settingsChanged.emit()

    @Slot(str)
    def setAccentPreset(self, preset_id: str) -> None:
        self._theme.setPreset(preset_id)
        self._config.accent_source = "preset"
        self._config.accent_preset = self._theme.accentPreset
        save_config(self._config)
        self.settingsChanged.emit()

    @Slot()
    def useWallpaperTheme(self) -> None:
        if not self._theme.hasCustomPalette:
            return
        self._theme.useCustomPalette()
        self._config.accent_source = "wallpaper"
        save_config(self._config)
        self.settingsChanged.emit()

    @Slot(str, str, str)
    def save(self, host: str, username: str, password: str) -> None:
        self._config.host = host.strip()
        self._config.username = username.strip()
        self._config.password = password
        self._config.theme_mode = self._theme.mode  # type: ignore[assignment]
        save_config(self._config)
        self._light.notify_config_updated()
        self.settingsChanged.emit()
        self._test_ok = True
        self._test_message = f"Saved settings to {self._config_path}"
        self.testChanged.emit()

    @Slot()
    def resetTestStatus(self) -> None:
        if self._test_message:
            self._test_message = ""
            self.testChanged.emit()

    @Slot(str, str, str)
    def testConnection(self, host: str, username: str, password: str) -> None:
        temp_host = host.strip()
        temp_user = username.strip()
        temp_pass = password
        if not temp_user or not temp_pass:
            env_user, env_pass = effective_credentials(self._config)
            temp_user = temp_user or env_user
            temp_pass = temp_pass or env_pass

        self._testing = True
        self._test_ok = False
        self._test_message = "Testing connection (read-only)..."
        self.testChanged.emit()

        async def _run() -> DeviceState:
            return await fetch_state(temp_host, temp_user, temp_pass)

        future = self._worker.submit(_run())

        def _done(fut: Any) -> None:
            try:
                state = fut.result()
            except TapoError as err:
                self._testResult.emit(False, str(err))
            except Exception as err:
                self._testResult.emit(False, f"Unexpected error ({type(err).__name__}).")
            else:
                power = "On" if state.is_on else "Off"
                self._testResult.emit(
                    True,
                    f"Connected: {state.alias} ({state.model}) at {state.host} — {power}, {state.brightness}%",
                )

        future.add_done_callback(_done)
