#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NAME="lightctrl"
# Use system Python so an activated uv .venv (without pip) does not break wheel download.
if [[ -x /usr/bin/python3 ]]; then
    SYS_PYTHON="/usr/bin/python3"
else
    SYS_PYTHON="$(command -v python3)"
fi
if ! "${SYS_PYTHON}" -m pip --version >/dev/null 2>&1; then
    echo "Error: ${SYS_PYTHON} has no pip module. Install it with: sudo dnf install python3-pip" >&2
    exit 1
fi
VERSION="$("${SYS_PYTHON}" -c 'import sys, tomllib, pathlib; print(tomllib.loads(pathlib.Path(sys.argv[1]).read_text())["project"]["version"])' "${ROOT_DIR}/pyproject.toml")"

RPMBUILD_DIR="${RPMBUILD_DIR:-${HOME}/rpmbuild}"
mkdir -p "${RPMBUILD_DIR}/"{SOURCES,SPECS,BUILD,RPMS,SRPMS}

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "${WORK_DIR}"' EXIT

echo "==> Packaging ${NAME}-${VERSION}.tar.gz"
STAGE_DIR="${WORK_DIR}/${NAME}-${VERSION}"
mkdir -p "${STAGE_DIR}"
cp -a "${ROOT_DIR}/pyproject.toml" "${ROOT_DIR}/README.md" "${ROOT_DIR}/LICENSE" "${ROOT_DIR}/src" "${ROOT_DIR}/tests" "${ROOT_DIR}/packaging" "${STAGE_DIR}/"
tar -C "${WORK_DIR}" -czf "${RPMBUILD_DIR}/SOURCES/${NAME}-${VERSION}.tar.gz" "${NAME}-${VERSION}"

echo "==> Downloading pure-Python wheels absent from Fedora 44-45 base repos"
WHEEL_DIR="${WORK_DIR}/vendor-wheels"
mkdir -p "${WHEEL_DIR}"
# Download only the wheels missing from Fedora 44-45 base repos, pinned to the
# exact versions locked in uv.lock so the RPM bundles what development tested.
# System packages provide aiohttp, cryptography, typing-extensions, PySide6, and Qt6.
mapfile -t VENDOR_PINS < <("${SYS_PYTHON}" -c '
import sys, tomllib, pathlib
lock = tomllib.loads(pathlib.Path(sys.argv[1]).read_text())
wanted = {"python-kasa", "asyncclick", "mashumaro"}
for entry in lock["package"]:
    if entry["name"] in wanted:
        print(entry["name"] + "==" + entry["version"])
' "${ROOT_DIR}/uv.lock")
if (( ${#VENDOR_PINS[@]} != 3 )); then
    echo "Error: expected python-kasa, asyncclick, and mashumaro in uv.lock" >&2
    exit 1
fi
"${SYS_PYTHON}" -m pip download --no-deps --only-binary=:all: -d "${WHEEL_DIR}" "${VENDOR_PINS[@]}"
tar -C "${WHEEL_DIR}" -czf "${RPMBUILD_DIR}/SOURCES/${NAME}-vendor-wheels-${VERSION}.tar.gz" .

cp -a "${ROOT_DIR}/packaging/${NAME}.spec" "${RPMBUILD_DIR}/SPECS/${NAME}.spec"

echo "==> Building RPMs in ${RPMBUILD_DIR}"
rpmbuild -ba "${RPMBUILD_DIR}/SPECS/${NAME}.spec"

echo "==> Built RPM(s):"
ls -lh "${RPMBUILD_DIR}/RPMS/noarch/${NAME}-${VERSION}"*.rpm
