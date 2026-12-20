# 私有记录格式

池路径：默认 `~/.codex/experience-pool/`，或命令的 `--pool`。脚本保存每条 `entries/<id>.json`；`INDEX.md`仅是自动生成的浏览投影，不能作为第二份主数据。脚本每次写入前保留旧版本到 `history/`。跨池迁移须明确处理，不能同时维护两个事实源。

每条至少包含：

```json
{
  "id": "FB-YYYYMMDD-001",
  "recorded_at": "ISO8601",
  "incident_id": "同一失败实例的稳定ID",
  "cluster": "候选共同原因；不同原因不要为凑数强合并",
  "context": "具体任务场景，不是任意编号",
  "title": "短标题",
  "feedback_type": "criticism",
  "sources": [{"kind": "conversation", "locator": "可定位的会话/消息或原话检索锚点", "quote": "用户原话"}],
  "observed_behavior": "用户批评的具体行为",
  "verification": "user_reported",
  "expected_behavior": "用户要的改法",
  "cause_hypothesis": "原因尚未核实则明确标注",
  "scope": "适用对象及边界",
  "non_applicable": "至少一个不能套用的情境",
  "target_skills": ["目标skill名"],
  "status": "collecting",
  "rule_check": {"state": "not_checked", "sources": []},
  "update_ids": [],
  "outcome": {"state": "not_observed", "evidence": []}
}
```

- `feedback_type`：`criticism` / `preference` / `question` / `self_observation`。
- `verification`：`user_reported` / `artifact_verified` / `hypothesis`。记录用户反馈真实存在与确认其推断正确是两件事。
- `status`：`recorded` / `collecting` / `covered` / `ready` / `applied_pending_validation` / `validated` / `superseded` / `not_applicable`。`validated`只表示此次修改验收通过；实际效果另记`outcome`。
- 重复来源可追加到`sources`，不新增`incident_id`。已覆盖条目仍可成为背景证据，但不能仅靠它们的数量触发重复更新。已证错误的推断标注原因和更正，不悄悄删除原用户反馈。
- `superseded`须增加`superseded_by`或解释新的生效指令；不要把范围不同的偏好误判为冲突。
- 不能获得消息ID/准确发生时间时直说；`recorded_at`是入池时间，不冒充事件时间。对话原话是有效定位锚点，不伪造链接。

`updates/<ID>/receipt.json`至少记录：触发条目ID、独立事件/场景、门槛与例外、目标文件、改前/后SHA、备份位置、改动摘要、验证方法/结果、实际效果状态。历史更新只能绑定当前可核产物，未知改前SHA留null；状态标`historical_verified`，不称本轮刚完成。

用户明确要求实施的 SciTaste 优化在原记录增加 `"sync_policy": "scitaste_direct"`，保留原话、对应技能、可验证改动与不适用范围。普通反馈省略此字段。初筛单列本轮需同步或待验证的 ID，仍按真实事件计数。完成更新并验证后填 validated，已等价覆盖且核实的填 covered。不要用关键词猜测用户是否要求实施。

## 命令

```bash
python scripts/pool.py put --file /tmp/feedback.json
python scripts/pool.py report --write-index
python scripts/pool.py report --cluster some-cluster
python scripts/pool.py --pool /tmp/isolated-pool put --file /tmp/test-feedback.json
```

编辑已有条目时先读其当前SHA，再用`put --expected-sha`；脚本拒绝盲覆盖并保留历史。脚本只给出按独立事件/场景计数的初筛结果，因果解释、规则缺口及是否更新仍由执行助手依SKILL.md审查。一个成熟聚类更新后，应把覆盖的相关条目关联同一更新回执；不能把相同反馈重新标成新候选。
