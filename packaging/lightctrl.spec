Name:           lightctrl
Version:        0.1.0
Release:        2%{?dist}
Summary:        Material Design 3 controller for TP-Link Tapo L900 RGB light strips

License:        MIT
Source0:        %{name}-%{version}.tar.gz
# Pure-Python wheels absent from base Fedora 44-45 repos (python-kasa, asyncclick, mashumaro).
# System packages provide PySide6, Qt6, aiohttp, and cryptography.
Source1:        %{name}-vendor-wheels-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  python3-pip
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3-uv-build
BuildRequires:  desktop-file-utils
BuildRequires:  appstream

Requires:       python3-pyside6 >= 6.8
Requires:       qt6-qtdeclarative
Requires:       qt6-qtsvg
Requires:       python3-aiohttp
Requires:       python3-cryptography
Requires:       python3-typing-extensions
Requires:       hicolor-icon-theme

# Optional: wallpaper palette extraction
Suggests:       matugen

# python-kasa, asyncclick, and mashumaro are not packaged in Fedora and are
# bundled from Source1 under /usr/lib/lightctrl/vendor instead (see prep/install
# sections below). Suppress the auto-generated python3dist() requirements for
# the bundled wheels so dnf never asks Fedora for packages it cannot provide.
# Their dependency tree that the system must provide (aiohttp, cryptography,
# typing-extensions) is covered by the explicit Requires above. Note: keep this
# pattern free of backslash escapes - rpm 6 eats lone backslashes in macro
# bodies and the filter then silently stops matching (rich "(a with b)"
# requirements included).
%global __requires_exclude python-kasa|asyncclick|mashumaro

%description
lightctrl is a desktop-environment-independent PySide6 and QML desktop
application following Google's Material Design 3 guidelines to control a
TP-Link Tapo L900 RGB light strip over the local network via python-kasa.

It supports System, Light, and Dark themes, bundled MD3 vector icons,
safe single-request color/power updates, and optional wallpaper color
extraction powered by matugen.

This package uses Fedora's system PySide6, Qt6, aiohttp, and cryptography
packages and vendors only the pure-Python wheels absent from base Fedora
44-45 repositories (python-kasa, asyncclick, mashumaro) under
%{_prefix}/lib/%{name}/vendor.

%prep
%autosetup
mkdir -p vendor-wheels
tar -xzf %{SOURCE1} -C vendor-wheels

# python-kasa is bundled into /usr/lib/lightctrl/vendor by this spec because Fedora
# does not package it. Remove it from the wheel metadata so the RPM does not carry
# an unresolvable python3dist(python-kasa) requirement and "pip check" stays clean
# on installed systems (the vendored kasa is not visible to pip in site-packages).
sed -i '/python-kasa/d' pyproject.toml

%build
%pyproject_wheel

%install
%pyproject_install

# Install vendored pure-Python wheels (python-kasa, asyncclick, mashumaro)
install -d %{buildroot}%{_prefix}/lib/%{name}/vendor
%{python3} -m pip install --no-deps --no-index --no-compile --target=%{buildroot}%{_prefix}/lib/%{name}/vendor vendor-wheels/*.whl

# Desktop entry & AppStream metadata
install -Dpm 0644 packaging/%{name}.desktop %{buildroot}%{_datadir}/applications/%{name}.desktop
install -Dpm 0644 packaging/%{name}.metainfo.xml %{buildroot}%{_metainfodir}/%{name}.metainfo.xml

# Hicolor icons (scalable SVG + rendered PNGs)
install -Dpm 0644 packaging/icons/hicolor/scalable/apps/%{name}.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
for size in 16 24 32 48 64 128 256 512; do
    install -Dpm 0644 packaging/icons/hicolor/${size}x${size}/apps/%{name}.png \
        %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps/%{name}.png
done

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{name}.desktop
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{name}.metainfo.xml

# Verify the bundled wheels are installed and pip-visible under the vendor dir,
# satisfy the supported python-kasa range, and that the app package (whose
# entry point prepends the vendor dir to sys.path) imports cleanly.
PYTHONPATH="%{buildroot}%{python3_sitelib}:%{buildroot}%{_prefix}/lib/%{name}/vendor" \
%{python3} -c "import importlib.metadata as m; import lightctrl; kasa = m.version('python-kasa'); assert kasa >= '0.10' and not kasa.startswith('1'); m.version('asyncclick'); m.version('mashumaro'); print('vendored wheels OK: python-kasa', kasa)"

%files
%doc README.md
%{_bindir}/%{name}
%{python3_sitelib}/%{name}/
%{python3_sitelib}/%{name}-%{version}.dist-info/
%{_prefix}/lib/%{name}/
%{_datadir}/applications/%{name}.desktop
%{_metainfodir}/%{name}.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
%{_datadir}/icons/hicolor/*/apps/%{name}.png

%changelog
* Wed Dec 30 2026 indx0 <l0rmin@yandex.com> - 0.1.0-2
- Make the RPM installable without python-kasa from Fedora: strip python-kasa
  from the wheel metadata, filter the auto-generated python3dist(python-kasa)
  requirement, and verify the bundled wheels in %check

* Wed Dec 30 2026 indx0 <l0rmin@yandex.com> - 0.1.0-1
- Initial Fedora 44-45 package with bundled MD3 SVG icons, app icon, and vendored python-kasa wheels
