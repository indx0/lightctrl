"""XDG-compliant configuration storage for lightctrl."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import tempfile
from typing import Any, Literal

from lightctrl.palettes import DEFAULT_PRESET_ID, PRESET_BY_ID, validate_palette

ThemeMode = Literal["system", "light", "dark"]
MatugenMode = Literal["match", "dark", "light"]
AccentSource = Literal["preset", "wallpaper"]

VALID_THEME_MODES = ("system", "light", "dark")
VALID_MATUGEN_MODES = ("match", "dark", "light")
VALID_ACCENT_SOURCES = ("preset", "wallpaper")


def xdg_dir(env_name: str, fallback: str) -> Path:
    raw = os.environ.get(env_name)
    return Path(raw) if raw else Path.home() / fallback


def default_config_path() -> Path:
    return xdg_dir("XDG_CONFIG_HOME", ".config") / "lightctrl" / "config.json"


@dataclass
class Config:
    host: str = ""
    username: str = ""
    password: str = ""
    theme_mode: ThemeMode = "system"
    last_wallpaper: str = ""
    matugen_scheme: str = "scheme-tonal-spot"
    matugen_source_index: int = 0
    matugen_mode: MatugenMode = "match"
    accent_source: AccentSource = "preset"
    accent_preset: str = DEFAULT_PRESET_ID
    custom_palette: dict[str, dict[str, str]] | None = None
    custom_palette_source: str = ""

    def normalized(self) -> "Config":
        if self.theme_mode not in VALID_THEME_MODES:
            self.theme_mode = "system"
        if self.matugen_mode not in VALID_MATUGEN_MODES:
            self.matugen_mode = "match"
        self.matugen_source_index = max(0, min(4, int(self.matugen_source_index)))
        if self.accent_preset not in PRESET_BY_ID:
            self.accent_preset = DEFAULT_PRESET_ID
        self.custom_palette = validate_palette(self.custom_palette)
        if self.accent_source not in VALID_ACCENT_SOURCES:
            self.accent_source = "preset"
        if self.accent_source == "wallpaper" and self.custom_palette is None:
            self.accent_source = "preset"
        return self


def load_config(path: Path | None = None) -> Config:
    target = path or default_config_path()
    if not target.exists():
        return Config()
    try:
        with target.open(encoding="utf-8") as stream:
            data = json.load(stream)
    except (OSError, json.JSONDecodeError):
        return Config()
    if not isinstance(data, dict):
        return Config()
    known = {field for field in Config.__dataclass_fields__}
    filtered = {k: v for k, v in data.items() if k in known}
    return Config(**filtered).normalized()


def save_config(config: Config, path: Path | None = None) -> Path:
    target = path or default_config_path()
    config.normalized()
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(target.parent, 0o700)
    except OSError:
        pass
    fd, tmp_name = tempfile.mkstemp(dir=target.parent, prefix=".config.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(asdict(config), stream, indent=2)
            stream.write("\n")
        os.replace(tmp_name, target)
    finally:
        Path(tmp_name).unlink(missing_ok=True)
    return target


def effective_credentials(config: Config) -> tuple[str, str]:
    """Return Tapo credentials, allowing KASA_USERNAME/KASA_PASSWORD env overrides."""
    username = os.environ.get("KASA_USERNAME") or config.username
    password = os.environ.get("KASA_PASSWORD") or config.password
    return username.strip(), password


def is_device_configured(config: Config) -> bool:
    username, password = effective_credentials(config)
    return bool(config.host.strip() and username and password)
