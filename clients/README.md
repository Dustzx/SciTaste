# SciTaste clients · Preview

[Download the preview](https://github.com/Dustzx/SciTaste/releases/tag/clients-20261229) · [中文安装说明](#安装与连接) · [Research workspace](../README.md)

| Device | Start here | Pairing |
| --- | --- | --- |
| Linux | Extract the Linux source bundle or use this directory. Run `bash workbench/install.sh` and `python3 scitaste_desktop.py`. | Open Devices and connections on the workstation. |
| Browser | Start the [research workspace](../README.md) and open [My desktop](http://127.0.0.1:8765/#/desktop). The [workbench](http://127.0.0.1:18768/) can also run independently. | Use a two-minute code from the workstation. |
| Windows x64 | Run the unsigned 0.2.0 installer or extract the portable ZIP. [First connection](windows-desktop/README.md) | Use the Windows SSH client and a private workstation code. |
| Android 11+ | Install SciTaste Open 0.4.0 and run `python3 SciTaste-Station.pyz` on a trusted computer. [Mobile guide](mobile/ANDROID.md) | Scan the QR code shown on that computer. |

The Linux chat adapter currently uses the Linux x64 Codex executable bundled with the VS Code extension, an authenticated profile and a user-configured local HTTP CONNECT proxy. It stops if the proxy check fails. The Android launcher has its own service and starts in echo mode. It does not grant access to desktop history. Review the [network and device boundaries](workbench/DEPLOYMENT.md) before pairing. Check SHA256SUMS after downloading. Windows and Android hardware verification is pending.

## 安装与连接

### Linux 桌面及网页

在独立的 Linux 用户目录下解压 Linux 源码包，或从仓库根目录进入 `clients`。需要系统 Python 3、GTK 3、PyGObject、WebKit2 GTK 4.1 或 4.0、用户级 systemd 会话。桌面程序的账户管理和工作台使用相同的本机数据目录。请选择仅本人可写的安装位置。

```bash
bash workbench/install.sh
~/.local/bin/scitaste-workbench doctor
python3 scitaste_desktop.py
```

研究网站按[中文首页](../README.zh-CN.md)单独启动。浏览器访问 [我的桌面](http://127.0.0.1:8765/#/desktop)，点击「工作台」。独立工作台使用回环端口 18768。可以在「设备与连接」配对，或用 `~/.local/bin/scitaste-workbench pair --read-only` 签发只读码。只读也能查看最近 200 个会话，限本人可信设备。不要把这两个本地服务直接暴露到公网。

聊天需要 VS Code 的 Linux x64 Codex 扩展、已登录的账号以及本机 HTTP CONNECT 代理。使用自己的代理端口，在上面的安装目录执行下列命令。已有配置请先核对。本机代理或 TLS 检查失败时会停止连接。

```bash
umask 077
mkdir -p .local/linux-accounts
read -r -p '本机 HTTP 代理端口 ' port
( set -C; printf '%s\n' "$port" > .local/linux-accounts/.proxy-port )
python3 linux_accounts.py check-proxy
```

在桌面资源管理中选择默认账号。多个账号使用独立登录状态，同一系统用户下共用本机历史。多人请使用不同的 Linux 用户。可选的 VS Code 扩展在本机运行 `python3 desktop-failover/build.py` 构建，产物引用当前安装位置，不要分发给其他人。

### Windows

打开 [Windows 连接指南](windows-desktop/README.md)。请先在 Linux 端启用工作台。Windows 主动建立 SSH 隧道，Linux 端的私有授权默认只读。发送消息需要在签发配对码前勾选相应权限。

### Android 与移动浏览器

[Android 公开预览版](mobile/ANDROID.md)使用单独的二维码，需 Python 3.10+ 和 OpenSSL。只在可信网络上运行，确认防火墙限制了连接来源。二维码及配对页地址都需要保密。与研究网站同时使用时可选 `python3 SciTaste-Station.pyz --port 8766`。移动浏览器的独立演示见[移动端说明](mobile/README.md)。
