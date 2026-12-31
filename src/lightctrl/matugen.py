"""Matugen integration for extracting Material Design 3 palettes from images."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import shutil
import subprocess
from typing import Any

from lightctrl.device import hex_to_hsv, normalize_hex
from lightctrl.palettes import extract_dual_mode_palette

SCHEME_TYPES: tuple[str, ...] = (
    "scheme-tonal-spot",
    "scheme-vibrant",
    "scheme-expressive",
    "scheme-fidelity",
    "scheme-content",
    "scheme-fruit-salad",
    "scheme-neutral",
    "scheme-rainbow",
    "scheme-monochrome",
    "scheme-smart",
)

ROLE_LABELS: tuple[tuple[str, str], ...] = (
    ("source_color", "Source"),
    ("primary", "Primary"),
    ("secondary", "Secondary"),
    ("tertiary", "Tertiary"),
    ("primary_container", "Primary Container"),
    ("secondary_container", "Secondary Container"),
    ("tertiary_container", "Tertiary Container"),
    ("primary_fixed", "Primary Fixed"),
    ("tertiary_fixed", "Tertiary Fixed"),
)

INSTALL_METHODS: tuple[dict[str, str], ...] = (
    {
        "label": "Fedora",
        "hint": "Copr · dux-repo",
        "command": "sudo dnf copr enable duxlabs/dux-repo && sudo dnf install matugen",
        "icon": "distro_fedora",
    },
    {
        "label": "Ubuntu",
        "hint": "PPA · dux-repo",
        "command": "sudo add-apt-repository ppa:duxlabs/dux-repo && sudo apt install matugen",
        "icon": "distro_ubuntu",
    },
    {
        "label": "Arch / CachyOS",
        "command": "sudo pacman -S matugen",
        "icon": "distro_arch",
    },
    {
        "label": "Nix",
        "command": "nix profile install nixpkgs#matugen",
        "icon": "distro_nix",
    },
)

INSTALL_INSTRUCTIONS = (
    "Install matugen to extract color palettes from wallpaper images:\n"
    "• Fedora (dux-repo): sudo dnf copr enable duxlabs/dux-repo && sudo dnf install matugen\n"
    "• Ubuntu (dux-repo): sudo add-apt-repository ppa:duxlabs/dux-repo && sudo apt install matugen\n"
    "• Arch / CachyOS: sudo pacman -S matugen\n"
    "• Nix: nix profile install nixpkgs#matugen"
)


class MatugenError(Exception):
    """Base error for matugen operations."""


class MatugenNotInstalledError(MatugenError):
    pass


@dataclass(frozen=True)
class ColorSwatch:
    role: str
    label: str
    hex: str
    hue: int
    saturation: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "role": self.role,
            "label": self.label,
            "hex": self.hex,
            "hue": self.hue,
            "saturation": self.saturation,
        }


@dataclass(frozen=True)
class MatugenPalette:
    image_path: str
    mode: str
    scheme_type: str
    source_color_index: int
    swatches: tuple[ColorSwatch, ...]
    app_theme: dict[str, dict[str, str]] | None = None


def is_matugen_installed() -> bool:
    return shutil.which("matugen") is not None


def get_matugen_version() -> str | None:
    binary = shutil.which("matugen")
    if not binary:
        return None
    try:
        result = subprocess.run(
            [binary, "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    output = (result.stdout or result.stderr).strip()
    return output.splitlines()[0] if output else None


def _resolve_hex(entry: Any, mode: str) -> str | None:
    """Resolve a hex color from matugen 4.x or legacy JSON color entries."""
    if isinstance(entry, str):
        try:
            return normalize_hex(entry)
        except ValueError:
            return None
    if not isinstance(entry, dict):
        return None
    for key in (mode, "default", "dark", "light"):
        candidate = entry.get(key)
        if isinstance(candidate, dict) and isinstance(candidate.get("color"), str):
            try:
                return normalize_hex(candidate["color"])
            except ValueError:
                continue
        if isinstance(candidate, str):
            try:
                return normalize_hex(candidate)
            except ValueError:
                continue
    if isinstance(entry.get("color"), str):
        try:
            return normalize_hex(entry["color"])
        except ValueError:
            return None
    return None


def parse_matugen_json(
    raw_json: str,
    *,
    image_path: str,
    mode: str,
    scheme_type: str,
    source_color_index: int,
) -> MatugenPalette:
    try:
        data = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise MatugenError("Failed to parse matugen JSON output.") from exc

    colors = data.get("colors") if isinstance(data, dict) else None
    if not isinstance(colors, dict):
        raise MatugenError("matugen output did not contain a 'colors' object.")

    swatches: list[ColorSwatch] = []
    seen_roles: set[str] = set()
    for role, label in ROLE_LABELS:
        if role not in colors or role in seen_roles:
            continue
        hex_color = _resolve_hex(colors[role], mode)
        if not hex_color:
            continue
        hue, sat = hex_to_hsv(hex_color)
        swatches.append(ColorSwatch(role=role, label=label, hex=hex_color, hue=hue, saturation=sat))
        seen_roles.add(role)

    if not swatches:
        raise MatugenError("No usable color swatches were returned by matugen.")

    return MatugenPalette(
        image_path=image_path,
        mode=mode,
        scheme_type=scheme_type,
        source_color_index=source_color_index,
        swatches=tuple(swatches),
        app_theme=extract_dual_mode_palette(colors),
    )


def extract_palette_from_hex(
    hex_color: str,
    *,
    scheme_type: str = "scheme-tonal-spot",
    timeout: float = 15.0,
) -> dict[str, dict[str, str]]:
    """Generate a dual-mode MD3 app theme palette from a single hex color (no image file needed)."""
    binary = shutil.which("matugen")
    if not binary:
        raise MatugenNotInstalledError(
            "matugen is not installed or not in PATH."
        )
    normalized = normalize_hex(hex_color)
    resolved_scheme = scheme_type if scheme_type in SCHEME_TYPES else "scheme-tonal-spot"
    cmd = [
        binary,
        "color",
        "hex",
        normalized,
        "--json",
        "hex",
        "--dry-run",
        "-t",
        resolved_scheme,
        "-m",
        "dark",
    ]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise MatugenError("matugen timed out while generating theme colors.") from None
    except OSError as error:
        raise MatugenError(f"Failed to run matugen: {error}") from None

    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip().splitlines()
        message = detail[-1] if detail else f"exit code {result.returncode}"
        raise MatugenError(f"matugen failed: {message}")

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise MatugenError("Failed to parse matugen JSON output.") from exc

    dual = extract_dual_mode_palette(data.get("colors") if isinstance(data, dict) else {})
    if not dual:
        raise MatugenError("matugen did not return a complete Material Design 3 palette.")
    return dual


def extract_palette(
    image_path: str | Path,
    *,
    mode: str = "dark",
    scheme_type: str = "scheme-tonal-spot",
    source_color_index: int = 0,
    timeout: float = 15.0,
) -> MatugenPalette:
    binary = shutil.which("matugen")
    if not binary:
        raise MatugenNotInstalledError(
            "matugen is not installed or not in PATH. Install it to extract colors from wallpapers."
        )

    path = Path(image_path).expanduser()
    if not path.is_file():
        raise MatugenError(f"Image file not found: {path}")

    resolved_mode = mode if mode in ("dark", "light") else "dark"
    resolved_scheme = scheme_type if scheme_type in SCHEME_TYPES else "scheme-tonal-spot"
    resolved_index = max(0, min(4, int(source_color_index)))

    cmd = [
        binary,
        "image",
        str(path),
        "--json",
        "hex",
        "--dry-run",
        "-t",
        resolved_scheme,
        "-m",
        resolved_mode,
        "--source-color-index",
        str(resolved_index),
    ]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise MatugenError("matugen timed out while extracting colors.") from None
    except OSError as error:
        raise MatugenError(f"Failed to run matugen: {error}") from None

    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip().splitlines()
        message = detail[-1] if detail else f"exit code {result.returncode}"
        raise MatugenError(f"matugen failed: {message}")

    return parse_matugen_json(
        result.stdout,
        image_path=str(path),
        mode=resolved_mode,
        scheme_type=resolved_scheme,
        source_color_index=resolved_index,
    )
