#!/bin/bash
# Launch the paired desk independently of the desktop chat service.
set -eu
cd "$(dirname "$(readlink -f "$0")")"
if [ -f SciTaste-Station.pyz ]; then
    exec python3 -I SciTaste-Station.pyz "$@"
fi
exec python3 -B mobile/server.py --pair "$@"
