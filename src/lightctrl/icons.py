"""QQuickImageProvider that renders bundled MD3 SVG icons tinted to any color."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PySide6.QtCore import QByteArray, QSize, Qt
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtQuick import QQuickImageProvider
from PySide6.QtSvg import QSvgRenderer


class Md3IconProvider(QQuickImageProvider):
    """Serves tinted, HiDPI-sharp SVG icons via ``image://md3icon/<name>/<rrggbb>``."""

    def __init__(self, icons_dir: Path) -> None:
        super().__init__(QQuickImageProvider.ImageType.Image)
        self._icons_dir = icons_dir
        self._svg_cache: dict[str, str] = {}

    def _load_svg(self, name: str) -> str | None:
        if name in self._svg_cache:
            return self._svg_cache[name]
        safe_name = Path(name).name
        if not safe_name or safe_name != name:
            return None
        path = self._icons_dir / f"{safe_name}.svg"
        if not path.is_file():
            return None
        data = path.read_text(encoding="utf-8")
        self._svg_cache[name] = data
        return data

    def requestImage(self, icon_id: str, size: QSize, requestedSize: QSize) -> QImage:
        # Format: "<name>/<hex_color_without_hash>[/<alpha_0_255>]"
        parts = icon_id.split("?")[0].split("/")
        name = parts[0] if parts else ""
        color_hex = f"#{parts[1]}" if len(parts) > 1 and parts[1] else "#ffffff"
        qcolor = QColor(color_hex)
        if not qcolor.isValid():
            qcolor = QColor("#ffffff")

        svg_template = self._load_svg(name)
        width = requestedSize.width() if requestedSize.width() > 0 else 48
        height = requestedSize.height() if requestedSize.height() > 0 else 48

        img = QImage(QSize(width, height), QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(Qt.GlobalColor.transparent)

        if svg_template is None:
            return img

        # Tint official Google Material Symbols SVGs cleanly to the requested RGB hex color.
        hex_color = qcolor.name(QColor.NameFormat.HexRgb)
        if "#ffffff" in svg_template:
            tinted = svg_template.replace("#ffffff", hex_color)
        elif 'fill="' in svg_template:
            tinted = svg_template.replace('fill="#000000"', f'fill="{hex_color}"')
        else:
            tinted = svg_template.replace("<svg ", f'<svg fill="{hex_color}" ', 1)
        renderer = QSvgRenderer(QByteArray(tinted.encode("utf-8")))
        if not renderer.isValid():
            return img

        painter = QPainter(img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        if qcolor.alphaF() < 1.0:
            painter.setOpacity(qcolor.alphaF())
        renderer.render(painter)
        painter.end()
        return img
