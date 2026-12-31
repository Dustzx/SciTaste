#!/bin/bash
# Build only committed client sources and the optional local hub.
set -euo pipefail
cd "$(dirname "$0")/.."
out=${1:?Supply a new .tar.gz output path}
[[ ! -e "$out" && ! -L "$out" ]] || { echo 'Output already exists' >&2; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git archive --format=tar --prefix=SciTaste-Linux/ HEAD -- \
    LICENSE README.md README.zh-CN.md clients start.py skills \
    site/assets/scitaste-mascot-cropped.png workspace/README.md \
    workspace/hub workspace/scripts > "$tmp/client.tar"
tar -xf "$tmp/client.tar" -C "$tmp"
(
    cd "$tmp/SciTaste-Linux"
    test -x clients/workbench_server.py
    test -x clients/research-desk.sh
    python3 clients/mobile/build_station.py
    mv clients/mobile/.local/SciTaste-Station.pyz clients/
    rmdir clients/mobile/.local
    tar -rf "$tmp/client.tar" -C "$tmp" SciTaste-Linux/clients/SciTaste-Station.pyz
    bash clients/research-desk.sh --help >/dev/null
    test -s workspace/hub/hub.js
    test -s site/assets/scitaste-mascot-cropped.png
    python3 -IBS - <<'PY'
import sys
sys.path[:0] = ["workspace/scripts", "clients", "clients/mobile"]
import service_hub, station_link, workbench_server, server, check_hub_health
import threading
with service_hub.server(0) as hub:
    threading.Thread(target=hub.serve_forever, daemon=True).start()
    try:
        check_hub_health.probe(hub.server_port)
    finally:
        hub.stopping.set()
        hub.shutdown()
PY
)
(set -o noclobber; gzip -c "$tmp/client.tar" > "$out")
