'use strict';
window.SciTasteFigureReferences = (() => {
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const labels = {teaser:'Teaser', method:'方法图', related:'任务与可视化'};
  const groups = {all:'全部参考', author:'作者样例', recent:'近期项目', preferred:'优先方法图', history:'历史对照', context:'任务／数据流程'};
  let data, kind = '', group = 'all', search = '', project = '';
  const safeURL = u => typeof u === 'string' && (/^\/assets\/figure-references\/[a-zA-Z0-9/_.-]+$/.test(u) || /^https:\/\//.test(u));
  const localURL = u => typeof u === 'string' && /^\/assets\/figure-references\/[a-zA-Z0-9/_.-]+$/.test(u);
  const priority = a => a.preference_level === 'preferred' ? 0 : a.collection === 'author' ? 1 : a.collection === 'recent' ? 2 : a.collection === 'context' ? 3 : 4;
  const matches = a => (!kind || a.kind === kind) && (!project || a.project === project) &&
    (group === 'all' || (group === 'preferred' ? a.preference_level === 'preferred' : a.collection === group)) &&
    [a.project,a.name,a.version,a.description,a.source_label,a.reference_note].join(' ').toLowerCase().includes(search.toLowerCase());
  const links = a => `<a class="button button-small" href="${esc(a.original.url)}" target="_blank" rel="noopener noreferrer">打开原${a.original.format === 'pdf' ? ' PDF' : '图'}</a><a class="button button-small" href="${esc(a.original.url)}" download="${esc(a.id+'.'+a.original.format)}">下载 ${esc(a.original.format.toUpperCase())}</a>${a.extras.map(x=>`<a class="button button-small" href="${esc(x.url)}" download="${esc(a.id+'.'+x.format)}">${esc(x.format.toUpperCase())}</a>`).join('')}`;
  function card(a) {
    const badge = a.preference_level === 'preferred' ? '<span class="fr-badge fr-preferred">作者优先参考</span>' : `<span class="fr-badge">${esc(a.collection==='author'?'作者样例':a.collection==='history'?'历史版本':a.collection==='context'?'任务／数据流程':'近期图稿')}</span>`;
    return `<article class="fr-card" data-figure-reference="${esc(a.id)}"><div class="fr-card-head"><span>${esc(a.project)} · ${esc(labels[a.kind]||a.kind)}</span>${badge}</div><button class="fr-preview" data-fr-open="${esc(a.id)}" aria-label="放大${esc(a.name)}"><img src="${esc(a.preview.url)}" alt="${esc(a.project+' '+a.name)}" loading="lazy"></button><div class="fr-card-body"><h2><button data-fr-open="${esc(a.id)}">${esc(a.name)}</button></h2><p class="fr-version">${esc(a.version)}</p><p>${esc(a.description)}</p><p class="fr-reference-note">${esc(a.reference_note)}</p><div class="fr-actions">${links(a)}<button class="button button-small" data-fr-copy="${esc(a.id)}">复制参考信息</button></div></div></article>`;
  }
  function options() {
    return `<option value="">全部项目</option>${[...new Set(data.items.map(a=>a.project))].sort().map(p=>`<option value="${esc(p)}" ${p===project?'selected':''}>${esc(p)}</option>`).join('')}`;
  }
  function refresh(root) {
    const items = data.items.filter(matches).sort((a,b)=>priority(a)-priority(b));
    root.querySelector('[data-fr-grid]').innerHTML = items.length ? items.map(card).join('') : '<div class="panel fr-empty">没有匹配图稿，请切换类别或清除搜索。</div>';
    root.querySelector('[data-fr-count]').textContent = `${items.length} / ${data.items.length} 张参考图`;
    root.querySelectorAll('[data-fr-kind]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.frKind===kind)));
    root.querySelectorAll('[data-fr-group]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.frGroup===group)));
  }
  async function render(params) {
    const response = await fetch('/assets/figure-references/catalog.json',{cache:'no-store'});
    if (!response.ok) throw new Error('参考图目录暂不可读');
    data = await response.json();
    if (data.schema_version!==1 || !Array.isArray(data.items) || data.items.some(a=>!localURL(a.original?.url)||!localURL(a.preview?.url)||(a.extras||[]).some(x=>!localURL(x.url)))) throw new Error('参考图目录格式无效');
    kind = Object.hasOwn(labels,params.get('kind')) ? params.get('kind') : '';
    group = Object.hasOwn(groups,params.get('group')) ? params.get('group') : 'all';
    search = params.get('q') || ''; project = data.items.some(a=>a.project===params.get('project')) ? params.get('project') : '';
    const items = data.items.filter(matches).sort((a,b)=>priority(a)-priority(b));
    const pending = data.items.some(a=>a.collection==='author'&&a.kind==='method'&&a.reference_note?.includes('尚待具体指认'));
    const preferredCount = data.items.filter(a=>a.preference_level==='preferred').length;
    return `<div class="fa-library fr-library" data-figure-references><div class="page-title"><div><span class="eyebrow">SCITASTE / FIGURE REFERENCES</span><h1>绘图参考图</h1><p>按用途浏览授权参考，比较具体场景、机制表示与构图。</p></div><a class="button" href="/assets/figure-references/NOTICE.md">参考范围与来源</a></div><nav class="fa-view-tabs" aria-label="绘图资料"><a href="#/figure-assets?view=references" aria-current="page">参考图</a><a href="#/figure-assets">图标素材</a></nav><section class="panel fr-toolbar"><div class="fr-search-row"><label>搜索参考图<input data-fr-search type="search" value="${esc(search)}" placeholder="搜索项目、图名、版本或内容"></label><label>项目<select data-fr-project>${options()}</select></label></div><div class="fr-filters" aria-label="图的用途"><button data-fr-kind="" aria-pressed="${!kind}">全部用途</button>${Object.entries(labels).map(([k,v])=>`<button data-fr-kind="${k}" aria-pressed="${kind===k}">${v} <small>${data.items.filter(a=>a.kind===k).length}</small></button>`).join('')}</div><div class="fr-filters fr-groups" aria-label="参考来源">${Object.entries(groups).filter(([k])=>k==='all'||(k==='preferred'?preferredCount:data.items.some(a=>a.collection===k))).map(([k,v])=>`<button data-fr-group="${k}" aria-pressed="${group===k}">${v}${k==='preferred'?' · '+preferredCount:''}</button>`).join('')}</div></section><div class="fr-context"><p>按 Teaser 与方法图比较具体场景、机制表示和版面。仅提供作者授权的参考预览，不能当作本平台实测证据。</p></div><div class="fa-grid-head"><span data-fr-count>${items.length} / ${data.items.length} 张参考图</span><label class="fr-large-toggle"><input type="checkbox" data-fr-large> 单图大览</label></div><div class="fr-grid" data-fr-grid>${items.map(card).join('')}</div><p class="fa-status" data-fr-status role="status" aria-live="polite"></p><dialog class="fr-dialog" data-fr-dialog aria-labelledby="fr-title"><div class="fa-dialog-head"><h2 id="fr-title">参考图</h2><button class="icon-button" data-fr-close aria-label="关闭参考图">×</button></div><div data-fr-detail></div></dialog></div>`;
  }
  function open(root,id) {
    const a=data.items.find(x=>x.id===id);if(!a)return;
    root.querySelector('#fr-title').textContent=a.project+' · '+a.name;
    root.querySelector('[data-fr-detail]').innerHTML=`<img class="fr-detail-image" src="${esc(a.preview.url)}" alt="${esc(a.name)}"><p>${esc(a.description)}</p><p class="fr-reference-note">${esc(a.reference_note)}</p><p class="fr-version">${esc(a.version)} · ${esc(a.source_label)}</p><div class="fr-actions">${links(a)}${safeURL(a.source_url)?`<a class="button button-small" href="${esc(a.source_url)}" target="_blank" rel="noopener noreferrer">来源页面 ↗</a>`:''}<button class="button button-small" data-fr-copy="${esc(a.id)}">复制参考信息</button></div><details class="fr-file-detail"><summary>文件身份</summary><p>预览文件 SHA256：<code>${esc(a.original.sha256)}</code></p><p>所示为保留原图像素的授权预览，不包含论文源码或私有实验资料。</p></details>`;
    root.querySelector('[data-fr-dialog]').showModal();
  }
  document.addEventListener('input',event=>{
    const root=event.target.closest('[data-figure-references]');if(!root)return;
    if(event.target.matches('[data-fr-search]')){search=event.target.value;refresh(root);}
  });
  document.addEventListener('change',event=>{
    const root=event.target.closest('[data-figure-references]');if(!root)return;
    if(event.target.matches('[data-fr-project]')){project=event.target.value;refresh(root);}
    if(event.target.matches('[data-fr-large]'))root.querySelector('[data-fr-grid]').classList.toggle('fr-single',event.target.checked);
  });
  document.addEventListener('click',async event=>{
    const root=event.target.closest('[data-figure-references]');if(!root)return;
    const k=event.target.closest('[data-fr-kind]'),g=event.target.closest('[data-fr-group]'),o=event.target.closest('[data-fr-open]'),copy=event.target.closest('[data-fr-copy]');
    if(k){kind=k.dataset.frKind;refresh(root);}if(g){group=g.dataset.frGroup;refresh(root);}if(o)open(root,o.dataset.frOpen);
    if(event.target.closest('[data-fr-close]'))root.querySelector('[data-fr-dialog]').close();
    if(copy){const a=data.items.find(x=>x.id===copy.dataset.frCopy);if(!a)return;const text=[`${a.project} / ${labels[a.kind]} / ${a.version}`,a.name,a.reference_note,`预览：${location.origin+a.preview.url}`,`原文件：${location.origin+a.original.url}`,`SHA256：${a.original.sha256}`].join('\n');try{await navigator.clipboard.writeText(text);root.querySelector('[data-fr-status]').textContent='参考信息已复制，可带入后续绘图任务';}catch(_){root.querySelector('[data-fr-status]').textContent=text;}}
  });
  return {render};
})();
