/* Local author-response workspace. This UI never posts to a conference system. */
window.ResearchRebuttal = (() => {
  const e = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
  const links = text => /https?:\/\/|www\.|\b(?:[a-z0-9-]+\.)+(?:com|org|net|io|ai|edu|cn|uk)\b|doi:\s*10\.|href\s*=/i.test(text);
  const stored = key => { try { return JSON.parse(localStorage.getItem(key) || 'null'); } catch (_) { return null; } };
  function draftKey(p, id) {
    const artifacts = (p.rebuttal.artifacts || []).map(a => a.sha256).join(':');
    return `scitaste:rebuttal:${p.project_id}:${id}:${artifacts}`;
  }
  function workingMaterial(r, limit) {
    const material = r.working_response_material;
    if (typeof material?.text !== 'string' || !material.text.trim()) return '';
    const count = material.text.length;
    return `<details class="rb-original rb-source-material" data-rb-source-material><summary>来源工作稿 · ${e(count)}${limit ? ` / ${e(limit)}` : ''} 字符 · 点击核对</summary><p class="rb-note">本地整理的工作素材，不覆盖下方浏览器草稿，不表示已提交；使用前核对当前证据与会议规则。${limit && count > limit ? '此版本超出当前字符上限，需压缩。' : ''}</p><pre>${e(material.text)}</pre>${material.source_key ? `<button class="button button-small" type="button" data-progress-source="${e(material.source_key)}">核对来源</button>` : ''}</details>`;
  }
  function slot(p, r, confidential = false) {
    const w = p.rebuttal, limit = confidential ? w.rules.confidential_character_limit : w.rules.response_character_limit;
    const key = draftKey(p, r.id), saved = stored(key);
    const value = saved?.text ?? r.response ?? '';
    return `<details class="rb-review" data-rb-slot="${e(r.id)}" ${!confidential && r === w.reviewers[0] ? 'open' : ''}><summary><span><strong>${e(r.label)}</strong><small>${e(confidential ? '仅给 SPC / AC；邮件未规定此栏字符上限' : r.kind === 'ai' ? 'AI review · 独立入口待表单核对' : `评分 ${r.rating ?? '未知'} · 置信度 ${r.confidence ?? '未知'}`)}</small></span><span class="tag">${value ? '浏览器草稿' : '尚未起草'} · 未核提交</span></summary><div class="rb-review-body">${r.summary ? `<p>${e(r.summary)}</p>` : ''}${r.evidence_update?`<p class="rb-note">本轮证据：${e(r.evidence_update)}</p>`:''}${!confidential ? workingMaterial(r, limit) : ''}${!confidential ? `<details class="rb-original"><summary>审稿原文与中文整理</summary><h3>English original</h3><pre>${e(r.review_english)}</pre><h3>中文整理</h3><pre>${e(r.review_chinese)}</pre></details><p class="rb-note">相关问题：${(r.concern_ids || []).map(id => `<a href="#rb-concern-${e(id)}" data-rb-jump="${e(id)}">${e(w.concerns.find(c => c.id === id)?.title || id)}</a>`).join(' · ')}</p>` : ''}<label class="rb-editor-label" for="rb-text-${e(r.id)}">${confidential ? '保密评论工作稿' : '本 review 的一条完整回复'}${limit ? ` · 上限 ${e(limit)} 字符` : ' · 上限待表单核对'}</label><textarea id="rb-text-${e(r.id)}" data-rb-text data-rb-key="${e(key)}" data-rb-limit="${limit ?? ''}" data-rb-id="${e(r.id)}" data-rb-project="${e(p.project_id)}" data-rb-revision="${e(w.workspace_sha256)}" rows="8" spellcheck="true" placeholder="在这里整理回复；本浏览器保存，不会提交OpenReview。">${e(value)}</textarea><div class="rb-editor-foot"><span data-rb-count></span><button class="button button-small" type="button" data-rb-download>下载此条工作稿 TXT</button></div><p data-rb-validation role="status"></p>${saved?.revision && saved.revision !== w.workspace_sha256 ? '<p class="rb-warning">来源快照已更新，请复核这份浏览器旧草稿。</p>' : ''}</div></details>`;
  }
  function evidenceCases(w) {
    const gallery = w.evidence_cases;
    if (!gallery?.cases?.length) return '';
    const localImage = value => /^\/assets\/rebuttal-cases\/[A-Za-z0-9_./-]+\.(?:png|jpg|jpeg|webp)$/.test(value || '') && !value.includes('..');
    return `<details class="panel rb-cases" data-rb-cases><summary><strong>${e(gallery.title || '真实案例核查')}</strong><span>${gallery.cases.length} 条 · 点击展开图像与核验结论</span></summary><p class="rb-note">${e(gallery.summary)}</p><div class="rb-case-grid">${gallery.cases.map(c => `<article data-rb-case="${e(c.case_id)}"><header><b>${e(c.case_id)}</b><span class="tag">${e(c.audit_title)}</span></header>${localImage(c.image_url) ? `<a href="${e(c.image_url)}" target="_blank" rel="noopener"><img src="${e(c.image_url)}" alt="${e(c.case_id)} 原输入检查图" loading="lazy"></a>` : '<p>检查图未接入</p>'}<small>${e(c.inspection_transform)}</small><p><b>问题</b> ${e(c.question)}</p><div class="rb-case-answer"><span>参考答案 <b>${e(c.gt_answer)}</b></span><span>原评分 <b>${c.correct === false ? '判错' : '见来源'}</b></span></div><p><b>视觉核查</b> ${e(c.observation)}</p><p class="rb-note">${e(c.limits)}</p><details><summary>完整模型输出与来源身份</summary><pre>${e(c.prediction)}</pre><p>${e(c.image)}</p><code>检查图 SHA256 ${e(c.inspection_sha256)}</code></details></article>`).join('')}</div>${gallery.source_key ? `<button class="button button-small" data-progress-source="${e(gallery.source_key)}">核查回执与保留边界</button>` : ''}</details>`;
  }
  function evidenceFigure(record) {
    const url = record.figure_url;
    if (!/^\/assets\/rebuttal-figures\/[A-Za-z0-9_./-]+\.(?:png|jpg|svg|webp)$/.test(url || '') || url.includes('..')) return '';
    return `<figure class="rb-evidence-figure"><img src="${e(url)}" alt="${e(record.figure_caption || record.title)}" loading="lazy"><figcaption class="rb-note">${e(record.figure_caption || '')}</figcaption></figure>`;
  }
  function evidenceUpdates(w) {
    if (!w.latest_update && !w.evidence_updates?.length) return '';
    const table = record => !record ? '' : `<section class="panel"><h2>${e(record.title)}</h2>${evidenceFigure(record)}<div class="table-wrap"><table class="research-table"><thead><tr>${record.columns.map(c=>`<th scope="col">${e(c)}</th>`).join('')}</tr></thead><tbody>${record.rows.map(row=>`<tr>${row.map(cell=>`<td>${e(cell)}</td>`).join('')}</tr>`).join('')}</tbody></table></div><p class="rb-note">${e(record.note)}</p>${record.source_key?`<button class="button button-small" data-progress-source="${e(record.source_key)}">核查回执</button>`:''}</section>`;
    return `<section class="panel rb-update-panel" data-rb-evidence-update><h2>${e(w.latest_update?.title || '证据核查更新')}</h2><p>${e(w.latest_update?.summary || '')}</p><p class="rb-note">${e(w.latest_update?.main_table_note || '')}</p><p class="rb-note">本次同步 ${e(w.latest_update?.checked_at || w.reviewed_at)} · 原回执采集 ${e(w.latest_update?.source_collected_at || '见原来源')}</p><div class="rb-concerns">${(w.evidence_updates || []).map(item=>`<article><h3>${e(item.title)}</h3><p><b>${e(item.status)}</b></p><p>${e(item.summary)}</p><button class="button button-small" data-progress-source="${e(item.source_key)}">查看证据</button></article>`).join('')}</div></section>${table(w.reporting_corrections)}${table(w.cached_output_summary)}${(w.evidence_tables || []).map(table).join('')}${evidenceCases(w)}`;
  }
  function render(p) {
    const w = p.rebuttal;
    if (!w) return '<section class="panel"><h2>Rebuttal</h2><p>尚未登记当届规则、实际提交件与审稿来源。</p></section>';
    const rules = w.rules;
    return `<section class="rb-workspace" data-rebuttal-project="${e(p.project_id)}"><header class="rb-hero"><div><span>AUTHOR RESPONSE · ${e(w.venue)} ${e(w.venue_year)} · #${e(w.submission_id)}</span><h2>Rebuttal · 作者回复</h2><p>意见 → 证据 → 逐条回复 → 检查 → 人工提交</p></div><div class="rb-deadline"><small>截止 · 北京时间</small><strong>${e(new Date(rules.deadline_aoe).toLocaleString('zh-CN',{timeZone:'Asia/Shanghai',hour12:false}))}</strong><span>AoE ${e(rules.deadline_aoe.replace('T',' ').replace('-12:00',''))}</span><b data-rb-countdown="${e(rules.deadline_aoe)}"></b></div></header><div class="rb-rule-grid"><article><strong>${e(rules.response_character_limit)}</strong><span>字符 / 每条review回复</span></article><article><strong>1 条 / review</strong><span>另可1条SPC/AC保密评论</span></article><article><strong>无外链 · 无附件</strong><span>邮件明确：回复含外链将被拒稿</span></article><article><strong>截止前可编辑</strong><span>表单计数与保密栏上限待核</span></article></div><p class="rb-note">规则依据：${e(rules.basis)}。邮件未说明新实验结果政策，不套用往届规则。本页仅组织资料；实际实验与提交状态以项目记录和真实回执为准。</p>${window.RebuttalGraph?.render(p) || ''}${evidenceUpdates(w)}${w.changed_sources?.length ? '<p class="rb-warning">部分来源已改变，当前展示仍是已整理快照；请重新核对意见与策略。</p>' : ''}<div class="rb-split"><section class="panel"><h2>实际提交件 · 冻结版本</h2><p class="rb-note">以实际提交PDF的原句、表号和页码为准；旧工程与历史归档继续保留。</p>${(w.artifacts || []).map(a => `<div class="rb-artifact"><div><strong>${e(a.title)}</strong><small>${e(a.filename)}</small><code>SHA256 ${e(a.sha256)}</code></div><a class="button button-small" href="/api/research/rebuttal/artifact?${e(new URLSearchParams({project:p.project_id,artifact:a.id}).toString())}" target="_blank" rel="noopener">查看提交PDF</a></div>`).join('')}</section><section class="panel"><h2>本轮工作流</h2><ol class="rb-workflow">${(w.workflow || []).map((step,i) => `<li data-stage="${i < 3 ? 'mapped' : 'pending'}"><b>${i+1}</b><span>${e(step)}<small>${i < 3 ? '已登记资料，仍需逐项核实' : '待推进'}</small></span></li>`).join('')}</ol><p class="rb-note">${e(w.skill_status)}</p></section></div><section class="panel"><div class="section-head"><h2>问题—证据—缺口矩阵</h2><span>${w.concerns.length} 项 · 仅核查/建议</span></div><div class="rb-concerns">${w.concerns.map(c => `<article id="rb-concern-${e(c.id)}"><div><span class="tag ${c.priority === 'P0' ? 'amber' : ''}">${e(c.priority)}</span><h3>${e(c.title)}</h3></div><small>${e(c.reviewer_ids.join(' · '))}</small><p><b>已有依据：</b>${e(c.evidence)}</p><p><b>尚缺 / 边界：</b>${e(c.gap)}</p><span class="rb-note">${e(c.status_label || '待证据核查')} · 授权与执行见项目记录</span></article>`).join('')}</div></section><section class="panel"><h2>逐 review 回复工作区</h2><p class="rb-note">四份人工review与AI review分别保留；保密评论独立处理。草稿仅自动保存在当前浏览器，未写回原项目、未同步其他机器、未提交OpenReview。TXT为内部工作稿，不是上传附件。</p>${w.reviewers.map(r => slot(p,r)).join('')}${slot(p,{id:'confidential',label:'Confidential Comment · SPC / AC'},true)}<p class="rb-note">字符计数含空格、换行，采用UTF-16保守计数；最终以OpenReview表单为准。下载前检查长度、疑似外链及来源变更；通过格式检查不代表事实和论证已审核。</p></section><section class="panel"><h2>规则、评语与当前思路来源</h2><div class="actions">${(w.source_keys || []).map((key,i) => `<button class="button" data-progress-source="${e(key)}">${e(w.source_labels?.[key] || ['当届官方邮件','审稿原文与翻译','当前回复思路'][i] || key)}</button>`).join('')}</div><p class="rb-note">源核查：${e(w.reviewed_at)}。本页为写作与证据组织功能，没有会议系统提交功能。</p></section></section>`;
  }
  function check(textarea) {
    const body = textarea.closest('.rb-review-body'), value = textarea.value;
    const limit = Number(textarea.dataset.rbLimit) || null, tooLong = limit && value.length > limit, hasLinks = links(value);
    const count = body.querySelector('[data-rb-count]'); count.textContent = `${value.length} / ${limit ?? '上限待核'} 字符`;
    const warning = body.querySelector('[data-rb-validation]');
    warning.textContent = tooLong ? '超出字符上限，请压缩后再导出。' : hasLinks ? '检测到疑似外链，请移除；官方邮件禁止回复包含外部材料链接。' : !value.trim() ? '尚未起草，未提交。' : '长度与链接初检通过；证据、措辞和实际表单仍需复核。';
    warning.className = tooLong || hasLinks ? 'rb-warning' : 'rb-note';
    body.querySelector('[data-rb-download]').disabled = Boolean(tooLong || hasLinks || !value.trim());
  }
  document.addEventListener('input', event => {
    if (!event.target.matches('[data-rb-text]')) return;
    const field = event.target; check(field);
    try { localStorage.setItem(field.dataset.rbKey,JSON.stringify({text:field.value,revision:field.dataset.rbRevision,updated_at:new Date().toISOString()})); }
    catch (_) { field.closest('.rb-review-body').querySelector('[data-rb-validation]').textContent += ' 浏览器保存失败，请复制保存工作稿。'; }
  });
  document.addEventListener('click', event => {
    const jump = event.target.closest('[data-rb-jump]');
    if (jump) { event.preventDefault(); document.getElementById('rb-concern-'+jump.dataset.rbJump)?.scrollIntoView({behavior:'smooth',block:'center'}); }
    const button = event.target.closest('[data-rb-download]'); if (!button) return;
    const field = button.closest('.rb-review-body').querySelector('textarea'); check(field); if (button.disabled) return;
    const url = URL.createObjectURL(new Blob([field.value],{type:'text/plain;charset=utf-8'}));
    const a = document.createElement('a');a.href=url;a.download=`${field.dataset.rbProject}-${field.dataset.rbId}-working-draft.txt`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  function mount() {
    document.querySelectorAll('[data-rb-text]').forEach(check);
    document.querySelectorAll('[data-rb-countdown]').forEach(node => {
      const left = Date.parse(node.dataset.rbCountdown)-Date.now();
      const value = left <= 0 ? '回复窗口已截止' : `剩余 ${Math.floor(left/86400000)} 天 ${Math.floor(left/3600000)%24} 小时`;
      if (node.textContent !== value) node.textContent = value;
    });
  }
  document.addEventListener('DOMContentLoaded',()=>{
    // Observe page replacement only; editing and count updates do not rebuild the workspace.
    new MutationObserver(mount).observe(document.getElementById('main'),{childList:true}); mount();
  });
  setInterval(mount,60000);
  return {render, mount};
})();
