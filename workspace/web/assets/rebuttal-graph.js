/* Source-bound opinion graph. Selection is local UI state, never an evidence verdict. */
window.RebuttalGraph = (() => {
  const e = value => String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const labels={verified:'事实已核',partial:'部分有据',missing:'所需证据缺失',needs_check:'待核',editorial:'编辑待办',source_incomplete:'原文待补'};
  const kinds={weakness:'Weakness',feedback:'明确追问',suggestion:'建议',minor:'Minor'};
  const stateByProject=new Map(); let current=null;
  const short=(s,n=24)=>String(s??'').length>n?String(s).slice(0,n)+'…':String(s??'');
  function context(p) {
    let ui=stateByProject.get(p.project_id);
    if(!ui){ui={reviewer:p.rebuttal.reviewers[0]?.id,issue:null,evidence:null,part:null,filter:'all',category:'all',search:'',task:null,allTasks:false};stateByProject.set(p.project_id,ui);}
    return {p,map:p.rebuttal.issue_map,ui};
  }
  function filtered(c) {
    const {map,ui}=c,needle=ui.search.toLowerCase();
    return map.items.filter(i=>i.reviewer_id===ui.reviewer&&(ui.filter==='all'||(ui.filter==='minimum-open'?c.map.planning?.items[i.id]?.minimum_state!=='ready':ui.filter==='minimum-ready'?c.map.planning?.items[i.id]?.minimum_state==='ready':ui.filter==='collected'?c.map.planning?.items[i.id]?.collection==='complete':ui.filter==='open'?i.state!=='verified':i.state===ui.filter))&&(ui.category==='all'||i.category===ui.category)&&(!needle||(i.code+' '+i.title+' '+i.original_text+' '+i.translation).toLowerCase().includes(needle)));
  }
  function selected(c) {
    const visible=filtered(c);
    return visible.find(i=>i.id===c.ui.issue)||visible[0]||null;
  }
  function badge(state){return `<span class="rg-status" data-state="${e(state)}">${e(labels[state]||state)}</span>`;}
  const minimumLabels={ready:'最低证据就绪',ready_limited:'限定回复有据',partial:'最低证据未齐',missing:'最低证据缺失',needs_check:'来源待复核',editorial:'编辑方案待备',source_incomplete:'原文待补'};
  const minimumBadge=state=>`<span class="rg-minimum" data-minimum="${e(state)}">${e(minimumLabels[state]||state)}</span>`;
  const evidenceIds=item=>[...new Set(item.parts.flatMap(p=>[...p.evidence_ids,...(p.minimum_response?.evidence_ids||[])]))];
  const assessment=(c,item)=>c.map.planning?.items[item.id];
  function readiness(c,item) {
    const a=assessment(c,item);if(!a)return '';
    const collection={complete:'所需证据已收齐',incomplete:'完整证据仍待补',editorial:'编辑项 · 科学证据不适用',needs_check:'来源变化 · 需复核'};
    return `<div class="rg-readiness" data-collection="${e(a.collection)}"><div><span>完整问题证据</span><b>${e(collection[a.collection])}</b></div><div><span>最低回复证据</span><b>${a.minimum_ready} / ${a.minimum_total} 个必要子问</b>${minimumBadge(a.minimum_state==='ready'&&a.limited?'ready_limited':a.minimum_state)}</div><p>最低门与完整实证分开；限定回复不会将缺失实验变为已完成。${a.limited?`${a.limited} 项仅支持明确限定的答复。`:''}</p></div>`;
  }
  function taskLinks(c,t) {
    return Object.entries(t.reviewers).map(([rid,r])=>`<div class="rg-task-review"><b>${e(rid)}</b>${r.item_ids.map(id=>{const i=c.map.items.find(i=>i.id===id);return `<button type="button" data-rg-issue="${e(id)}" data-minimum="${r.ready?'ready':'partial'}">${e(i.code)}</button>`;}).join('')}</div>`).join('');
  }
  function planning(c) {
    const p=c.map.planning;if(!p)return '';
    const chosen=p.tasks.find(t=>t.id===c.ui.task);
    const rank=new Map(p.queue.map((t,n)=>[t.id,n]));
    const shared=p.tasks.filter(t=>Object.keys(t.reviewers).length>1).sort((a,b)=>(rank.get(a.id)??999)-(rank.get(b.id)??999));
    const tasks=c.ui.allTasks?[...p.tasks].sort((a,b)=>(rank.get(a.id)??999)-(rank.get(b.id)??999)):shared.slice(0,10);
    return `<div class="rg-planning"><div class="rg-plan-heading"><div><h3>最低回复覆盖与共享补证</h3><p>${p.minimum_parts_ready} / ${p.minimum_parts_total} 个必要子问达到最低证据门 · ${p.minimum_items_ready} / ${c.map.items.length} 条意见最低证据就绪</p></div><span class="rg-plan-mode">建议排序 · 不自动执行</span></div><div class="rg-plan-columns"><section class="rg-shared"><div class="rg-detail-title"><h4>跨 Reviewer 证据矩阵</h4><button class="button button-small" type="button" data-rg-all-tasks>${c.ui.allTasks?'收起 · 只看共享前10项':`展开全部 ${p.tasks.length} 项`}</button></div><p class="rg-note">同一证据可支撑不同问题，策略分别保留。点击单元格跳转原意见；绿=最低证据有据，橙=待补，灰=仅关联背景。</p><div class="rg-matrix-scroll"><table class="rg-matrix"><thead><tr><th>共享证据任务</th>${c.p.rebuttal.reviewers.map(r=>`<th>${e(r.id)}<small>${e(r.rating??'?')} 分 / C${e(r.confidence??'?')}</small></th>`).join('')}</tr></thead><tbody>${tasks.map(t=>`<tr data-active="${t.id===c.ui.task}"><th><button type="button" data-rg-task="${e(t.id)}">${e(t.title)}</button><small>${t.minimum_ready}/${t.minimum_total} 最低子问就绪${t.collection_complete?' · 证据齐备':''}</small></th>${c.p.rebuttal.reviewers.map(r=>{const cell=t.reviewers[r.id];return `<td data-cell-state="${!cell?'none':cell.pending?'pending':cell.ready?'ready':'context'}">${cell?cell.item_ids.map(id=>{const i=c.map.items.find(x=>x.id===id);return `<button type="button" data-rg-issue="${e(id)}" title="${e(i.title)}">${e(i.code)}</button>`;}).join(''):'·'}</td>`;}).join('')}</tr>`).join('')}</tbody></table></div></section><section class="rg-queue"><h4>先补哪些证据</h4><p class="rg-note">先让所有人工review在本轮获得补证关注，再进入下一轮；一项共享任务只计每位review一次。覆盖行动不等于证据已到位。</p><div class="rg-queue-list">${p.queue.slice(0,6).map((t,n)=>`<button type="button" data-rg-task="${e(t.id)}" data-active="${t.id===c.ui.task}"><span class="rg-queue-rank">${n+1}</span><span><b>${e(t.title)}</b><small>覆盖轮次 ${t.round} · ${e(t.new_human_coverage.length?t.new_human_coverage.join(' / '):'AI或后续补齐')}</small><small>必要子问待补 ${t.pending_parts} · 工作量 ${t.effort}/5 · 权重值 ${t.priority_value}</small></span></button>`).join('')||'<p class="rg-note">所有已登记最低门均具备依据；完整实证加强另行决策。</p>'}</div><details class="rg-weight-policy"><summary>分数、confidence与排序依据</summary><p>${e(p.policy.rating_basis)}</p><p>${e(p.policy.confidence_basis)}</p><p>${e(p.policy.unknown_basis)}</p><p>${e(p.policy.formula)}</p><p>工作量为人工粗估，非运行时间；必要事实错误与完整性问题不因评分被忽略。</p></details></section></div>${chosen?`<section class="rg-task-focus" data-rg-task-detail="${e(chosen.id)}"><div class="rg-detail-title"><h4>${e(chosen.title)} · 最低证据要求</h4><span>${rank.has(chosen.id)?`建议顺位 ${rank.get(chosen.id)+1} · `:''}${chosen.pending_parts} 个必要子问待补</span></div><p>${e(chosen.criterion)}</p><div class="rg-task-links">${taskLinks(c,chosen)}</div><details><summary>建议动作与可解释权重</summary><p>${e(chosen.next_action)}</p><p>${e(chosen.effort_basis)}</p><p>${chosen.contributions.map(v=>`${e(v.reviewer_id)}：影响${v.impact} × 评分/置信权重${v.weight} × (1+缺口${v.deficit}) = ${v.value}`).join('；')||'此任务最低门已过；进一步实验属于加强证据，不能因仍有科学缺口自动启动。'}</p></details></section>`:''}<details class="rg-strengthening"><summary>最低门已过后的加强层 · 不与待补最低证据混排</summary><div class="rg-strengthening-list">${p.tasks.filter(t=>t.state==='minimum_ready').map(t=>`<button type="button" data-rg-task="${e(t.id)}">${e(t.title)}<small>${t.collection_complete?'相关证据齐备':'最低有据 · 完整实证边界仍保留'}</small></button>`).join('')}</div></details></div>`;
  }
  function crosslinks(c,item) {
    const p=c.map.planning;if(!p)return '';
    const tids=new Set(item.parts.flatMap(v=>v.minimum_response?.task_ids||[]));
    const linked=p.tasks.filter(t=>tids.has(t.id)&&Object.keys(t.reviewers).some(r=>r!==item.reviewer_id));
    return linked.length?`<section class="rg-crosslinks"><h4>其他 Reviewer 的关联问题</h4><p class="rg-note">按同一证据需求联动；不代表意见等同，也不共享回复措辞。</p>${linked.map(t=>`<div><button type="button" class="rg-cross-title" data-rg-task="${e(t.id)}">${e(t.title)}</button>${Object.entries(t.reviewers).filter(([rid])=>rid!==item.reviewer_id).map(([rid,r])=>r.item_ids.map(id=>{const i=c.map.items.find(v=>v.id===id);return `<button type="button" data-rg-issue="${e(id)}" data-minimum="${assessment(c,i)?.minimum_state}">${e(rid)} ${e(i.code)}</button>`;}).join('')).join('')}</div>`).join('')}</section>`:'';
  }
  function summary(c) {
    const coverage=c.map.coverage,items=c.map.items,verified=items.filter(i=>i.state==='verified').length;
    return `<div class="rg-summary"><div><b>${coverage.mapped}<small> / ${coverage.expected}</small></b><span>原意见已映射</span></div><span class="rg-summary-arrow" aria-hidden="true">→</span><div><b>${coverage.parts}</b><span>实际子问已拆解</span></div><span class="rg-summary-arrow" aria-hidden="true">→</span><div><b>${verified}</b><span>条目所需事实已核</span></div><div class="rg-summary-open"><b>${items.length-verified}</b><span>仍有缺口 / 编辑 / 待核</span></div></div><p class="rg-note">W/F重复意见保留入口并互链；计数含追问、建议及minor，不代表独立weakness数。映射完整 ≠ 证据闭环 ≠ 回复已提交。</p>`;
  }
  function tabs(c) {
    return `<div class="rg-reviewers" role="tablist" aria-label="选择审稿人">${c.p.rebuttal.reviewers.map(r=>{
      const entries=c.map.items.filter(i=>i.reviewer_id===r.id),counts={};entries.forEach(i=>counts[i.state]=(counts[i.state]||0)+1);
      return `<button type="button" role="tab" aria-selected="${r.id===c.ui.reviewer}" data-rg-reviewer="${e(r.id)}"><strong>${e(r.label)}</strong>${c.map.planning?`<span class="rg-review-weight">${e(r.rating??'未提供')} 分 · Confidence ${e(r.confidence??'未提供')} · 权重 ${c.map.planning.reviewers[r.id].weight}</span><span class="rg-core-floor">核心最低证据 ${c.map.planning.reviewers[r.id].core_ready}/${c.map.planning.reviewers[r.id].core_total} · 必要子问 ${c.map.planning.reviewers[r.id].minimum_ready}/${c.map.planning.reviewers[r.id].minimum_total}</span>`:''}<span>${entries.length} 条意见 · ${entries.filter(i=>i.state==='verified').length} 条事实已核</span><span class="rg-state-strip" aria-hidden="true">${Object.entries(counts).map(([state,n])=>`<span data-state="${e(state)}">${Array(n).fill('<i></i>').join('')}</span>`).join('')}</span></button>`;
    }).join('')}</div>`;
  }
  function nav(c) {
    const list=filtered(c),sel=selected(c);
    return `<div class="rg-nav"><div class="rg-nav-head"><b>逐条意见</b><span>${list.length} 项</span></div><div class="rg-opinion-grid">${list.map(i=>`<button type="button" data-rg-issue="${e(i.id)}" data-state="${e(i.state)}" aria-pressed="${i.id===sel?.id}" title="${e(i.title+' · '+labels[i.state])}"><b>${e(i.code)}</b><span>${e(short(i.title,17))}</span><small>${e(labels[i.state])}</small>${assessment(c,i)?`<small class="rg-nav-minimum" data-minimum="${assessment(c,i).minimum_state}">最低 ${assessment(c,i).minimum_ready}/${assessment(c,i).minimum_total}</small>`:''}</button>`).join('')||'<p class="rg-note">此筛选下没有意见；可清除筛选。</p>'}</div></div>`;
  }
  function svg(c,item) {
    const ids=evidenceIds(item),nodes=ids.map(id=>c.map.evidence.find(v=>v.id===id));
    const height=Math.max(190,nodes.length*64+24),middle=height/2;
    return `<div class="rg-chart-scroll"><svg class="rg-chart" viewBox="0 0 780 ${height}" role="img" aria-label="${e(item.code)} 审稿意见到回复策略和 ${nodes.length} 项证据的关联图"><defs><marker id="rg-arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z"/></marker></defs><path class="rg-edge" d="M185,${middle} C220,${middle} 220,${middle} 255,${middle}" marker-end="url(#rg-arrow)"/><g class="rg-source-node"><rect x="8" y="${middle-41}" width="177" height="82" rx="10"/><text x="22" y="${middle-17}">${e(item.reviewer_id)} · ${e(item.code)}</text><text class="rg-svg-small" x="22" y="${middle+5}">${e(short(item.title,12))}</text><text class="rg-svg-small" x="22" y="${middle+24}">原评语 · ${item.parts.length} 个子问</text></g><g class="rg-strategy-node"><rect x="255" y="${middle-41}" width="190" height="82" rx="10"/><text x="271" y="${middle-17}">回复策略</text><text class="rg-svg-small" x="271" y="${middle+5}">直接回答实际问题</text><text class="rg-svg-small" x="271" y="${middle+24}">限定事实与正式回复范围</text></g>${nodes.map((node,n)=>{
      const y=12+n*64+27,active=node.id===c.ui.evidence;
      return `<path class="rg-edge" data-state="${e(node.state)}" d="M445,${middle} C500,${middle} 500,${y} 553,${y}" marker-end="url(#rg-arrow)"/><g class="rg-evidence-node" data-rg-evidence="${e(node.id)}" data-state="${e(node.state)}" data-active="${active}" role="button" tabindex="0" aria-label="查看证据：${e(node.title)}，${e(labels[node.state])}"><title>${e(node.title+' · '+labels[node.state])}</title><rect x="553" y="${y-26}" width="218" height="54" rx="8"/><text x="567" y="${y-5}">${e(short(node.title,16))}</text><text class="rg-svg-small" x="567" y="${y+15}">${e(labels[node.state])} · 点击定位来源</text></g>`;
    }).join('')}</svg></div>`;
  }
  function evidenceDetail(c,item) {
    const ids=evidenceIds(item);
    if(!ids.includes(c.ui.evidence))c.ui.evidence=ids[0];
    const node=c.map.evidence.find(n=>n.id===c.ui.evidence);
    if(!node)return '';
    const inventory=node.candidate_inventory;
    const candidates=inventory?`<div class="rg-candidate-inventory"><h4>这批候选是什么 · 共 ${e(inventory.total)} 条</h4><div>${inventory.groups.map(g=>`<span><b>${e(g.count)}</b>${e(g.name)}</span>`).join('')}</div><p>${e(inventory.selection)}</p><p><b>保存字段：</b>${e(inventory.fields)}</p><p><b>核验状态：</b>${e(inventory.verification)}</p><p class="rg-limit">${e(inventory.limitation)}</p></div>`:'';
    const source=node.artifact_id?`<a class="button button-small" href="/api/research/rebuttal/artifact?${e(new URLSearchParams({project:c.p.project_id,artifact:node.artifact_id}).toString())}" target="_blank" rel="noopener">查看冻结提交件</a>`:`<button class="button button-small" data-progress-source="${e(node.source_key)}">打开登记证据</button>`;
    return `<section class="rg-evidence-detail" data-rg-evidence-detail="${e(node.id)}"><div class="rg-detail-title"><h4>${e(node.title)}</h4>${badge(node.state)}</div>${candidates}<p><b>可回答：</b>${e(node.answer_basis)}</p><p class="rg-limit"><b>范围与未决：</b>${e(node.limits)}</p><dl><dt>具体位置</dt><dd>${e(node.locator)}</dd><dt>证据身份</dt><dd>${e(node.kind)}</dd><dt>来源SHA</dt><dd><code>${e(node.source_sha256)}</code></dd></dl>${source}${node.internal_note?`<details class="rg-internal"><summary>内部依据 · 不自动写入正式回复</summary><p>${e(node.internal_note)}</p></details>`:''}</section>`;
  }
  function inspector(c) {
    const item=selected(c);if(!item)return '<div class="rg-empty">请更换审稿人或清除筛选。</div>';
    c.ui.issue=item.id;
    const ev=evidenceDetail(c,item);
    const related=(item.related_ids||[]).map(id=>c.map.items.find(i=>i.id===id)).filter(Boolean);
    return `<div class="rg-inspector"><div class="rg-selected-head"><div><span class="rg-kicker">${e(kinds[item.category])} · ${e(item.code)} · ${item.numbering==='original'?'原始编号':'整理者编号'}</span><h3>${e(item.title)}</h3></div>${badge(item.state)}</div>${readiness(c,item)}<div class="rg-original"><p>${e(short(item.original_text,270))}</p><details><summary>完整原评语与中文 · 来源第 ${e(item.source_line_1based)} 行</summary><h4>English original</h4><pre>${e(item.original_text)}</pre><h4>中文整理</h4><pre>${e(item.translation)}</pre><button class="button button-small" data-progress-source="${e(item.source_key)}">原评语来源</button></details></div>${svg(c,item)}${crosslinks(c,item)}<div class="rg-detail-grid"><section class="rg-strategy-detail"><div class="rg-detail-title"><h4>这条怎么回应</h4><button type="button" class="button button-small" data-rg-draft="${e(item.reviewer_id)}">进入此review回复 ↓</button></div><p>${e(item.strategy)}</p><details><summary>已有事实，可供组织回复</summary><p>${e(item.public_answer_basis)}</p></details><div class="rg-subquestions"><h4>子问题逐项核查</h4>${item.parts.map(part=>`<button type="button" data-rg-part="${e(part.id)}" data-state="${e(part.state)}" aria-pressed="${part.id===c.ui.part}"><span>${e(part.request)}</span><span class="rg-part-badges">${badge(part.state)}${assessment(c,item)?minimumBadge(assessment(c,item).parts.find(p=>p.id===part.id).state):''}${part.minimum_response?.required===false?'<small>关联背景 · 非当前review必答</small>':''}</span></button>`).join('')}</div>${c.ui.part?`<p class="rg-note">${e(item.parts.find(p=>p.id===c.ui.part)?.missing || '')}</p>${assessment(c,item)?(()=>{const m=assessment(c,item).parts.find(p=>p.id===c.ui.part);return `<div class="rg-minimum-contract"><b>最低回复证据合同</b>${minimumBadge(m.state)}<p>${e(m.criterion)}</p><p>已有依据：${e(m.basis)}</p><p>仍缺：${e(m.gap||'无额外最低证据缺口')}</p>${m.qualification?`<p class="rg-limit">限定：${e(m.qualification)}</p>`:''}</div>`;})():''}`:''}${related.length?`<div class="rg-related"><span>直接关联追问：</span>${related.map(i=>`<button type="button" data-rg-issue="${e(i.id)}">${e(i.reviewer_id)} ${e(i.code)}</button>`).join('')}</div>`:''}<details class="rg-internal"><summary>内部核查与下一步 · 不直接对外披露</summary><p>${e(item.internal_note)}</p><p>${e(item.next_action)}</p></details></section>${ev}</div></div>`;
  }
  function body(c) {
    const stateOptions=[['all','全部状态'],['open','只看仍需处理'],...(c.map.planning?[['minimum-open','最低回复仍缺证据'],['minimum-ready','最低回复证据就绪'],['collected','完整证据已收齐']]:[]),...Object.entries(labels)];
    return `${tabs(c)}${planning(c)}<div class="rg-controls"><label>状态<select data-rg-filter>${stateOptions.map(([v,label])=>`<option value="${v}" ${v===c.ui.filter?'selected':''}>${label}</option>`).join('')}</select></label><label>类型<select data-rg-category><option value="all">全部类型</option>${Object.entries(kinds).map(([v,label])=>`<option value="${v}" ${v===c.ui.category?'selected':''}>${label}</option>`).join('')}</select></label><label class="rg-search">定位意见<input type="search" data-rg-search value="${e(c.ui.search)}" placeholder="编号、关键词或原评语"></label><button class="button button-small" type="button" data-rg-clear>清除筛选</button></div><div class="rg-layout">${nav(c)}${inspector(c)}</div>`;
  }
  function render(p) {
    if(!p.rebuttal.issue_map?.items)return '';
    const c=context(p);current=c;
    const changed=c.map.changed_sources?.length;
    return `<section class="panel rg-panel" data-rg-project="${e(p.project_id)}"><div class="section-head"><div><span class="rg-kicker">REVIEW → RESPONSE → EVIDENCE</span><h2>逐条意见 · 策略与证据联动图</h2></div><a class="button button-small" href="#/skills/research-rebuttal">Rebuttal技能 →</a></div>${summary(c)}${changed?'<p class="rb-warning">部分来源已变更，映射内容需要复核；未将旧依据刷新为新证据。</p>':''}${c.map.coverage.unmapped.length?`<p class="rb-warning">尚未映射：${e(c.map.coverage.unmapped.join('、'))}</p>`:''}<div class="rg-legend">${Object.entries(labels).map(([state,label])=>`<span data-state="${state}"><i></i>${label}</span>`).join('')}</div><div data-rg-body>${body(c)}</div></section>`;
  }
  function redraw(focus) {
    const host=document.querySelector('[data-rg-body]');if(!host||!current)return;
    host.innerHTML=body(current);
    if(focus){const n=host.querySelector(focus);n?.focus({preventScroll:true});if(n?.setSelectionRange)n.setSelectionRange(n.value.length,n.value.length);}
  }
  function act(target) {
    if(!current)return;
    const {ui,map}=current;
    const jump=target.matches('[data-rg-issue]')&&target.closest('.rg-matrix,.rg-task-links,.rg-crosslinks');
    if(target.dataset.rgReviewer){ui.reviewer=target.dataset.rgReviewer;ui.issue=null;ui.evidence=null;ui.part=null;}
    if(target.dataset.rgIssue){const item=map.items.find(i=>i.id===target.dataset.rgIssue);if(!item)return;ui.reviewer=item.reviewer_id;ui.issue=item.id;ui.evidence=null;ui.part=null;ui.filter='all';ui.category='all';ui.search='';}
    if(target.dataset.rgEvidence)ui.evidence=target.dataset.rgEvidence;
    if(target.hasAttribute('data-rg-all-tasks'))ui.allTasks=!ui.allTasks;
    if(target.dataset.rgTask){const t=map.planning?.tasks.find(t=>t.id===target.dataset.rgTask);if(t){ui.task=t.id;const ids=t.reviewers[ui.reviewer]?.item_ids||Object.values(t.reviewers)[0].item_ids;const i=map.items.find(i=>i.id===ids[0]);ui.reviewer=i.reviewer_id;ui.issue=i.id;ui.part=i.parts.find(p=>p.minimum_response?.task_ids.includes(t.id))?.id;ui.evidence=t.evidence_ids.find(id=>evidenceIds(i).includes(id));ui.filter='all';ui.category='all';ui.search='';}}
    if(target.dataset.rgPart){const item=selected(current),part=item?.parts.find(p=>p.id===target.dataset.rgPart);if(part){ui.part=part.id;ui.evidence=part.evidence_ids[0];}}
    if(target.hasAttribute('data-rg-clear')){ui.filter='all';ui.category='all';ui.search='';}
    if(target.dataset.rgDraft){const field=document.getElementById('rb-text-'+target.dataset.rgDraft);if(field){field.closest('[data-rb-slot]').open=true;field.scrollIntoView({block:'center',behavior:'smooth'});field.focus({preventScroll:true});}return;}
    redraw();
    if(jump)document.querySelector('.rg-inspector')?.scrollIntoView({block:'start',behavior:'instant'});
  }
  document.addEventListener('click',event=>{const n=event.target.closest('[data-rg-reviewer],[data-rg-issue],[data-rg-evidence],[data-rg-part],[data-rg-clear],[data-rg-draft],[data-rg-task],[data-rg-all-tasks]');if(n){event.preventDefault();act(n);}});
  document.addEventListener('keydown',event=>{if(['Enter',' '].includes(event.key)&&event.target.matches('[data-rg-evidence]')){event.preventDefault();act(event.target);}});
  document.addEventListener('change',event=>{
    if(!current)return;
    if(event.target.matches('[data-rg-filter]')){current.ui.filter=event.target.value;current.ui.issue=null;current.ui.part=null;redraw('[data-rg-filter]');}
    if(event.target.matches('[data-rg-category]')){current.ui.category=event.target.value;current.ui.issue=null;current.ui.part=null;redraw('[data-rg-category]');}
  });
  document.addEventListener('input',event=>{if(current&&event.target.matches('[data-rg-search]')){current.ui.search=event.target.value;current.ui.issue=null;current.ui.part=null;redraw('[data-rg-search]');}});
  return {render};
})();
