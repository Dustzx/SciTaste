# 版本交接协议

工具仅使用 Python 标准库和项目本地 SQLite。`--root` 必须是原项目真实目录，`--store` 默认 `platform/collaboration`；其他项目可显式指定既有协作目录。初始化第一项 lane 为需求/决策发布角色。所有变更在 SQLite `BEGIN IMMEDIATE` 内完成；摘要在同一写锁下替换，避免旧导出覆盖新版本。只读来源检测不改原事实源。

```bash
python /path/to/skill/scripts/collab.py --root /project init --project-id example --lanes main data
python /path/to/skill/scripts/collab.py --root /project join --lane data --owner current-session
python /path/to/skill/scripts/collab.py --root /project check
python /path/to/skill/scripts/collab.py --root /project bind --path docs/PLAN.md --section '## Current task'
```

主窗口自行 join main；非主窗口不能发布 need/decision。无 Codex 会话 ID 时明确用本地标签，不冒充真实聊天身份。owner 是合作式归属检查，不是同一操作系统用户之间的安全认证。初始化不覆写已存在配置，角色无自动过期接管。

发布 JSON 结构如下，refs 用 bind 返回的对象；修改来源前后要核实摘要仍成立。section 必须是完整 Markdown 标题且唯一；pointer 使用 JSON Pointer。只有选中片段的 SHA 决定语义失效，file_sha256 保留获取时文件版本，片段未变时全文 SHA 可不同。不要同时指定两种选择器。

```json
{
  "topic": "dataset-contract",
  "kind": "proposal",
  "title": "数据资格变更建议",
  "summary": "从单帖计数转为参与者双方可见历史；以下是观察到的变化，等待主线确认。",
  "recipients": ["main"],
  "basis": [],
  "refs": [{"path":"docs/PLAN.md","section":"## Current task","sha256":"由 bind 生成","file_sha256":"由 bind 生成"}],
  "acceptance": ["说明缺失曝光如何收窄任务"],
  "next_action": "主窗口核来源后确认需求版本"
}
```

kind 为 need/proposal/finding/delivery/decision。summary 最多2400字符，整份交接最多24KiB。更新同一 topic 时仅原角色的当前 owner 可用 `--expected <已读取的revision>` 发布；不可用新topic绕开冲突。新话题 expected=0。delivery 的 basis 为 `[{"topic":"authoritative-need","revision":2}]`，发布时核当前来源和依赖。每次需求更新都使旧 basis 的材料待重审，即使旧产物本身仍可复用。

```bash
python /path/to/skill/scripts/collab.py --root /project publish --lane data --file delivery.json --expected 0
python /path/to/skill/scripts/collab.py --root /project ack --lane main --topic dataset-contract --revision 1 --disposition seen
```

owner 默认取 CODEX_THREAD_ID；无环境值时显式传入自己的标签。签收不改变 topic 内容；新 revision 要重新签收。`adopted` 说明接收方实际采用，仍需由其维护原计划/状态；不会自动修改模型、数据源、计划或授权。

共享路径支持文件或目录前缀。认领和重叠检查同事务执行，资源不因标签不同而可双重认领。只对具体文件记录内容基线；目录范围用于排他协调，不能当目录树完整性校验。

```bash
python /path/to/skill/scripts/collab.py --root /project claim --lane data --task source-view --paths src/data.js docs/DATA.md --basis basis.json
python /path/to/skill/scripts/collab.py --root /project guard --lane data --task source-view
# guard 是修改前的检查；修改后原始基线自然会变化，不能将其解释为无并发覆盖证明。
python /path/to/skill/scripts/collab.py --root /project release --lane data --task source-view --note '已按交付记录合入；或取消原因'
```

`check`/`refresh` 输出最新摘要、每条绑定来源/依赖变化、当前版本回执和未读角色；同时导出 BRIEF.md 与 snapshot.json。ledger.sqlite 为唯一交接事实源，其余文件都是可重建投影。原数据与实验状态仍在项目原位置。不要在 need 中引用会被本工具自己反复刷新而循环失效的 BRIEF/snapshot。

自动刷新可用项目本地文件监听或 systemd.path；只监听已明确绑定的计划/需求/证据文件，不能递归扫描全部聊天、凭据和其他项目。事件只标变化，窗口在有意义边界 check 并理解变化。未采用该入口的旧窗口不会被技术强制暂停，未签收保持未签收。

角色交接由当前 owner 使用 `handoff --lane <角色> --to-owner <对方会话ID> --note <原因>` 明确转交；先处置该角色活动路径认领。不存在按超时自动接管。changes_requested 会使当前交接待修订，发布新 revision 后才能继续依赖。

日常用 `inbox --lane data` 获取角色相关待办、当前 need 版本和己方交付的回执摘要；已签收需求只列版本与下一动作。新事项用 `show --topic main-data-need` 查看完整当前记录及来源，再执行 ack。inbox 不隐式签收、采用或清除待重审；check 保留完整快照用于诊断。项目配置监听器时，新增绑定来源也须进入监听清单，避免只监控初始化时的路径；窗口边界检查仍会重新核所有来源。
