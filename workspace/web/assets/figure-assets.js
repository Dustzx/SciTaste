'use strict';

window.SciTasteFigureAssets = (() => {
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const kinds = {generated:'生成图标', external:'外部图标', 'user-supplied':'作者提供', native:'原生图形'};
  let catalog, category = '', query = '';
  const url = (id, download = false) => '/api/figure-assets?asset=' + encodeURIComponent(id) + (download ? '&download=1' : '');
  const safeLink = (u, label) => /^https?:\/\//.test(u || '') ? `<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(label)} ↗</a>` : esc(label);
  const size = n => n > 1048576 ? (n / 1048576).toFixed(1) + ' MiB' : Math.round(n / 1024) + ' KiB';
  const documented = a => a.origins.some(o => o.license?.status === 'documented');
  const matches = a => (!category || a.category === category) &&
    JSON.stringify([a.name, a.tags, a.category_label, a.origins, a.usages]).toLowerCase().includes(query.toLowerCase());
  function card(a) {
    return `<article class="fa-card" data-figure-asset="${esc(a.id)}"><button class="fa-preview" data-fa-open="${esc(a.id)}" aria-label="查看${esc(a.name)}"><img src="${url(a.id)}" alt="${esc(a.name)}" loading="lazy"></button><div class="fa-card-body"><div class="fa-meta"><span>${esc(a.category_label)}</span><span>${esc(a.format.toUpperCase())}</span></div><h3><button data-fa-open="${esc(a.id)}">${esc(a.name)}</button></h3><div class="fa-tags">${a.tags.slice(0, 3).map(t=>`<span>${esc(t)}</span>`).join('')}</div><p class="fa-license ${documented(a) ? '' : 'fa-unknown'}">${documented(a) ? '来源与许可已登记' : '许可待核实'}</p><div class="fa-card-actions"><a class="button button-small" href="${url(a.id, true)}" download>下载 ${esc(a.format.toUpperCase())}</a><button class="button button-small" data-fa-copy="${esc(a.id)}">复制 ID</button></div></div></article>`;
  }
  function refresh(root) {
    const items = catalog.items.filter(matches);
    root.querySelector('[data-fa-count]').textContent = `${items.length} / ${catalog.items.length} 个素材`;
    root.querySelector('[data-fa-grid]').innerHTML = items.length ? items.map(card).join('') : '<div class="panel fa-empty"><h3>没有匹配素材</h3><p>尝试其他关键词或切换类别。</p></div>';
    root.querySelectorAll('[data-fa-category]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.faCategory === category)));
  }
  async function render(params) {
    if (params.get('view') === 'references') return window.SciTasteFigureReferences.render(params);
    const response = await fetch('/api/figure-assets', {cache:'no-store'});
    if (!response.ok) throw new Error('绘图素材库暂不可读');
    catalog = await response.json();
    if (catalog.schema_version !== 1 || !Array.isArray(catalog.items)) throw new Error('素材目录格式无效');
    category = catalog.categories.some(c=>c.id===params.get('category')) ? params.get('category') : '';
    query = params.get('q') || '';
    const items = catalog.items.filter(matches);
    return `<div class="fa-library" data-figure-library><div class="page-title"><div><span class="eyebrow">SCITASTE / FIGURE ASSETS</span><h1>绘图素材库</h1><p>把绘图中积累的图标集中复用，保留来源、署名和使用记录。</p></div><a class="button" href="#/experiments">实验工作台 →</a></div><nav class="fa-view-tabs" aria-label="绘图资料"><a href="#/figure-assets?view=references">参考图</a><a href="#/figure-assets" aria-current="page">图标素材</a></nav><section class="panel fa-toolbar"><label class="fa-search">搜索素材<input type="search" data-fa-search value="${esc(query)}" placeholder="搜索用途、图标名称、作者或标签" aria-label="搜索绘图素材"></label><div class="fa-categories" aria-label="素材类别"><button data-fa-category="" aria-pressed="${!category}">全部 <small>${catalog.items.length}</small></button>${catalog.categories.filter(c=>catalog.items.some(a=>a.category===c.id)).map(c=>`<button data-fa-category="${esc(c.id)}" aria-pressed="${category===c.id}">${esc(c.name)} <small>${catalog.items.filter(a=>a.category===c.id).length}</small></button>`).join('')}</div></section><div class="fa-grid-head"><span data-fa-count>${items.length} / ${catalog.items.length} 个素材</span><span>点击图标查看大图与来源</span></div><div class="fa-grid" data-fa-grid>${items.length ? items.map(card).join('') : '<div class="panel fa-empty">暂无素材；按下方登记方法添加。</div>'}</div><details class="panel fa-register"><summary>新增素材与跨项目复用</summary><p>绘图前先搜索现有素材；新增图标后登记类别、标签、来源与使用记录。相同文件自动合并，不重复保存。</p><pre>python scripts/figure_assets.py register --file ./icon.png --name "图标名称" --category general --tag "用途" --usage "使用位置"</pre><p>可同时填写 --source-url、--creator、--license-label、--license-status、--attribution。未核实的许可保留为待核实；私有素材留在本地素材目录。</p><a href="#/documents?path=docs/FIGURE_ASSETS.md">查看素材库维护说明 ↗</a></details><p class="fa-status" data-fa-status role="status" aria-live="polite"></p><dialog class="fa-dialog" data-fa-dialog aria-labelledby="fa-dialog-title"><div class="fa-dialog-head"><h2 id="fa-dialog-title">素材详情</h2><button class="icon-button" data-fa-close aria-label="关闭素材详情">×</button></div><div data-fa-detail></div></dialog></div>`;
  }
  function open(root, id) {
    const a = catalog.items.find(x=>x.id===id);
    if (!a) return;
    root.querySelector('#fa-dialog-title').textContent = a.name;
    root.querySelector('[data-fa-detail]').innerHTML = `<div class="fa-detail"><div class="fa-detail-preview"><img src="${url(a.id)}" alt="${esc(a.name)}"></div><div><span class="tag">${esc(a.category_label)}</span><p>${a.tags.map(esc).join(' · ')}</p><p class="fa-muted">${esc(a.format.toUpperCase())} · ${size(a.bytes)} · ${esc(a.id)}</p>${a.origins.map(o=>`<section class="fa-origin"><h3>${esc(kinds[o.kind] || o.kind)}</h3><dl><dt>来源</dt><dd>${safeLink(o.url, o.url ? '打开原始来源' : o.creator || '本地素材')}</dd><dt>作者 / 工具</dt><dd>${esc(o.creator || '待核实')}</dd><dt>许可</dt><dd>${safeLink(o.license?.url, o.license?.label || '待核实')} <span class="fa-muted">${o.license?.status==='documented' ? '· 已登记' : '· 待核实'}</span></dd>${o.license?.attribution ? `<dt>署名</dt><dd>${esc(o.license.attribution)}</dd>` : ''}</dl></section>`).join('')}${a.usages.length ? `<h3>已用位置</h3><ul>${a.usages.map(u=>`<li>${esc(u)}</li>`).join('')}</ul>` : ''}</div></div><div class="fa-detail-actions"><a class="button primary" href="${url(a.id, true)}" download>下载素材</a><button class="button" data-fa-copy="${esc(a.id)}">复制素材 ID</button>${a.origins.some(o=>o.license?.attribution) ? `<button class="button" data-fa-attribution="${esc(a.id)}">复制署名</button>` : ''}</div>`;
    root.querySelector('[data-fa-dialog]').showModal();
  }
  document.addEventListener('input', event => {
    if (!event.target.matches('[data-fa-search]')) return;
    const root = event.target.closest('[data-figure-library]');
    query = event.target.value; refresh(root);
  });
  document.addEventListener('click', async event => {
    const root = event.target.closest('[data-figure-library]');
    if (!root) return;
    const categoryButton = event.target.closest('[data-fa-category]');
    if (categoryButton) { category = categoryButton.dataset.faCategory; refresh(root); }
    const button = event.target.closest('[data-fa-open]');
    if (button) open(root, button.dataset.faOpen);
    if (event.target.closest('[data-fa-close]')) root.querySelector('[data-fa-dialog]').close();
    const copy = event.target.closest('[data-fa-copy],[data-fa-attribution]');
    if (copy) {
      const id = copy.dataset.faCopy || copy.dataset.faAttribution;
      const a = catalog.items.find(v=>v.id===id);
      const text = copy.hasAttribute('data-fa-copy') ? id : a.origins.map(o=>o.license?.attribution).filter(Boolean).join('\n');
      try { await navigator.clipboard.writeText(text); root.querySelector('[data-fa-status]').textContent = copy.hasAttribute('data-fa-copy') ? '素材 ID 已复制' : '署名已复制'; const label = copy.textContent; copy.textContent = '已复制'; setTimeout(()=>{ if(copy.isConnected) copy.textContent=label; },1500); }
      catch (_) { root.querySelector('[data-fa-status]').textContent = '请复制：' + text; }
    }
  });
  return {render};
})();
