#!/bin/bash
# Run from the extracted folder at its final location. No administrator privileges required.
set -euo pipefail
cd "$(dirname "$0")"
if [[ $(uname -s) != Linux ]]; then
  echo "This installer requires Linux." >&2
  exit 1
fi
if [[ $EUID -eq 0 ]]; then
  echo "Run as the desktop user, without sudo." >&2
  exit 1
fi
bash workbench/install.sh
printf '%s\n' '工作台已安装。请保留当前目录。' '在应用菜单打开「SciTaste 设备与连接」，或在终端运行 ~/.local/bin/scitaste-workbench manage'
if [ -f SciTaste-Station.pyz ]; then
  directory="$HOME/.local/share/applications"
  mkdir -p "$directory"
  entry="$directory/scitaste-research-desk.desktop"
  if [[ ! -e "$entry" && ! -L "$entry" && "$PWD" != *['"$%`\']* ]]; then
    (set -o noclobber; cat > "$entry" <<ENTRY
[Desktop Entry]
Type=Application
Name=SciTaste 科研台
Exec="$PWD/research-desk.sh"
Icon=$PWD/workbench/brand.png
Terminal=true
Categories=Utility;
ENTRY
    )
  fi
  echo '在安装目录运行 bash clients/research-desk.sh 打开科研台与手机配对。'
fi
