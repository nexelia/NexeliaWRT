#!/usr/bin/env bash
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-"$repo/installer-out"}
python=${PYTHON:-python3}
mkdir -p "$out"
QT_QPA_PLATFORM=offscreen "$python" "$repo/installer/app.py" --self-test --smoke-ui
"$python" "$repo/installer/test_download.py"
QT_QPA_PLATFORM=offscreen "$python" "$repo/installer/test_app.py"
"$python" "$repo/installer/test_portable.py"
"$python" -m PyInstaller --noconfirm --clean --onefile --windowed \
  --name NexeliaAX50 --icon "$repo/installer/nexelia-wrt.ico" \
  --add-data "$repo/installer/catalog.json:." \
  --add-data "$repo/installer/nexelia-wrt.png:." \
  --distpath "$out/dist" --workpath "$out/work" --specpath "$out" \
  "$repo/installer/app.py"
# Test the packaged executable against already verified local fixtures. Draft
# release URLs are not a build input and must not trigger network downloads.
cache="$out/self-test-cache"
install -d -m700 "$cache/nexelia-ax50/images"
"$python" - "$repo/installer" "$cache/nexelia-ax50/images" <<'PYTEST'
import hashlib,json,shutil,sys
from pathlib import Path
source,dest=map(Path,sys.argv[1:])
for item in json.loads((source/'catalog.json').read_text())['images']:
    image=source/'images'/item['filename']
    assert hashlib.sha256(image.read_bytes()).hexdigest()==item['sha256']
    shutil.copyfile(image,dest/item['filename'])
PYTEST
XDG_CACHE_HOME="$cache" QT_QPA_PLATFORM=offscreen "$out/dist/NexeliaAX50" --self-test --smoke-ui

stage="$out/debroot"
rm -rf "$stage"
install -d "$stage/DEBIAN" "$stage/usr/bin" "$stage/usr/share/applications" \
  "$stage/usr/share/icons/hicolor/256x256/apps" "$stage/usr/share/doc/nexelia-ax50-installer"
install -m 755 "$out/dist/NexeliaAX50" "$stage/usr/bin/nexelia-ax50"
install -m 644 "$repo/installer/nexelia-ax50.desktop" "$stage/usr/share/applications/"
install -m 644 "$repo/installer/nexelia-wrt.png" \
  "$stage/usr/share/icons/hicolor/256x256/apps/nexelia-ax50.png"
install -m 644 "$repo/installer/README.md" "$stage/usr/share/doc/nexelia-ax50-installer/README.md"
cat > "$stage/DEBIAN/control" <<'EOF'
Package: nexelia-ax50-installer
Version: 0.3.1
Section: net
Priority: optional
Architecture: amd64
Maintainer: Nexelia <10757373+nexelia@users.noreply.github.com>
Depends: libc6 (>= 2.36), libx11-6, libxcb1, libxkbcommon0
Description: AX50 v1 EU authenticated SSH firmware installer
 Installs verified NexeliaWRT or OWC images through pre-authorized SSH.
EOF
dpkg-deb --build --root-owner-group "$stage" \
  "$out/nexelia-ax50-installer_0.3.1_amd64.deb"
dpkg-deb --contents "$out/nexelia-ax50-installer_0.3.1_amd64.deb" > "$out/deb-contents.txt"
(cd "$out" && sha256sum nexelia-ax50-installer_0.3.1_amd64.deb > SHA256SUMS)
echo "Built $out/nexelia-ax50-installer_0.3.1_amd64.deb"
