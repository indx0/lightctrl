"""Tapo L900 RGB light strip controller using PySide6, QML, and Material Design 3."""

from pathlib import Path
import sys

__version__ = "0.1.0"

# When installed via Fedora RPM (Option A), pure-Python wheels absent from base repos
# (python-kasa, asyncclick, mashumaro) live under /usr/lib/lightctrl/vendor.
_VENDOR_DIR = Path("/usr/lib/lightctrl/vendor")
if _VENDOR_DIR.is_dir():
    _vendor_str = str(_VENDOR_DIR)
    if _vendor_str not in sys.path:
        sys.path.insert(0, _vendor_str)


def main() -> None:
    from lightctrl.app import run

    raise SystemExit(run())


def run() -> int:
    from lightctrl.app import run as _run

    return _run()


__all__ = ["__version__", "main", "run"]
