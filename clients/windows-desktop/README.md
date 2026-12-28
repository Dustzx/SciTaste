# SciTaste 工作台 · Windows x64 预览版 0.2.0

此版本连接已有 Linux SciTaste 工作站。需要 Windows x64、WebView2 运行时。Windows 主动连接 Linux，无需在 Windows 上安装 SSH 服务端或开放入站端口。Linux 需运行 scitaste-workbench 服务，并提供允许转发到 127.0.0.1:18768 的 SSH 登录。

## 安装

运行 SciTaste-Setup-0.2.0-x64.exe 安装到当前用户目录。安装器提供开始菜单、桌面快捷方式和卸载入口。也可以解压便携包后打开 SciTaste.exe。预览版未进行 Windows 代码签名。请核对交付来源和安装包 SHA-256。安装不会写入 SSH 配置。

## 首次连接

1. 在 Linux 打开「SciTaste 设备与连接 → 连接设备 → Windows 桌面版」，查看参考地址和 ED25519 主机指纹。也可运行 scitaste-workbench manage 打开。参考地址可能来自多个网卡，请使用 Windows 可达的地址。
2. 在 Windows 选择「首次连接 · 系统 SSH 登录」，输入 Linux 用户名@主机或 SSH 别名。端口留空时使用 SSH 配置，通常为 22。若提示缺少 OpenSSH 客户端，在系统设置中搜索「可选功能」，安装「OpenSSH 客户端」后点「重新检测」。
3. 点「连接并检查」。在系统窗口核对同类型主机指纹，一致时才确认。若提示其他类型、主机密钥更改或指纹不符，请先向工作站管理员核实。根据服务器设置使用已有密钥或在系统窗口输入 Linux 登录密码。应用不接收密码。请保持 SSH 窗口打开，首次连接等待约 100 秒，期间可取消。
4. Windows 显示「配对工作站」后，在 Linux 启用私有配对。默认只读，如需聊天请先勾选「允许发送消息」。生成配对码，在两分钟内填入 Windows。若配对码过期，可直接生成新码重试。旧版 Linux 管理窗口可选择「另一台电脑 · SSH 隧道」生成私有码，无需再开隧道。
5. 只读也能查看最近 200 个会话。仅授权本人可信设备，授权最长八小时。允许对话时支持新建、续聊、查看进度和停止本次配对发起的回复。网络异常时先看历史，软件不会自动重发。

## 其他连接方式

- 已配置免交互 SSH 登录并确认主机指纹时，可选「已配置密钥 · 后台连接」。
- 已自行建立本机 127.0.0.1:18768 到工作站 127.0.0.1:18768 的可信隧道时，可选「已有本地隧道」。请保持该隧道运行。
- 工作站终端可用 scitaste-workbench mode private 启用私有配对，再运行 scitaste-workbench pair --private 获取只读码。如需聊天，在后一条命令末尾添加 --chat。请勿使用手机配对码。
- 旧便携版同步专用密钥可能限制转发。请使用具有端口转发权限的 SSH 账号。无法连接时，先用 scitaste-workbench doctor 检查 Linux 工作台是否在线，再检查网络、端口和转发权限。

关闭窗口会尝试撤销本次授权并关闭应用启动的隧道。已有外部隧道由用户管理。退出不会中止工作站任务。异常退出或失联可在 Linux 授权管理中撤销。没有本地 AI 服务或离线模型。WebView2 缓存使用当前用户目录。

## 源码构建

在 Linux 工程 windows-desktop 目录运行 bash build.sh。需要 Go、go-winres、Node、Python 3、GdkPixbuf、NSIS 及 zip。UI 从相邻的 workbench 源同步，在 Go 进程内调用专用连接接口。测试用例从工程根目录运行 PYTHONPATH=. python3 windows-desktop/check_ui.py，依赖 Playwright 和现有本地 Codex 程序，使用隔离账号和模拟模型。

可选的隔离 SSH 验证在 windows-desktop 目录运行 python3 -B check_ssh.py，依赖 Paramiko 和 OpenSSH 客户端，仅使用本机临时测试密钥和服务。
