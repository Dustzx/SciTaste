# SciTaste Research Workspace

**SciTaste: Learning Scientific Taste for Autonomous Research Decision Making**

当前重点：**Learning Scientific Taste for Efficient Research Idea Discovery**。

快速检索 → 证据综合 → Idea 构造 → Taste 指导优化。Idea、Experiment、Writing、Figure、Review 通过 Shared Scientific Taste 共享科研判断。FastResearch 是此前目录与兼容 ID 的名称；产品统一为 SciTaste。检索能力是基础，Taste 的表示、决策参与、跨阶段迁移及有限预算有效性才是研究问题。详见 [定位](docs/SCITASTE_POSITIONING.md)。

## 启动

仅使用技能无需运行工作台，见[编程助手接入](../docs/integrations/AI_ASSISTANTS.md)。工作台需要Python 3.12；在仓库根目录运行：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -e '.[workspace]'
.venv/bin/python workspace/scripts/serve_web.py --host 127.0.0.1 --port 8765
```

打开 [我的桌面](http://127.0.0.1:8765/#/desktop)，从「全部应用」选择工具。默认提供公共文献/benchmark 资料、Idea 候选、CCF A/B 投稿目录，以及原生研究桌面。没有 API key、模型下载或 GPU 需求；网页刷新不会运行研究任务。`workspace/outputs/` 保存此工作台创建的项目，CLI 可通过 `.venv/bin/python workspace/scripts/fastresearch.py ...` 操作同一棵输出树。仓库根目录 CLI 的默认 `outputs/` 是独立目录。

在本机网页点击「工作台」可以进入独立的对话页面。先按[客户端指南](../clients/README.md)安装 Linux 本机服务，再从「设备与连接」获取一次性配对码。仅在工作站本机使用默认地址访问时显示这个入口。Windows 通过 SSH 连接，Android Open 使用独立二维码。

![空白安装中的个人桌面](../site/assets/platform-desktop.png)

用户级常驻服务可用：

```bash
.venv/bin/python workspace/scripts/manage_web.py install
```

保留 `fastresearch-web.service` 作为兼容服务名。个人桌面在 `/#/desktop`，原生项目元数据视图在 `/studio/`，投稿规划在 `/#/program`，项目进展、分支赛马和共享经验分别在 `/#/progress`、`/#/race`、`/#/experience`。

## 投稿规划与来源

