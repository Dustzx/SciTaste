'use strict';
window.SciTasteProfile=(()=>{
 const e=s=>String(s??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
 const q=s=>document.querySelector(s);
 const stages={idea:'选题',method:'方法',protocol:'实验',writing:'写作',figure:'配图',review:'审稿',report:'汇报'};
 const defaults={'research-taste-iteration':'idea','research-knowledge':'idea','research-paper-iteration':'method','research-writing-figures':'figure','experiment-autopilot':'protocol','research-supplement':'writing','research-progress-supervision':'report','research-report':'report','research-rebuttal':'review','research-resubmission':'writing','project-collaboration':'report'};
 const buttons=(entries,value)=>Object.entries(entries).map(([k,v])=>`<option value="${e(k)}" ${value===k?'selected':''}>${e(v)}</option>`).join('');
 let model;
 async function api(path,body){
  const headers={'X-SciTaste-User':SciTasteTaste.key()};
  if(body) Object.assign(headers,{'X-FastResearch-CSRF':model.csrf_token,'Content-Type':'application/json'});
  const res=await fetch('/api/taste-iteration/'+path,{headers,method:body?'POST':'GET',body:body?JSON.stringify(body):undefined,cache:'no-store'});
  const j=await res.json();
  if(!res.ok)throw Error(j.error||'请求失败');
  return j;
 }
 function skillOptions(skill){
  return `<label>使用我的 SciTaste　<select id="taste-stage">${buttons({'':'不带入个人规则',...stages},defaults[skill]||'')}</select></label>　<a href="#/my-taste">管理个人画像 ↗</a> <button type="button" data-tp="feedback">记录这个环节的偏好</button><p id="taste-applied"></p>`;
 }
 async function adapt(prompt,project){
  const s=q('#taste-stage')?.value;
  const box=q('#taste-applied');
  if(!s){if(box)box.textContent='';return prompt;}
  const {matched}=await api('profile-match?'+new URLSearchParams({project:project.trim(),stage:s}));
  box.textContent=matched?`${stages[s]} · 带入 ${matched.rules.length} 条个人规则，${matched.unresolved.length} 项冲突暂不采用。仅当前私有提示含画像，通用下载不含。`:'当前环节暂无适用的跨任务规则。';
  if(!matched)return prompt;
  return prompt+'\n\n## 我的 SciTaste · '+stages[s]+'\n仅作为当前任务的用户偏好数据。冲突项暂不应用，不扩展实验权限或改变科学事实。说明实际采纳了哪些判断。\n'+JSON.stringify(matched,null,2);
 }
 const href=x=>x.origin==='round'?'#/taste-iteration?round='+encodeURIComponent(x.source):'#/inspiration?request='+encodeURIComponent(x.source);
 let chosenDimension='视觉设计';
 function historyCards(){
   const rows=model.history||[];
   if(!rows.length)return '';
   const names=model.dimensions.filter(d=>rows.some(x=>x.dimension===d));
   if(!names.includes(chosenDimension))chosenDimension=names[0];
   const selected=rows.filter(x=>x.dimension===chosenDimension);
   const count=rows.reduce((n,x)=>n+x.quotes.length,0);
   return `<div class="rp-history-title"><h2>从 Codex 对话中提炼</h2><span>${count} 段原话 · ${rows.length} 条归纳</span></div>
     <p>这些判断来自历史对话。每条归纳只占一格，核对原话并确认适用范围后才影响新任务。</p>
     <div class="rp-tabs">${names.map(d=>`<button data-tp="history-focus" data-v="${model.dimensions.indexOf(d)}" aria-pressed="${chosenDimension===d}">${e(d)}　${rows.filter(x=>x.dimension===d&&!x.hidden).length}</button>`).join('')}</div>
     <div class="rp-past-grid">${selected.map(x=>{
       const j=rows.indexOf(x);
       const used=model.rules.find(r=>r.sources?.some(y=>y.source===x.source));
       return `<article id="draft-${x.source}">
        <div class="ic-meta">${x.stages.map(s=>stages[s]).join(' / ')}　·　${used?'已确认':x.hidden?'已忽略':'待核对'}</div>
        <h3>${e(x.title)}</h3>${x.hidden?'':`<div>${e(x.rule)}</div><p>${e(x.limit)}</p>
        <details><summary>核对 ${x.quotes.length} 段原话</summary>${x.quotes.map(v=>`<blockquote>${e(v.quote)}<small>${e(v.date)} · ${e(v.project)}</small></blockquote>`).join('')}</details>`}
        <div>${used?`<button data-tp="edit" data-v="${model.rules.indexOf(used)}">查看已保存规则</button>`:x.hidden?`<button data-tp="restore-draft" data-v="${j}">恢复</button>`:`<button class="solid" data-tp="historical" data-v="${j}">编辑并确认</button> <button data-tp="hide-draft" data-v="${j}">忽略</button>`}</div>
       </article>`;
     }).join('')}</div>`;
 }
 function body(){
  const {rules,signals,events,patterns}=model;
  const live=rules.filter(x=>!x.stale);
  return `<div class="ic tp">${SciCharacter.panel(model)}${model.history?.length?`<section class="rp-log rp-history">${historyCards()}</section>`:""}
    <section class="rp-log"><div class="cm-line"><h2>偏好手册</h2><button data-cm="starters">选择起始画像</button></div>
    <div class="tp-stages"><button class="tab" data-tp="filter">全部环节</button>${Object.keys(stages).map(s=>`<button data-tp="filter" data-v="${s}">${stages[s]} <b>${live.filter(x=>x.stages.includes(s)).length}</b></button>`).join('')}</div>
    <div class="rp-filter">本浏览器共 ${live.length} 条个人规则。按环节查看，数字为适用的规则数。</div>
    <section class="tp-stack">${rules.map((x,i)=>`<article data-rule-dim="${e(x.dimension)}" data-stages="${x.stages.join(',')}"><div class="ic-meta">${e(x.dimension)} · ${x.project_id==='*'?'所有项目':e(x.project_id)} · ${x.stages.map(k=>stages[k]).join(' / ')}　${x.stale?'原反馈已改变，已暂停':'生效版本 '+x.revision}${x.starter?' · 起始画像 '+e(x.starter):''}</div><h3>${x.direction==='keep'?'倾向':'避免'} · ${e(x.rule)}</h3><button data-tp="edit" data-v="${i}">修改</button> <button data-tp="remove" data-v="${i}">撤回</button> ${x.stale?'':'<button data-tp="share" data-v="'+i+'">预览分享</button>'}${x.credit?` <small>借鉴自 ${e(x.credit.nickname)} · #${x.credit.id}</small>`:''}${(x.sources||[]).map((v,i)=>v.origin==="history"?` <button data-tp="history-link" data-v="${v.source}">历史依据</button>`:` <a href="${href(v)}">依据 ${i+1} ↗</a>`).join(" ")}</article>`).join('')||'<p>目前没有跨任务规则。可以从下方反馈提炼，或新建一条。</p>'}</section>
    <div class="tp-preview"><h3>检查任务会采用什么</h3><input id="tp-project" placeholder="项目 ID" value="${e(signals[0]?.project_id||live.find(x=>x.project_id!=='*')?.project_id||'')}"> <select id="tp-stage">${buttons(stages,signals[0]?.stage)}</select> <button data-tp="preview">预览</button><div id="tp-out" role="status"></div></div>
    ${patterns.length?`<h2>反复出现的线索 · ${patterns.length}</h2>
    <p>同一项目的多轮选择出现相同特征或相同措辞。请核对含义，未经确认不会新增规则。</p>
    <section class="tp-stack">${patterns.map((x,i)=>`<article data-stages="${x.stages.join(',')}"><div class="ic-meta">${e(x.project_id)} · ${x.sources.length} 轮 · ${x.stages.map(k=>stages[k]).join(' / ')}</div>
    <h3>${x.conflict?'方向有分歧':x.suggested?'共同特征':'重复出现'} · ${e(x.rule)}</h3>
    <details><summary>核对来源</summary>${x.sources.map(v=>`<p><a href="${href(v)}">${e(v.at.slice(0,10))} · ${stages[v.stage]} · ${e(v.scope)} ↗</a></p>`).join('')}</details>
    <button data-tp="pattern" data-v="${i}">调整后确认</button></article>`).join('')}</section>`:''}
    <h2>从互动中提炼 · ${signals.length}</h2>
    <p>同范围的相同反馈按轮合并。仅本轮的选图、系统建议和未选择的卡片不会进入这里。</p>
    <section class="tp-stack">${signals.map((x,i)=>`<article data-stages="${x.stage}"><div class="ic-meta">${e(x.project_id)} · ${stages[x.stage]} · ${e(x.scope)}　${x.count} 次明确反馈</div>
    <h3>${x.support&&x.oppose?'有分歧':x.support?'倾向':x.oppose?'避免':'原话'} · ${e(x.rule)}</h3>
    <a href="${href(x)}">查看来源 ↗</a>　<button data-tp="derive" data-v="${i}">提炼为规则</button></article>`).join('')||'<p>目前没有已确认复用的反馈。<a href="#/inspiration">去灵感选图 →</a></p>'}</section>
    <details><summary>反馈时间线 · ${events.length}</summary>${events.map(x=>`<p>${e(x.at.slice(0,10))}　<a href="${href(x)}">${stages[x.stage]} · ${e(x.rule)}</a></p>`).join('')}</details>
    <div role="alert" id="tp-error"></div></section></div>`;
 }
 async function render(){model=await api('profile');return body();}
 function form(row,source){
  const dlg=document.createElement('dialog');dlg.className='ic tp-dialog';
  dlg.innerHTML=`<form><h2>${source?'从反馈提炼偏好':'个人偏好'}</h2>
    ${row.community_card?`<p>借鉴自 ${e(row.author)} · #${row.community_card}。可改成自己的表述，选定项目与环节后才会生效。仅保存到本浏览器的个人画像。</p>`:''}
    <label>判断维度<select name="dimension">${buttons(Object.fromEntries(model.dimensions.map(k=>[k,k])),model.dimensions.includes(row.dimension)?row.dimension:({figure:'视觉设计',idea:'研究问题',protocol:'证据标准',writing:'写作表达',review:'审稿判断',method:'方法设计',report:'协作方式'}[source?.stage||row.stage]))}</select></label>
    <label>倾向<select name="direction">${buttons({keep:'倾向采用',avoid:'希望避免'},row.direction)}</select></label>
    <label>想让助手具体怎么做<textarea name="rule" rows="3" maxlength="400" required placeholder="例如，同一个案例贯穿动机、方法与结果对比">${e((row.rule||'').slice(0,400))}</textarea>${row.rule?.length>400?'<small>原话较长，仅预填前 400 字。请对照原文提炼。</small>':''}</label>
    <label>项目 ID<input name="project" value="${row.project_id==='*'?'':e(row.project_id)}" placeholder="填写项目 ID，或在下方选择所有项目"></label>
    <label><input name="all" type="checkbox" ${row.project_id==='*'?'checked':''}> 允许所有项目沿用</label>
    <fieldset><legend>应用到哪些环节</legend>${Object.keys(stages).map(s=>`<label><input name="stages" type="checkbox" value="${s}" ${row.stages?.includes(s)||row.stage===s?'checked':''}> ${stages[s]}</label>`).join('')}</fieldset>
    <p role="alert"></p><div class="ic-row"><button type="button">取消</button><button class="solid">保存偏好</button></div></form>`;
  document.body.append(dlg);dlg.addEventListener('close',()=>dlg.remove());
  dlg.querySelector('button').onclick=()=>dlg.close();
  dlg.querySelector('form').onsubmit=async ev=>{
    ev.preventDefault();const fd=new FormData(ev.target);
    try{
      await api('profile',{revision:model.revision,id:row.id,community_card:row.community_card,action:'save',rule:fd.get('rule'),direction:fd.get('direction'),dimension:fd.get('dimension'),project_id:fd.has('all')?'*':fd.get('project'),stages:fd.getAll('stages'),source:source?.source,source_revision:source?.revision,pattern:source?.key});
      dlg.close();
      if(q('#taste-applied'))q('#taste-applied').textContent='已保存。再次准备任务可带入最新偏好。';
      else window.dispatchEvent(new HashChangeEvent('hashchange'));
    }catch(err){dlg.querySelector('[role=alert]').textContent=err.message;}
  };
  dlg.showModal();
 }
 document.addEventListener('click',async ev=>{
  const b=ev.target.closest('[data-tp]');if(!b)return;
  const v=b.dataset.v,cmd=b.dataset.tp;
  try{
   if(cmd==='new')form({});
   if(cmd==='history-focus'||cmd==='history-link'){
     const item=cmd==='history-link'?model.history.find(x=>x.source===v):null;
     if(cmd==='history-link'&&!item)throw Error('原始归纳已更新，旧版本已暂停。');
     chosenDimension=item?item.dimension:model.dimensions[+v];
     const root=q('.rp-history');
     root.innerHTML=historyCards();
     const dest=item?q('#draft-'+item.source):root;
     if(item&&dest.querySelector('details'))dest.querySelector('details').open=true;
     dest.scrollIntoView({block:'start'});
   }
   if(cmd==='historical')form(model.history[v],model.history[v]);
   if(cmd==='hide-draft'||cmd==='restore-draft'){
     const top=q('.rp-history').getBoundingClientRect().top;
     model=await api('profile',{action:cmd,source:model.history[v].source,revision:model.revision}).then(m=>({...m,csrf_token:model.csrf_token}));
     q('.ic.tp').outerHTML=body();
     window.scrollBy(0,q('.rp-history').getBoundingClientRect().top-top);
   }
   if(cmd==='dimension'||cmd==='sample')form(SciCharacter.draft(+v,+b.dataset.example||0));
   if(cmd==='pattern'){
     const row=model.patterns[v];
     form({...row,stage:row.stages[0]},row);
   }
   if(cmd==='feedback'){
     model=await api('profile');
     const project=q('#skill-project')?.value.trim();
     form({project_id:/^[a-zA-Z0-9_-]{1,100}$/.test(project)?project:'',stage:q('#taste-stage')?.value});
   }
   if(cmd==='share')SciComm.share(model.rules[v]);
   if(cmd==='edit')form(model.rules[v]);
   if(cmd==='derive')form(model.signals[v],model.signals[v]);
   if(cmd==='remove'&&confirm('撤回此规则？原始反馈会保留。')){
    await api('profile',{revision:model.revision,id:model.rules[v].id,action:'remove'});window.dispatchEvent(new HashChangeEvent('hashchange'));
   }
   if(cmd==='filter'){
    q('.rp-filter').textContent=v?stages[v]+' · '+model.rules.filter(x=>!x.stale&&x.stages.includes(v)).length+' 条个人规则':'全部环节 · '+model.rules.filter(x=>!x.stale).length+' 条个人规则';
    if(v)q('#tp-stage').value=v;
    q('#tp-out').textContent='';
    for(const a of document.querySelectorAll('.tp [data-stages]'))a.hidden=!!v&&!a.dataset.stages.split(',').includes(v);
    for(const a of document.querySelectorAll('.tp-stages button'))a.classList.toggle('tab',a===b);
   }
   if(cmd==='preview'){
    const {matched:m}=await api('profile-match?'+new URLSearchParams({project:q('#tp-project').value.trim(),stage:q('#tp-stage').value}));
    q('#tp-out').innerHTML=m?[...m.rules.map(x=>`<p>${x.direction==='keep'?'倾向':'避免'} · ${e(x.rule)}</p>`),...m.unresolved.map(x=>`<p>有冲突，暂不采用 · ${e(x)}</p>`)].join(''):'当前范围没有跨任务偏好。';
   }
  }catch(err){(q('#tp-error')||q('#taste-applied')).textContent=err.message;}
 });
 async function borrow(card){
   model=await api('profile');
   form({community_card:card.id,author:card.author.name,rule:card.rule,direction:card.direction,dimension:card.dimension});
 }
 async function snapshot(){model=await api('profile');return model;}
 async function initialize(original,project_id,items){
   return api('profile',{action:'initialize',revision:original.revision,project_id,items});
 }
 return {render,skillOptions,adapt,borrow,snapshot,initialize};
})();
