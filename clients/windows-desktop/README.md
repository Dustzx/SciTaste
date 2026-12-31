# SciTaste 工作台 · Windows x64 预览版 0.5.1

Windows 安装后在开始菜单打开「SciTaste 科研台」，便携版运行 ResearchDesk.cmd。Linux 解压后运行 `bash clients/research-desk.sh`。科研台使用浏览器与手机共享，和原有桌面对话独立。需 Python 3.10+、OpenSSL，打包前安装 clients/mobile/requirements.txt。

电脑端可在 Windows 独立运行，或关联 Linux 工作站。需要 Windows x64 和 WebView2 运行时。

本版本在关联同版 Linux 工作站时支持[共享对话与交叉复核](../workbench/README.md#跨助手续聊)。需同时配置 Codex 与 Qwen Code。独立模式仍使用本机 Codex。

## 选择对话来源

- **关联 Linux** · 首次打开默认选择此模式。使用 Windows OpenSSH 客户端连接运行 scitaste-workbench 的 Linux 工作站。需要转发到 Linux 的 127.0.0.1:18768，无需在 Windows 启用 SSH 服务端。
- **本机使用** · 先安装并登录本机 Codex，确保系统 PATH 能找到 codex.exe，或已安装支持的 VS Code Windows x64 扩展。选择「打开本机工作台」。本机通过标准输入输出使用工具，不需要 Linux 或配对码。新建会话使用当前用户 LocalAppData 下的 SciTaste/Workspace。工具可能需要联网，费用取决于所选服务。

两种模式都显示最近 200 个会话。关联模式在线访问 Linux 的历史，续聊保留原会话和工作目录。不会复制登录凭据或将远端记录写入本机会话库。窗口在前台时每 6 秒核对列表，切回时立即检查。正在查看较早的消息时可点侧栏的同步提示查看最新消息。编辑草稿期间如果原会话新增轮次，请先刷新核对，草稿会保留。

断开后可切换电脑。断开会清除本窗口未发送的临时草稿，请先保留重要内容。已确认的对话留在选定的电脑上。两种模式均使用只读工具沙箱。

## 安装

运行 SciTaste-Setup-0.5.1-x64.exe 安装到当前用户目录。安装器提供开始菜单、桌面快捷方式和卸载入口。也可以解压便携包后打开 SciTaste.exe。预览版未进行 Windows 代码签名。请核对交付来源和安装包 SHA-256。安装不会写入 SSH 配置。

## 首次关联 Linux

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

关联模式下关闭窗口会尝试撤销本次授权并关闭应用启动的隧道。已有外部隧道由用户管理。退出不会中止工作站任务。异常退出或失联可在 Linux 授权管理中撤销。本机模式不会安装模型。WebView2 缓存使用当前用户目录。

## 源码构建

在 Linux 工程 windows-desktop 目录运行 bash build.sh。需要 Go、go-winres、Node、Python 3、GdkPixbuf、NSIS 及 zip。UI 从相邻的 workbench 源同步，在 Go 进程内调用专用连接接口。测试用例从工程根目录运行 PYTHONPATH=. python3 windows-desktop/check_ui.py，依赖 Playwright 和现有本地 Codex 程序，使用隔离账号和模拟模型。

可选的隔离 SSH 验证在 windows-desktop 目录运行 python3 -B check_ssh.py，依赖 Paramiko 和 OpenSSH 客户端，仅使用本机临时测试密钥和服务。
