# 常驻管理端与一次运行契约

安装布局：本地为`scripts/research_supervisor.py`，公开工作台为`workspace/scripts/research_supervisor.py`。默认私有目录`private/supervisor/`，由`SCITASTE_SUPERVISOR_HOME`显式覆盖；资源仍沿用共享协调目录。所有窗口必须使用同一套入口。公开clone无默认连接与任务。

## 服务与监听

`watch`常驻：本地项目/任务每20秒检查；GPU传感器每入口最短60秒，通过现有SSH密钥、别名或SHA绑定的ASKPASS辅助程序只读查询GPU及计算进程。失败同样退避，不将短本地循环变成频繁SSH。复用密码来源时由既有辅助程序运行时读取，保持已核验known_hosts与StrictHostKeyChecking；不持久化密码。没有合法认证入口时显示缺口。真实显存、UUID和进程细节只入私有资源观测。

`private/supervisor/config.json`包含`enabled`、`probe_enabled`和`dispatch_enabled`。启用调度仍只能运行逐项签收的契约，没有契约时不发明实验。网页只读`/api/research-supervisor`，没有网页任意命令执行接口。服务控制使用`manage_supervisor.py`；服务运行与网页/聊天会话独立。

源项目必须已在报告的项目接入登记中。`platform/dispatch/project.json`的`mode`为`active`才允许新启动；`paused`或缺少登记均阻止新启动，已运行任务仍监控，不自动杀掉。此文件是运行交接，不覆盖项目科学计划。暂停项目还应沿原计划记录停止原因。

## 注册契约

项目执行助手在现有明确授权内准备私有JSON并使用 `register --file <private-json>`。注册只签收，不立即执行；启动由常驻调度决定。登记内容不可原地改写，同项目/task唯一；任何修正使用新task/run与明确授权，防止重复执行。

必需字段：

- `schema_version: 1`、`project_id`、`task_id`、`run_id`。
- `approval`: `status: approved`、`scope: one_run`、实际授权出处`reference`、带时区`valid_until`。这只是已授权事项的执行记录，不能自己签发新科研权限。
- `launch`: 固定`argv`数组、源项目根`cwd`、`files`列表（实际启动程序及源码/配置`path`与`sha256`）。启动前及执行器再次核版本；不要使用会随工作目录修改的未冻结代码或任意外部输入拼命令。凭据不得写argv/日志。
- `status_path`: 源项目内的JSON摘要；新run必须使用尚不存在的新路径，避免复用历史运行。
- `request`: 资源协调要求的`resource_id`、`device_uuids`、峰值显存与余量、实测速率支持的`expected_seconds`、缓冲、优先级及`main_table_ref`。owner与请求ID由管理端统一生成。
- `expected_progress`: 完整产出/优化步数的目标整数；`stall_seconds`为疑似停滞阈值，默认1800，不会据此杀进程。
- `after`: 前驱task与`gate`（`completed`或`evidence_accepted`）；默认空，前驱仅在同项目内解析。

私有启动器应执行原项目已批准队列/脚本，不把新意向方案当作已授权任务。可使用本地前台启动器，或已有授权的远端持久启动器；远端启动确认退出不等于远端任务完成。状态同步沿既有授权通道落盘。

## 实际状态协议

源摘要包含准确`run_id`、`status`（running/completed/failed/cancelled）、非负整数`progress`、远端`boot_id`及`gpu_processes`（本run实际GPU进程的`pid`和`start_ticks`）。`completed`还需`coverage_complete: true`并达到契约目标。显卡观测中的主机/UUID、boot ID及PID出生信息用于防止PID复用。旧running但进程消失显示需要复核，不自动补跑。

启动器日志和启动/退出收据留在私有job目录。未知启动结果不会重发。实验完成后仍由项目助手评分/审阅并提交原证据收据；需要科学验收的后继以`evidence_accepted`为门，普通已授权的执行后继可用`completed`。GPU释放不删除输出或归还磁盘配额。

`scan`用于一次受锁保护的检查；`status`只读。管理进程具有单实例锁；注册使用独立原子发布，不要求停服务。新项目/运行若不采用状态协议，页面保留“来源记录/推进待核实”，不能据此说项目没有在推进。
