# SciTaste clients · Preview

[Open 0.6.0](https://github.com/Dustzx/SciTaste/releases/tag/clients-0.6.0) · 电脑打开 SciTaste，选择 ChatGPT 登录 Codex 或输入百炼北京地域 API Key。手机单独文字聊天可直接输入 OpenAI 或百炼北京地域 API Key，可能产生费用。要使用科研台，在电脑「账号与设备 → 连接手机」生成二维码，同一可信网络内扫码。退出程序会断开所有设备，清除内存对话。研究岛登录可跳过。

## 旧版桌面与源码安装

Windows 安装后在开始菜单打开「SciTaste 科研台」，便携版运行 ResearchDesk.cmd。Linux 解压后运行 `bash clients/research-desk.sh`。科研台使用浏览器与手机共享，和原有桌面对话独立。需 Python 3.10+、OpenSSL，打包前安装 clients/mobile/requirements.txt。

[Download the preview](https://github.com/Dustzx/SciTaste/releases/tag/clients-0.5.1) · [中文安装说明](#安装与连接) · [Research workspace](../README.md)

| Client | Get started |
| --- | --- |
| Desktop · Windows or Linux | [Windows x64 0.5.1](windows-desktop/README.md) can use the current PC or connect to a Linux workstation. On Linux, run the GTK desktop and use the optional [web workbench](workbench/README.md). |
| Mobile · Android or browser | Use [SciTaste Open 0.5.1](mobile/ANDROID.md) and its QR pairing launcher or the [mobile browser](mobile/README.md). |

Windows local mode uses a signed-in native Codex installation. Linked mode fetches history from the selected Linux computer and submits messages there. It does not merge local databases.

The Linux chat adapter currently uses the Linux x64 Codex executable bundled with the VS Code extension, an authenticated profile and a user-configured local HTTP CONNECT proxy. It stops if the proxy check fails. The Android launcher has its own service and starts in echo mode. It does not grant access to desktop history. Review the [network and device boundaries](workbench/DEPLOYMENT.md) before pairing. Check SHA256SUMS after downloading. Windows and Android hardware verification is pending.

[服务中心内测](../workspace/README.md#service-hub-preview)提供社区账号、技能和设备在线状态。用自己的工作站配对聊天。服务中心使用 Linux 包或完整源码。发布维护者可在仓库根目录运行 `bash clients/package-linux.sh /tmp/SciTaste-Linux.tar.gz` 打包当前提交，构建时会从解压目录检查服务中心。

## 官方服务、个人工作站与客户端

目标是由官方维护公共服务，用户掌握自己的科研工作站。下表区分产品设计与这次源码预览可验证的功能。

| 层 | 职责 | 目前的边界 |
| --- | --- | --- |
| SciTaste Cloud | 统一身份、设备发现与连接协调、通知、社区和知识服务、版本与技能分发 | 本分支含服务中心预览。同账号可发现在线设备，Linux 支持[终端确认浏览器连接](../workspace/README.md#同账号工作站连接)。自动建隧道、跨网中继和可选加密同步仍在规划中。 |
| SciTaste Station | 在个人电脑或服务器上管理模型登录、API Key、科研资料、对话、计算资源和任务 | 工作站角色不限定操作系统。当前 Linux 可配置两种助手，Windows 独立模式支持本机 Codex。选择外部模型时，提交的内容会发给对应服务商。 |
| SciTaste Client | 查看已授权工作站，切换平台、模型和思考深度，继续对话 | 目前仍需配对。Android 和移动网页使用移动配对服务。工作台网页和关联模式的 Windows 共用工作台服务。 |

同账号登录只负责发现候选工作站。首次连接由可信设备确认，工作站签发并可撤销权限。社区登录、设备登记与模型授权相互独立。公共服务不需要接收个人密钥、项目或聊天正文。用户可只使用社区和公开技能，也可离线管理本地工作站。

## Codex 与千问共享对话 · 开发版

已有文字问答可从顶部切换平台，发送前核对接收方和历史范围。Linux 版可在[手机配对服务中复用工作站的千问配置](mobile/README.md#复用工作站配置)。

工作台选「共享」可在同一条文字对话中切换助手。选「协作」可请另一位复核或综合意见。历史范围由发送者预览确认。参阅[跨助手续聊](workbench/README.md#跨助手续聊)。手机预览客户端的共享历史仅在本次打开期间保留。

## Qwen Code · 开发版

The Linux web workbench and linked Windows client can switch between Codex and Qwen Code. The Android and mobile browser services accept a separate `--qwen` option. Qwen uses ACP in plan mode with a read-only workspace and its own Linux profile. Windows standalone and native GTK chat still use Codex. See the [workstation setup](workbench/README.md#qwen-code) and [mobile setup](mobile/README.md#连接助手).

Linux 桌面可打开 `SciTaste-AI`，或在「常用入口 → AI 工具」安装、测试和启用千问。参阅[工作站配置](workbench/README.md#qwen-code)。手机使用单独的配对服务。

## Message actions in the development branch

Copy a reply, quote a passage or edit your previous message in a draft. Sending is always a separate step. Read-only workbench connections only allow copying. Drafts stay on the current device.

For Codex conversations, choose a model and reasoning effort from the connected computer. Add up to six images, or insert UTF-8 text files into the editable draft. Images are resized and kept in the open window until the turn is accepted. Closing or reloading the page drops unsent images. In the workbench sidebar, star recent conversations or open 我的 to set the send shortcut and opt in to reply alerts. These preferences last for the current window. These changes require an updated client and workstation.

## 开发分支的消息操作

电脑工作台和移动网页支持复制、引用和编辑自己的消息。Linux 桌面可直接引用最近的回复，也可选中一段文字后右键引用。编辑会保留原消息，已有草稿不会被覆盖。上翻时可点「回到最新」。只读连接仅提供复制，草稿保留在当前设备。

Codex 对话可从工作站提供的列表中选择模型和思考深度。发送前可添加最多六张图片，也可将 UTF-8 文本文件的内容插入草稿。图片会压缩，关闭或刷新窗口会丢失未发送的图片。工作台侧栏可收藏近期对话，在「我的」里设置发送快捷键和回复提醒。收藏和设置仅在当前窗口保留。请同时更新客户端与工作站，已发布的旧安装包不包含这些改动。

## 安装与连接

### 电脑端 · Windows 与 Linux

**Windows** · [安装与首次连接](windows-desktop/README.md)。选择「本机使用」直接使用已登录的本机工具，或选择「关联 Linux」在线查看并接续原会话。切换前先断开当前连接。两种模式独立，支持刷新、翻页和停止本次发送。

**Linux 与电脑浏览器**

在独立的 Linux 用户目录下解压 Linux 源码包，或从仓库根目录进入 `clients`。需要系统 Python 3、GTK 3、PyGObject、WebKit2 GTK 4.1 或 4.0、用户级 systemd 会话。桌面程序的账户管理和工作台使用相同的本机数据目录。请选择仅本人可写的安装位置。

```bash
bash install-linux.sh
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

### 移动端 · Android 与移动浏览器

[Android 公开预览版](mobile/ANDROID.md)使用单独的二维码，需 Python 3.10+ 和 OpenSSL。只在可信网络上运行，确认防火墙限制了连接来源。二维码及配对页地址都需要保密。与研究网站同时使用时可选 `python3 SciTaste-Station.pyz --port 8766`。移动浏览器的独立演示见[移动端说明](mobile/README.md)。
