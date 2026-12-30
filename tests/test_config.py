"""Tests for XDG configuration storage."""

from __future__ import annotations

import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch

from lightctrl.config import Config, effective_credentials, is_device_configured, load_config, save_config


class ConfigTests(unittest.TestCase):
    def test_round_trip_and_permissions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cfg" / "config.json"
            cfg = Config(
                host="192.168.1.50",
                username="user@example.com",
                password="secret",
                theme_mode="dark",
                last_wallpaper="/tmp/wall.png",
                matugen_scheme="scheme-vibrant",
                matugen_source_index=2,
                matugen_mode="light",
            )
            save_config(cfg, path)
            self.assertTrue(path.exists())
            dir_mode = stat.S_IMODE(path.parent.stat().st_mode)
            file_mode = stat.S_IMODE(path.stat().st_mode)
            self.assertEqual(dir_mode, 0o700)
            self.assertEqual(file_mode, 0o600)

            loaded = load_config(path)
            self.assertEqual(loaded, cfg)

    def test_invalid_values_are_normalized(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(
                '{"theme_mode": "neon", "matugen_mode": "weird", "matugen_source_index": 99}',
                encoding="utf-8",
            )
            loaded = load_config(path)
            self.assertEqual(loaded.theme_mode, "system")
            self.assertEqual(loaded.matugen_mode, "match")
            self.assertEqual(loaded.matugen_source_index, 4)

    def test_env_overrides(self) -> None:
        cfg = Config(host="192.168.1.10", username="a@b.c", password="old")
        with patch.dict(os.environ, {"KASA_USERNAME": "env@b.c", "KASA_PASSWORD": "new"}, clear=False):
            self.assertEqual(effective_credentials(cfg), ("env@b.c", "new"))
            self.assertTrue(is_device_configured(cfg))

    def test_custom_palette_round_trip_and_fallback(self) -> None:
        from lightctrl.palettes import PRESET_BY_ID

        sage = PRESET_BY_ID["sage"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            cfg = Config(
                accent_source="wallpaper",
                accent_preset="sage",
                custom_palette={"dark": sage.dark, "light": sage.light},
                custom_palette_source="#4a7c59",
            )
            save_config(cfg, path)
            loaded = load_config(path)
            self.assertEqual(loaded.accent_source, "wallpaper")
            self.assertEqual(loaded.accent_preset, "sage")
            self.assertEqual(loaded.custom_palette, {"dark": sage.dark, "light": sage.light})
            self.assertEqual(loaded.custom_palette_source, "#4a7c59")

            # Missing custom_palette must fall back cleanly to preset.
            path.write_text('{"accent_source": "wallpaper", "accent_preset": "unknown"}', encoding="utf-8")
            fallback = load_config(path)
            self.assertEqual(fallback.accent_source, "preset")
            self.assertEqual(fallback.accent_preset, "blue")


if __name__ == "__main__":
    unittest.main()
