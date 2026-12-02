/* Local completion receipts: source-bound projections, no experiment actions. */
window.ExperimentSync = (() => {
  let data=null, busy=false;
  const e=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const names={main_ready:'主表证据已同步',clue_ready:'关键线索已同步',engineering_ready:'工程记录 · 不计主结果',awaiting_review:'已完成 · 待验收',awaiting_mapping:'待绑定主表/主张',stale:'来源已变化 · 待复核',failed:'失败/取消记录已保留',unavailable:'同步容量/索引待处理',source_changed:'来源更新 · 待主表对齐'};
  const actions={proposed:'建议',approved:'已批准',queued:'已排队',running:'来源声明执行中',none:'无后续动作'};
  const stamp=s=>s?new Intl.DateTimeFormat('zh-CN',{timeZone:'Asia/Shanghai',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'}).format(new Date(s)):'待同步';
  const url=id=>'#/experiments/'+encodeURIComponent(id)+'?origin=fastresearch&view=run-stage-explorer';
  const event=r=>`<article class="es-event es-${e(r.sync_state)}" data-sync-event="${e(r.event_id)}"><header><span class="es-dot"></span><b>${e(names[r.sync_state]||r.sync_state)}</b><small>${e(stamp(r.synced_at))}</small></header><h3>${e(r.finding)}</h3><p class="es-binding">${r.main_table?`主表 ${e(r.main_table.id)} · ${e(r.main_table.version)}`:'主表映射尚缺'} · ${r.claim_ids?.length?'主张 '+e(r.claim_ids.join(' / ')):'主张映射尚缺'} · ${e(r.run_id)}</p>${r.measurements?.length?`<div class="table-wrap"><table class="research-table"><caption>来源数值 · ${e(names[r.sync_state])}，不能自动替代正式主表</caption><thead><tr><th>方法</th><th>任务/来源</th><th>指标</th><th>数值</th></tr></thead><tbody>${r.measurements.map(m=>`<tr><th>${e(m.method)}</th><td>${e(m.task)}</td><td>${e(m.metric)}</td><td>${r.sync_state==='stale'?'来源变化，旧值待复核':e(m.value)+e(m.unit)}</td></tr>`).join('')}</tbody></table></div>`:''}<div class="es-decision"><div><small>对主张的影响 · 来源声明</small><p>${e(r.claim_impact)}</p></div><div><small>下一判别 · ${e(actions[r.next_action?.state]||'待明确')}</small><p>${e(r.next_action?.description)}</p></div></div><details><summary>来源与验收范围</summary><p>${e(r.scope||'仅检测来源变化，未验收科学结论。')}</p>${r.reviewer?`<p>来源验收：${e(r.reviewer)}</p>`:''}<ul>${(r.evidence||[]).map(s=>`<li>${e(s.name)} · SHA256 <code>${e(s.sha256)}</code>${s.matches===false?' · 引用已失效':''}</li>`).join('')}</ul></details></article>`;
  function cards(main){
    main.querySelectorAll('[data-lab-project]').forEach(card=>{
      const p=data.projects.find(x=>x.project_id===card.dataset.labProject), r=p?.latest;
      card.querySelector('[data-sync-badge]')?.remove();
      let box=card.querySelector('[data-sync-card]');
      if(!r){box?.remove();return;}
      if(box?.dataset.revision===data.revision)return;
      if(!box){box=document.createElement('details');box.className='es-card-update';box.dataset.syncCard=p.project_id;const foot=card.querySelector('.card-foot');if(foot)foot.before(box);else card.append(box);}
      box.dataset.revision=data.revision;
      const values=r.sync_state==='stale'||r.sync_state==='unavailable'?[]:(r.measurements||[]).slice(0,3);
      box.innerHTML=`<summary>最新进展 · ${e(names[r.sync_state]||r.sync_state)}</summary><div class="es-card-content"><small>${e(stamp(r.synced_at))}${r.main_table?' · 主表 '+e(r.main_table.id)+' / '+e(r.main_table.version):''}</small><p>${e(r.finding)}</p>${values.length?`<ul>${values.map(m=>`<li>${e(m.method)} · ${e(m.metric)}：<strong>${e(m.value)}${e(m.unit)}</strong></li>`).join('')}</ul>`:''}<p><b>主张影响：</b>${e(r.claim_impact)}</p><p><b>下一步 · ${e(actions[r.next_action?.state]||'待明确')}：</b>${e(r.next_action?.description)}</p><a href="${url(p.project_id)}">查看该课题实验结果 →</a></div>`;
    });
  }
  function projectUpdates(main,pid,events){
    const params=new URLSearchParams(location.hash.split('?')[1]||''), view=params.get('view')||'project-progress';
    if(!['project-progress','run-stage-explorer','results','run-comparison'].includes(view))return;
    const visible=events.filter(r=>r.kind!=='engineering'), engineering=events.filter(r=>r.kind==='engineering');
    if(!events.length)return;
    const target=main.querySelector('[data-main-experiment]')?.closest('.panel')||main.querySelector('.rp-live-panel')||main.querySelector('section.panel')||main.querySelector('.panel');
    if(!target)return;
    let host=main.querySelector('[data-project-sync]');
    if(host?.dataset.revision===data.revision)return;
    if(!host){host=document.createElement('details');host.className='es-project-update';host.dataset.projectSync=pid;target.append(host);}
    host.dataset.revision=data.revision;
    host.innerHTML=`<summary>最新实验进展 · ${visible.length}项${engineering.length?' · 工程记录 '+engineering.length+'项':''}</summary><div class="es-timeline">${visible.slice(0,12).map(event).join('')}</div>${engineering.length?`<details><summary>工程与接口记录（不计主结果）</summary>${engineering.map(event).join('')}</details>`:''}`;
  }
  function mount(){
    if(!data)return;
    const parts=location.hash.split('?')[0].replace(/^#\/?/,'').split('/');
    if(!['experiments','progress','race'].includes(parts[0]))return;
    const main=document.getElementById('main');
    if(!main||!main.querySelector('h1'))return;
    const pid=parts[0]==='experiments'&&parts[1]?decodeURIComponent(parts[1]):null;
    const projectQuery=new URLSearchParams(location.hash.split('?')[1]||'').get('project');
    const selected=data.projects.filter(p=>(!pid||p.project_id===pid)&&(!projectQuery||p.report_id===projectQuery));
    const ids=new Set(selected.map(p=>p.project_id)), events=data.events.filter(r=>ids.has(r.project_id));
    cards(main);
    if(parts[0]==='experiments'){
      main.querySelector('[data-experiment-sync]')?.remove();
      if(pid)projectUpdates(main,pid,events);
      return;
    }
    const revision=data.revision+'|'+location.hash;
    let host=main.querySelector('[data-experiment-sync]');
    if(host?.dataset.revision===revision)return;
    if(!host){host=document.createElement('section');host.className='panel es-panel';host.dataset.experimentSync='';const target=main.querySelector('[data-main-experiment]')?.closest('.panel')||main.querySelector('.rp-provenance')||main.querySelector('.page-title');if(target)target.insertAdjacentElement('afterend',host);else main.prepend(host);}
    host.dataset.revision=revision;
    const count=state=>events.filter(r=>r.sync_state===state).length;
    const ready=count('main_ready'), clues=count('clue_ready'), pending=events.filter(r=>['awaiting_review','awaiting_mapping','source_changed','stale','unavailable'].includes(r.sync_state)).length;
    const visible=events.filter(r=>r.kind!=='engineering').slice(0,pid?12:8), engineering=events.filter(r=>r.kind==='engineering');
    host.innerHTML=`<div class="section-head"><div><div class="eyebrow">EXPERIMENT → EVIDENCE → MAIN TABLE</div><h2>${pid?'本课题主表与线索更新':'实验完成后的自动进展同步'}</h2></div><span class="tag">本地观察器 · ${e(data.observer.registered_projects??0)} 个项目</span></div><div class="es-flow"><span>研究主张/主表绑定</span><span>实验完成收据</span><span>引用核验与来源验收</span><span>可视化进展</span></div><div class="es-stats"><div><strong>${ready}</strong><span>主表证据已同步</span></div><div><strong>${clues}</strong><span>关键线索</span></div><div><strong>${pending}</strong><span>待验收/映射/复核</span></div><div><strong>${count('failed')}</strong><span>失败/取消记录</span></div></div>${!pid?`<div class="es-project-grid">${selected.map(p=>`<a href="${url(p.project_id)}"><b>${e(p.report_id||p.project_id)}</b><span>${p.latest?e(names[p.latest.sync_state]):'已接通 · 尚无新实验收据'}</span><i class="es-track"><i style="width:${p.latest?100:0}%" class="es-${e(p.latest?.sync_state||'empty')}"></i></i></a>`).join('')}</div>`:''}<p class="es-policy">主表数值与关键线索优先；完成任务不自动通过科学门。首次接入不把历史文件冒充新实验。观察器只读已登记本地记录，不查询远端、不执行模型。页面可见时约15秒刷新，来源检查约20秒。</p>${visible.length?`<div class="es-timeline">${visible.map(event).join('')}</div>`:'<p class="es-empty">尚无新增主表/线索收据。执行助手完成验收后提交收据，系统会自动展示；没有收据不能推断实验没有运行。</p>'}${engineering.length?`<details><summary>工程与接口记录 · ${engineering.length}项（不计主结果）</summary>${engineering.map(event).join('')}</details>`:''}${data.observer.errors?.length?`<p class="es-warning">${data.observer.errors.length}项收据/配置未通过读取校验，未计入有效主表证据。</p>`:''}`;

  }
  async function refresh(){if(busy||document.hidden)return;busy=true;try{const response=await fetch('/api/experiment-sync',{cache:'no-cache'});if(response.ok){data=await response.json();mount();}}catch(_){/* Existing research views remain usable if observer unavailable. */}finally{busy=false;}}
  window.addEventListener('hashchange',()=>setTimeout(()=>{mount();refresh();},0));
  document.addEventListener('DOMContentLoaded',()=>{const main=document.getElementById('main');new MutationObserver(()=>mount()).observe(main,{childList:true});refresh();});
  setInterval(refresh,15000);
  return {refresh,mount};
})();
