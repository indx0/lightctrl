"""Async TP-Link Tapo L900 client built on python-kasa."""

from __future__ import annotations

import colorsys
from dataclasses import dataclass
import ipaddress
import re
from typing import Any

HEX_COLOR_RE = re.compile(r"^#?([0-9a-fA-F]{6})$")


class TapoError(Exception):
    """Base error with a safe, user-facing message."""


class DeviceNotConfiguredError(TapoError):
    pass


class ConnectionFailedError(TapoError):
    pass


class AuthFailedError(TapoError):
    pass


class UnsupportedProtocolError(TapoError):
    pass


class InvalidModelError(TapoError):
    pass


@dataclass(frozen=True)
class DeviceState:
    is_on: bool
    hue: int
    saturation: int
    brightness: int
    model: str
    alias: str
    host: str

    @property
    def hex_color(self) -> str:
        return hsv_to_hex(self.hue, self.saturation, 100)


def normalize_hex(color: str) -> str:
    match = HEX_COLOR_RE.match(color.strip())
    if not match:
        raise ValueError(f"Invalid hex color: {color!r}")
    return "#" + match.group(1).lower()


def hex_to_hsv(color: str) -> tuple[int, int]:
    """Convert #RRGGBB hex string to Tapo (hue 0..359, saturation 0..100)."""
    normalized = normalize_hex(color)
    rgb = tuple(int(normalized[i : i + 2], 16) / 255.0 for i in (1, 3, 5))
    h, s, _ = colorsys.rgb_to_hsv(*rgb)
    return round(h * 360) % 360, round(s * 100)


def hsv_to_hex(hue: int, saturation: int, value: int = 100) -> str:
    """Convert HSV (hue 0..359, sat 0..100, val 0..100) to #rrggbb."""
    h = (hue % 360) / 360.0
    s = max(0, min(100, saturation)) / 100.0
    v = max(0, min(100, value)) / 100.0
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return f"#{round(r * 255):02x}{round(g * 255):02x}{round(b * 255):02x}"


def validate_host(host: str) -> str:
    cleaned = host.strip()
    if not cleaned:
        raise DeviceNotConfiguredError("Device IP address is not configured.")
    try:
        ipaddress.IPv4Address(cleaned)
    except ValueError as exc:
        raise ConnectionFailedError(f"Invalid IPv4 address: {cleaned}") from exc
    return cleaned


def _extract_state(device: Any, light: Any) -> DeviceState:
    hsv = light.hsv
    hue = int(hsv.hue) % 360
    sat = max(0, min(100, int(hsv.saturation)))
    brightness = max(1, min(100, int(light.brightness)))
    return DeviceState(
        is_on=bool(device.is_on),
        hue=hue,
        saturation=sat,
        brightness=brightness,
        model=str(getattr(device, "model", "")),
        alias=str(getattr(device, "alias", "") or getattr(device, "model", "Tapo L900")),
        host=str(getattr(device, "host", "")),
    )


async def _connect(
    host: str,
    username: str,
    password: str,
    *,
    discover_cls: Any = None,
    module_cls: Any = None,
    discovery_timeout: float = 5,
    timeout: float = 10,
) -> tuple[Any, Any]:
    address = validate_host(host)
    if not username or not password:
        raise DeviceNotConfiguredError(
            "Tapo account email and password are required. Configure them in Settings."
        )

    if discover_cls is None or module_cls is None:
        from kasa import Discover, Module

        discover_cls = Discover
        module_cls = Module
    from kasa.exceptions import AuthenticationError, KasaException, UnsupportedDeviceError

    device = None
    try:
        device = await discover_cls.discover_single(
            address,
            username=username,
            password=password,
            discovery_timeout=discovery_timeout,
            timeout=timeout,
        )
        if device is None:
            raise ConnectionFailedError(f"No Tapo device found at {address}.")
        await device.update()
    except UnsupportedDeviceError as error:
        info = getattr(error, "discovery_result", None) or {}
        scheme = info.get("mgt_encrypt_schm") or {}
        encrypt_type = str(scheme.get("encrypt_type", "")).upper()
        if encrypt_type == "TPAP":
            raise UnsupportedProtocolError(
                "This strip uses TPAP encryption, which python-kasa does not support. "
                "In the Tapo app, enable Me -> Third-Party Services -> Third-Party Compatibility, then retry."
            ) from None
        raise UnsupportedProtocolError(
            "Unsupported device protocol. Enable Third-Party Compatibility in the Tapo app and retry."
        ) from None
    except AuthenticationError:
        raise AuthFailedError(
            "Authentication failed. Verify your Tapo email/password and ensure Third-Party Compatibility is enabled."
        ) from None
    except TapoError:
        if device is not None:
            await device.disconnect()
        raise
    except (KasaException, OSError, TimeoutError) as error:
        if device is not None:
            await device.disconnect()
        raise ConnectionFailedError(
            f"Could not reach Tapo strip at {address} ({type(error).__name__})."
        ) from None

    model = str(getattr(device, "model", ""))
    if not model.upper().startswith("L900"):
        await device.disconnect()
        raise InvalidModelError(f"Found device {model or 'unknown'} at {address}, expected a Tapo L900.")

    light = device.modules.get(module_cls.Light)
    if light is None or not light.has_feature("hsv"):
        await device.disconnect()
        raise UnsupportedProtocolError("This device does not expose HSV color control.")

    return device, light


async def fetch_state(
    host: str,
    username: str,
    password: str,
    *,
    discover_cls: Any = None,
    module_cls: Any = None,
) -> DeviceState:
    """Connect, read current strip state without changing it, and disconnect."""
    device = None
    try:
        device, light = await _connect(
            host, username, password, discover_cls=discover_cls, module_cls=module_cls
        )
        return _extract_state(device, light)
    finally:
        if device is not None:
            await device.disconnect()


async def apply_state(
    host: str,
    username: str,
    password: str,
    *,
    light_on: bool,
    hue: int,
    saturation: int,
    brightness: int,
    discover_cls: Any = None,
    module_cls: Any = None,
) -> DeviceState:
    """Send power, brightness, and HSV color in one request (prevents off-strip flash)."""
    from kasa.exceptions import KasaException
    from kasa.interfaces.light import LightState

    target_hue = int(hue) % 360
    target_sat = max(0, min(100, int(saturation)))
    target_bri = max(1, min(100, int(brightness)))
    target_on = bool(light_on)

    device = None
    try:
        device, light = await _connect(
            host, username, password, discover_cls=discover_cls, module_cls=module_cls
        )
        try:
            await light.set_state(
                LightState(
                    light_on=target_on,
                    brightness=target_bri,
                    hue=target_hue,
                    saturation=target_sat,
                    color_temp=0,
                )
            )
            await device.update()
        except (KasaException, OSError, TimeoutError) as error:
            raise ConnectionFailedError(
                f"Failed to update Tapo strip ({type(error).__name__})."
            ) from None
        return _extract_state(device, light)
    finally:
        if device is not None:
            await device.disconnect()
