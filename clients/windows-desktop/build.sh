#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
umask 077
if [ -f ../.local/toolchain/env ]; then . ../.local/toolchain/env; fi
out=$(realpath -m "${1:-../.local/windows-build}")
mkdir -p "$out"
python3 -B assets.py
python3 ../mobile/build_station.py
cp ../mobile/.local/SciTaste-Station.pyz ResearchDesk.cmd "$out/"
node --check ui/app.js
go test -tags fixture ./...
go build -tags fixture -o "$out/fixture" .
python3 - "$out/icon.png" <<'PY'
import gi,sys
gi.require_version("GdkPixbuf","2.0")
from gi.repository import GdkPixbuf
GdkPixbuf.Pixbuf.new_from_file_at_scale('ui/brand.png',256,256,True).savev(sys.argv[1],'png',[],[])
# NSIS needs a classic icon frame alongside the full-size PNG.
GdkPixbuf.Pixbuf.new_from_file_at_scale('ui/brand.png',48,48,True).savev(sys.argv[1]+'.ico','ico',[],[])
PY
export PATH="$(go env GOPATH)/bin:$PATH"
go-winres simply --arch amd64 --manifest gui --icon "$out/icon.png" --product-version 0.5.1 --file-version 0.5.1 --file-description 'SciTaste 工作台' --product-name SciTaste --original-filename SciTaste.exe
export GOOS=windows GOARCH=amd64 CGO_ENABLED=0
go build -trimpath -buildvcs=false -tags "desktop production" -ldflags="-s -w -H windowsgui" -o "$out/SciTaste.exe" .
python3 -B notice.py "$out/NOTICE.txt"
if [ -x "$out/nsis/usr/bin/makensis" ]; then
  export PATH="$out/nsis/usr/bin:$PATH"
  export NSISDIR="$out/nsis/usr/share/nsis"
fi
makensis -V2 -INPUTCHARSET UTF8 -DBUILD="$out" setup.nsi
cp README.md "$out/README.md"
cd "$out"
zip -q -j SciTaste-Portable-0.5.1-x64.zip SciTaste.exe NOTICE.txt README.md ResearchDesk.cmd SciTaste-Station.pyz
unzip -tq SciTaste-Portable-0.5.1-x64.zip
sha256sum SciTaste.exe SciTaste-Setup-0.5.1-x64.exe SciTaste-Portable-0.5.1-x64.zip >SHA256SUMS
sha256sum -c SHA256SUMS
