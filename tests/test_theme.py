"""Tests for DE-independent theme mode resolution."""

from __future__ import annotations

import unittest

from PySide6.QtCore import Qt

from lightctrl.theme import resolve_is_dark


class ThemeTests(unittest.TestCase):
    def test_explicit_modes(self) -> None:
        self.assertTrue(resolve_is_dark("dark", Qt.ColorScheme.Light))
        self.assertFalse(resolve_is_dark("light", Qt.ColorScheme.Dark))

    def test_system_mode(self) -> None:
        self.assertTrue(resolve_is_dark("system", Qt.ColorScheme.Dark))
        self.assertFalse(resolve_is_dark("system", Qt.ColorScheme.Light))


if __name__ == "__main__":
    unittest.main()
