# 实验完成到主表进展的本地自动同步

三项技能共用项目原有主表与结果台账：论文迭代确定主张和必要比较，实验执行在授权内产出并验收，汇报将同版证据同步为可视化进展。网页不执行研究；本地观察器只维护可重建的展示索引。

## 两种接入

平台启动时在后台每20秒检查已登记项目的`platform/progress/`。已打开的研究进展、实验工作台及课题页面约15秒读取新投影。原项目的状态、结果和计划发生变化时，先显示“来源更新，待主表对齐”；不会自动猜测科学结论。首次接入只建立基线，不把旧文件冒充刚完成的实验。

登记文件为报告根的`PROJECT_INTEGRATIONS.json`，也可用`SCITASTE_SYNC_REGISTRY`指定。每项包含`project_id`、`report_id`、`source_root`和位于该项目内的`integration_dir`。结果、数据和凭据不随通用代码发布。

在已授权实验启动并实际生成状态文件后，登记该run的本地状态路径：

```bash
python workspace/scripts/experiment_sync.py watch-run --project example-project --run run-one --status runs/run-one/STATUS.json
```

路径相对已登记的源项目根，默认读取`/status` JSON pointer；其他结构使用`--pointer`。从运行态转到`completed`、`complete`、`completed_scored`、`failed`、`cancelled`或`stopped`后，自动出现在可视化进展中，完成者先标“待验收”。远端任务必须先通过原有授权通道将状态/摘要同步到本地；观察器不SSH、不复制账户、不保证未落盘的远端变化可见。

实验执行助手完成评分、覆盖和可比性验收后，提交显式收据：

```bash
python workspace/scripts/experiment_sync.py record --project example-project --receipt ./receipt.json
```

作者本地部署使用`scripts/`，公开工作台布局使用`workspace/scripts/`。登记和提交立即扫描一次；平时无需手动点击同步。收据存入项目`platform/progress/events/`，SQLite展示索引位于工作台缓存目录。更新同一收据时提高`receipt_revision`，旧版本保留；重复扫描不重复计数。

## 收据格式

以下仅为结构示例，不能作为真实结果提交；SHA与数值必须从实际源文件取得。

```json
{
  "schema_version": 1,
  "project_id": "example-project",
  "event_id": "run-one-score",
  "receipt_revision": 1,
  "run_id": "run-one",
  "kind": "main_result",
  "status": "completed",
  "claim_ids": ["C1"],
  "main_table": {"id": "T1", "version": "design-v2", "source": {"path": "docs/MAIN_TABLE.md", "sha256": "真实SHA256"}},
  "evidence": [{"path": "runs/run-one/SUMMARY.json", "sha256": "真实SHA256"}],
  "measurements": [{"method": "真实方法身份", "task": "实际来源及划分", "metric": "预定主指标", "value": 0.0, "unit": "实际单位", "evidence_index": 0, "pointer": "/metrics/primary"}],
  "finding": "实际完整结果及范围，不只报告赢家",
  "claim_impact": "支持、削弱或尚不能判定哪些主张",
  "next_action": {"state": "proposed", "description": "下一项有区分力的比较"},
  "review": {"status": "pending"}
}
```

`kind`区分`main_result`、`diagnostic`、`engineering`及`unmapped`。主结果必须绑定主表版本和摘要中的真实数值；每个数值通过JSON pointer与源摘要核对。诊断只在绑定主张或主表时计为关键线索，工程检查另列。正、零、负、失败和未知均保留。

来源验收后用`review.status=accepted`，记录`reviewer`及`reviewed_at`，并提高修订号。这个状态是执行助手的验收声明；系统核对引用、路径、SHA和数值，不代替科研判断，不代表独立复制、会议录用或科学门晋升。来源变化或缺失会使旧投影失效，旧值不得继续显示为可用主结果。

同一run已有有效主表/关键线索收据后，自动终态的待验收通知从日常展示合并掉，原通知仍保存在收据历史中；证据失效时通知可以重新出现。登记的旧状态缺失不阻断其他run；临时写入失败会重试。无法辨认损坏收据所属事件时，该项目暂不展示有效数值；全局观察器故障也撤回缓存的有效资格，修复后重新核验。

## 可视化与职责边界

研究进展页提供主表证据、关键线索、待验收/映射/复核及失败状态。实验工作台沿用原有项目卡片，在卡片内折叠显示最新更新，不再在顶部重复列流程、统计或项目列表；同版数值表、主张影响、下一判别和来源指纹嵌入课题已有的项目进度/实验结果内容。无新增收据时不额外占用卡片空间，不能从无收据推断实验没有运行。

收据与缓存是结果台账的展示投影，不覆盖源主表、简报或科学计划。下一步即使写“已批准”或“已排队”，观察器也不启动该任务。纯问询只读取已有投影；需要实质改变研究设计时回到论文迭代流程，普通补数不自动触发全文审稿。

平台服务未运行时，收据仍留在项目目录，服务恢复后接续导入；网页不会冒充跨会话的科研助手。可用`scan`进行一次扫描、`status`读取索引；`GET /api/experiment-sync`是只读接口，没有对应网页写入或执行接口。

## 运行与容量

单项目收据目录最多2000个文件；到达上限时明确拒绝新增或显示容量错误，不静默截断。保留历史后由维护者显式归档和调整接入，不自动删除科研证据。缓存索引保留修订历史并单独维护当前投影；撤销项目登记或改变登记根后，旧事件不继续由API返回。自动终态通知也写入本地收据，缓存删除后可以重建；初次来源变更检测会重新建立基线。
