<h1 align="center"><img src="site/assets/scitaste-mascot-cropped.png" width="84" align="absmiddle" alt="SciTaste：手持热咖啡与科研笔记本的研究者"> &nbsp; SciTaste</h1>
<p align="center"><strong>让自动化科研始终带着你的科研品味。</strong></p>
<p align="center"><a href="https://github.com/Dustzx/SciTaste/releases/tag/clients-0.5.1">电脑端下载</a> · <a href="#手机端功能一览">手机端预览</a> · <a href="https://github.com/Dustzx/SciTaste/releases/tag/clients-0.5.1">Open 下载</a> · <a href="#最快接入-codex">快速开始</a> · <a href="README.md">English</a> · <a href="docs/integrations/AI_ASSISTANTS.md">AI 助手接入</a> · <a href="docs/operations/PUBLIC_RELEASE_STATUS.md">当前状态</a></p>

哪些问题值得追，怎样的证据才有说服力，由你判断。SciTaste 让这些判断持续引导 AI 助手的工作。

当前提供14个独立技能、可选本地科研工作台和原生研究运行时。可以先把所需技能接入自己的 AI 编程助手；**只使用技能无需启动平台、安装模型或配置API。** [完整接入说明](docs/integrations/AI_ASSISTANTS.md)

## 手机端功能一览

