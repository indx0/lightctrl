<div align="center">

<img src="packaging/icons/hicolor/scalable/apps/lightctrl.svg" width="148" alt="lightctrl">

# lightctrl

A Material Design 3 desktop app to control your TP-Link Tapo L900 RGB light strip.

</div>

Control power, brightness, and color straight from your PC — with an interactive color
wheel, quick presets, and one-click color themes extracted from your wallpaper.

## Features

- Power, brightness, and color control with an HSV wheel, hex input, and quick presets
- Color themes extracted from your wallpaper via [matugen](https://github.com/InioX/matugen) (optional)
- System / Light / Dark themes, following your desktop color scheme

## Requirements

- A **TP-Link Tapo L900** on your local network
- **Third-Party Compatibility** enabled in the Tapo app (**Me → Third-Party Services → Third-Party Compatibility**)

## Installation

**Fedora 44–45 (RPM)** — build and install locally:

```bash
sudo dnf install rpm-build pyproject-rpm-macros python3-devel python3-uv-build \
    python3-pip desktop-file-utils appstream
./packaging/build-rpm.sh
sudo dnf install ~/rpmbuild/RPMS/noarch/lightctrl-*.rpm
```

The RPM uses Fedora's own Qt/PySide6 packages and bundles the few small Python libraries
Fedora doesn't ship, so it installs on a stock Fedora system.

**Optional — wallpaper themes:** install [matugen](https://github.com/InioX/matugen):

```bash
sudo dnf copr enable duxlabs/dux-repo
sudo dnf install matugen
```

## Building from source

Requires [uv](https://docs.astral.sh/uv/) and Python 3.15+:

```bash
uv sync
uv run lightctrl
```

Run the tests:

```bash
uv run python -m unittest discover -s tests -v
```

## Notes

- Tapo credentials and settings are stored in `~/.config/lightctrl/config.json` (`0600`);
  you can also provide them via the `KASA_USERNAME` and `KASA_PASSWORD` environment variables.
- Bundled UI icons are from [Google Material Symbols](https://github.com/google/material-design-icons) (Apache-2.0).

## License

[MIT](LICENSE)
