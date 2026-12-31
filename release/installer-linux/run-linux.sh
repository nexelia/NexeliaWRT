#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
set -eu
case "${1:-}" in
  --help|-h)
    printf '%s\n' 'NexeliaAX50 0.2.1 — launcher dla Linux x86_64' \
      './run-linux.sh           uruchom okno instalatora' \
      './run-linux.sh --check   sprawdź środowisko bez połączenia z routerem' \
      'Pierwszy start pobiera biblioteki Pythona do osobnego środowiska użytkownika.'
    exit 0 ;;
esac
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
python=${PYTHON:-python3}
"$python" - <<'PY'
import platform,sys
if sys.version_info < (3,10):raise SystemExit('Wymagany Python 3.10 lub nowszy.')
if platform.system()!='Linux' or platform.machine() not in ('x86_64','amd64'):
    raise SystemExit('Ta paczka jest sprawdzana dla Linux x86_64.')
libc,version=platform.libc_ver()
if libc!='glibc' or tuple(map(int,version.split('.')[:2]))<(2,34):
    raise SystemExit('Biblioteki Qt tej paczki wymagają glibc >= 2.34; musl/Alpine nie są obsługiwane.')
PY
state=${NEXELIA_INSTALLER_STATE:-${XDG_DATA_HOME:-"$HOME/.local/share"}/nexelia-ax50-linux/0.2.1-linux2}
umask 077
mkdir -p "$state"
if [ ! -x "$state/venv/bin/python" ]; then
    "$python" -m venv "$state/venv" || {
        echo 'Doinstaluj obsługę venv i pip dla Pythona z menedżera pakietów dystrybucji.' >&2
        exit 1
    }
fi
requirements=$(sha256sum "$here/requirements-runtime.txt" | cut -d ' ' -f1)
if [ "$(cat "$state/requirements.sha256" 2>/dev/null || true)" != "$requirements" ]; then
    "$state/venv/bin/python" -m pip --disable-pip-version-check install --only-binary=:all: -r "$here/requirements-runtime.txt"
    printf '%s\n' "$requirements" >"$state/requirements.sha256"
fi
if [ "${1:-}" = --check ]; then
    "$state/venv/bin/python" - <<'PY'
from PyQt6.QtCore import QT_VERSION_STR
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
import paramiko,cryptography
print('OK: Qt',QT_VERSION_STR,'Paramiko',paramiko.__version__,'cryptography',cryptography.__version__)
print('Sprawdzono biblioteki. Nie połączono z routerem.')
PY
    exit 0
fi
exec "$state/venv/bin/python" "$here/installer/app.py" "$@"
