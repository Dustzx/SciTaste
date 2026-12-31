#!/bin/bash
# Set up this user's web workbench and local administration, without restarting running jobs.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
fail(){ echo "$*" >&2; exit 1; }
[ -x /usr/bin/python3 ] && [ -x workbench_server.py ] || fail "缺少系统 Python 或可执行工作台入口"
for item in station_cli.py station_access.py station_presence.py station_manager.py station_tools.py station_tools_ui.py qwen_workbench.py shared_chat.py mobile/qwen.py mobile/agents.py workbench/{index.html,app.js,style.css}; do
  [ -r "$item" ] || fail "缺少 $item"
done
/usr/bin/python3 -B -c 'import workbench_server,station_cli,station_access,station_presence'
systemctl --user show-environment >/dev/null || fail '当前用户没有可用的 systemd 会话'
mkdir -p .local "$HOME/.local/bin" "$HOME/.config/systemd/user"
link="$HOME/.local/bin/scitaste-workbench"
unit="$HOME/.config/systemd/user/scitaste-workbench.service"
launcher="$HOME/.local/share/applications/scitaste-devices.desktop"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat >"$tmp/unit" <<'UNIT'
[Unit]
Description=SciTaste local web workbench
[Service]
Type=simple
ExecStart=%h/.local/bin/scitaste-workbench serve
UMask=0077
Restart=on-failure
RestartSec=5
NoNewPrivileges=yes
[Install]
WantedBy=default.target
UNIT
if [ -e "$unit" ] || [ -L "$unit" ]; then
  cmp -s "$tmp/unit" "$unit" || fail '已有其他工作台服务配置，已保留原文件'
fi
if [ -e "$link" ] || [ -L "$link" ]; then
  [ "$(readlink -f "$link")" = "$PWD/workbench_server.py" ] || fail '工作台命令已指向其他目录'
fi
gui=false
if /usr/bin/python3 -I -c 'import gi;gi.require_version("Gtk","3.0");from gi.repository import Gtk' 2>/dev/null; then
  gui=true
  mkdir -p "$(dirname "$launcher")"
  cat >"$tmp/desktop" <<ENTRY
[Desktop Entry]
Type=Application
Name=SciTaste 设备与连接
Comment=管理工作台授权、连接设备与检查部署
Exec="$link" manage
Icon=$PWD/workbench/brand.png
Terminal=false
Categories=Utility;
ENTRY
  if [ -e "$launcher" ] || [ -L "$launcher" ]; then
    if ! cmp -s "$tmp/desktop" "$launcher"; then
      sed 's|^Icon=.*|Icon=preferences-system-network|' "$tmp/desktop" >"$tmp/previous"
      cmp -s "$tmp/previous" "$launcher" || fail '已有其他设备管理入口，已保留原文件'
      install -m 600 "$tmp/desktop" "$launcher"
    fi
  fi
fi
if ! systemctl --user is-active --quiet scitaste-workbench.service; then
  /usr/bin/python3 -I -c 'import socket
with socket.socket() as s:
    s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
    s.bind(("127.0.0.1",18768))' || fail '端口 18768 已被占用，请先检查其他服务'
fi
[ -e "$link" ] || ln -s "$PWD/workbench_server.py" "$link"
[ -e "$unit" ] || install -m 600 "$tmp/unit" "$unit"
systemctl --user daemon-reload
systemctl --user enable --now scitaste-workbench.service
for attempt in {1..20}; do
  if systemctl --user is-active --quiet scitaste-workbench.service && "$link" doctor | grep -q '"webReachable": true'; then
    if "$gui"; then
      [ -e "$launcher" ] || install -m 600 "$tmp/desktop" "$launcher"
      echo '应用菜单 → SciTaste 设备与连接'
    else
      echo '当前仅安装命令行管理。图形管理需要 python3-gi、gir1.2-gtk-3.0'
    fi
    "$link" doctor
    echo '本机工作台 http://127.0.0.1:18768/'
    exit 0
  fi
  sleep .3
done
fail '工作台没有通过启动检查，请查看 journalctl --user -u scitaste-workbench'
