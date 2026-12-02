# 本地GPU准入与项目绑定

作者本地入口为 `scripts/resource_coordinator.py`，公开工作台为 `workspace/scripts/resource_coordinator.py`。下文省略布局前缀。`SCITASTE_RESOURCE_HOME`可指定所有窗口共用的私有目录；默认工作台根下`private/resources/`。公开clone默认为空，不继承作者私有目录。不要为绕过占用另设目录。

常规状态/预约操作不SSH；仅显式 `reserve-idle --refresh` 沿既有认证读取允许池的GPU传感器。工具不启动模型、不设远端队列或抢占。它只保存执行助手提供的核验声明，并以SQLite事务协调合作窗口；未使用该工具的外部任务仍需实际核验。获取预约后到启动前应再核设备状态，存在外部进程竞争时放弃启动并按检查结果处理。

## 私有登记与观测

`registry.json` schema1 包含 `resources` 与 `storage_pools`。每个资源有安全的 `resource_id`、`label`、`declared_kind`及`availability`（`long_term`或`until`，后者须带时区的`available_until`）。连接资料仅在私有记录维护；凭据用已有引用，不复制密码。`storage_pools`是共享存储登记：同一配额池只记一次，用户提供与实测分开；本版不自动扫描、分配或清理磁盘，不能把GPU释放当存储回收。

授权通道核验后，提供私有观测JSON并运行 `observe --file <private-json>`：

```json
{
  "resource_id": "compute-one",
  "observed_at": "带时区的实际核验时间",
  "machine_id": "经核验的稳定物理主机标识",
  "devices": [{"uuid": "实际设备UUID", "total_memory_mb": "实测整数", "free_memory_mb": "实测整数", "occupied": "实际布尔值"}]
}
```

上面是字段示意，字符串占位不能提交。采用统一的MiB计量；`occupied`必须核实际计算进程，不只看利用率。不同入口通向同一物理主机时使用同一 `machine_id`。准入要求观测不超过120秒且不过度超前；旧值不能直接改时间冒充新核验。

## 请求、预约、执行身份

`enqueue --file <private-request>` 要求：唯一`request_id`，`resource_id`、`project_id`、`run_id`、窗口`owner`，`authorization_ref`、`main_table_ref`，`device_uuids`列表，整数`peak_memory_mb`、`headroom_mb`、`expected_seconds`、`buffer_seconds`及`priority`（0最高，100最低）。资源ID应与已有原生目录映射一致；没有真实卡信息时不要创建假请求。

`acquire --id <request-id> --owner <window>` 原子核观测、实际空闲显存与峰值余量、原预约、多卡整体可用、同卡等待的更高优先级及有效期。成功为`reserved_not_started`，尚未执行；失败不产生部分预约。队列只是等待元数据，没有无人值守远端启动器。

实际启动并确认产出后使用 `mark-running --id <claim-id> --owner <window> --proof <private-proof>`。证明包含实际`observed_at`、`observer`、`run_id`、`machine_id`、完整`device_uuids`，以及`owned_process_present: true`。同一请求不可修改成不同内容，修正需取消等待请求再创建新ID。

## 释放与复核

任务退出核验后执行 `release --id <claim-id> --owner <window> --proof <private-proof>`。证明字段同上，使用`owned_process_absent: true`，核验时间必须晚于预约和最近一次进程核验且保持新鲜；这是核验助手的声明，不是独立硬件取证。释放不能结束别人的任务，不删除产物。未启动预约同样需核设备与本任务没有进程后释放。等待请求用`cancel --id <request-id> --owner <window>`取消。

预计预约结束时间到达但未释放时，卡继续被占用锁保护，页面显示待复核。原窗口失联需显式交接并核查原任务，不能冒充新窗口或自动清锁。本版没有无证据的强制解锁操作。

`status`及只读 `/api/resource-coordination`显示入口核验状态、项目/run占用与等待；不返回地址、端口、凭据、UUID、显存数值或私有来源引用。显存与详细连接记录只供执行助手在私有入口使用，不进入技能包或常规图文导出。UI展示的资源可用性并不保证下一时刻仍空闲。

## 项目端自动选择空闲卡

当前首选此入口，无需管理端服务。私有需求JSON包含 `project_id`、唯一 `run_id`、窗口 `owner`、显式 `allowed_resource_ids` 列表、正整数 `device_count`，以及与前述请求一致的峰值显存/余量、ETA/缓冲、优先级、授权及主表出处。不要向通用技能填入真实资源ID/地址/容量。

