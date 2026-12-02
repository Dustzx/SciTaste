# 项目端执行状态

管理端自动协调保持关闭。平台感知项目端已授权任务的必要入口固定为登记的 `integration_dir/runtime/PROJECT_STATE.json`，通常是项目根下的 `platform/runtime/PROJECT_STATE.json`。文件由 `scripts/project_runtime.py` 原子维护，不手工覆盖。它只引用原有科学计划、主表和授权，不创建第二份科学台账；结果与主张验收继续用 安装内的 `workspace/docs/EXPERIMENT_SYNC.md`。

## 启动前先登记

1. `python scripts/project_runtime.py init --project <已登记项目ID>` 创建入口，首次保持 `uninitialized`，不会把历史文件冒充实时状态。
2. `python scripts/project_runtime.py status` 查询当前版本。按原任务实际信息准备私有 JSON，然后执行 `prepare --file <私有准备记录>`。

```json
{
  "project_id": "example",
  "run_id": "run-001",
  "owner": "project-window",
  "expected_revision": 1,
  "main_table_version": "T1.v1",
  "authorization_valid_until": "2099-01-01T00:00:00+00:00",
  "freshness_seconds": 300,
  "sources": {
    "main_table": {"path": "MAIN_TABLE.md", "sha256": "实际文件的SHA256"},
    "plan": {"path": "PLAN.md", "sha256": "实际文件的SHA256"},
    "authorization": {"path": "AUTHORIZATION.md", "sha256": "实际文件的SHA256"}
  },
  "status_path": "runs/run-001/PROGRESS.json"
}
```

这些路径相对项目 `source_root`，引用真实现有授权即可，不要求另造授权文件。示例日期不提供运行授权；填写本次真实有效期。`status_path` 可在启动后产生；其余三个引用必须存在且SHA匹配。多分支使用不同run ID，不能用新owner覆盖已有run。有效期不代替原授权边界。`freshness_seconds` 为明确约定的本地状态新鲜度（30–86400秒），按已有状态发布频率设置；远端任务经原授权同步通道发布，本观察器不自行SSH。

3. 项目端按原需求执行 `resource_coordinator.py reserve-idle --file <私有GPU需求> --refresh`。需求的project/run/owner必须与准备记录一致。已登记项目的底层 `acquire` 同样检查状态，缺失、过期、暂停、来源变化不能预约。预约成功自动将claim绑定到固定状态入口；登记成功和预约成功均不表示已运行。
4. 启动前重新读取状态版本，执行 `project_runtime.py begin-launch --file <动作记录>`，然后才沿原批准的启动器执行一次。此动作只持久记录启动尝试，不启动进程。未知启动结果禁止重试同run；先核原进程、产出和预约，人工接手。动作记录字段为 `project_id, run_id, owner, expected_revision`。

## 发布实际产出

项目执行器/项目助手沿原授权通道原子更新绑定的本地摘要，例如：

```json
{
  "run_id": "run-001",
  "observed_at": "2099-01-01T00:00:00+00:00",
  "status": "running",
  "completed": 32,
  "target": 100,
  "boot_id": "实际启动身份",
  "gpu_processes": [{"pid": 12345, "start_ticks": "实际进程出生时钟"}]
}
```

`observed_at` 使用核查者本地实际核验时间，不能在重复复制旧摘要时刷新时间。`running` 需要真实产出计数和稳定进程出生身份；目标固定，不允许降计数/换目标伪装新进展。平台本地观察器约20秒读取已显式绑定的摘要变化，网页约15秒刷新。它不查询远端、不启动任务、不自动核准科学结论。也可显式执行 `observe --file <动作记录>`，额外带 `source:{path,sha256}`。

`heartbeat` 只说明窗口仍在，不刷新实际产出时间或资源传感器。摘要状态分开：`running`、`scoring`、`completed`、`failed`。`scoring` 要求完整输出覆盖（`completed == target, coverage_complete: true`）；`completed` 还要求 `scoring_complete: true`。进程启动但未有产出时保留启动结果待确认，不能伪报运行进度。

项目 `control --file <记录>` 使用 `project_id, expected_revision, control`，其中control为active/paused/stopped；暂停不杀进程也不释放预约，但阻止新准入和启动。旧窗口会因版本冲突拒绝写入，需重新读取后明确处理。既有任务记录仍可发布实际终态。

## 平台呈现与交接

原项目卡片及项目进度页包含折叠的“执行状态”，分别显示状态版本、主表版本、运行阶段、产出进度、最近增量、窗口心跳和资源释放。缺失/过期/读取失败/来源变化/进程身份不符/孤立预约均显式显示未知、过期或冲突；心跳无法遮盖旧产出。接口 `/api/project-runtime` 仅限本机同源只读，隐藏私有来源路径、授权、owner、设备UUID、地址、容量和进程细节。

执行完成、GPU退出释放、CPU评分和科学验收独立。依照GPU技能核进程退出后释放；依照实验同步规范验收并回填主表/线索收据。平台执行状态不会自动释放卡、接续实验或把完成解释成正向证据。管理端未来还必须核有效授权、依赖、资源实时观测及固定启动契约，不能单靠该状态调度。

现有项目只初始化入口，不把旧运行声明迁成实时任务。正在运行但未登记的任务需按原证据和原run显式接手；不可重跑补登记。私有状态/动作/摘要不能进入公开Git、技能下载或默认报告包。
