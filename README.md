# lightctrl

A desktop-environment-independent **PySide6 + QML** application following **Google's Material Design 3** to control a **TP-Link Tapo L900** RGB light strip over your local network.

## Features

- **Main:** Power switch, live ambient color orb, brightness slider, interactive HSV color wheel, hex color input with clipboard copy, and quick color presets.
- **Wallpaper:** Extract Material Design 3 color palettes from any wallpaper image using [`matugen`](https://github.com/InioX/matugen) (with scheme type, dominant color index `0–4`, and dark/light/match-theme modes). If `matugen` is not installed, the app displays clear installation guidance and a **Check Again** button.
- **Settings:** Tapo L900 IP and account credentials with read-only **Test Connection**, plus **System / Light / Dark** theme switching (follows OS color scheme live via Qt's `styleHints.colorScheme()`).
- **DE-independent UI:** Uses Qt Quick `Basic` style, custom MD3 components, and bundled 24px [Google Material Symbols Rounded](https://github.com/google/material-design-icons) SVG icons (Apache-2.0, no system icon theme or DE style bleed).
- **Safe L900 control:** Sends power, brightness, and HSV color in a single `LightState` request so adjusting color or brightness while the strip is off never flashes it on.

## Prerequisites

- A **TP-Link Tapo L900** light strip on the same local network.
- In the Tapo mobile app, enable **Me → Third-Party Services → Third-Party Compatibility**.
- *(Optional)* [`matugen`](https://github.com/InioX/matugen) `4.x` for wallpaper palette extraction:
  - Fedora (COPR): `sudo dnf copr enable solopasha/hyprland && sudo dnf install matugen`
  - Arch / AUR: `pacman -S matugen`
  - Cargo: `cargo install matugen`
  - Nix: `nix profile install nixpkgs#matugen`

## Running from Source

Requires [`uv`](https://docs.astral.sh/uv/) and Python `>=3.15` (tested on Fedora 45 with `PySide6 6.12.1` and `python-kasa 0.13.0`):

```bash
uv sync
uv run lightctrl
```

## Installing on Fedora 44–45 (RPM)

Fedora 44–45 packages `python3-pyside6`, `python3-uv-build`, `qt6-qtdeclarative`, `qt6-qtsvg`, `python3-aiohttp`, and `python3-cryptography`, while `python-kasa`, `asyncclick`, and `mashumaro` are not in the base repos. The RPM spec ([`packaging/lightctrl.spec`](packaging/lightctrl.spec)) uses all system Qt/PySide6/crypto/aiohttp packages and vendors only those three small pure-Python wheels under `/usr/lib/lightctrl/vendor` so the resulting `.rpm` installs cleanly on stock Fedora 44–45.

Build prerequisites:

```bash
sudo dnf install rpm-build pyproject-rpm-macros python3-devel python3-uv-build \
    python3-pip desktop-file-utils libappstream-glib
```

Build and install the RPM:

```bash
./packaging/build-rpm.sh
sudo dnf install ~/rpmbuild/RPMS/noarch/lightctrl-*.rpm
```

*(Note: `matugen` is listed as a weak `Suggests:` dependency and is optional.)*

## Configuration

Settings are saved outside the repository at:

```text
$XDG_CONFIG_HOME/lightctrl/config.json   (default: ~/.config/lightctrl/config.json)
```

The directory is created with mode `0700` and the file with mode `0600` (atomic writes). The Tapo password is stored in plaintext unless overridden by environment variables:

```bash
export KASA_USERNAME="you@example.com"
export KASA_PASSWORD="your-password"
```

## Running Tests

```bash
uv run python -m unittest discover -s tests -v
```

Validate desktop & AppStream metadata:

```bash
desktop-file-validate packaging/lightctrl.desktop
appstreamcli validate --no-net packaging/lightctrl.metainfo.xml
```

## Troubleshooting

- **`TPAP` / unsupported protocol error:** Enable **Me → Third-Party Services → Third-Party Compatibility** in the Tapo app and retry.
- **Authentication failed:** Verify your Tapo account email/password and confirm Third-Party Compatibility is turned on.
- **Cannot reach device:** Confirm the strip's IPv4 address (consider assigning a static DHCP lease) and check Wi-Fi client isolation / firewall rules.
- **Wallpaper page says `matugen` is missing:** Install `matugen` and make sure it is in your `PATH`, then click **Check Again**.
