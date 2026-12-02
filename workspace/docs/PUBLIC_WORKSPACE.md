# 公开工作台合同

SciTaste 吸收 FastResearch 的快速调研能力，产品名称统一为 SciTaste。兼容 ID 和现有 `cvpr_` 文件名保留；这些名称不代表投稿录用或贡献已成立。

## 空安装

公开发布只包含通用平台能力、公开文献资料和流程技能。课题身份、未公开方案、实验数值、稿件、进展、投稿路线、资源入口及原始经验留在本地。资源记录中的 `/local/` 为隐私处理后的占位路径，需要使用者重新配置并核验合同；不能据此启动维护者资源或复用原授权。历史文档的明确隐私处理在文档迁移清单中绑定原SHA与公开SHA，不表示修改后的文件仍是原始字节。

默认只启动本地网页、公共目录与原生研究元数据服务。项目档案、简介、赛马、共享经验、Route/history 结果来自用户自己的资料；缺失时为空，不把样例或文献分数充当实测。新建项目保存在本地 `workspace/outputs/`，网页不会启动实验。

## 可选资料

- `SCITASTE_REPORT_ROOT`：本地 `STATUS_BOARD.json`、`sources.json`、`EXPERIENCE_POOL.json` 和 `projects/*.md`。
- `SCITASTE_RESEARCH_PROFILES_ROOT`：可选审阅档案 JSON；须与已登记报告身份和来源匹配。不完整项目省略。
- `SCITASTE_RESEARCH_INTRODUCTIONS_ROOT`：可选 schema 1 简介 JSON；身份、解释字段和来源索引必须通过校验。缺失简介显示暂无资料。
- `SCITASTE_SHARED_RACE_PATH`：可选共享赛马 JSON，默认 `workspace/report/SHARED_RACE.json`。

项目身份从本地档案文件名及 project_id/report_id 显式绑定读取；公开源码不内置维护者课题名。共享赛马通过 project_ids 指定参加项目，通过 race_arm_id 绑定具体实验臂。详细字段校验在 `research_dossiers.py`、`research_introductions.py` 中；任何新身份或资料布局应独立审阅。资料来源文本必须已索引、位于工作台或配置报告根目录内、格式为 Markdown/JSON/TeX、大小不超过 2 MiB。原始调用和授权账本不可下载。

## 投稿与证据

CCF A/B 会议、期刊使用现有固定公共目录。分支路线接入本地 portfolio 后展示；目标与内部检查点独立于科学门，日期未知不推算。没有分支时不生成虚构路线。实验叙述保留完整样本分母、有效性、官方指标和实际资源口径；网页只读取用户配置的记录。

## 本地执行与公开产品分离

课题实现、专用解析器、运行合同、结果投影及对应测试留在维护者本地。公开平台不内置这些方案，用户可对接自己的审阅叙述、档案与实验记录。平台浏览、模块导入和课题元数据写入不启动实验。

## 验证

运行 `python workspace/scripts/check_workspace.py` 验证空安装、可选资料端点、原生资源接口及元数据写入；全程无 API/GPU。平台工程检查不证明任何课题方法的科学效果。

## GPU预约看板

`/#/resources` 从本安装的只读资源投影展示资源卡片、利用诊断、任务分布和运行/预约/等待分栏。点击资源或顶部状态统计筛选任务；每30秒同步本地台账，可暂停看板同步；进入页面及“立即刷新”请求真实设备查询。筛选与详情展开状态在视图更新时保留，重新加载页面后重置。设备观测独立计时，断线快照明确标注；变化记录仅覆盖本次浏览，不代表历史审计或实验验收。

任务分布不等于显卡利用率，关联预约可能来自同设备的其他入口。本安装受保护的资源卡片按用户授权显示逐卡显存、GPU计算利用率、主机CPU和内存采样；公开安装初始为空，实际数值不随代码发布。界面不显示设备UUID或连接凭据，只通过已登记、核验身份的通道查询设备，不释放预约、调度或启用管理端。没有本地资源时显示空状态。项目资源页保留本项目范围，实验工作台顶部不添加全局面板。

`python workspace/scripts/check_resource_coordination_ui.py` 使用隔离合成数据验证自动同步、筛选、断线恢复、过期观测和手机布局；需要Playwright与Chromium，不访问真实GPU或项目台账。

## 子课题经验接入