`reserve-idle --file <私有需求> --refresh` 沿既有密钥/别名或绑定SHA的ASKPASS辅助程序核验允许池，未知/过期/核验失败不算空闲。独占模式选择满足需求的空卡；`memory_budgeted`模式也评估已有进程的设备。按合适的剩余显存选择并原子预约；同卡竞争则尝试其他合法卡，不跨主机拼多卡任务。所有分配仍受原队列优先级、租期、物理卡锁与显存余量约束。工具不替执行助手判断吞吐、计时公平性或其他项目的隔离要求。

已接入项目必须先按 [固定状态协议](project-state.md) 完成prepare。新分配返回 `reserved_not_started` / `launch_allowed: false` / `needs_begin_launch: true`；按最新状态revision执行 `project_runtime.py begin-launch` 成功后才取得单次启动许可。该动作不启动进程，也不提供新增研究授权。读取 `allocation_file` 指向的私有文件获得UUID、源观测绑定和预约明细，沿原项目启动器使用这些设备；CLI不打印显存或UUID。原命令、方法和模型保持原协议。

相同run重复请求只返回现有分配并设置 `launch_allowed: false`，必须先核原任务，不重复启动；其他窗口/不同需求/已结束run不能重新抢占。无合法匹配返回 `waiting_no_verified_fit`，它不能证明远端整体空闲或整体繁忙。输出私有收据失败时预约仍保留，重试同一需求可恢复收据，不能换run绕开占用。

启动后标实际运行；核本任务退出后释放，授权内下一个独立任务可立即再选卡。CPU评分可继续，主张/主表收据仍须完整验收。管理端是否启用不改变这些项目端义务。


## 显式授权的显存共享

先主动判断共享是否适合本次必要任务。用户已有同卡并行授权覆盖该范围时，需求设置 `sharing_mode: "memory_budgeted"`，并提供 `sharing_authorization: {path, sha256}`，不每次重复请求许可。该JSON必须位于已绑定项目内，记录真实 `user_instruction`、该 `project_id`、`allowed_resource_ids` 和 `allow_colocation_with_existing_budgeted_claims: true`。它只记录已有用户授权，不能通过工具自行创造授权；省略模式的工具兼容默认值仍为独占。其他项目已声明的独占/隔离要求仍须满足，不能以新任务共享授权覆盖旧约束。

共享准入继续使用同一 `reserve-idle --refresh` 与 `begin-launch`，不绕过预约。基础门为：**当前物理free ≥ 新请求峰值＋余量＋所有重叠旧预约的完整峰值和余量**。这会保守重复计入旧任务已常驻的显存；可用下述受核验的自身常驻抵扣避免重复计账，但不削减任何旧预算。共享状态记录共存的claim，退出只释放本run。未知身份、旧观测、来源变化及优先队列照常阻断。

### 自身常驻显存不重复计账

协调器支持时可设置 `credit_own_resident_memory: true`，授权JSON还须有 `allow_verified_own_resident_credit: true`。门变为：**物理free＋已核自身常驻显存 ≥ 新预算＋全部重叠旧预算**，预算均含峰值及余量。抵扣仅针对同一project/owner旧claim、同物理机和boot、同GPU、PID/进程出生时钟完全匹配、120秒内的执行证明和传感器；未知项抵扣0。逐进程抵扣去重，每claim不超过其原峰值，合计不超过设备实测已使用量。不能抵扣其他项目/窗口的进程，不按nvidia-smi瞬时free推算未知峰值。

旧claim由其owner在既定核查点通过 `mark-running --proof` 发布实际 `boot_id` 和 `execution_processes: [{pid, start_ticks, gpu_uuid}]`；证明仍须含原本的observer、run、machine、device_uuids、observed_at和owned_process_present。PID使用传感器的namespace_pid映射，不能拿宿主PID错配容器PID；进程证明过期则不给抵扣，不改时间伪造新证据。新任务不能代他人发布证明。常驻抵扣不是释放、缩减预算或硬件隔离。

仅允许本project/owner内部共享时，同时设置 `colocation_scope: "same_project_owner"`；授权JSON须含 `same_project_owner_only: true` 与匹配owner。可用 `colocation_peer_run_prefix` 限定现有run前缀；这些限制必须保留到最终claim及begin-launch核验。旧版选择器若丢弃字段须先升级/验收，不能以去掉限制让预约通过。跨项目共享仍用统一台账，逐项核双方原生约束，不能借用此限定模式给其他项目抵扣。

同一run内部多个worker可作为一个聚合请求，但须明确并发上限、各worker allocator上限、CUDA非allocator开销与共同物理余量，并由同一控制器持有原设备锁；每个worker仍记录真实PID、出生身份、实际产出。若平台协调器版本不支持这些字段，先完成实现和测试，不能把`occupied`伪报为false。
