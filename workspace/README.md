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
