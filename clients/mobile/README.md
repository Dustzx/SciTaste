# SciTaste Mobile · 0.4.2 · Source preview

[参与功能共创与 PR 评审](CONTRIBUTING.md)

[Android 独立预览版首次使用](ANDROID.md) · 以下为浏览器模式说明。

个人自托管的移动端助手。浏览器只与自己的工作站交互，工作站通过本地标准输入输出连接助手。无需 SciTaste 云账号。模型登录、调用费用和可用功能取决于工作站端的助手。

## 先试演示

在工作站用 Python 3.10 或更新版本运行以下命令。浏览器模式只需标准库，配对与完整测试另需 pip install -r requirements.txt。

```sh
python3 server.py
```

在同一台电脑打开 http://127.0.0.1:8765 ，输入终端显示的连接码。演示模式只回显文字。按 Ctrl+C 关闭服务，重新启动会生成新的连接码。不要公开终端输出。

## 连接助手

先在工作站安装并登录所需助手。用独立系统用户和专用空目录试用，目录内不要存放凭据。以下命令按需选择一条，使用前先停止演示服务。

```sh
mkdir -p "$HOME/scitaste-sandbox"
python3 server.py --workspace "$HOME/scitaste-sandbox" --codex
python3 server.py --workspace "$HOME/scitaste-sandbox" --codex --acp '["your-acp-agent","--acp"]'
```

Linux 上可按[工作台说明](../workbench/README.md#qwen-code)为移动服务另建 Qwen Code 专用安装和登录目录。以下示例假定专用目录为 `$HOME/.local/share/scitaste-mobile-qwen`。移动服务只读挂载指定的项目目录。不要将 Qwen 安装目录、登录目录或其上级目录用作项目。菜单中选择 Qwen Code 即可进行文字对话。移动网页会显示进度，历史仅在本次连接内可见。

```sh
python3 server.py --workspace "$HOME/scitaste-sandbox" --codex --qwen "$HOME/.local/share/scitaste-mobile-qwen"
```

上面的通用 `--acp` 命令是模板，将数组替换成所选 ACP 助手文档中指定的可执行文件与参数。平台菜单展示已配置的入口，首次发消息才启动进程。不同平台的会话、草稿和回复分开保存。点击「新对话」清理该平台的进程与页面记录。页面断开和刷新只清除页面状态，工作站保留当前上下文。每个平台仅一个会话，持有同一个连接码的设备共享它。仅供本人使用。

| 接口 | 当前支持 | 限制 |
| --- | --- | --- |
| [Codex App Server](https://developers.openai.com/codex/app-server/) | 新建临时线程、多轮文字、只读沙箱 | 不接管 VS Code 会话，不批准额外权限 |
| [ACP v1](https://agentclientprotocol.com/protocol/v1/initialization) | 初始化、新建会话、文字分块合并、取消权限请求 | 需要助手自行完成认证，未提供文件系统和终端能力 |
| 本地演示 | 测试连接、发送、重置 | 不调用模型 |

浏览器只接收整轮文本结果，每个平台同时只处理一条消息。180 秒未完成时关闭助手连接，不自动重发。连接丢失时先核对工作站执行结果。助手或其子进程可能继续执行。

## 手机上使用

服务只监听工作站回环地址。手机需通过自己的可信私网和同源 HTTPS 反向代理访问该服务，使用受信任的证书，代理应保留 Authorization 请求头且响应超时大于 180 秒。不要直接暴露开发服务器或记录认证头、消息正文。手机上的 127.0.0.1 指向手机自身。

用 Android 浏览器或 iPhone Safari 打开该 HTTPS 地址。在 [iPhone Safari](https://support.apple.com/zh-cn/guide/iphone/iphea86e5236/ios) 里可从共享菜单选择「添加到主屏幕」。请从主屏幕启动后输入连接码。网页需要联网，未实现后台提醒或原生应用安装。

## 边界与扩展

- 连接码在服务生命周期内可重复使用。怀疑泄露时关闭并重新启动服务。暂无逐设备撤销、多人账号或断线补发。
- ACP 助手是本机程序。工作目录不提供隔离，拒绝协议审批也不能阻止助手自行访问文件或网络。只运行信任的助手，使用系统沙箱或容器限制权限。只读 Codex 仍可读取文件。请求可能发送到所选模型提供方。
- 新平台优先采用 ACP。专用协议在 agents.py 中实现启动、发送、会话隔离和关闭，在 server.py 显式注册，前端只显示已注册入口。不要传递未过滤的工具输出或私有推理内容。
- 发布前需验证目标助手版本、真实 iPhone 和 Android、逐设备认证、回收失效连接与长任务恢复。此预览尚未迁移 Android 版的历史、Markdown、图片、社区与资源管理。

## 验证

```sh
python3 -B -m unittest -v
```

测试仅使用回环地址和模拟进程。可选浏览器检查需要 Playwright 和 Chromium，运行 python3 check_browser.py。

## 复用工作站配置

在同一份完整源码的 Linux 桌面版「设备与连接 → AI 工具」保存并启用 Qwen Code。安装移动配对依赖后，在 `clients/mobile` 运行以下命令。若已在当前系统用户下登录 Codex CLI，可追加 `--codex`。只在本机浏览器试用可去掉 `--pair`。

```sh
mkdir -p "$HOME/scitaste-sandbox"
python3 server.py --pair --workspace "$HOME/scitaste-sandbox" --workbench-qwen
```

工作站本地复用服务地址、密钥和默认模型，给移动端分配独立的 Qwen 配置目录。手机不会收到 API Key。仅为本人可信设备启用，模型请求可能计费。工作站停用或更换配置后，后续发送会被拦截，已提交的任务可能继续。更换配置请重启配对服务并重新连接。独立 pyz 仍用 `--qwen`，两个参数互斥。

## 源码范围

SOURCE_FILES 列出候选版文件。分发前请按清单检查全部文件及其许可，禁止直接将工作目录、终端日志或私有配置打包。移动网页和 Android 使用相同的 SciTaste 标识。


## 千问和 Codex 共享对话（源码预览）

同步更新客户端与配对服务，在移动服务同时启用 Codex 和 Qwen Code。已有完整问答时，顶部选择另一平台会保留当前文字与草稿，后续每轮均需确认接收方和历史范围。使用「切换会话」（移动网页为「返回原会话」）可查看另一会话。另有「共享 · Codex」与「共享 · Qwen Code」共用独立的临时文字记录。每次选择要带入的最近问答（最多 12 轮）并预览后再发送，也可只发本条。未显示的历史、未完成的回复和图片不会自动导入，已粘贴到文字里的内容请自行核对。客户端不跨页面、应用重开或设备同步共享记录。工作站工具和模型服务可能留存输入。桌面工作台的共享库与手机独立。
