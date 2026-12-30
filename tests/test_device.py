"""Tests for Tapo L900 device control without physical hardware."""

from __future__ import annotations

from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock

from kasa import Module
from kasa.exceptions import AuthenticationError, UnsupportedDeviceError
from kasa.interfaces.light import HSV
from kasa.smart.modules.light import Light

from lightctrl.device import (
    AuthFailedError,
    InvalidModelError,
    UnsupportedProtocolError,
    apply_state,
    fetch_state,
    hex_to_hsv,
    hsv_to_hex,
)


def _make_fake_device(*, initially_on: bool, model: str = "L900-5"):
    color = SimpleNamespace(hsv=HSV(0, 100, 42))
    dimmer = SimpleNamespace(brightness=42)
    device = SimpleNamespace(
        host="192.0.2.1",
        alias="Desk strip",
        model=model,
        is_on=initially_on,
        modules={Module.Color: color, Module.Brightness: dimmer},
        update=AsyncMock(),
        disconnect=AsyncMock(),
        turn_on=AsyncMock(),
        turn_off=AsyncMock(),
    )

    async def query(method, params):
        assert method == "set_device_info"
        device.is_on = params["device_on"]
        dimmer.brightness = params["brightness"]
        color.hsv = HSV(params["hue"], params["saturation"], params["brightness"])
        return {}

    device._query_helper = AsyncMock(side_effect=query)
    light = Light(device, "light")
    light.has_feature = lambda attribute: attribute == "hsv"
    device.modules[Module.Light] = light
    return device


class DeviceTests(unittest.IsolatedAsyncioTestCase):
    async def test_off_strip_stays_off_in_single_request(self) -> None:
        device = _make_fake_device(initially_on=False)
        discover = SimpleNamespace(discover_single=AsyncMock(return_value=device))
        state = await apply_state(
            "192.0.2.1",
            "user@example.com",
            "pw",
            light_on=False,
            hue=28,
            saturation=53,
            brightness=65,
            discover_cls=discover,
            module_cls=Module,
        )
        device._query_helper.assert_awaited_once()
        params = device._query_helper.await_args.args[1]
        self.assertIs(params["device_on"], False)
        self.assertEqual(params["hue"], 28)
        self.assertEqual(params["saturation"], 53)
        self.assertEqual(params["brightness"], 65)
        self.assertEqual(params["color_temp"], 0)
        self.assertFalse(state.is_on)
        device.disconnect.assert_awaited_once()

    async def test_fetch_state_is_read_only(self) -> None:
        device = _make_fake_device(initially_on=True)
        discover = SimpleNamespace(discover_single=AsyncMock(return_value=device))
        state = await fetch_state(
            "192.0.2.1",
            "user@example.com",
            "pw",
            discover_cls=discover,
            module_cls=Module,
        )
        device._query_helper.assert_not_called()
        self.assertTrue(state.is_on)
        self.assertEqual(state.model, "L900-5")
        device.disconnect.assert_awaited_once()

    async def test_tpap_error_mentions_third_party_compatibility(self) -> None:
        err = UnsupportedDeviceError(
            "TPAP unsupported",
            discovery_result={"mgt_encrypt_schm": {"encrypt_type": "TPAP"}},
        )
        discover = SimpleNamespace(discover_single=AsyncMock(side_effect=err))
        with self.assertRaises(UnsupportedProtocolError) as ctx:
            await fetch_state("192.0.2.1", "a@b.c", "pw", discover_cls=discover, module_cls=Module)
        self.assertIn("Third-Party Compatibility", str(ctx.exception))

    async def test_auth_error_maps_cleanly(self) -> None:
        discover = SimpleNamespace(discover_single=AsyncMock(side_effect=AuthenticationError("bad")))
        with self.assertRaises(AuthFailedError):
            await fetch_state("192.0.2.1", "a@b.c", "pw", discover_cls=discover, module_cls=Module)

    async def test_wrong_model_rejected_and_disconnected(self) -> None:
        device = _make_fake_device(initially_on=True, model="L530")
        discover = SimpleNamespace(discover_single=AsyncMock(return_value=device))
        with self.assertRaises(InvalidModelError):
            await fetch_state("192.0.2.1", "a@b.c", "pw", discover_cls=discover, module_cls=Module)
        device.disconnect.assert_awaited_once()

    def test_hex_hsv_conversion(self) -> None:
        self.assertEqual(hex_to_hsv("#ff0000"), (0, 100))
        self.assertEqual(hsv_to_hex(0, 100, 100), "#ff0000")
        self.assertEqual(hex_to_hsv("#ffffff"), (0, 0))


if __name__ == "__main__":
    unittest.main()
