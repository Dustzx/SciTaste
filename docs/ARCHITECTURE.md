# SciTaste 架构

维护对象是当前组件职责、数据流和约束。实验数值、每日进度和逐次修复记录回到项目台账；完整旧稿见[架构历史快照](archive/snapshots/ARCHITECTURE.pre-20261012.md)。

## 产品与研究对象

SciTaste 的产品定位是让研究者自身的科研品味参与并引导自动化科研，贯穿 idea 迭代、实验迭代与论文创作（写作、图表、rebuttal）。可移植技能、本地工作台与原生研究运行时分别承载流程指导、证据组织和受约束的执行；各部分的当前实现与验收范围见[公开状态](operations/PUBLIC_RELEASE_STATUS.md)。原生运行时对 Taste 指导行动选择的研究合同与科学验收条件继续按各自版本维护。

FastResearch 保留为本地目录和兼容标识。原生运行时在 `src/scitaste/`；公开产品 workspace 在仓库 `workspace/`，本地迁移布局由其桥接器兼容。外部科研框架是被比较或适配的执行系统，不承载 SciTaste 控制逻辑。

## 组件边界

| 层次 | 源码 | 职责与约束 |
| --- | --- | --- |
| 项目与状态 | `project/`、`state/`、`schema/` | 维护版本、证据、候选行动、决策和投稿计划；当前交付以项目 submission_plan 为准 |
| Idea 与证据 | `discovery/`、`evidence/` | 获取允许的来源、组织证据、构造和修订研究问题；检索结果不自动成为已验证结论 |
| Scientific Taste | `taste/`、`data/` | 保留有来源的决策先例、作用域、反例、检索、迁移判断和归因；未准入经验保持隔离 |
| 决策与执行 | `taste/controller.py`、`executor/`、`model_nodes/` | SciTaste 选择行动，执行器执行受约束的行动；模型建议不能越过预算、数据与执行合同 |
| 写作、图表、审阅 | `writing/`、`visual/`、`review/` | 将已登记主张和证据组织为稿件、图表与审阅反馈；文字改善不代替实验补证 |
| 评测 | `evaluation/`、`benchmark/` | 分开工程验收、开发诊断、独立确认及科学有效性；匹配资源和真实系统身份 |
| 界面与资源 | `generative_ui/`、`resources/`、workspace | 生成有证据约束的视图，展示来源与状态；刷新网页不启动实验或模型调用 |

以上路径相对 `src/scitaste/`，workspace 为独立产品入口。

## 决策与反馈

```mermaid
flowchart LR
  Q[研究问题与当前证据] --> A[可行行动候选]
  T[作用域内的 Taste] --> J[迁移判断与行动选择]
  A --> J
  J --> X[受约束的执行]
  X --> E[结果与失败证据]
  E --> Q
  E --> C[隔离经验与归因]
  C --> T
```

Knowledge 保存已知事实，Taste 保存“此情境为何选择这个行动”的经验。Planning Taste 冻结库和输入，留下建议及采用记录；Writing contract 有专门检索接点。网页共享经验池是展示投影。通用外部经验自动导入和赛马建议应用仍需显式贯通，详见[经验接入规范](taste/EXPERIENCE_INTEGRATION.md)。

## 核心流程技能

第一方可复用流程随仓库`skills/catalog.json`与`skills/<id>/`分发。workspace的`platform_skills.py`按显式文件清单加载、绑定完整内容SHA，并为执行助手准备任务；`/#/skills`提供规范、模板、流程展示、技能包和任务下载。research-report用于汇报整理；research-paper-iteration用于完整意向稿、独立会议审稿、关键实验及证据驱动定稿。任务编排提示遵循所选技能，准备任务与实际执行分别记录。注册/准备不调用模型，也不自动进入原生harness动作选择；科学事实、Taste策略与执行授权仍由原模块维护。

GPU资源协调由项目端按任务峰值和剩余显存选择同卡共享或有理由的独占，统一私有台账原子保护完整预约预算。受核验的同项目/owner常驻显存抵扣只避免重复计账，不削减旧峰值；共享范围一直保留到启动复核。利用诊断区分预算差距与小预算整卡独占，网页仅投影定性提示，诊断不启动、抢占或改变现有预约。