统一按[经验接入规范](../../docs/taste/EXPERIENCE_INTEGRATION.md)维护：原始证据 → 隔离经验 → 有来源的 Taste → 具体决策点使用与反馈；稳定流程再封装 skill。规范含 Writing Taste 与分支赛马示例，区分现有能力与待实现接口。网页经验池只投影展示，不等同自动学习或策略更新。

设备查询由网页服务内的独立后台工作线程执行，固定读取本安装私有登记，不接受客户端提供地址或命令。所有窗口共用60秒冷却与跨进程锁，最多2个并发查询；过期入口跳过，失败保留原观测时间。实时监测默认关闭，用户开启后每60秒查询并持久保存设置，关闭页面后继续；关闭开关不取消在途查询。状态/设置接口沿用同源校验、CSRF及远程网关认证。运行 `python workspace/scripts/check_resource_monitor.py` 可验证合并请求、限频、失败隔离与默认关闭，不连接真实资源。

CPU使用率来自约200毫秒的 `/proc/stat` 差分；逻辑核数和内存来自主机可见信息，不等同容器配额。缺失字段保留待采样，过期值标为历史快照。默认协调器快照仍省略容量，仅受同源/认证保护的资源页面显式请求硬件读数；真实观测、截图和响应不可加入公开提交。

## 作者回复（Rebuttal）

已投稿项目可在审阅档案中配置 `rebuttal.source_key`，指向已登记的 schema 1 工作区JSON。工作区绑定project_id/report_id、当届规则、带时区的截止、reviewer身份与原评语、问题—证据—缺口矩阵、来源SHA和实际提交PDF的来源键/SHA。没有配置则不生成review、规则或回复。

课题卡片与项目进度提示当前阶段，`view=rebuttal` 提供独立入口。规则采用用户提供的当届来源，不从往届限制推断。普通回复逐review计数，AI意见独立标记，保密评论分开；未知表单字段留待核。浏览器草稿仅保存在本机浏览器localStorage，绑定项目、reviewer与提交件SHA，不写回项目文件或会议系统；通过检查可下载内部工作稿TXT，不是上传附件。链接检查是启发式，最终须人工核对表单、字符数、事实和当届规则。

`/api/research/rebuttal/artifact` 仅提供显式登记、SHA匹配的PDF，不接受任意文件路径。实际评语、稿件、草稿、截止、截图及项目对应全部属于安装私有数据，不进入公共仓库。运行 `python workspace/scripts/check_research_rebuttal.py` 与 `python workspace/scripts/check_research_rebuttal_ui.py` 可用合成资料验证来源、冻结件、字数、链接和布局；不运行实验或提交会议回复。

这是独立的回复组织与检查功能，不替代会议表单；专用rebuttal技能应从真实实践、证据核查和修订反馈中提炼，不自动授予实验或提交权限。

### 逐条意见联动图

工作区可通过 `issue_map.source_key` 引用显式索引的schema 1台账。台账包含原reviewer与W/F/I/M清单、完整原文/编号来源、复合子问、逐条策略、共享证据节点、来源位置和SHA。后端验证身份、重复条目和所有证据引用，计算映射遗漏并标记已变更来源。UI提供reviewer切换、意见状态网格、搜索/筛选、实际关系连线和可定位的证据检查器，内部备注默认折叠；已有回复草稿不被改写。

映射率、子问状态、编辑待办和真实提交分别记录；重复追问互链，不能混称独立weakness。`/#/skills/research-rebuttal`提供通用规范、逐条台账和交接说明及可携带任务包；具体会议规则、稿件、评语与证据只留本安装。`check_rebuttal_issue_map.py`、`check_rebuttal_graph_ui.py`使用合成资料验证覆盖、引用、交互与窄屏布局，不执行实验。

Background shell synchronization checks for local changes without replacing the current reading view. The sync button announces pending data; explicit loading preserves reading position and expanded evidence sections. Dynamic resource widgets continue their scoped updates. Candidate evidence inventories distinguish cached scoring errors from visually verified failure cases.

## 精简技能与绘图参考

11个公开版技能单独版本化，不回写本地工作安装。任务提示仅读所选入口，支持文件保留在完整SHA绑定ZIP中按需读取；不再默认捆绑其他技能。详见[技能接入](CORE_SKILLS.md)。

绘图参考页只附五张作者授权预览，按内容SHA审核。它们不等于平台验证结果；原论文工程、实验表格/曲线和候选稿保持本地。图标库读取本安装私有登记，默认空，详见[绘图参考](FIGURE_ASSETS.md)。
