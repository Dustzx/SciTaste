'use strict';
window.SciTasteCards = (() => {
  const e = s => String(s??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const link = id => '#/inspiration?request='+encodeURIComponent(id);
  const key = () => window.SciTasteTaste.key();
  const header = {'open':'挑选中','done':'已完成','withdrawn':'已撤回','more':'等待补图','skip':'已跳过'};
  const el = s => document.querySelector(s);
  const btn = (cmd,txt,cls='',id='')=>`<button type="button" class="${cls}" data-ic="${cmd}" data-id="${e(id)}">${txt}</button>`;
  const uniq = a => [...new Set(a)];
  const toggle = (a,v) => a.includes(v)?a.filter(x=>x!==v):[...a,v];
  let r,d,csrf,busy=false,editing=false,assets=new Map(),timer=0;
  function free(){
    clearTimeout(timer);
    for(const u of assets.values()) URL.revokeObjectURL(u);
    assets.clear();
    const modal=el('#ic-modal');if(modal){modal.close();modal.remove();}
  }
  window.addEventListener('hashchange', free);
  function storage(id){return 'scitaste.cards.'+key().slice(0,16)+'.'+id;}
  function read(id,fallback){try{return JSON.parse(localStorage.getItem(storage(id)))??fallback;}catch{return fallback;}}
  function write(id,data){localStorage.setItem(storage(id),JSON.stringify(data));}
  async function api(endpoint,payload){
    const headers={'X-SciTaste-User':key()};
    if(payload) Object.assign(headers,{'X-FastResearch-CSRF':csrf,'Content-Type':'application/json'});
    const resp=await fetch('/api/taste-iteration/'+endpoint,{headers,cache:'no-store',method:payload?'POST':'GET',body:payload?JSON.stringify(payload):undefined});
    const x=await resp.json();
    if(!resp.ok)throw Error(x.error||'请求失败，请刷新后重试');
    return x;
  }
  function reload(){window.dispatchEvent(new HashChangeEvent('hashchange'));}
  async function render(params){
    free();
    const rid=params.get('request');
    const here=location.hash;
    try{
      if(!rid){
        const {items}=await api('choices');
        const history=[...items,...read('recent',[]).filter(x=>!items.some(y=>y.id===x.id))];
        return `<div class="ic"><div class="page-title"><div><span class="eyebrow">SCITASTE / INSPIRATION</span><h1>灵感选图</h1><p>按项目和图的用途积累自己的参考与偏好。打开一轮可以回看、修改或撤回。</p></div><div>${btn("import-new","＋ 导入论文链接","solid")} <a class="button" href="#/my-taste">我的科研画像 →</a></div></div>
          ${history.length?history.map(x=>`<a class="ic-history" href="${link(x.id)}"><div><small>${e(x.bounds.project_id)} · ${e(x.bounds.scope)}</small><h3>${e(x.title)}</h3></div><b>${header[x.state]||'继续挑选'} →</b></a>`).join(''):'<section class="panel"><h2>从一张要画的图开始</h2><p>在对话里告诉助手你要画什么图，例如“帮我找双路检索方法图，用 SciTaste 选参考”。打开助手返回的本机选图链接后，这里会保留入口。</p></section>'}</div>`;
      }
      const result=await api('choice?id='+encodeURIComponent(rid));
      if(here!==location.hash)return '';
      r=result; csrf=r.csrf_token;
      write('recent',[{id:r.id,bounds:r.bounds,title:r.title},...read('recent',[]).filter(x=>x.id!==r.id)].slice(0,30));
      const old=read(r.id,{});
      const draft=old.revision===r.revision || (r.state==='open' && r.decision?.action==='more' && old.revision===r.revision-1);
      d={selected:[],keep:[],avoid:[],note:'',reuse:false,pages:[],index:0,tab:'all',...(draft?old:r.decision),revision:r.revision};
      editing=['open','more'].includes(r.state)||(draft&&old.editing===true);
      if(!d.pages.length){if(unread().length)nextPage();else d.pages=[d.selected.slice(0,6)];}
      return '<div id="ic-root" class="ic"></div>';
    }catch(err){return `<div class="panel"><h1>灵感选图</h1><p>${e(err.message)}</p><a href="#/inspiration">返回我的选图</a></div>`;}
  }
  const card=id=>r.cards.find(c=>c.id===id);
  function matching(c) {
    const old=r.previous?.traits||{};
    const positive=[],negative=[];
    const profile=r.personal_profile;
    for(const x of c.traits){
      if(d.keep.includes(x)) positive.push(x);
      else if(d.avoid.includes(x)) negative.push(x);
      else if(!profile?.unresolved.includes(x)){
        const rules=profile?.rules.filter(v=>v.rule===x)||[];
        const keep=old[x]?.keep||rules.some(v=>v.direction==='keep');
        const avoid=old[x]?.avoid||rules.some(v=>v.direction==='avoid');
        if(keep&&!avoid)positive.push(x);
        if(avoid&&!keep)negative.push(x);
      }
    }
    return {positive,score:positive.length-negative.length};
  }
  function unread(){const seen=new Set(d.pages.flat());return r.cards.filter(c=>!seen.has(c.id)&&!d.selected.includes(c.id));}
  function nextPage(){
    const pool=unread().sort((a,b)=>matching(b).score-matching(a).score);
    if(pool.length){d.pages.push(pool.slice(0,6).map(c=>c.id));d.index=d.pages.length-1;}
    d.tab='all';
  }
  async function hydrate(){
    const id=r.id;
    await Promise.all([...document.querySelectorAll('[data-ic-img]')].map(async n=>{
      const cid=n.dataset.icImg;
      try{
        if(!assets.has(cid)){
          const resp=await fetch('/api/taste-iteration/choice-image?'+new URLSearchParams({id,card:cid}),{headers:{'X-SciTaste-User':key()}});
          if(!resp.ok)throw Error();
          const blob=await resp.blob();
          if(!n.isConnected||id!==r.id)return;
          if(!assets.has(cid))assets.set(cid,URL.createObjectURL(blob));
        }
        n.src=assets.get(cid);
      }catch{n.alt='原图暂不可用，请刷新重试';}
    }));
  }
  const img=c=>`<img data-ic-img="${c.id}" alt="${e(c.title+' '+c.figure)}">`;
  function tile(c){
    const on=d.selected.includes(c.id), m=matching(c);
    return `<article class="ic-tile ${on?'picked':''}">
      <button type="button" class="ic-preview" data-ic="zoom" data-id="${c.id}" aria-label="查看大图 ${e(c.title)}">${img(c)}<span>⤢</span></button>
      <div class="ic-info"><div class="ic-meta">${e(c.venue)} · ${e(c.figure)}</div>
      <div class="ic-row"><a target="_blank" rel="noopener noreferrer" href="${e(c.url)}">${e(c.title)} ↗</a>
      ${editing?btn('pick',on?'✓ 已选':'＋ 加入',on?'solid':'add',c.id):''}</div>
      <p>${e(c.insight)}</p>
      <div class="ic-traits">${c.traits.map(x=>`<span class="${m.positive.includes(x)?'fit':''}">${m.positive.includes(x)?'✓ ':''}${e(x)}</span>`).join('')}</div></div></article>`;
  }
  function summary(){
    const traits=new Map();
    for(const id of d.selected)for(const t of card(id).traits)traits.set(t,(traits.get(t)||0)+1);
    const choices=uniq([...d.keep,...d.avoid,...[...traits].sort((a,b)=>b[1]-a[1]).map(x=>x[0])]);
    const previous=r.previous;
    const profile=r.personal_profile;
    const applied=profile?`<details open><summary>本轮画像 · ${profile.rules.length} 条</summary>
      ${profile.rules.map(x=>`<p>${x.direction==='keep'?'借鉴':'避免'} · ${e(x.rule)}</p>`).join('')}
      ${profile.unresolved.map(x=>`<p>有分歧，暂不用 · ${e(x)}</p>`).join('')}
      <a href="#/my-taste">查看与调整 →</a></details>`:'';
    const old=previous?Object.entries(previous.traits).map(([t,x])=>`<span>${x.keep&&x.avoid?'有分歧':x.keep?'偏好':'避免'} · ${e(t)} ×${x.keep+x.avoid}</span>`).join(''):'';
    return `<aside class="ic-side"><div class="ic-row"><h2>我的 SciTaste</h2><b>${d.selected.length} 张</b></div>
    <div class="ic-minis">${d.selected.map(id=>btn('zoom',img(card(id)),'mini',id)).join('')}</div>
    ${editing?`<h3>${d.selected.length>1?'提炼选图共性':'想借鉴什么？'}</h3>
    <p>${choices.length?'数字表示所选图中出现的次数。点＋保留，点 − 避免，再点取消。':d.selected.length?'可以在下方写出喜欢的细节，例如图文对应方式。':'先选几张图，它们的共同特点会出现在这里。'}</p>
    <div class="ic-votes">${choices.map(x=>`<div><span>${e(x)} <small>${traits.get(x)||0}/${d.selected.length}</small></span>
    ${btn('keep','＋',d.keep.includes(x)?'solid':'',x)}${btn('avoid','−',d.avoid.includes(x)?'against':'',x)}</div>`).join('')}</div>
    <textarea aria-label="偏好补充" id="ic-note" maxlength="600" rows="2" placeholder="可选，例如只借鉴第二张的连线">${e(d.note)}</textarea>
    <label class="ic-reuse"><input type="checkbox" id="ic-reuse" ${d.reuse?'checked':''}> 后续同项目、同类图也沿用</label>`:''}
    <div class="ic-brief"><b>${editing?'本轮绘图指引':'已提交的绘图指引'}</b>
    <p>${d.keep.length?'借鉴 '+e(d.keep.join('、')):''}${d.avoid.length?'　避免 '+e(d.avoid.join('、')):''}${!d.keep.length&&!d.avoid.length&&!(r.decision?.rules?.length&&!editing)?'仅参考所选图片，不推断细节偏好。':''}</p>${!editing?(r.decision?.rules||[]).map(x=>`<p>${x.direction==="keep"?"借鉴":"避免"} · ${e(x.title)}</p>`).join(""):""}<p id="ic-note-preview">${e(d.note)}</p></div>
    ${editing?`<div class="ic-commit">${btn('done','选择完成 →','solid') }${btn('skip','跳过')}</div><small>${d.reuse?'提交后可回看、修改或撤回。':'只用于本轮。换一批不会记为不喜欢。'}</small>`:''}
    ${applied}${previous?`<details open><summary>此前确认 · ${previous.rounds} 轮</summary><div class="ic-traits">${old}</div>${previous.evidence.map(x=>`<a href="${link(x.request_id)}">${e(x.note||'回看依据')} ↗</a>`).join('<br>')}</details>`:''}</aside>`;
  }
  function suggestions(){
    if(editing||r.state!=='done')return '';
    const ref=r.reflection;
    if(!ref&&!r.agent_linked)return '<div class="ic-brief">这是自主导入的参考。可复制绘图指引给助手，或在 <a href="#/my-taste">我的科研画像</a> 中整理偏好。</div>';
    if(!ref)return '<div class="ic-brief">原图已保存。助手回传分析后，这里会出现可以逐条确认的建议。 <button data-ic="reload">检查更新</button></div>';
    const votes=Object.fromEntries((r.decision.rules||[]).map(x=>[x.key,x.direction]));
    return `<section class="ic-refine"><h2>从这次选择中提炼</h2>
    <p>${r.decision.refined?'已保存你的判断。可以随时调整。':'以下是助手的理解。只采纳你明确点过的条目。'}</p>
    ${ref.preview?`<button class="ic-example" data-ic="example"><img data-ic-img="${ref.preview.sha256}" alt="基于参考图的构图示意"></button><small>构图试样 · 未替换原稿，点图放大</small>`:''}
    ${ref.suggestions.map(h=>`<article data-rule="${h.key}"><div class="ic-row"><h3>${e(h.title)}</h3><button data-ic="zoom" data-id="${h.source}">看原图</button></div><p>${e(h.observation)}</p>
    <div>${e(h.apply)}</div><div class="ic-vote">${btn('yes','想借鉴',votes[h.key]==='keep'?'solid':'')}${btn('no','希望避免',votes[h.key]==='avoid'?'against':'')}</div></article>`).join('')}
    <textarea id="ic-correction" maxlength="600" rows="2" placeholder="还可以用自己的话纠正或补充">${e(d.note)}</textarea>
    <div class="ic-row"><label><input id="ic-remember" type="checkbox" ${d.reuse?'checked':''}> 同项目同类图沿用</label>${btn('refine','保存我的判断','solid')}</div>
    <p>想用于写作、选题或其他项目时，到 <a href="#/my-taste">我的科研画像</a> 确认适用范围。</p></section>`;
  }
  function importPaper(attached){
    const modal=document.createElement('dialog');modal.id='ic-modal';modal.className='ic ic-dialog';
    modal.innerHTML=`<div class="ic-row"><h2>从论文中选图</h2>${btn('close','关闭')}</div>
      <form class="ic-url"><input required type="url" placeholder="粘贴论文页或 PDF 链接" aria-label="论文链接"><button class="solid">解析论文</button></form>
      <p>支持 arXiv、ACL Anthology、CVF、NeurIPS 和 OpenReview。最多 32 MiB，前 32 页中提取至多 24 张图。仅供本机参考。</p>
      ${attached?'':'<div><small>下方分别是项目 ID 与图的用途，可按项目修改。</small></div><div class="ic-url"><input id="ic-project" aria-label="项目 ID" placeholder="项目 ID" value="personal"><input id="ic-scope" aria-label="图的用途" placeholder="图的用途" value="method"></div>'}
      <div id="ic-progress" role="status"></div><div class="ic-imports"></div>
      <div class="ic-row ic-import-footer"><span>自动裁图可能不完整，可切换到整页，或打开原文。</span><button id="ic-attach" class="solid" disabled>加入已选</button></div>`;
    document.body.append(modal);modal.showModal();
    const ctrl=new AbortController(),urls=[],picked=new Set(),area=modal.querySelector('.ic-imports');
    const submit=el('#ic-attach'),status=el('#ic-progress');
    let result;
    modal.addEventListener('close',()=>{ctrl.abort();urls.forEach(u=>URL.revokeObjectURL(u));modal.remove();});
    modal.querySelector('form').onsubmit=async ev=>{
      ev.preventDefault();
      const go=ev.target.querySelector('button');go.disabled=true;
      area.innerHTML='';picked.clear();submit.disabled=true;submit.textContent='加入已选';status.textContent='正在下载并定位图注，请稍候…';
      try{
        if(!attached)csrf=(await api('choices')).csrf_token;
        result=await api('paper',{url:ev.target.querySelector('input').value.trim()});
        if(!modal.isConnected)return;
        const figs=result.cards.filter(c=>!c.figure.startsWith('整页'));
        status.textContent=`找到 ${figs.length} 张图 · ${result.cards[0].title}`;
        const show=(page)=>{
          area.scrollTop=0;
          area.innerHTML=`<div class="ic-tools"><button data-show="fig" ${!figs.length?'disabled':''} class="${!page?'tab':''}">候选图</button><button data-show="page" class="${page?'tab':''}">整页</button></div><div class="ic-grid">${result.cards.filter(c=>page===c.figure.startsWith('整页')).map(c=>`<article class="ic-tile ${picked.has(c.id)?'picked':''}"><button class="ic-preview" data-view="${c.id}" disabled aria-label="放大 ${e(c.figure)}"><img alt="${e(c.figure)}"><span>⤢</span></button><div class="ic-info"><div class="ic-row"><strong>${e(c.figure)}</strong><a href="${e(c.url)}" target="_blank" rel="noopener noreferrer">原页 ↗</a></div><p>${e(c.insight)}</p><button data-toggle="${c.id}" class="${picked.has(c.id)?'solid':''}">${picked.has(c.id)?'✓ 已选':'＋ 选择'}</button></div></article>`).join('')}</div>`;
          area.querySelectorAll('[data-show]').forEach(b=>b.onclick=()=>show(b.dataset.show==='page'));
          area.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{
            const c=result.cards.find(x=>x.id===b.dataset.view);
            const detail=document.createElement('dialog');detail.className='ic ic-dialog ic-enlarge';
            detail.innerHTML=`<div class="ic-row"><strong>${e(c.figure)} · ${e(c.title)}</strong><button type="button">关闭 ×</button></div>
              <div class="ic-big"><img alt="${e(c.figure)}"></div>
              <div class="ic-row"><span>${e(c.insight)}</span><button class="solid" type="button">${picked.has(c.id)?'移出已选':'＋ 选择这张'}</button></div>`;
            modal.append(detail);
            const photo=detail.querySelector('img');photo.src=b.querySelector('img').src;
            photo.onclick=()=>photo.classList.toggle('expanded');
            detail.querySelector('button').onclick=()=>detail.close();
            detail.querySelector('.solid').onclick=()=>{b.closest('article').querySelector('[data-toggle]').click();detail.close();};
            detail.onclose=()=>detail.remove();detail.showModal();
          });
          area.querySelectorAll('[data-toggle]').forEach(b=>b.onclick=()=>{
            const id=b.dataset.toggle; if(picked.has(id))picked.delete(id);else picked.add(id);
            const tile=b.closest('article');tile.classList.toggle('picked',picked.has(id));
            const cb=tile.querySelector('.ic-info button');cb.classList.toggle('solid',picked.has(id));cb.textContent=picked.has(id)?'✓ 已选':'＋ 选择';
            submit.disabled=!picked.size;submit.textContent='加入已选 · '+picked.size;
          });
          area.querySelectorAll('img').forEach(async img=>{
            try{
              const res=await fetch('/api/taste-iteration/import-image?'+new URLSearchParams({token:result.token,card:img.parentNode.dataset.view}),{headers:{'X-SciTaste-User':key()},signal:ctrl.signal});
              if(!res.ok)throw Error();
              const blob=await res.blob();
              if(img.isConnected){img.src=URL.createObjectURL(blob);urls.push(img.src);img.parentNode.disabled=false;}
            }catch{img.alt='预览加载失败';}
          });
        };show(!figs.length);
      }catch(err){status.textContent=err.message;}finally{go.disabled=false;}
    };
    submit.onclick=async()=>{
      submit.disabled=true;
      try{
        const target=attached?{id:r.id,revision:r.revision,deck_sha:r.deck_sha}:{project_id:el('#ic-project').value.trim(),scope:el('#ic-scope').value.trim(),stage:'figure',title:result.cards[0].title};
        const rep=await api('attach',{...target,token:result.token,chosen:[...picked]});
        const next=attached?d:{pages:[],selected:[],index:0};
        write(rep.id,{...next,revision:rep.revision,selected:uniq([...next.selected,...picked]),tab:'selected',editing:true});
        modal.close();
        if(attached)reload();else location.hash=link(rep.id);
      }catch(err){submit.disabled=false;status.textContent=err.message;}
    };
  }

  function paint(){
    const root=el('#ic-root');if(!root)return;
    const n=unread().length;
    const tray=d.tab==='selected'||!editing;
    const list=tray?d.selected:(d.pages[d.index]||d.selected);
    const pending=r.state==='more';
    root.innerHTML=`<div class="ic-top"><div><a href="#/inspiration">← 灵感选图</a>　/　${e(r.bounds.project_id)} · ${e(r.bounds.scope)}</div><div>${btn('import','＋ 导入论文链接','add')}　<a href="#/my-taste">我的科研画像 ↗</a>　<span>${pending?header.more:editing?'挑选中':header[r.state]}</span></div></div>
    <h1>${e(r.title)}</h1>
    <p class="ic-lead">${editing?'点图看细节，跨批次挑选。确认的特征会优先用于下一批推荐。':r.state==='done'?'选择已保存。'+(d.reuse?'后续同范围任务会读取这些偏好。':'仅本轮使用。'):'此次未留下生效偏好。'}</p>
    <div id="ic-error" role="status"></div>
    <div class="ic-body"><div>
    <div class="ic-tools">${editing?`${btn('all','第 '+(d.index+1)+' 批',!tray?'tab':'')}${btn('selected','已选 '+d.selected.length,tray?'tab':'')}
    <span class="ic-fill"></span>${d.index>0?btn('prev','上一批'):''}${d.index<d.pages.length-1?btn('next','下一批'):''}${n?btn('shuffle','↻ 换一批 · 余 '+n,'add'):pending?'<span>正在等候新参考…</span>':r.state==='open'&&r.agent_linked?btn('more','请助手再找一批','add'):''}`:
    `${btn('edit','重新挑选','add')}${r.state==='done'?btn('withdrawn','撤回本轮'):''}${btn('copy','复制绘图指引')}`}</div>
    ${suggestions()}<div class="ic-grid">${list.map(id=>tile(card(id))).join('')||'<p>没有已选图片。</p>'}</div>
    </div>${summary()}</div>`;
    for(const b of root.querySelectorAll('[data-ic=keep],[data-ic=avoid]')){
      b.setAttribute('aria-pressed',String(d[b.dataset.ic].includes(b.dataset.id)));
      b.setAttribute('aria-label',(b.dataset.ic==='keep'?'借鉴':'避免')+b.dataset.id);
    }
    if(editing)root.querySelector('[data-ic=done]').disabled=!d.selected.length;
    hydrate();
  }
  function mount(){
    if(!el('#ic-root'))return;
    paint();
    if(r.state==='more'||(!editing&&r.agent_linked&&r.state==='done'&&!r.reflection&&Date.now()-Date.parse(r.decision.at)<600000)){
      const id=r.id;
      timer=setTimeout(async function check(){
        if(!el('#ic-root')||r.id!==id||(editing&&r.state!=='more')||Date.now()-Date.parse(r.decision.at)>600000)return;
        try{const latest=await api('choice?id='+id);if(!el('#ic-modal')&&(latest.revision!==r.revision||latest.reflection?.sha!==r.reflection?.sha)){reload();return;}}catch{}
        timer=setTimeout(check,4000);
      },4000);
    }
  }
  function save(){write(r.id,{...d,editing});}
  function zoom(c){
    const modal=document.createElement('dialog'); modal.className='ic ic-dialog';modal.id='ic-modal';
    modal.innerHTML=`<div class="ic-row"><strong>${e(c.title+' · '+c.venue+' · '+c.figure)}</strong>${btn('close','关闭 ×')}</div><div class="ic-big">${img(c)}</div>
    <div class="ic-row"><div>${e(c.insight)}　<a href="${e(c.url)}" target="_blank" rel="noopener noreferrer">查看论文 ↗</a></div>${editing?btn('pick',d.selected.includes(c.id)?'移出已选':'＋ 加入已选','solid',c.id):''}</div>`;
    document.body.append(modal);modal.addEventListener('close',()=>modal.remove());modal.showModal();hydrate();
    modal.querySelector('img').onclick=ev=>ev.target.classList.toggle('expanded');
  }
  document.addEventListener('input',ev=>{
    if(ev.target.id==='ic-note'){d.note=ev.target.value;el('#ic-note-preview').textContent=d.note;save();}
    if(ev.target.id==='ic-reuse'){d.reuse=ev.target.checked;save();}
  });
  document.addEventListener('click',async ev=>{
    const b=ev.target.closest('.ic [data-ic]');if(!b||busy)return;
    const cmd=b.dataset.ic,id=b.dataset.id;
    try{
      if(cmd==='zoom')return zoom(card(id));
      if(cmd==='import-new'||cmd==='import')return importPaper(cmd==='import');
      if(cmd==='reload')return reload();
      if(cmd==='example'){
        const h=r.reflection.suggestions[0];
        zoom({id:r.reflection.preview.sha256,title:'构图试样',venue:r.bounds.project_id,figure:r.bounds.scope,insight:'概念示意',url:card(h.source).url});return;
      }
      if(cmd==='yes'||cmd==='no'){
        const active=cmd==='yes'?'solid':'against';
        const chosen=!b.classList.contains(active);
        b.parentNode.querySelectorAll('button').forEach(n=>n.classList.remove('solid','against'));
        b.classList.toggle(active,chosen);return;
      }
      if(cmd==='refine'){
        const votes={};
        for(const row of document.querySelectorAll('[data-rule]')){
          if(row.querySelector('.solid'))votes[row.dataset.rule]='keep';
          if(row.querySelector('.against'))votes[row.dataset.rule]='avoid';
        }
        busy=true;b.disabled=true;
        await api('choice',{id:r.id,revision:r.revision,deck_sha:r.deck_sha,action:'refine',reflection_sha:r.reflection.sha,votes,note:el('#ic-correction').value,reuse:el('#ic-remember').checked});
        localStorage.removeItem(storage(r.id));reload();return;
      }
      if(cmd==='close')return el('#ic-modal')?.close();
      if(cmd==='copy'){
        await navigator.clipboard.writeText([r.title,...d.selected.map(i=>card(i).title+' '+card(i).figure+' '+card(i).url),'借鉴 '+d.keep.join('、'),'避免 '+d.avoid.join('、'),...(!editing?(r.decision?.rules||[]).map(x=>(x.direction==='keep'?'借鉴 ':'避免 ')+x.title):[]),d.note].join('\n'));
        b.textContent='已复制';return;
      }
      if(['done','withdrawn','skip','more'].includes(cmd)){
        if(['withdrawn','skip'].includes(cmd)&&!confirm(cmd==='skip'?'跳过本轮并清空本次选择？':'撤回后后续生成将不再读取本轮偏好。'))return;
        busy=true;b.disabled=true;
        const rid=r.id;
        const reply=await api('choice',{id:rid,revision:r.revision,deck_sha:r.deck_sha,action:cmd,selected:d.selected,keep:d.keep,avoid:d.avoid,reuse:d.reuse,note:d.note});
        if(cmd==='more'){d.revision=reply.revision;save();}else localStorage.removeItem(storage(rid));
        if(el('#ic-root')&&r.id===rid)reload();return;
      }
      if(cmd==='pick'){d.selected=toggle(d.selected,id);el('#ic-modal')?.close();}
      if(cmd==='edit'){editing=true;d.tab='all';}
      if(cmd==='all'||cmd==='selected')d.tab=cmd;
      if(cmd==='shuffle')nextPage();
      if(cmd==='next'||cmd==='prev'){d.index+=cmd==='next'?1:-1;d.tab='all';}
      if(cmd==='keep'||cmd==='avoid'){
        d[cmd]=toggle(d[cmd],id);const other=cmd==='keep'?'avoid':'keep';
        d[other]=d[other].filter(y=>y!==id);
      }
      save();paint();
    }catch(err){if(el('#ic-error'))el('#ic-error').textContent=err.message;}
    finally{busy=false;b.disabled=false;}
  });
  return {render,mount};
})();