[CCF-DDL](https://github.com/ccfddl/ccf-deadlines) 固定快照的 A/B 会议与 CCF 2026 目录镜像的 A/B 期刊，覆盖十个领域。支持领域、等级、类型、届次、状态、搜索、分页和浏览器收藏。多轮截止时间保留原始时区并显示北京时间；期刊未核日期不推算。镜像、页码与验证码访问限制见 [来源说明](docs/SUBMISSION_VENUES.md)。

```bash
cd workspace
../.venv/bin/python scripts/sync_venues.py --refresh
```

这是显式的手动网络更新，不调用模型；期刊目录版本独立维护。31 个 benchmark、229 条文献成绩、48 个公开方法属于资料快照，文献成绩不是本项目复现实测。维护见 [RESEARCH_REGISTRY](docs/RESEARCH_REGISTRY.md)。

## 本地研究记录

公开版本不携带作者的私有项目、实验输出、API 响应、数据图像或账户/资源配置。新安装的进展、经验与赛马区域为空；在本地配置 `SCITASTE_REPORT_ROOT` 可对接现有汇报目录。报告结构为 `STATUS_BOARD.json`、`sources.json`、`EXPERIENCE_POOL.json` 与 `projects/*.md`。原本相邻 `report/` 布局继续兼容。

原生后端自动解析仓库父目录的 `src/scitaste`；也支持本机此前 `backend/scitaste` 布局，或显式设置 `SCITASTE_SOURCE_ROOT`。旧 origin/API 字段保留兼容，不作为新的品牌。

课题自有的实验实现、冻结合同和运行记录留在本地；公开平台只提供通用网页、元数据和来源记录接入，不恢复历史队列。

## 验证

```bash
# 空项目、空汇报目录、父目录后端、HTTP 边界与元数据保存；无模型调用
.venv/bin/python workspace/scripts/check_workspace.py
```

`check_program.py` 另用 Playwright 验证真实浏览器的投稿筛选、收藏、多轮时间与移动端。原生测试中的少数私有研究合同检查在配置缺失时明确跳过；私有合同在本地存在时仍按原断言运行。

## 可选项目资料与执行器

分支路线与实验结果从本地记录只读接入。公开仓库不附带维护者课题的实现或结果；空安装显示暂无项目。UI 刷新与课题创建不会付费调用。

可选环境变量 `SCITASTE_RESEARCH_PROFILES_ROOT`、`SCITASTE_RESEARCH_INTRODUCTIONS_ROOT` 指向用户自行审阅的本地资料目录；`SCITASTE_SHARED_RACE_PATH` 可接入本地共享赛马汇总。缺失资料直接省略，不构造实验记录。配置格式与执行边界见 [公开工作台合同](docs/PUBLIC_WORKSPACE.md)。项目身份由本地档案中的 project_id/report_id 显式绑定，不内置维护者课题列表。资料导出只包含已配置的叙述和摘要，公开版不打包数据图像。

课题执行器、模型/数据选择、协议、资源与费用授权由各自本地项目维护，不随平台发布。

## 核心技能与绘图参考

`/#/skills` 提供14个可移植流程技能，覆盖研究迭代、授权实验、资源协调、报告、写作绘图、补充、作者回复、知识关联、窗口协作与登录复用。任务只载入所选入口，ZIP保留完整按需参考与SHA；准备任务不执行研究。用法见[技能接入](docs/CORE_SKILLS.md)。

`/#/figure-assets?view=references` 提供作者授权的五张构图参考预览；`/#/figure-assets` 为本安装的图标登记库，空安装无私有素材。见[参考范围](docs/FIGURE_ASSETS.md)。

## Service hub preview

### 快速试用

在 Linux 或 macOS 上使用 Python 3.12，从仓库根目录启动。仅体验服务中心无需模型账号、API Key 或 GPU。已有本分支源码可跳过前两行。

```bash
git clone --branch main --single-branch https://github.com/Dustzx/SciTaste.git SciTaste-beta
cd SciTaste-beta
python3.12 workspace/scripts/service_hub.py
```

在同一台电脑打开 [服务中心](http://127.0.0.1:18769/)，先以游客身份查看技能库。注册测试账号后，在「我的设备」登记浏览器，确认出现在线状态，再移除设备。登录后保持「我的设备」在前台并关闭弹窗，列表每 5 秒检查一次变化。工作站登记码会显示剩余时间，过期后请重新生成。使用 Ctrl+C 停止服务。重新启动同一目录的服务会保留账号和登记记录。

运行 `python3 workspace/scripts/check_hub_health.py` 可从服务器本机检查页面、脚本、通知、技能和研究岛。端口改变时加 `--port`，配置了反向代理来源时加相同的 `--origin`。探针只连接回环地址，失败时返回非零退出码。

若内测组织者已提供 HTTPS 地址，直接用浏览器访问该地址即可。自行启动的实例有各自独立的账号和内容。体验对话请按[客户端说明](../clients/README.md)连接自己的工作站。工作站登记码用于关联账号和设备。读取历史和对话需要工作站另行授权。

To try the hub on Linux or macOS, run the commands above with Python 3.12 and open the [local hub](http://127.0.0.1:18769/). Browse skills as a guest or register a test account to add and revoke devices. If your group runs a hosted instance, use its HTTPS address instead. Station registration alone grants no chat access. Follow the [client guide](../clients/README.md) to pair your own chat workstation.

The optional hub runs separately from the personal workspace. From the repository root on Linux, run `python3 workspace/scripts/service_hub.py` and open [the hub](http://127.0.0.1:18769/). This checkout uses its own Research Island database. It does not import an existing workstation, start an AI tool or create any account automatically. Public hosting and native app integration are pending.

### 同账号工作站连接

本阶段支持 Linux 作为授权端，客户端使用浏览器。Windows 原生独立版可直接使用本机 Codex，Android 原生版仍走扫码。首次测试建议在同一台 Linux 上使用两个独立浏览器窗口。

1. 从 Linux 包解压目录或完整源码根目录运行 `python3 start.py --hub`，在打开的服务中心注册或登录。若已有可信的 HTTPS 服务中心，直接打开它。不同实例间账号互不相通。
2. 在「我的设备 → 登记设备 → 登记工作站」填写别名，生成两分钟有效的登记码。保持弹窗打开。
3. 在 Linux 工作站另开终端，同一份源码运行 `python3 start.py --station`。使用远端服务中心时加 `--origin https://你的服务域名`。首次启用私有模式时输入 `y`。粘贴登记码，看到登记成功后关闭弹窗。保持终端运行。私有模式会保留在此工作站。同目录安装且正在运行的工作台会自动复用。也可在私有模式下改用 `python3 workspace/scripts/station_link.py --approve`，可在命令末尾追加服务中心地址。
4. 在另一浏览器登录同一服务中心账号。点击在线工作站的「连接工作台」，在本人工作站终端输入浏览器显示的 8 位确认码。直接回车拒绝。请求两分钟有效，确认后浏览器自动进入工作台。需在工作站完成模型配置才能发送真实请求。
5. 新授权支持查看历史和对话，最长 8 小时。浏览器点「断开配对」或在工作站「设备与连接」中撤销。服务中心移除登记可阻止后续请求，已有工作台授权需单独撤销。工作站运行 `python3 clients/workbench_server.py mode local` 可关闭私有模式并撤销全部私有授权。

**跨设备访问**需要已有的可信连接。工作台固定打开客户端回环端口 18768。远程浏览器使用前，确认这个端口转发到所选工作站。若服务中心也在该机，且已有经过核验的 SSH 主机别名，可在客户端运行以下命令。占用端口时请先确认归属，避免连接错误的工作站。

```sh
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18768:127.0.0.1:18768 -L 127.0.0.1:18769:127.0.0.1:18769 YOUR_STATION_ALIAS
```

启用确认后工作站每 5 秒检查请求。服务中心只协调一次性请求编号和在线状态，浏览器授权凭据直接在工作台连接中传递。确认码只在本人工作台页面查看，勿接受他人转发的码。此版本没有自动建隧道或云端聊天中继。

On Linux, run `python3 start.py --hub`, sign in and create a station invite. In another terminal run `python3 start.py --station`, enable private mode if prompted and enter the invite. A browser signed into the same hub can request access. Enter its eight-character check code at the station to authorize history and chat for up to eight hours. The browser needs local access or a trusted loopback forward to port 18768. Revoke the grant on the workstation.

### 服务中心与个人工作站

服务中心只暴露独立网页和有限的服务接口。个人工作站继续独立保存会话、项目、模型登录和计算资源。技能安装、个人工作台与执行环境均可离线独立使用。账号和设备登记不授予任务执行、邮件、GPU 或历史记录访问权限。

1. 访客可以浏览研究岛、搜索和下载当前检出版本的公开技能包、查看服务通知和 GitHub 发布页。安装技能前可先审阅文件，下载不会自动安装或运行。
2. 使用本实例的研究岛账号登录或注册。账号、角色与公开分享由已有社区模块处理。未关联其他实例的同名账号。当前标签页保存登录凭据，关闭标签页后需要重新登录。
3. 在「我的设备」选择「登记设备」。登记浏览器只在当前标签页保持在线。登记工作站时为其设置别名，用目标电脑运行页面所示命令，再按提示输入两分钟内有效的一次性连接码。每个账号只保留最近生成的一个未使用连接码。请将代码粘贴到自己的终端，避免写入命令历史。
4. Windows 可用 PowerShell 执行仓库中的 `workspace/scripts/station_link.ps1`，遵循本机脚本策略。Linux、macOS 或已安装 Python 的 Windows 可运行 `python3 workspace/scripts/station_link.py`。程序仅前台运行，设备凭据仅存于内存。每 30 秒报告随机编号和协议版本，90 秒无心跳显示离线。进程退出后可移除旧登记并重新登记。移除登记不影响已有的独立工作台配对。
5. 本机预览只监听 127.0.0.1。跨机试用可在客户端建立同端口转发 `ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18769:127.0.0.1:18769 <已验证的服务主机别名>`。实际用户应使用运营方提供的 HTTPS 地址。

运营者在服务所在检出目录运行 `python3 workspace/scripts/service_hub.py --publish 公告 --title "公告内容"`，可选类型为「公告」「技能」「版本」。页面打开时通过服务端事件接收新通知编号，断线时定期刷新，已读进度按账号同步。网页无公告发布接口。关闭页面后没有系统推送。

### 部署边界

使用单独的非特权服务账号和干净的公开检出。运行记录保存在 `workspace/private/taste_workflow/community/`。请勿挂载个人工作目录、SSH 配置、模型凭据或生产科研资料。网络预览可指定 `--origin https://hub.example.org`，受信任的反向代理需保留请求 Origin、将上游 Host 设为回环监听地址及端口，并关闭事件流缓冲。仅转发此服务，保留个人工作台的本地监听。公网开放前还需部署真实域名、TLS、限流、注册治理、备份恢复、滥用处置和监控。当前单实例 SQLite 与线程式 HTTP 服务用于原型验证。

运行 `python3 -m unittest discover -s workspace/tests -p test_service_hub.py` 验证隔离数据库。安装 Playwright 和 Chromium 后，运行 `python3 workspace/scripts/check_service_hub.py` 检查两种窗口尺寸及跨端流程。
