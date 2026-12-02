/* Fixed-registry observation controls. All remote work is deduplicated by the server. */
window.ResourceMonitor = (() => {
  let state = null, token = '', busy = false, entered = false, notice = '', poll = null;
  const relevant = () => location.hash.split('?')[0] === '#/resources';
  function mount() {
    if (!relevant()) return;
    const host = document.querySelector('.rc-dashboard');
    if (!host) return;
    let controls = host.querySelector('[data-resource-monitor]');
    if (!controls) {
      controls = document.createElement('div'); controls.dataset.resourceMonitor = ''; controls.className = 'rc-monitor';
      controls.innerHTML = '<div><button type="button" role="switch" aria-checked="false" data-monitor-toggle>实时监测</button><span>每60秒查询设备 · 关闭后仍可手动查询</span></div><p data-monitor-status role="status"></p>';
      host.querySelector('.rc-header').after(controls);
      controls.querySelector('button').addEventListener('click', () => configure(!state?.enabled));
    }
    const toggle = controls.querySelector('button');
    toggle.setAttribute('aria-checked', String(Boolean(state?.enabled)));
    toggle.disabled = busy || !state;
    const toggleText = '实时监测 ' + (state?.enabled ? '已开启' : '已关闭');
    if (toggle.textContent !== toggleText) toggle.textContent = toggleText;
    const results = state?.resources || [];
    const summary = results.length ? `成功 ${results.filter(r => r.outcome === 'observed').length} · 失败 ${results.filter(r => r.outcome === 'failed').length} · 跳过到期 ${results.filter(r => r.outcome === 'skipped_expired').length}` : '';
    const text = notice || (state?.phase === 'querying' ? '正在后台查询设备；多个窗口共用本次查询…' : state?.phase === 'failed' ? '本次设备查询失败，保留原观测时间。' : state?.finished_at ? `设备查询 ${new Date(state.finished_at * 1000).toLocaleTimeString('zh-CN', {hour12:false})} · ${summary}` : '尚未查询设备');
    const label = controls.querySelector('[data-monitor-status]');
    if (label.textContent !== text) label.textContent = text;
  }
  async function load() {
    const response = await fetch('/api/resource-monitor', {cache:'no-cache'});
    if (!response.ok) throw new Error('设备查询服务不可用');
    state = await response.json(); token = state.csrf_token; mount();
    clearTimeout(poll);
    if (relevant()) poll = setTimeout(() => update().catch(() => {}), state.phase === 'querying' ? 2000 : 15000);
  }
  async function update() {
    try {
      const previous = state?.finished_at;
      await load(); notice = '';
      if (state.finished_at !== previous) await window.ResourceCoordination?.refresh();
      mount();
    } catch (_) { notice = '设备查询服务连接失败；当前显示旧观测。'; mount(); }
  }
  async function post(payload) {
    if (!token) await load();
    const response = await fetch('/api/resource-monitor', {method:'POST', headers:{'Content-Type':'application/json', 'X-FastResearch-CSRF':token}, body:JSON.stringify(payload)});
    if (!response.ok) throw new Error('设备查询失败');
    return response.json();
  }
  async function query() {
    if (busy) return;
    busy = true; notice = '正在请求设备查询…'; mount();
    try {
      const result = await post({action:'refresh'});
      notice = result.reason === 'cooldown' ? '已复用最近查询；全局最短查询间隔60秒。' : '';
      await load(); await window.ResourceCoordination?.refresh();
    } catch (_) { notice = '设备查询请求失败；旧观测不会被标记为新鲜。'; }
    finally { busy = false; mount(); }
  }
  async function configure(enabled) {
    if (busy) return;
    busy = true; mount();
    try { await post({action:'configure', enabled}); notice = ''; await load(); }
    catch (_) { notice = '监测开关保存失败，请重试。'; }
    finally { busy = false; mount(); }
  }
  function route() {
    if (!relevant()) { entered = false; clearTimeout(poll); return; }
    mount();
    if (!entered) { entered = true; query(); }
  }
  document.addEventListener('DOMContentLoaded', () => {
    new MutationObserver(mount).observe(document.getElementById('main'), {childList:true, subtree:true});
    route();
  });
  window.addEventListener('hashchange', route);
  document.addEventListener('visibilitychange', () => { if (!document.hidden && relevant()) update(); });
  return {query, mount};
})();
