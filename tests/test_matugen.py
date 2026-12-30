"""Tests for matugen detection and palette parsing."""

from __future__ import annotations

import json
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

from lightctrl.matugen import (
    MatugenNotInstalledError,
    extract_palette,
    is_matugen_installed,
    parse_matugen_json,
)

SAMPLE_MATUGEN_4_JSON = json.dumps(
    {
        "colors": {
            "source_color": {"dark": {"color": "#3c78dc"}, "light": {"color": "#3c78dc"}},
            "primary": {"dark": {"color": "#adc6ff"}, "light": {"color": "#445e91"}},
            "secondary": {"dark": {"color": "#bfc6dc"}, "light": {"color": "#575e71"}},
            "tertiary": {"dark": {"color": "#debcdf"}, "light": {"color": "#715573"}},
        }
    }
)


def _write_test_png(path: str, rgb=(60, 120, 220)) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    w, h = 8, 8
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    with open(path, "wb") as stream:
        stream.write(data)


class MatugenTests(unittest.TestCase):
    def test_parse_matugen_4_json_dark_and_light(self) -> None:
        dark = parse_matugen_json(
            SAMPLE_MATUGEN_4_JSON,
            image_path="/tmp/test.png",
            mode="dark",
            scheme_type="scheme-tonal-spot",
            source_color_index=0,
        )
        primary_dark = next(s for s in dark.swatches if s.role == "primary")
        self.assertEqual(primary_dark.hex, "#adc6ff")

        light = parse_matugen_json(
            SAMPLE_MATUGEN_4_JSON,
            image_path="/tmp/test.png",
            mode="light",
            scheme_type="scheme-tonal-spot",
            source_color_index=0,
        )
        primary_light = next(s for s in light.swatches if s.role == "primary")
        self.assertEqual(primary_light.hex, "#445e91")

    def test_missing_binary_raises(self) -> None:
        with patch("lightctrl.matugen.shutil.which", return_value=None):
            self.assertFalse(is_matugen_installed())
            with self.assertRaises(MatugenNotInstalledError):
                extract_palette("/tmp/nonexistent.png")

    def test_real_matugen_if_installed(self) -> None:
        if not is_matugen_installed():
            self.skipTest("matugen not installed")
        with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
            _write_test_png(tmp.name)
            palette = extract_palette(tmp.name, mode="dark", scheme_type="scheme-tonal-spot", source_color_index=0)
            self.assertGreaterEqual(len(palette.swatches), 3)
            roles = {s.role for s in palette.swatches}
            self.assertIn("primary", roles)


if __name__ == "__main__":
    unittest.main()
