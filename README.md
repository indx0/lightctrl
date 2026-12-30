<p align="center">
  <img src="https://shieldcn.dev/header/glow.svg?title=lightctrl&subtitle=Desktop+control+for+your+Tapo+L900+RGB+light+strip&mode=dark&size=banner&titleColor=F4F7FF&subtitleColor=B8C2D8&bg=0B1020&glow=7868FF&accent=25D5E8&logo=data%3Aimage%2Fwebp%3Bbase64%2CUklGRh4FAABXRUJQVlA4WAoAAAAQAAAAPwAAPwAAQUxQSCUBAAABgGNbe%2BLmE4zqOV5IaA%2BOe3sRgb3QmpjTMfe2y6Dm12cG%2FW5zTkQwctvGkTRl%2B9neJ2CaJoOYQ%2BO8RQaNd2bWIwwMZW1Oy4CBMx1YoGjsHry3u3Pafj%2FYbQTATsXBb98ym3fbHm4KHmvnpMRK0txKFYU8X4OfMlufjMJsSuRna%2BJwaJIVs1qRzQk3LZa%2BkzCzIt9LYx8ztrgZPc59eFNYM%2FrQBiMVjNwYecaY8JxEA0nPwRjAoU6hisI63PB8P0UdYtofnhocsdKh4hEMDMKH3slHgDEoO0w6JHbKIbWuHt3a%2F08WIDcY%2Fdyim5sOYfRzm35u1M%2Bt6rlZP7dr9ob0vQSr3lsWoDdNHKsKvU2zN95ue7iZeuv6Ts7eqt6bF6i3q%2F83AABWUDgg0gMAAPARAJ0BKkAAQAA%2BYSiQRaQioZULNuRABgS0AGAP48G0Np2EM5txNw56AHSubx%2B4Eg9CxhxI6YmYj5Ffyr%2FC%2BwP%2BsvWA8oBEOxv47azAD207TqOWO7VgpXM4DWrqFxsB94mWr4tJ5T3APt9a648oW0CUpaTGEWMNYQFXBjkWdPRpRhaTp9%2Bp%2B4qEL%2FJzq9lbU2l1x2hZg4oQAP77aa9YpH1sPXjJbvp%2F7TnOmUfaL33YrzaD3dyUzaSwo1F97Y29rr2mOBpojkjH1w7TWE0S8c6SUNCrv3D7Cd2S9H72Qn5eat7j8jFki7IIA6v38OA%2FS2n4hvXoBnmb5wx4libRiIgFgLjeaKz8yZYdBOUAkdCe4GEmk5GuopV%2FbRYR1eZNgOGoOyVq%2BF3D7g%2BSuz%2Ft%2FyBLL%2BSx8I7dhluF5B%2FuqgeoN60GmA1%2F0AcX7VxoOVPZlluC3ePRKrrCwJHOxdX2KPdgbs%2FKpt8k3N7EFkH65un0kzb9mSgAvKzf%2FtJEsuJhr7EachoY6nX41OZIX%2FYwiF7VijfQiM%2FbJrznJ6VzSXzoSSEoxbVqgFyr%2F5D%2FFItd%2Bf%2BR1eF1zcXp%2BGV4cnGI%2B8dShqyIGaE3QY%2F0DO22vJQG9pmYiJwr9%2FMcnvSR4lwAlJGTx6UvjhIjKXB6TsK7KMDXarcy5O63LhKUcxSkEhYsfuVaHMlL6Db%2F0Ljf%2Brfm8HUkDOMQrdXXeHZoWFF3Crl48q8s6Z1j2X%2FI01FGzlIh%2FHUqeSVGHuAXDfyTfIiNbAcTk0Q7WkX%2B3IlplZAh76o1vmFpJd4lW5f%2BG%2BlEk4TfYdUQrCdSXhnm%2FoyLf01n2zDmVNfQ1QtmEuu1d2%2F%2FI%2FEfJfMG2580JfV%2B3%2FP%2F%2BOKJrnA2afXTpvPyX%2Fyn%2FbGe%2FlkiLNSd4f1BR%2FihfPxMxh3porlmKlUpix63G077pQ3HoxYGp%2FyPUr2i%2BfiJZ%2F%2FYZLIfi%2FeyMaW%2FxhZ9N1ExENbUEl4JQAeYbEnSVnCmZOuEEsWRwsqqoavgkRViDbhZ0Mow%2FB38zQXDYoxm04T%2F3V9myKB57e8C7MD3pQWWqqOu3greW3n4eYn1pOQ5xXxqkG5pjiHQsxKIiCR%2BXtFIgh5ixmvn%2FJz7hhf0zDapVsHNNSrXgEKHkGDbsDSKO6u%2BlUrkjMBEz9dD%2Bc9%2FlOFMaOll9o7obcmO6TiRs%2FzaRXpMZAFo%2FzCv2x0Tyrfljht17Adz92mvlW6adPfcXF5rMSWqykJ53I%2BTLAIGdnPrkCNZAYdsJB7u6e9xniTj9PmI5APSXCjVKe%2F%2F8%2B2CuqABJSwAAA%3D%3D" alt="lightctrl" />
</p>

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
