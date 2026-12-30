"""Material Design 3 dynamic palette mapping and built-in Pixel-style theme presets."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

# Maps matugen JSON color role names to collision-free MD3.qml property names.
# (Never use "on<Prop>" in QML because it collides with property-change handlers.)
MATUGEN_KEY_MAP: dict[str, str] = {
    "primary": "primary",
    "on_primary": "textOnPrimary",
    "primary_container": "primaryContainer",
    "on_primary_container": "textOnPrimaryContainer",
    "secondary": "secondary",
    "on_secondary": "textOnSecondary",
    "secondary_container": "secondaryContainer",
    "on_secondary_container": "textOnSecondaryContainer",
    "tertiary": "tertiary",
    "on_tertiary": "textOnTertiary",
    "tertiary_container": "tertiaryContainer",
    "on_tertiary_container": "textOnTertiaryContainer",
    "surface": "surface",
    "surface_container_lowest": "surfaceContainerLowest",
    "surface_container_low": "surfaceContainerLow",
    "surface_container": "surfaceContainer",
    "surface_container_high": "surfaceContainerHigh",
    "surface_container_highest": "surfaceContainerHighest",
    "on_surface": "textOnSurface",
    "on_surface_variant": "textOnSurfaceVariant",
    "outline": "outline",
    "outline_variant": "outlineVariant",
    "error": "error",
    "on_error": "textOnError",
    "error_container": "errorContainer",
    "on_error_container": "textOnErrorContainer",
}

REQUIRED_TOKEN_KEYS: tuple[str, ...] = tuple(MATUGEN_KEY_MAP.values()) + ("cardBorder",)


@dataclass(frozen=True)
class ThemePreset:
    id: str
    name: str
    seed: str
    dark: dict[str, str]
    light: dict[str, str]

    def preview(self, is_dark: bool) -> dict[str, str]:
        pal = self.dark if is_dark else self.light
        return {
            "id": self.id,
            "name": self.name,
            "primary": pal["primary"],
            "secondaryContainer": pal["secondaryContainer"],
            "tertiaryContainer": pal["tertiaryContainer"],
        }


def _blend_hex(hex_a: str, hex_b: str, ratio: float) -> str:
    ra, ga, ba = int(hex_a[1:3], 16), int(hex_a[3:5], 16), int(hex_a[5:7], 16)
    rb, gb, bb = int(hex_b[1:3], 16), int(hex_b[3:5], 16), int(hex_b[5:7], 16)
    return (
        f"#{round(ra + (rb - ra) * ratio):02x}"
        f"{round(ga + (gb - ga) * ratio):02x}"
        f"{round(ba + (bb - ba) * ratio):02x}"
    )


def _resolve_color(entry: Any, mode: str) -> str | None:
    if isinstance(entry, str) and HEX_RE.match(entry.strip()):
        return entry.strip().lower()
    if not isinstance(entry, dict):
        return None
    for key in (mode, "default", "dark", "light"):
        val = entry.get(key)
        if isinstance(val, dict) and isinstance(val.get("color"), str) and HEX_RE.match(val["color"].strip()):
            return val["color"].strip().lower()
        if isinstance(val, str) and HEX_RE.match(val.strip()):
            return val.strip().lower()
    if isinstance(entry.get("color"), str) and HEX_RE.match(entry["color"].strip()):
        return entry["color"].strip().lower()
    return None


def extract_md3_tokens(matugen_colors: dict[str, Any], mode: str) -> dict[str, str] | None:
    """Extract a complete MD3 token dict for one mode ('dark' or 'light') from matugen JSON."""
    if not isinstance(matugen_colors, dict):
        return None
    out: dict[str, str] = {}
    for src, dst in MATUGEN_KEY_MAP.items():
        color = _resolve_color(matugen_colors.get(src), mode)
        if not color:
            return None
        out[dst] = color
    out["cardBorder"] = _blend_hex(out["surfaceContainerLow"], out["outlineVariant"], 0.65)
    return out


def extract_dual_mode_palette(matugen_colors: dict[str, Any]) -> dict[str, dict[str, str]] | None:
    """Extract both 'dark' and 'light' full MD3 palettes from a single matugen JSON payload."""
    dark = extract_md3_tokens(matugen_colors, "dark")
    light = extract_md3_tokens(matugen_colors, "light")
    if not dark or not light:
        return None
    return {"dark": dark, "light": light}


def validate_palette(data: Any) -> dict[str, dict[str, str]] | None:
    """Validate a persisted dual-mode palette dictionary loaded from config.json."""
    if not isinstance(data, dict):
        return None
    cleaned: dict[str, dict[str, str]] = {}
    for mode in ("dark", "light"):
        section = data.get(mode)
        if not isinstance(section, dict):
            return None
        out: dict[str, str] = {}
        for key in REQUIRED_TOKEN_KEYS:
            val = section.get(key)
            if not isinstance(val, str) or not HEX_RE.match(val.strip()):
                return None
            out[key] = val.strip().lower()
        cleaned[mode] = out
    return cleaned


def preview_from_palette(palette: dict[str, dict[str, str]], is_dark: bool, label: str = "Wallpaper") -> dict[str, str]:
    pal = palette["dark"] if is_dark else palette["light"]
    return {
        "id": "wallpaper",
        "name": label or "Wallpaper",
        "primary": pal["primary"],
        "secondaryContainer": pal["secondaryContainer"],
        "tertiaryContainer": pal["tertiaryContainer"],
    }


THEME_PRESETS: tuple[ThemePreset, ...] = (
    ThemePreset(
        id='blue',
        name='Blue',
        seed='#3b6fc2',
        dark={           'cardBorder': '#35383e',
            'error': '#ffb4ab',
            'errorContainer': '#93000a',
            'outline': '#8e9099',
            'outlineVariant': '#44474e',
            'primary': '#acc7ff',
            'primaryContainer': '#294677',
            'secondary': '#bec6dc',
            'secondaryContainer': '#3f4759',
            'surface': '#111318',
            'surfaceContainer': '#1e2025',
            'surfaceContainerHigh': '#282a2f',
            'surfaceContainerHighest': '#33353a',
            'surfaceContainerLow': '#1a1c20',
            'surfaceContainerLowest': '#0c0e13',
            'tertiary': '#ddbce0',
            'tertiaryContainer': '#573e5b',
            'textOnError': '#690005',
            'textOnErrorContainer': '#ffdad6',
            'textOnPrimary': '#0d2f5f',
            'textOnPrimaryContainer': '#d7e2ff',
            'textOnSecondary': '#283041',
            'textOnSecondaryContainer': '#dae2f9',
            'textOnSurface': '#e2e2e9',
            'textOnSurfaceVariant': '#c4c6d0',
            'textOnTertiary': '#3f2844',
            'textOnTertiaryContainer': '#fad7fc'},
        light={           'cardBorder': '#d4d6df',
            'error': '#ba1a1a',
            'errorContainer': '#ffdad6',
            'outline': '#74777f',
            'outlineVariant': '#c4c6d0',
            'primary': '#425e91',
            'primaryContainer': '#d7e2ff',
            'secondary': '#565e71',
            'secondaryContainer': '#dae2f9',
            'surface': '#f9f9ff',
            'surfaceContainer': '#ededf4',
            'surfaceContainerHigh': '#e8e7ee',
            'surfaceContainerHighest': '#e2e2e9',
            'surfaceContainerLow': '#f3f3fa',
            'surfaceContainerLowest': '#ffffff',
            'tertiary': '#705574',
            'tertiaryContainer': '#fad7fc',
            'textOnError': '#ffffff',
            'textOnErrorContainer': '#410002',
            'textOnPrimary': '#ffffff',
            'textOnPrimaryContainer': '#001b40',
            'textOnSecondary': '#ffffff',
            'textOnSecondaryContainer': '#131c2c',
            'textOnSurface': '#1a1c20',
            'textOnSurfaceVariant': '#44474e',
            'textOnTertiary': '#ffffff',
            'textOnTertiaryContainer': '#29132e'},
    ),
    ThemePreset(
        id='sage',
        name='Sage',
        seed='#4a7c59',
        dark={           'cardBorder': '#333a33',
            'error': '#ffb4ab',
            'errorContainer': '#93000a',
            'outline': '#8b938a',
            'outlineVariant': '#414942',
            'primary': '#96d5a6',
            'primaryContainer': '#12512e',
            'secondary': '#b6ccb8',
            'secondaryContainer': '#384b3c',
            'surface': '#101510',
            'surfaceContainer': '#1c211c',
            'surfaceContainerHigh': '#262b27',
            'surfaceContainerHighest': '#313631',
            'surfaceContainerLow': '#181d18',
            'surfaceContainerLowest': '#0a0f0b',
            'tertiary': '#a2ceda',
            'tertiaryContainer': '#214c57',
            'textOnError': '#690005',
            'textOnErrorContainer': '#ffdad6',
            'textOnPrimary': '#00391c',
            'textOnPrimaryContainer': '#b1f1c1',
            'textOnSecondary': '#223527',
            'textOnSecondaryContainer': '#d2e8d4',
            'textOnSurface': '#dfe4dc',
            'textOnSurfaceVariant': '#c1c9bf',
            'textOnTertiary': '#023640',
            'textOnTertiaryContainer': '#beeaf6'},
        light={           'cardBorder': '#d1d8cf',
            'error': '#ba1a1a',
            'errorContainer': '#ffdad6',
            'outline': '#717971',
            'outlineVariant': '#c1c9bf',
            'primary': '#2e6a44',
            'primaryContainer': '#b1f1c1',
            'secondary': '#4f6353',
            'secondaryContainer': '#d2e8d4',
            'surface': '#f6fbf3',
            'surfaceContainer': '#ebefe8',
            'surfaceContainerHigh': '#e5eae2',
            'surfaceContainerHighest': '#dfe4dc',
            'surfaceContainerLow': '#f0f5ed',
            'surfaceContainerLowest': '#ffffff',
            'tertiary': '#3a646f',
            'tertiaryContainer': '#beeaf6',
            'textOnError': '#ffffff',
            'textOnErrorContainer': '#410002',
            'textOnPrimary': '#ffffff',
            'textOnPrimaryContainer': '#00210e',
            'textOnSecondary': '#ffffff',
            'textOnSecondaryContainer': '#0d1f13',
            'textOnSurface': '#181d18',
            'textOnSurfaceVariant': '#414942',
            'textOnTertiary': '#ffffff',
            'textOnTertiaryContainer': '#001f26'},
    ),
    ThemePreset(
        id='teal',
        name='Teal',
        seed='#1f7a8c',
        dark={           'cardBorder': '#31393b',
            'error': '#ffb4ab',
            'errorContainer': '#93000a',
            'outline': '#899295',
            'outlineVariant': '#3f484b',
            'primary': '#84d2e6',
            'primaryContainer': '#004e5b',
            'secondary': '#b2cbd2',
            'secondaryContainer': '#334a50',
            'surface': '#0f1416',
            'surfaceContainer': '#1b2122',
            'surfaceContainerHigh': '#252b2d',
            'surfaceContainerHighest': '#303637',
            'surfaceContainerLow': '#171c1e',
            'surfaceContainerLowest': '#090f11',
            'tertiary': '#bec5eb',
            'tertiaryContainer': '#3e4565',
            'textOnError': '#690005',
            'textOnErrorContainer': '#ffdad6',
            'textOnPrimary': '#003640',
            'textOnPrimaryContainer': '#a9edff',
            'textOnSecondary': '#1d343a',
            'textOnSecondaryContainer': '#cee7ee',
            'textOnSurface': '#dee3e5',
            'textOnSurfaceVariant': '#bfc8cb',
            'textOnTertiary': '#282f4d',
            'textOnTertiaryContainer': '#dde1ff'},
        light={           'cardBorder': '#d0d7da',
            'error': '#ba1a1a',
            'errorContainer': '#ffdad6',
            'outline': '#6f797b',
            'outlineVariant': '#bfc8cb',
            'primary': '#006879',
            'primaryContainer': '#a9edff',
            'secondary': '#4b6268',
            'secondaryContainer': '#cee7ee',
            'surface': '#f5fafc',
            'surfaceContainer': '#e9eff1',
            'surfaceContainerHigh': '#e4e9eb',
            'surfaceContainerHighest': '#dee3e5',
            'surfaceContainerLow': '#eff4f6',
            'surfaceContainerLowest': '#ffffff',
            'tertiary': '#565d7e',
            'tertiaryContainer': '#dde1ff',
            'textOnError': '#ffffff',
            'textOnErrorContainer': '#410002',
            'textOnPrimary': '#ffffff',
            'textOnPrimaryContainer': '#001f26',
            'textOnSecondary': '#ffffff',
            'textOnSecondaryContainer': '#061f24',
            'textOnSurface': '#171c1e',
            'textOnSurfaceVariant': '#3f484b',
            'textOnTertiary': '#ffffff',
            'textOnTertiaryContainer': '#121a37'},
    ),
    ThemePreset(
        id='lavender',
        name='Lavender',
        seed='#6f5ea8',
        dark={           'cardBorder': '#39363e',
            'error': '#ffb4ab',
            'errorContainer': '#93000a',
            'outline': '#938f99',
            'outlineVariant': '#48454e',
            'primary': '#cdbdff',
            'primaryContainer': '#4b3e76',
            'secondary': '#cbc3dc',
            'secondaryContainer': '#494458',
            'surface': '#141318',
            'surfaceContainer': '#201f24',
            'surfaceContainerHigh': '#2b292f',
            'surfaceContainerHighest': '#36343a',
            'surfaceContainerLow': '#1c1b20',
            'surfaceContainerLowest': '#0f0d13',
            'tertiary': '#eeb8ca',
            'tertiaryContainer': '#633b4a',
            'textOnError': '#690005',
            'textOnErrorContainer': '#ffdad6',
            'textOnPrimary': '#34275e',
            'textOnPrimaryContainer': '#e8deff',
            'textOnSecondary': '#322e41',
            'textOnSecondaryContainer': '#e7def8',
            'textOnSurface': '#e6e1e9',
            'textOnSurfaceVariant': '#cac4cf',
            'textOnTertiary': '#492533',
            'textOnTertiaryContainer': '#ffd9e4'},
        light={           'cardBorder': '#dad4de',
            'error': '#ba1a1a',
            'errorContainer': '#ffdad6',
            'outline': '#79757f',
            'outlineVariant': '#cac4cf',
            'primary': '#63568f',
            'primaryContainer': '#e8deff',
            'secondary': '#615b71',
            'secondaryContainer': '#e7def8',
            'surface': '#fdf7ff',
            'surfaceContainer': '#f2ecf4',
            'surfaceContainerHigh': '#ece6ee',
            'surfaceContainerHighest': '#e6e1e9',
            'surfaceContainerLow': '#f7f2fa',
            'surfaceContainerLowest': '#ffffff',
            'tertiary': '#7d5261',
            'tertiaryContainer': '#ffd9e4',
            'textOnError': '#ffffff',
            'textOnErrorContainer': '#410002',
            'textOnPrimary': '#ffffff',
            'textOnPrimaryContainer': '#1f1048',
            'textOnSecondary': '#ffffff',
            'textOnSecondaryContainer': '#1d192b',
            'textOnSurface': '#1c1b20',
            'textOnSurfaceVariant': '#48454e',
            'textOnTertiary': '#ffffff',
            'textOnTertiaryContainer': '#31111e'},
    ),
    ThemePreset(
        id='terracotta',
        name='Terracotta',
        seed='#b85d3b',
        dark={           'cardBorder': '#423530',
            'error': '#ffb4ab',
            'errorContainer': '#93000a',
            'outline': '#a08d86',
            'outlineVariant': '#53433e',
            'primary': '#ffb59b',
            'primaryContainer': '#72351f',
            'secondary': '#e7bdb0',
            'secondaryContainer': '#5d4036',
            'surface': '#1a110f',
            'surfaceContainer': '#271d1a',
            'surfaceContainerHigh': '#322824',
            'surfaceContainerHighest': '#3d322f',
            'surfaceContainerLow': '#231a16',
            'surfaceContainerLowest': '#140c0a',
            'tertiary': '#d6c68e',
            'tertiaryContainer': '#51461a',
            'textOnError': '#690005',
            'textOnErrorContainer': '#ffdad6',
            'textOnPrimary': '#55200b',
            'textOnPrimaryContainer': '#ffdbcf',
            'textOnSecondary': '#442a21',
            'textOnSecondaryContainer': '#ffdbcf',
            'textOnSurface': '#f1dfd9',
            'textOnSurfaceVariant': '#d8c2bb',
            'textOnTertiary': '#393005',
            'textOnTertiaryContainer': '#f2e2a7'},
        light={           'cardBorder': '#e6d2cc',
            'error': '#ba1a1a',
            'errorContainer': '#ffdad6',
            'outline': '#85736d',
            'outlineVariant': '#d8c2bb',
            'primary': '#8f4c34',
            'primaryContainer': '#ffdbcf',
            'secondary': '#77574c',
            'secondaryContainer': '#ffdbcf',
            'surface': '#fff8f6',
            'surfaceContainer': '#fceae5',
            'surfaceContainerHigh': '#f7e4df',
            'surfaceContainerHighest': '#f1dfd9',
            'surfaceContainerLow': '#fff1ec',
            'surfaceContainerLowest': '#ffffff',
            'tertiary': '#695e2f',
            'tertiaryContainer': '#f2e2a7',
            'textOnError': '#ffffff',
            'textOnErrorContainer': '#410002',
            'textOnPrimary': '#ffffff',
            'textOnPrimaryContainer': '#380d00',
            'textOnSecondary': '#ffffff',
            'textOnSecondaryContainer': '#2c160d',
            'textOnSurface': '#231a16',
            'textOnSurfaceVariant': '#53433e',
            'textOnTertiary': '#ffffff',
            'textOnTertiaryContainer': '#221b00'},
    ),
    ThemePreset(
        id='rose',
        name='Rose',
        seed='#b24c6b',
        dark={           'cardBorder': '#413437',
            'error': '#ffb4ab',
            'errorContainer': '#93000a',
            'outline': '#9e8c8f',
            'outlineVariant': '#514346',
            'primary': '#ffb1c3',
            'primaryContainer': '#713345',
            'secondary': '#e3bdc4',
            'secondaryContainer': '#5b3f46',
            'surface': '#191113',
            'surfaceContainer': '#261d1f',
            'surfaceContainerHigh': '#312829',
            'surfaceContainerHighest': '#3c3234',
            'surfaceContainerLow': '#22191b',
            'surfaceContainerLowest': '#140c0e',
            'tertiary': '#edbd92',
            'tertiaryContainer': '#60401e',
            'textOnError': '#690005',
            'textOnErrorContainer': '#ffdad6',
            'textOnPrimary': '#551d2e',
            'textOnPrimaryContainer': '#ffd9e0',
            'textOnSecondary': '#43292f',
            'textOnSecondaryContainer': '#ffd9e0',
            'textOnSurface': '#efdee1',
            'textOnSurfaceVariant': '#d6c2c5',
            'textOnTertiary': '#472a0a',
            'textOnTertiaryContainer': '#ffdcbe'},
        light={           'cardBorder': '#e4d2d5',
            'error': '#ba1a1a',
            'errorContainer': '#ffdad6',
            'outline': '#847376',
            'outlineVariant': '#d6c2c5',
            'primary': '#8d4a5c',
            'primaryContainer': '#ffd9e0',
            'secondary': '#75565d',
            'secondaryContainer': '#ffd9e0',
            'surface': '#fff8f7',
            'surfaceContainer': '#fbeaec',
            'surfaceContainerHigh': '#f5e4e6',
            'surfaceContainerHighest': '#efdee1',
            'surfaceContainerLow': '#fff0f2',
            'surfaceContainerLowest': '#ffffff',
            'tertiary': '#7b5733',
            'tertiaryContainer': '#ffdcbe',
            'textOnError': '#ffffff',
            'textOnErrorContainer': '#410002',
            'textOnPrimary': '#ffffff',
            'textOnPrimaryContainer': '#3a071a',
            'textOnSecondary': '#ffffff',
            'textOnSecondaryContainer': '#2b151b',
            'textOnSurface': '#22191b',
            'textOnSurfaceVariant': '#514346',
            'textOnTertiary': '#ffffff',
            'textOnTertiaryContainer': '#2d1600'},
    ),
    ThemePreset(
        id='amber',
        name='Amber',
        seed='#a97118',
        dark={           'cardBorder': '#3f362c',
            'error': '#ffb4ab',
            'errorContainer': '#93000a',
            'outline': '#9c8e80',
            'outlineVariant': '#4f4539',
            'primary': '#f6bc70',
            'primaryContainer': '#643f00',
            'secondary': '#dec2a2',
            'secondaryContainer': '#57432b',
            'surface': '#18120b',
            'surfaceContainer': '#251f17',
            'surfaceContainerHigh': '#302921',
            'surfaceContainerHighest': '#3b342b',
            'surfaceContainerLow': '#211b13',
            'surfaceContainerLowest': '#130d07',
            'tertiary': '#b9cda0',
            'tertiaryContainer': '#3b4c29',
            'textOnError': '#690005',
            'textOnErrorContainer': '#ffdad6',
            'textOnPrimary': '#462b00',
            'textOnPrimaryContainer': '#ffddb5',
            'textOnSecondary': '#3e2d16',
            'textOnSecondaryContainer': '#fbdebc',
            'textOnSurface': '#ede0d4',
            'textOnSurfaceVariant': '#d3c4b4',
            'textOnTertiary': '#253514',
            'textOnTertiaryContainer': '#d5eaba'},
        light={           'cardBorder': '#e2d4c5',
            'error': '#ba1a1a',
            'errorContainer': '#ffdad6',
            'outline': '#817568',
            'outlineVariant': '#d3c4b4',
            'primary': '#815511',
            'primaryContainer': '#ffddb5',
            'secondary': '#705b40',
            'secondaryContainer': '#fbdebc',
            'surface': '#fff8f4',
            'surfaceContainer': '#f9ecdf',
            'surfaceContainerHigh': '#f3e6da',
            'surfaceContainerHighest': '#ede0d4',
            'surfaceContainerLow': '#fff1e5',
            'surfaceContainerLowest': '#ffffff',
            'tertiary': '#53643e',
            'tertiaryContainer': '#d5eaba',
            'textOnError': '#ffffff',
            'textOnErrorContainer': '#410002',
            'textOnPrimary': '#ffffff',
            'textOnPrimaryContainer': '#2a1800',
            'textOnSecondary': '#ffffff',
            'textOnSecondaryContainer': '#271905',
            'textOnSurface': '#211b13',
            'textOnSurfaceVariant': '#4f4539',
            'textOnTertiary': '#ffffff',
            'textOnTertiaryContainer': '#111f03'},
    ),
)

PRESET_BY_ID: dict[str, ThemePreset] = {preset.id: preset for preset in THEME_PRESETS}
DEFAULT_PRESET_ID = "blue"