**[Open 0.5.1 科研工作台](clients/mobile/README.md#科研工作台)** 已支持 Tavi 对话和待办、分角色群聊、提示型 Skill、平台选择、Codex 账号切换及研究岛动态。Android、iOS 开发版和电脑浏览器共用工作站。Tavi 支持前台到期提醒与可选浏览器通知，手机后台推送和地图尚未移植。 Windows 从开始菜单打开「SciTaste 科研台」，Linux 解压后运行 `bash clients/research-desk.sh`，需要 Python 3.10+ 和 OpenSSL。

组会前，先问 Tavi 还有哪些实验要核对，再把图表交给群里的不同窗口一起检查。常用的复核步骤可以保存为 Skill。

以下是 **SciTaste Mobile 安卓端**的模拟器截图。对话、帖子、账号和额度均为示例数据，多 AI 平台配置来自预览版本。[Open 0.5.1](https://github.com/Dustzx/SciTaste/releases/tag/clients-0.5.1) 是独立客户端，功能范围不同。点图可放大。

<table>
<tr>
<th width="33%">Tavi 科研助手</th>
<th width="33%">多窗口群聊</th>
<th width="33%">Skill 管理</th>
</tr>
<tr>
<td><a href="site/assets/platform-native-tavi.png"><img src="site/assets/platform-native-tavi.png" alt="Tavi 科研助手 · 追问实验进展，把待办整理成组会要点。" width="280"></a></td>
<td><a href="site/assets/platform-native-team.png"><img src="site/assets/platform-native-team.png" alt="多窗口群聊 · 让实验、写作和绘图窗口在群里核对同一张图。" width="280"></a></td>
<td><a href="site/assets/platform-native-skill.png"><img src="site/assets/platform-native-skill.png" alt="Skill 管理 · 启停个人技能，按场景组合，或为群聊单独配置。" width="280"></a></td>
</tr>
<tr>
<td valign="top">追问实验进展，把待办整理成组会要点。</td>
<td valign="top">让实验、写作和绘图窗口在群里核对同一张图。</td>
<td valign="top">启停个人技能，按场景组合，或为群聊单独配置。</td>
</tr>
<tr>
<th width="33%">科研社区</th>
<th width="33%">多 AI 工作站 · 预览</th>
<th width="33%">Codex 账号切换</th>
</tr>
<tr>
<td><a href="site/assets/platform-native-community.png"><img src="site/assets/platform-native-community.png" alt="科研社区 · 按研究问题、方法和证据浏览帖子，收藏复现经验。" width="280"></a></td>
<td><a href="site/assets/platform-native-ai.png"><img src="site/assets/platform-native-ai.png" alt="多 AI 工作站 · 预览 · 检查 Codex 和 Qwen Code 连接，设置模型和思考深度。" width="280"></a></td>
<td><a href="site/assets/platform-native-account.png"><img src="site/assets/platform-native-account.png" alt="Codex 账号切换 · 查看各账号余量，选择手机首选账号和自动切换阈值。" width="280"></a></td>
</tr>
<tr>
<td valign="top">按研究问题、方法和证据浏览帖子，收藏复现经验。</td>
<td valign="top">检查 Codex 和 Qwen Code 连接，设置模型和思考深度。</td>
<td valign="top">查看各账号余量，选择手机首选账号和自动切换阈值。</td>
</tr>
</table>

<details>
<summary>更多截图 · Tavi 主动提醒、账号余量与研究岛地图</summary>

<table>
<tr>
<th width="33%">Tavi 主动提醒</th>
<th width="33%">工作站概览</th>
<th width="33%">研究岛</th>
</tr>
<tr>
<td><a href="site/assets/platform-native-assistant.png"><img src="site/assets/platform-native-assistant.png" alt="Tavi 主动提醒 · 选择 Tavi 可以关注的内容，管理邮箱和科研偏好。" width="280"></a></td>
<td><a href="site/assets/platform-native-balance.png"><img src="site/assets/platform-native-balance.png" alt="工作站概览 · 横滑主页卡片，对照各账号的 5 小时和每周余量。" width="280"></a></td>
<td><a href="site/assets/platform-native-island.png"><img src="site/assets/platform-native-island.png" alt="研究岛 · 在像素地图上探索地标，与角色交谈、领取任务。" width="280"></a></td>
</tr>
<tr>
<td valign="top">选择 Tavi 可以关注的内容，管理邮箱和科研偏好。</td>
<td valign="top">横滑主页卡片，对照各账号的 5 小时和每周余量。</td>
<td valign="top">在像素地图上探索地标，与角色交谈、领取任务。</td>
</tr>
</table>

</details>

## 快速体验客户端

**第一次使用**，解压 [Linux 包](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Linux-0.5.1.tar.gz) 或下方完整源码，在目录里运行 `python3 start.py` 试发一句话。Windows 用 `py -3.12 start.py` 运行完整源码。默认只回显文字。

**受邀内测**，先访问邀请人给的服务中心地址。登录后在「我的设备」登记工作站，在 Linux 解压目录运行弹窗第一条命令，按提示粘贴登记码。自建服务中心可运行 `python3 start.py --hub`，账号与其他实例独立。跨设备对话需先按[工作站连接说明](workspace/README.md#同账号工作站连接)配置可信转发。原生手机应用使用单独的扫码流程。

| 设备 | 下载 | 第一次使用 |
| --- | --- | --- |
| Windows x64 | [安装版](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Setup-0.5.1-x64.exe) · [便携版](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Portable-0.5.1-x64.zip) | 已登录 Codex 时选择「本机使用」。也可关联 Linux 工作站。 |
| Linux | [工作台源码包](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Linux-0.5.1.tar.gz) | 解压到长期保留的位置，在解压目录运行 `bash clients/install-linux.sh`。 |
| Android 11+ | [Open 0.5.1 APK](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Open-0.5.1.apk) · [电脑端配对程序](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SciTaste-Station.pyz) | 在可信电脑上运行 `python3 SciTaste-Station.pyz`，手机扫码。默认回显，真实对话需[配置助手](clients/mobile/ANDROID.md)。 |
| iPhone / iPad | [Safari](clients/mobile/README.md#手机上使用) · [Xcode 工程](ios/README.md) | Safari 需要可信 HTTPS 转发。原生预览需自行签名，运行后扫描电脑端配对码。 |

安装前核对 [Open 0.5.1 校验值](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SHA256SUMS) 或 [桌面端校验值](https://github.com/Dustzx/SciTaste/releases/download/clients-0.5.1/SHA256SUMS)。Windows 包未进行代码签名。Android 使用独立预览证书。Linux 安装程序需要用户级 systemd。只体验浏览器版可使用下方源码入口。

[下载内测源码 ZIP](https://github.com/Dustzx/SciTaste/archive/refs/heads/main.zip) 并解压，在包含 `start.py` 的目录打开终端。推荐 Python 3.12。首次体验无需安装依赖、注册账号或提供模型密钥。

| 目的 | Windows PowerShell | Linux / macOS |
| --- | --- | --- |
| 打开本机演示 | `py -3.12 start.py` | `python3 start.py` |
| 检查可执行工具 | `py -3.12 start.py --check` | `python3 start.py --check` |
| 使用已登录的 Codex CLI | `py -3.12 start.py --codex` | `python3 start.py --codex` |

演示会自动打开浏览器，发送“你好”后能看到本机回显。没有自动打开时用终端显示的本机地址。按 Ctrl+C 结束。检查命令只探测 PATH，不验证登录或余额。真实 Codex 模式使用临时空目录，在本机网页输入终端显示的连接码。发送会使用已有模型账号及额度，请勿分享连接码。历史可能由模型工具保留。

**已有 AI 编程助手时，可把下面这段话交给它。**

> 请在独立目录下载 Dustzx/SciTaste 的 main 分支，先审阅 start.py，再用本机 Python 运行 start.py --check。根据当前系统启动默认回显演示并验证。不修改已有工作站，不读取或上传密钥，不调用付费模型。最后告诉我如何复用已登录的 AI 或接入个人工作站。

**希望手机和电脑一起用？** 0.5.1 配对工作站、Android、iOS 和电脑浏览器支持[同步近期对话与本机保存](clients/mobile/README.md#浏览器跨端续聊)。桌面工作台保留独立历史。先看[同账号工作站连接](workspace/README.md#同账号工作站连接)。移动浏览器可以接入已有的可信转发。Android 原生应用仍走[扫码配对](clients/mobile/ANDROID.md)。

**[从源码体验服务中心](workspace/README.md#service-hub-preview)** · 先浏览研究岛和技能库，再用自己的账号登记设备。对话和模型凭据保存在个人工作站。

**[电脑端与移动端使用说明](clients/README.md)** · Windows x64 0.5.1 和 Linux 桌面源码包可从[预览版下载页](https://github.com/Dustzx/SciTaste/releases/tag/clients-0.5.1)获取。电脑端支持 Linux 和 Windows。Windows 可以独立运行，也可以关联 Linux 在线同步对话。iOS 提供开发工程和 Safari 入口。

## 最快接入 Codex

需要 Git 与 Python 3.9+。`--project` 指你自己的目标项目，不是技能库目录。

```bash
git clone https://github.com/Dustzx/SciTaste.git
cd SciTaste
python3 scripts/install_skills.py install --tool codex \
  --project /你的项目目录 --preset writing
```

在 Codex 打开目标项目，通过 `/skills` 查找，或发送：

```text
$research-writing-figures 根据已有稿件和参考图打磨引言与teaser，不启动实验。
```

`writing` 安装写作绘图、补充材料和科研汇报三项技能；文件进入目标项目的 `.agents/skills/`。只复制所选技能及其参考/脚本，不改项目 AGENTS.md、客户端设置或已安装的技能。若列表未刷新，重启客户端。

Claude Code 使用 `--tool claude`，安装后用 `/research-writing-figures`；Cursor 使用 `--tool cursor`。其他支持 Agent Skills 的客户端可显式提供 `--dest <技能目录>`。插件模式、个人安装、版本更新与客户端差异见[接入说明](docs/integrations/AI_ASSISTANTS.md)。没有实际客户端运行记录时，不把文件复制验收称为端到端能力验证。

## 选择、校验与更新

```bash
python3 scripts/install_skills.py list
python3 scripts/install_skills.py install --tool codex \
  --project /你的项目目录 --skill research-report
python3 scripts/install_skills.py verify --tool codex \
  --project /你的项目目录 --preset writing
```

`research` 预设包含论文迭代、汇报、知识关联；`runtime` 包含实验执行、GPU协调、管理端监督。可用 `--all` 显式选择全部，但通常先选本次需要的技能。更新先 `git pull --ff-only`，再对同一安装命令加 `--update`；仅更新本工具管理且未被本地修改的副本，有冲突则停止，保留原文件。安装不会执行脚本、联网或授予实验权限。

## 可选：运行本地平台

平台需要 Python 3.12，工作台安装包含元数据视图需要的 NumPy，无需完整研究或训练依赖：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -e '.[workspace]'
.venv/bin/python workspace/scripts/serve_web.py --host 127.0.0.1 --port 8765
```

启动后打开 [我的桌面](http://127.0.0.1:8765/#/desktop)。选择「工作台」进入单独配对的聊天页面。请先按[工作台指南](clients/README.md)安装本机服务。

![SciTaste desktop](site/assets/platform-desktop.png)

完整平台建议用 Linux 或 Windows 的 WSL。链接提图还需 Poppler 和 `prlimit`（Debian/Ubuntu 对应 `poppler-utils` 和 `util-linux`）。访问 <http://127.0.0.1:8765>，Ctrl+C 停止前台服务。

- `/#/desktop` 可以固定常用应用，也可以组合个人工作区。
- `/#/my-taste` 可逐项确认、限定或撤回七个维度的偏好。
- `/#/inspiration` 可从公开论文链接提取候选图、换批和多选，并将结果交回等待中的会话。
- `/#/taste-iteration` 可比较候选并准备下一轮任务。
- `/#/community` 是本地实例的研究社区，内置虚构示例，可自行选择展示内容。
- `/#/skills`：14项技能、按需任务入口及完整ZIP。
- `/#/figure-assets?view=references`：5张授权构图参考，不是平台实测结果。
- `/#/program`：场所资料快照，具体截止应再核官方来源。
- `/#/progress`：接入自己的报告后展示，空安装不预装私有项目。

技能可独立使用，平台特定操作须先配置自己的接入。可选浏览器、PDF工具和GPU依赖仅在相关工作需要时安装。公开版不带维护者实验、资源、登录或费用授权。

## 当前状态

![本地平台的核心技能目录](site/assets/platform-skills.png)

这仍是研究预览。独立技能安装和工作台有专项验收；完整历史研究测试集尚未全绿，已观察到的冻结合同/哈希失败在上游基线也存在。具体检查范围、已知缺口与验证命令见[公开状态](docs/operations/PUBLIC_RELEASE_STATUS.md)。仓库历史稿件与投稿目标不代表当前已投稿、录用或证明科研有效性。

[文档导航](docs/README.md) · [工作台接入](workspace/README.md) · [贡献说明](CONTRIBUTING.md) · [许可证](LICENSE)
