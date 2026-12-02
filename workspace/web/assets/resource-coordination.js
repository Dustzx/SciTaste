/* Read-only dashboard over the private admission projection. No GPU probes or mutations. */
window.ResourceCoordination = (() => {
  const e = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
  const interval = 30000;
  const states = {unverified:'待核验', verified:'观测有效', stale:'观测过期', expired:'窗口已结束', overdue:'预约超时待复核', reserved:'已预约', running:'运行登记'};
  const reviewFindings = new Set(['unknown', 'unclaimed_process', 'budget_review_candidate', 'budget_review_sustained', 'exclusive_capacity_review', 'usage_exceeds_reserved', 'process_missing', 'observation_conflict', 'project_binding_unresolved']);
  let data = null, busy = false, paused = false, error = '', lastSuccess = 0, nextPoll = 0;
  let selectedResource = '', selectedLane = '', attentionOnly = false;
  const events = [];
  const expandedDetails = new Set();
  const parts = () => location.hash.split('?')[0].replace(/^#\/?/, '').split('/');
  const relevant = () => ['resources', 'experiments'].includes(parts()[0]);
  const ms = value => value == null ? NaN : typeof value === 'number' ? value * 1000 : Date.parse(value);
  const clock = value => Number.isFinite(ms(value)) ? new Date(ms(value)).toLocaleTimeString('zh-CN', {hour12:false}) : '未记录';
  const date = value => Number.isFinite(ms(value)) ? new Date(ms(value)).toLocaleString('zh-CN', {hour12:false}) : '未记录';
  function age(value) {
    const elapsed = Math.max(0, Math.floor((Date.now() - ms(value)) / 1000));
    if (!Number.isFinite(elapsed)) return '暂无观测';
    if (elapsed < 60) return `${elapsed} 秒前`;
    if (elapsed < 3600) return `${Math.floor(elapsed / 60)} 分钟前`;
    if (elapsed < 86400) return `${Math.floor(elapsed / 3600)} 小时前`;
    return `${Math.floor(elapsed / 86400)} 天前`;
  }
  function resourceState(r) {
    if (r.state === 'verified' && (!Number.isFinite(ms(r.observed_at)) || Date.now() - ms(r.observed_at) > 120000)) return 'stale';
    return r.state || 'unverified';
  }
  const needsAttention = r => resourceState(r) !== 'verified' || (r.efficiency?.findings || []).some(f => reviewFindings.has(f));
  const tone = r => resourceState(r) === 'verified' ? needsAttention(r) ? 'amber' : 'green' : ['overdue', 'expired'].includes(resourceState(r)) ? 'red' : 'amber';
  const resourceLabel = id => data?.resources.find(r => r.resource_id === id)?.label || id || '待匹配资源';
  const projectLink = id => `#/experiments/${encodeURIComponent(id)}?origin=fastresearch&view=resources`;
  function record(message, kind = 'neutral') {
    events.unshift({message, kind, at:Date.now() / 1000}); events.splice(24);
  }
  function changes(before, after) {
    if (!before) return;
    for (const [key, idKey, added, removed] of [['claims', 'claim_id', '新增预约', '离开活动台账'], ['queue', 'request_id', '进入等待队列', '离开等待队列']]) {
      const old = new Map(before[key].map(c => [c[idKey], c]));
      const current = new Map(after[key].map(c => [c[idKey], c]));
      for (const [id, c] of current) {
        const prev = old.get(id);
        if (!prev) record(`${c.project_id} · ${added} · ${c.run_id}`, 'green');
        else if (c.state !== prev.state) record(`${c.project_id} · ${states[prev.state] || prev.state} → ${states[c.state] || c.state} · ${c.run_id}`, 'green');
      }
      for (const [id, c] of old) if (!current.has(id)) record(`${c.project_id} · ${removed} · ${c.run_id}`);
    }
    for (const r of after.resources) {
      const prev = before.resources.find(p => p.resource_id === r.resource_id);
      if (prev && prev.state !== r.state) record(`${r.label} · ${states[r.state] || r.state}`, r.state === 'verified' ? 'green' : 'amber');
    }
  }
  const numeric = n => typeof n === 'number' && Number.isFinite(n) && n >= 0;
  const gib = n => numeric(n) ? (n / 1024).toFixed(1) + ' GiB' : '待采样';
  const percent = n => numeric(n) ? n.toFixed(1) + '%' : '待采样';
  function usageMeter(used, total, label) {
    return numeric(used) && numeric(total) && total > 0 ? `<meter min="0" max="${total}" value="${Math.min(used, total)}" aria-label="${e(label)}"></meter>` : '<span class="rc-hardware-unknown">暂无有效采样</span>';
  }
  function hardwareHTML(r) {
    const h = r.hardware;
    if (!h) return '<span class="rc-hardware rc-hardware-unknown">显存 / CPU 尚未采样，请查询设备</span>';
    const host = h.host || {};
    const used = numeric(host.memory_total_mb) && numeric(host.memory_available_mb) ? host.memory_total_mb - host.memory_available_mb : null;
    return `<span class="rc-hardware"><span class="rc-hardware-label">设备采样 · ${resourceState(r) === 'verified' ? '最近观测' : '历史快照'}</span><span class="rc-gpu-readings">${(h.devices || []).map(d => `<span class="rc-device"><span class="rc-device-head"><strong>${numeric(d.index) ? 'GPU ' + e(d.index) : '卡 ' + (d.slot + 1)}</strong><span title="${e(d.name)}">${e(d.name)}</span></span><span class="rc-device-values"><b>${gib(d.used_memory_mb)} / ${gib(d.total_memory_mb)}</b><span>已用 ${numeric(d.used_memory_mb) && d.total_memory_mb > 0 ? percent(d.used_memory_mb / d.total_memory_mb * 100) : '待采样'}</span></span>${usageMeter(d.used_memory_mb, d.total_memory_mb, '显存占用')}<span class="rc-device-values"><span>空闲 ${gib(d.free_memory_mb)}</span><span>GPU计算 ${percent(d.gpu_utilization_percent)}</span></span></span>`).join('')}</span><span class="rc-host"><span class="rc-device-values"><b>主机 CPU</b><span>${percent(host.cpu_utilization_percent)} · ${numeric(host.logical_cpu_count) ? e(host.logical_cpu_count) + ' 逻辑核' : '核数待采样'}</span></span>${usageMeter(host.cpu_utilization_percent, 100, 'CPU使用率')}<span class="rc-device-values"><span>主机内存</span><span>${gib(used)} / ${gib(host.memory_total_mb)}</span></span>${usageMeter(used, host.memory_total_mb, '主机内存占用')}<span class="rc-hardware-label">主机口径，非容器配额；观测不代表可预约容量</span></span></span>`;
  }
  function resourcesHTML() {
    const rows = data.resources.filter(r => !attentionOnly || needsAttention(r));
    return `<div class="rc-section-title"><div><h3>资源池</h3><p>点击资源卡片，筛选下方任务</p></div><button type="button" class="rc-filter" data-rc-action="attention" aria-pressed="${attentionOnly}">只看待关注</button></div><div class="rc-resource-grid">${rows.map(r => {
      const own = data.claims.filter(c => c.resource_id === r.resource_id);
      const queued = data.queue.filter(c => c.resource_id === r.resource_id).length;
      const projects = new Set(own.map(c => c.project_id));
      const findings = r.efficiency?.labels?.length ? r.efficiency.labels : ['利用情况待核验'];
      return `<button type="button" class="rc-resource" data-rc-resource="${e(r.resource_id)}" data-tone="${tone(r)}" aria-pressed="${selectedResource === r.resource_id}"><span class="rc-resource-top"><span class="rc-chip-icon" aria-hidden="true">▦</span><span class="rc-resource-name" title="${e(r.label || r.resource_id)}"><strong>${e(r.label || r.resource_id)}</strong><small>${e(r.declared_kind)} · ${r.availability === 'long_term' ? '长期资源' : '限定窗口'}</small></span><span class="rc-status" data-tone="${tone(r)}">${e(states[resourceState(r)] || resourceState(r))}</span></span><span class="rc-resource-counts"><span><b>${e(r.device_count ?? '—')}</b> 观测卡数</span><span><b>${e(r.active_claims ?? 0)}</b> 关联预约</span><span><b>${queued}</b> 等待</span></span>${hardwareHTML(r)}<span class="rc-diagnoses">${findings.map(label => `<span>${e(label)}</span>`).join('')}</span><span class="rc-resource-foot"><span>${projects.size ? `${projects.size} 个项目绑定本入口` : '本入口暂无项目绑定'}</span><span title="${e(date(r.observed_at))}">设备观测 <span data-rc-age="${e(r.observed_at || '')}">${age(r.observed_at)}</span></span></span></button>`;
    }).join('') || '<p class="rc-empty">当前筛选下没有资源。接入后将在这里展示观测与预约状态。</p>'}</div>`;
  }
  function ringHTML() {
    const values = [data.claims.filter(c => c.state === 'running').length, data.claims.filter(c => c.state !== 'running').length, data.queue.length];
    const total = values.reduce((a, b) => a + b, 0); let offset = 0;
    return `<div class="rc-distribution"><div class="rc-ring"><svg viewBox="0 0 120 120" aria-hidden="true"><circle class="rc-ring-track" cx="60" cy="60" r="48"/>${values.map((n, i) => {
      const length = total ? n / total * 301.593 : 0;
      const segment = `<circle class="rc-ring-segment rc-series-${i}" cx="60" cy="60" r="48" stroke-dasharray="${length} ${301.593 - length}" stroke-dashoffset="${-offset}"/>`;
      offset += length; return segment;
    }).join('')}</svg><div><b>${total}</b><span>任务记录</span></div></div><div class="rc-legend">${['运行登记', '预约待启动', '等待资源'].map((label, i) => `<span><i class="rc-series-${i}" aria-hidden="true"></i>${label}<b>${values[i]}</b></span>`).join('')}</div></div><p class="rc-caption">按任务记录计数，非显卡占用率。共享任务可绑定同一张卡。</p>`;
  }
  function eventsHTML() {
    return `<div class="rc-section-title"><h3>近期变化</h3><span class="rc-caption">本次浏览</span></div><ol class="rc-events">${events.slice(0, 6).map(item => `<li data-tone="${item.kind}"><time>${clock(item.at)}</time><span>${e(item.message)}</span></li>`).join('') || '<li class="rc-event-empty">正在观察台账；新的预约、状态变化和移出记录会出现在这里。</li>'}</ol><p class="rc-caption">变化记录从本次打开开始；移出台账不代表实验验收通过。</p>`;
  }
  function taskHTML(c, queued) {
    const overdue = !queued && Number.isFinite(ms(c.reserved_until)) && ms(c.reserved_until) <= Date.now();
    return `<article class="rc-task" data-rc-task="${e(c.claim_id || c.request_id)}"><div class="rc-task-top"><a href="${projectLink(c.project_id)}">${e(c.project_id)}</a>${overdue ? '<span class="rc-status" data-tone="red">预约超时</span>' : ''}</div><p class="rc-run" title="${e(c.run_id)}">${e(c.run_id)}</p><div class="rc-task-meta"><span>${e(resourceLabel(c.resource_id))}</span>${queued ? `<span>优先级 ${e(c.priority)}</span>` : ''}</div><details data-rc-detail="${e(c.claim_id || c.request_id)}"><summary>运行详情</summary><dl><dt>完整 run</dt><dd>${e(c.run_id)}</dd><dt>${queued ? '排队状态' : '预约截止'}</dt><dd>${queued ? '等待资源，尚未启动' : e(date(c.reserved_until))}</dd></dl>${!queued ? `<p>${overdue ? '超时后仍保留绑定，须核实原任务退出。' : '截止时间用于预约管理，不代表实验完成时间。'}</p>` : ''}</details></article>`;
  }
  function lanesHTML(pid) {
    const filter = c => (!pid || c.project_id === pid) && (!selectedResource || pid || c.resource_id === selectedResource);
    const claims = data.claims.filter(filter), queue = data.queue.filter(filter);
    const lanes = [
      {id:'running', label:'运行登记', help:'台账已登记运行；实际进展见项目页', items:claims.filter(c => c.state === 'running')},
      {id:'reserved', label:'预约待启动', help:'已绑定资源，等待项目端启动', items:claims.filter(c => c.state !== 'running')},
      {id:'queued', label:'等待资源', help:'等待准入，尚未执行', items:queue},
    ].filter(l => pid || !selectedLane || l.id === selectedLane);
    return `<div class="rc-section-title rc-task-heading"><div><h3>任务流转</h3><p>${e(selectedResource && !pid ? resourceLabel(selectedResource) : pid ? '当前项目' : '全部资源')} · ${claims.length} 项活动预约 / ${queue.length} 项等待</p></div>${!pid && (selectedResource || selectedLane) ? '<button type="button" class="rc-filter" data-rc-action="clear">清除筛选 ×</button>' : ''}</div><div class="rc-lanes" data-single="${lanes.length === 1}">${lanes.map(lane => `<section class="rc-lane" data-lane="${lane.id}"><div class="rc-lane-heading"><span class="rc-lane-dot" aria-hidden="true"></span><h4>${lane.label}</h4><b>${lane.items.length}</b></div><p class="rc-caption">${lane.help}</p><div class="rc-task-list">${lane.items.map(c => taskHTML(c, lane.id === 'queued')).join('') || '<p class="rc-empty">暂无任务记录</p>'}</div></section>`).join('')}</div>`;
  }
  function metricsHTML() {
    const metrics = [
      ['running', data.claims.filter(c => c.state === 'running').length, '运行登记', '查看运行中的预约'],
      ['reserved', data.claims.filter(c => c.state !== 'running').length, '预约待启动', '查看已绑定的任务'],
      ['queued', data.queue.length, '等待资源', '查看等待中的任务'],
      ['attention', data.resources.filter(needsAttention).length, '待关注资源', '过期观测 / 利用诊断'],
    ];
    return `<div class="rc-metrics">${metrics.map(([id, count, label, help]) => `<button type="button" data-rc-metric="${id}" aria-pressed="${id === 'attention' ? attentionOnly : selectedLane === id}"><span>${label}</span><strong>${count.toString().padStart(2, '0')}</strong><small>${help} <span aria-hidden="true">↗</span></small></button>`).join('')}</div>`;
  }
  function updateBadges(main) {
    if (!data) return;
    main.querySelectorAll('[data-lab-project]').forEach(card => {
      const claims = data.claims.filter(c => c.project_id === card.dataset.labProject);
      let badge = card.querySelector('[data-gpu-binding]');
      if (!claims.length) { badge?.remove(); return; }
      if (!badge) {
        badge = document.createElement('small'); badge.dataset.gpuBinding = ''; badge.className = 'rc-binding';
        const foot = card.querySelector('.card-foot'); if (foot) foot.before(badge); else card.append(badge);
      }
      const text = `${error ? '台账连接中断 · 上次记录：' : 'GPU绑定：'}${claims.map(c => `${states[c.state] || c.state} · ${c.run_id}`).join('；')}`;
      if (badge.textContent !== text) badge.textContent = text;
    });
  }
  function mount(force = false) {
    if (!relevant()) return;
    const main = document.getElementById('main'); if (!main?.querySelector('h1')) return;
    updateBadges(main);
    const p = parts(), global = p[0] === 'resources', pid = global ? null : p[1];
    if (!global && (!pid || new URLSearchParams(location.hash.split('?')[1] || '').get('view') !== 'resources')) return;
    let host = main.querySelector('[data-resource-coordination]');
    if (!host) {
      host = document.createElement('section'); host.dataset.resourceCoordination = ''; host.className = global ? 'panel rc-panel' : 'rc-project';
      const target = global ? main.querySelector('.page-title') : main.querySelector('section.panel');
      if (global && target) target.after(host); else if (target) target.append(host); else main.append(host);
      host.innerHTML = `<div class="rc-dashboard"><header class="rc-header"><div><p class="rc-kicker">RESOURCE CONTROL</p><h2>${global ? 'GPU资源绑定与协调' : '当前GPU预约与等待'}</h2><p>资源观测 · 项目绑定 · 任务流转</p></div><div class="rc-refresh-tools"><span class="rc-feed" data-rc-feed></span><span class="rc-sync-time" data-rc-sync></span><div><button type="button" data-rc-action="pause" aria-pressed="false">暂停刷新</button><button type="button" data-rc-action="refresh">立即刷新 ↻</button></div></div></header><div class="rc-alert" data-rc-alert role="status" hidden></div><div data-rc-content><p class="rc-empty" data-rc-loading>正在读取预约台账…</p></div><footer class="rc-footer"><span>每 30 秒读取本地台账 · 设备观测独立计时 · 设备查询由独立开关与按钮控制</span><a href="#/skills/gpu-resource-coordination">协调技能 →</a></footer></div>`;
    }
    if (!data) { tick(); return; }
    const revision = JSON.stringify([data.revision, location.hash, selectedResource, selectedLane, attentionOnly, data.resources.map(r => [resourceState(r), needsAttention(r)]), data.claims.map(c => ms(c.reserved_until) <= Date.now()), events]);
    if (force || host.dataset.revision !== revision) {
      host.dataset.revision = revision;
      const content = host.querySelector('[data-rc-content]');
      const focused = content.contains(document.activeElement) ? document.activeElement : null;
      const focusKey = focused?.dataset.rcResource ? ['rcResource', focused.dataset.rcResource] : focused?.dataset.rcMetric ? ['rcMetric', focused.dataset.rcMetric] : focused?.dataset.rcAction ? ['rcAction', focused.dataset.rcAction] : focused?.closest('details') ? ['rcDetail', focused.closest('details').dataset.rcDetail] : null;
      content.innerHTML = global ? `${metricsHTML()}<div class="rc-overview"><section>${resourcesHTML()}</section><aside class="rc-sidebar"><section><h3>任务分布</h3>${ringHTML()}</section><section data-rc-events>${eventsHTML()}</section></aside></div>${lanesHTML()}<p class="rc-caption rc-privacy-note">关联预约包含同设备的其他入口，任务按绑定入口筛选。资源卡数不直接累加；显存与CPU采样仅在本安装受保护的页面展示。</p>` : lanesHTML(pid);
      content.querySelectorAll('details').forEach(d => { d.open = expandedDetails.has(d.dataset.rcDetail); });
      if (focusKey) {
        const node = [...content.querySelectorAll('button, details')].find(n => n.dataset[focusKey[0]] === focusKey[1]);
        (node?.tagName === 'DETAILS' ? node.querySelector('summary') : node)?.focus({preventScroll:true});
      }
    }
    tick();
  }
  function setText(node, value) { if (node && node.textContent !== value) node.textContent = value; }
  function tick() {
    const host = document.querySelector('[data-resource-coordination]'); if (!host) return;
    const feed = host.querySelector('[data-rc-feed]');
    const mode = error ? 'error' : busy ? 'loading' : paused || document.hidden ? 'paused' : 'connected';
    feed.dataset.mode = mode;
    setText(feed, error ? '台账连接中断' : busy ? '正在同步台账' : paused ? '自动刷新已暂停' : document.hidden ? '后台暂停刷新' : `台账同步 · ${Math.max(0, Math.ceil((nextPoll - Date.now()) / 1000))}s`);
    setText(host.querySelector('[data-rc-sync]'), lastSuccess ? `台账同步 ${clock(lastSuccess / 1000)}` : '尚未取得台账');
    const alert = host.querySelector('[data-rc-alert]'); alert.hidden = !error;
    setText(host.querySelector('[data-rc-loading]'), error ? '尚未取得有效台账' : '正在读取预约台账…');
    setText(alert, error ? `${error}。${lastSuccess ? `正在显示 ${date(lastSuccess / 1000)} 的上次快照，请勿据此判断可用资源。` : '暂无法显示预约状态，请稍后刷新。'}` : '');
    host.classList.toggle('rc-disconnected', Boolean(error));
    const button = host.querySelector('[data-rc-action="refresh"]'); button.disabled = busy;
    const pause = host.querySelector('[data-rc-action="pause"]'); pause.setAttribute('aria-pressed', String(paused));
    setText(pause, paused ? '恢复刷新' : '暂停刷新');
    host.querySelectorAll('[data-rc-age]').forEach(node => setText(node, age(node.dataset.rcAge)));
  }
  async function refresh() {
    if (busy || document.hidden || !relevant()) return;
    busy = true; tick();
    const controller = new AbortController(), timeout = setTimeout(() => controller.abort(), 12000);
    try {
      const response = await fetch('/api/resource-coordination', {cache:'no-cache', signal:controller.signal});
      if (!response.ok) throw new Error('台账读取失败');
      const next = await response.json();
      if (next.status !== 'ok' || !['resources', 'claims', 'queue'].every(k => Array.isArray(next[k]))) throw new Error('资源台账暂不可读');
      changes(data, next);
      if (error) record('台账连接已恢复', 'green');
      data = next; error = ''; lastSuccess = Date.now();
      if (selectedResource && !data.resources.some(r => r.resource_id === selectedResource)) selectedResource = '';
    } catch (err) {
      if (!error) record('台账连接中断，保留上次快照', 'amber');
      error = err.name === 'AbortError' ? '台账读取超时' : '台账暂不可读';
    } finally {
      clearTimeout(timeout); busy = false; nextPoll = Date.now() + interval; mount();
    }
  }
  document.addEventListener('click', event => {
    const button = event.target.closest('[data-resource-coordination] button'); if (!button) return;
    if (button.dataset.rcAction === 'refresh') { if (window.ResourceMonitor) window.ResourceMonitor.query(); else refresh(); return; }
    if (button.dataset.rcAction === 'pause') { paused = !paused; if (!paused) refresh(); tick(); return; }
    if (button.dataset.rcResource) selectedResource = selectedResource === button.dataset.rcResource ? '' : button.dataset.rcResource;
    if (button.dataset.rcMetric && button.dataset.rcMetric !== 'attention') selectedLane = selectedLane === button.dataset.rcMetric ? '' : button.dataset.rcMetric;
    if (button.dataset.rcAction === 'attention' || button.dataset.rcMetric === 'attention') attentionOnly = !attentionOnly;
    if (button.dataset.rcAction === 'clear') { selectedResource = ''; selectedLane = ''; }
    mount(true);
  });
  document.addEventListener('toggle', event => {
    const detail = event.target;
    if (!detail.matches?.('details[data-rc-detail]')) return;
    if (detail.open) expandedDetails.add(detail.dataset.rcDetail);
    else expandedDetails.delete(detail.dataset.rcDetail);
  }, true);
  window.addEventListener('hashchange', () => setTimeout(() => { mount(); if (!paused) refresh(); }, 0));
  document.addEventListener('visibilitychange', () => { if (!document.hidden && !paused) refresh(); tick(); });
  document.addEventListener('DOMContentLoaded', () => {
    const main = document.getElementById('main');
    if (main) new MutationObserver(() => mount()).observe(main, {childList:true});
    mount(); refresh();
  });
  setInterval(() => {
    if (!relevant() || document.hidden) return;
    mount(); if (!paused && Date.now() >= nextPoll) refresh();
  }, 1000);
  return {refresh, mount};
})();