资源看板通过只读投影每30秒同步资源卡片、任务分栏和本次浏览的变化记录。台账同步与设备观测使用独立时间，断线保留并明确标记上次快照。分布图按任务记录计数，不推断显存利用率或设备空闲；显示更新与管理端执行保持分离。

## 数据与信息权威

| 信息 | 唯一维护位置 |
| --- | --- |
| 项目当前任务、依赖与科学交付 | 原生项目 `PROJECT.json.submission_plan` 及项目状态接口 |
| 具体实验当前状态、数值与下一决策 | 对应项目的当前状态、计划与结果台账 |
| 原始预测、配置、请求、账本与评分记录 | 项目 run/artifact 目录；按版本及内容绑定 |
| 跨项目可读进展 | 本地 report 及网页投影，链接原始来源 |
| 通用行为与操作说明 | 本目录按模块维护的文档 |
| 已冻结研究合同 | 原配置指定的路径和 SHA；整理文档不修改它们 |

各入口引用唯一来源，避免同一实验数值在架构、路线图和多份计划中分别维护。

## 不变约束

- 候选、审查、准入、实际采用和有效性是不同状态；写入经验或加载 skill 不产生新的执行权限。
- 开发集、公开测试曝光与未曝光确认分开；结果出来后不能倒造事前冻结或覆盖失败。
- 费用、并发、工具权限及数据隔离由程序和项目合同执行；资源优先级由当前授权决定。
- 真实外部系统运行其原实现；模型/session 替代、骨干、预算与恢复差异需披露。
- 旧冻结版本不因新适配或新结果被改写。新实现与恢复产物关联原失败并分别留存。
- 工程通过、API 可调用、生成论文或 AI 评分都不单独建立科学收益或投稿就绪。

## 继续阅读

- [文档入口与维护分工](README.md)
- [工作流与项目维护](guides/README.md)
- [Taste 与自下而上经验迭代](taste/README.md)
- [评测和科学合同](evaluation/README.md)
- [界面使用说明](guides/GENERATIVE_UI.md)
- [范围与长期验收](ROADMAP.md)


## Optional private-network gateway

The integrated workspace can expose its loopback service through a separate authenticated HTTPS gateway. The gateway validates its external host and origin before translating legitimate requests to the owned loopback service, retaining the upstream CSRF gate. Its generated credentials, endpoint, certificate and key belong to the installation’s private directory. This is a single trusted installation user’s remote interface, not a multi-tenant authorization system or a research scheduler. Deployment details live in `workspace/docs/REMOTE_ACCESS.md`.

资源观测后台与任务调度分离：页面进入、手动查询或显式开启的实时监测触发固定私有登记的只读传感器，跨窗口/进程去重，60秒冷却、最多2个并发。实时监测默认关闭；到期入口跳过，失败不刷新旧观测。状态与控制沿用本机同源、CSRF和可选认证网关边界，连接、测量及错误详情不进入公开资产。

作者回复工作区以当届规则、实际提交件SHA、review原文和问题—证据映射为来源，作为已投稿课题的独立子页与卡片状态。浏览器草稿与原项目事实、会议提交分别维护；冻结PDF仅由登记来源且校验SHA后提供。格式检查不认证证据，界面不向会议系统写入。

逐条意见图通过来源索引读取原评语清单、子问、策略与共享证据节点，后端验证引用并计算遗漏/来源变更，前端按reviewer和意见联动展示。research-rebuttal作为独立流程技能维护当届规则、事实边界、正式回复范围及交接；不将覆盖率、事实核实、草稿、真实提交或科学验收混为一谈。

The author-response projection computes minimum evidence coverage and shared work ordering from source-owned contracts. It keeps full collection, limited response readiness, draft status and actual submission separate. Reviewer coverage rounds and bounded source-specific rating/confidence priors are planning hints; they do not dispatch research tasks.

## Portable procedure loading

The core-skill handoff embeds only the selected entrypoint plus a SHA-index of supporting files. A ZIP contains all declared references and helpers; other skills are selected separately. Revision identity covers the entire declared package, so a reference edit invalidates stale downloads without requiring unrelated procedures in context.

The figure library serves registered local assets by ID/SHA and a separately reviewed public reference catalog. Public reference media are pinned in their manifest; installation-private source paths and manuscripts are outside the package.
