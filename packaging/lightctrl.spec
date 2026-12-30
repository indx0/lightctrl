Name:           lightctrl
Version:        0.1.0
Release:        1%{?dist}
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
* Wed Dec 30 2026 indx0 <l0rmin@yandex.com> - 0.1.0-1
- Initial Fedora 44-45 package with bundled MD3 SVG icons, app icon, and vendored python-kasa wheels
