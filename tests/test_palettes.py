"""Tests for Material You dynamic palettes and built-in Pixel theme presets."""

from __future__ import annotations

import json
import unittest

from lightctrl.matugen import extract_palette_from_hex, is_matugen_installed
from lightctrl.palettes import (
    HEX_RE,
    PRESET_BY_ID,
    REQUIRED_TOKEN_KEYS,
    THEME_PRESETS,
    extract_dual_mode_palette,
    validate_palette,
)


class PaletteTests(unittest.TestCase):
    def test_builtin_presets_complete_and_valid(self) -> None:
        self.assertGreaterEqual(len(THEME_PRESETS), 7)
        for preset in THEME_PRESETS:
            for mode in ("dark", "light"):
                pal = getattr(preset, mode)
                for key in REQUIRED_TOKEN_KEYS:
                    self.assertIn(key, pal, f"{preset.id}.{mode} missing {key}")
                    self.assertRegex(pal[key], HEX_RE, f"{preset.id}.{mode}.{key} invalid hex: {pal[key]!r}")
            preview = preset.preview(True)
            self.assertEqual(preview["id"], preset.id)
            self.assertRegex(preview["primary"], HEX_RE)

    def test_validate_palette_accepts_valid_and_rejects_bad(self) -> None:
        blue = PRESET_BY_ID["blue"]
        valid = {"dark": blue.dark, "light": blue.light}
        self.assertIsNotNone(validate_palette(valid))
        self.assertIsNone(validate_palette({"dark": blue.dark}))
        bad = {"dark": {**blue.dark, "primary": "not-a-color"}, "light": blue.light}
        self.assertIsNone(validate_palette(bad))
        self.assertIsNone(validate_palette("oops"))

    def test_extract_dual_mode_from_matugen_hex(self) -> None:
        if not is_matugen_installed():
            self.skipTest("matugen not installed")
        dual = extract_palette_from_hex("#4a7c59", scheme_type="scheme-tonal-spot")
        self.assertIsNotNone(validate_palette(dual))
        self.assertNotEqual(dual["dark"]["surface"], dual["light"]["surface"])


if __name__ == "__main__":
    unittest.main()
