# 逐条意见台账与可视化

## 覆盖单位

先枚举原文里的W/F/I/M以及未编号问题。原编号和整理编号分别注明；重复反馈保留独立原文入口、通过related_ids关联，不当作额外独立科学问题。记录原文所在文件、段落/行号、语言和SHA。仅供流程通知的内容不算新review。

为一个复合意见保留一个父条目，内部parts列出每个实际子问，例如“原始端点、校准split、图像重叠”应有三个独立状态，而非只给父项贴绿色。细节要求可合并答复，不可遗漏核查。原文信息缺失时标source_incomplete。

推荐结构（字段可适配既有项目，不能为了格式重写旧事实源）：

```json
{
  "id": "reviewer-a-F1",
  "reviewer_id": "reviewer-a",
  "code": "F1",
  "numbering": "original",
  "source_key": "Example.reviews",
  "source_locator": "Reviewer A / Feedback / first paragraph",
  "source_sha256": "bound-at-import",
  "original_text": "Verbatim reviewer request",
  "related_ids": ["reviewer-a-W2"],
  "parts": [{"id": "F1-data", "request": "Actual subquestion", "state": "partial", "evidence_ids": ["control-data"], "missing": "Unresolved condition"}],
  "strategy": "Direct response scope and relevant support",
  "public_answer_basis": "Facts appropriate to answer this exact request",
  "internal_note": "Audit details not automatically included in the response",
  "next_action": "Existing-source check or writing; execution authority recorded separately"
}
```

证据节点保存id、标题、source_key、locator、SHA、证据性质（提交稿/历史日志/缓存核查/后续纠错/待查文献）、可支持和不支持的范围。链接必须引用登记来源，未知证据不能伪造节点或引用不存在文件。

状态：verified（该子问所需事实已核）、partial（有依据仍缺一部分）、missing（当前无所需实测）、needs_check（来源/解释尚待核）、editorial（有编辑策略但尚未改稿）、source_incomplete（原文缺失）。verified不表示reviewer已接受，更不表示全文科学门通过。

## 可视化验收

- 从任一reviewer能看见其全部原意见代码、状态及子问覆盖；选中意见后策略和证据同时变化。
- 重复反馈互链；未映射和未解决可单独筛选，不能通过筛选隐藏缺口而称全覆盖。
- 跨reviewer复用证据，但每条意见保留独立策略；内部审计与正式回复范围明确分开。
- 状态色有文字含义，键盘/手机可操作；原文可展开，证据可定位到登记来源，不能只展示标题。
- 覆盖统计给分母及含义。条目已登记率、证据完成率、草稿完成率和提交率不可混用。
- UI只读取项目持久台账，结构化数据、页面及内部导出引用同一修订。

逐子问最低合同与跨review优先级见 [evidence-priority.md](evidence-priority.md)。最低门必须有具体标准与来源，不能由父项颜色推断；跨review矩阵点击后应切到对应原意见并保留其独立策略。
