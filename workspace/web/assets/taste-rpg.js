'use strict';
window.SciCharacter=(()=>{
 const e=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const codes=['idea','method','protocol','writing','figure','review','report'];
 const colors=['#e88544','#8b73e1','#2dac94','#568adb','#d46694','#ba7f36','#4896b3'];
 const qs=[
  ['选题时，你会先看什么？','从一个有代表性的失败案例切入','先说明现有方法无法解释的现象'],
  ['方法图和方案先讲哪部分？','先讲核心机制，再展开完整流程','从输入到输出逐步展开设计'],
  ['什么证据能让你判断方法是否有效？','把最有竞争力的替代解释列入对照','主结果旁同时呈现关键失败案例'],
  ['你希望论文开头怎样展开？','以具体场景引出研究问题','首段直接陈述可检验的科学问题'],
  ['一张方法图里，你最想看清什么？','用同一案例贯穿输入、机制和输出','并排比较关键步骤前后的变化'],
  ['讨论评审意见时，先处理什么？','先列可能改变结论的证据缺口','先梳理多位审稿人的共同疑虑'],
  ['研究进展采用什么汇报方式？','先给结论和下一步，再展开证据','先列相对上次的变化，再讲判断']
 ];
 const nameKey=()=> 'scitaste.character.'+SciTasteTaste.key().slice(0,20);
 const name=()=>localStorage.getItem(nameKey())||'SciTaste 研究员';
 const star=(x,y,s=1,fill='#ffcd55')=>`<path transform="translate(${x} ${y}) scale(${s})" d="M-1-5H1V-2H2V-1H5V1H2V2H1V5H-1V2H-2V1H-5V-1H-2V-2H-1Z" fill="${fill}"/>`;
 function scenery(){
  return `<svg aria-hidden="true" viewBox="0 0 320 280" preserveAspectRatio="xMidYMax slice" shape-rendering="crispEdges" class="rp-scene">
    <defs><linearGradient id="rp-light" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#b6b2fa"/><stop offset=".5" stop-color="#ffd2c7"/><stop offset="1" stop-color="#ffeabb"/></linearGradient></defs>
    <path fill="url(#rp-light)" d="M0 0h320v280H0z"/>
    <path fill="#fff2da" d="M0 86h17v-9h13V63h12V53h24v8h13v12h13v6h22v10H0zM203 116h21v-10h17V91h16V81h22v6h15v14h26v20H203z"/>
    <path fill="#fff6c9" d="M265 20h16v4h7v7h4v17h-5v7h-7v4h-16v-4h-7v-6h-4V31h5v-7h7z"/>
    <path fill="#ded0fa" d="M0 140h17v-9h12v-9h11v-7h12v-6h10v9h9v8h7v7h10v9h11v9h130v-8h12v-7h12v-7h13v6h12v7h11v-13h15v-8h16v88H0z"/>
    <path fill="#af93dc" d="M0 142h29v14h12v11h21v-19h22v35h165v-19h24v-12h17v-14h30v112H0z"/>
    <path fill="#775597" d="M0 178h29v12h18v12h25v-10h38v21h133v-17h13v-19h29v12h18v-20h17v111H0z"/>
    <path fill="#ffdfa9" d="M8 183h6v10H8zm12 0h5v10h-5zm251 6h5v10h-5zm36-13h6v12h-6z"/>
    <path fill="#53365f" d="M0 252h320v28H0z"/><path fill="#e5936f" d="M0 256h320v12H0z"/><path fill="#ffd091" d="M0 257h320v4H0z"/>
    <g transform="translate(7 210)"><path fill="#46254e" d="M0 10h14V0h16v16h28v30H0z"/><path fill="#f7a346" d="M3 13h8v30H3zM17 3h10v40H17z"/><path fill="#65c6aa" d="M33 19h22v9H33zM33 33h22v10H33z"/><path fill="#fff7cd" d="M3 19h8v4H3zM17 12h10v4H17zM38 23h17v3H38zM38 36h17v4H38z"/></g>
    <g transform="translate(264 196)"><path fill="#285056" d="M17 42V24H3V17H0V6h12v6h5V0h11v19h5v-8h13v14h-6v5H26v12z"/><path fill="#64cba0" d="M4 10h6v5h5v6H9v-5H4zM20 4h5v24h-5zM31 23h6v-7h5v6h-4v5h-7z"/><path fill="#522c55" d="M3 32h38v12h-4v16H8V44H3z"/><path fill="#ff9d68" d="M7 35h30v6H7zM12 45h21v12H12z"/><path fill="#fff4c0" d="M14 45h5v8h-5z"/></g>
    ${star(67,29,1.4,'#fff')+star(22,108,1.3,'#fff')+star(265,146,1.7,'#fff8ba')+star(298,80,1,'#fff')+star(230,32,1,'#fff')+star(48,153,1.3,'#fffbad')+star(85,52,.7)}
    </svg>`;
 }
 const point=(i,r)=>[125+r*Math.sin(i*2*Math.PI/7),125-r*Math.cos(i*2*Math.PI/7)];
 const ring=r=>codes.map((_,i)=>point(i,typeof r==='function'?r(i):r).join(',')).join(' ');
 let store,idx=4;
 function chart(counts){
   return `<svg class="rp-radar" viewBox="0 0 250 250" role="img" aria-label="七个维度的偏好记录分布">
    ${[85,68,51,34,17].map((r,i)=>`<polygon points="${ring(r)}" stroke="#d8cfe4" fill="${i%2?'#fcfaff':'#f4f0fa'}"/>`).join('')}
    ${counts.map((_,i)=>{const [x,y]=point(i,85);return `<path d="M125 125L${x} ${y}" stroke="#d8cfe4"/>`;}).join('')}
    <polygon stroke-linejoin="round" stroke="#8054c7" stroke-width="2.5" fill="#9b6be84d" points="${ring(i=>Math.min(counts[i],5)*17)}"/>
    ${counts.map((v,i)=>{const [x,y]=point(i,Math.min(v,5)*17);return v?`<circle cx="${x}" cy="${y}" r="4" fill="${colors[i]}" stroke="#fff" stroke-width="1.5"/>`:'';}).join('')}
    ${star(125,125,1.25,'#6c429b')}
    ${codes.map((code,i)=>{const [x,y]=point(i,106);return `<g data-dim="${i}" class="rp-orb"><circle cx="${x}" cy="${y}" r="14" fill="${colors[i]}"/><text x="${x}" y="${y+4}" text-anchor="middle" font-size="13" font-weight="bold" fill="#fff">${['问','法','证','文','图','审','协'][i]}</text></g>`;}).join('')}</svg>`;
 }
 function historyFor(i){
   return (store.history||[]).filter(x=>!x.hidden&&x.dimension===store.dimensions[i]&&!store.rules.some(r=>r.sources?.some(v=>v.source===x.source)));
 }
 function current(i){
   const d=store.dimensions[i],rows=store.rules.filter(x=>!x.stale&&x.dimension===d),question=qs[i];
   const drafts=historyFor(i);
   if(drafts.length){
     const x=drafts[0];
     return `<div class="rp-brief"><div><span class="rp-kicker">${e(d)} · ${drafts.length} 条历史归纳 · ${rows.length} 条规则</span>
       <h3>${e(x.title)}</h3></div><button data-tp="dimension" data-v="${i}">＋ 自己写</button></div>
       <p class="rp-abstract">${e(x.rule)}</p><button class="rp-more" data-tp="history-focus" data-v="${i}">查看这一维度的原话与判断 ↓</button>`;
   }
   return `<div class="rp-brief"><div><span class="rp-kicker">${e(d)}　/　${rows.length} 条规则</span>
     <h3>${question[0]}</h3></div><button data-tp="dimension" data-v="${i}">＋ 自己写</button></div>
     <div class="rp-examples">${question.slice(1).map((x,j)=>`<button data-tp="sample" data-v="${i}" data-example="${j+1}"><b>${j?'B':'A'}</b>${x}</button>`).join('')}</div>
     <p>选项仅用于起草，确认并保存后才会生效。${rows.length?`<button class="rp-more" data-rp="list">查看这一维度的规则 ↓</button>`:''}</p>`;
 }
 function draft(i,j){
   return {dimension:store.dimensions[i],stage:codes[i],rule:j?qs[i][j]:'',project_id:store.events[0]?.project_id||''};
 }
 function panel(m){
   store=m;
   const live=m.rules.filter(x=>!x.stale);
   const counts=m.dimensions.map((d,i)=>historyFor(i).length+live.filter(x=>x.dimension===d).length+
     new Set(m.events.filter(x=>x.stage===codes[i]&&!live.some(r=>r.sources?.some(s=>s.source===x.source)&&r.dimension===d)).map(x=>x.source)).size);
   const n=new Set(m.events.map(x=>x.source)).size;
   const quotations=(m.history||[]).reduce((n,x)=>n+x.quotes.length,0);
   const levels=counts.filter(Boolean).length;
   return `<div class="rp-top"><div><div class="rp-kicker">SCITASTE　/　PLAYER PROFILE</div><h1>我的科研画像</h1></div>
      <div class="rp-menu"><button data-dress>装扮形象</button><a href="#/community">研究社区</a><a href="#/inspiration">✦　灵感选图</a><button class="solid" data-tp="new">＋ 新建偏好</button></div></div>
    <div class="rp-hero">
      <section class="rp-card rp-player">
       <div class="rp-art">${scenery()}<div class="rp-glow"></div>${SciStudio.portrait()}<span class="rp-id">P1</span></div>
       <div class="rp-player-info"><div class="rp-name"><strong>${e(name())}</strong><button data-rp="rename" title="修改角色名" aria-label="修改角色名">✎</button></div>
        <div class="rp-progress"><div>已记录维度</div><span>${levels} / 7</span></div>
        <div class="rp-meter" aria-hidden="true">${counts.map((n,i)=>`<i class="rp-c${i} ${n?'lit':''}"></i>`).join('')}</div>
        <div class="rp-totals"><span><b>${quotations||n}</b> ${quotations?'历史原话':'反馈轮次'}</span><span><b>${live.length}</b> 个人规则</span><span><b>${m.patterns.length+m.dimensions.reduce((n,d,i)=>n+historyFor(i).length,0)}</b> 待核线索</span></div></div>
      </section>
      <section class="rp-card rp-stats"><div class="rp-heading"><h2>七维偏好图谱</h2><span>记录数　/　点选维度</span></div>
       <div class="rp-center">${chart(counts)}
        <div class="rp-rows">${m.dimensions.map((d,i)=>`<button data-dim="${i}" aria-pressed="${idx===i}" class="rp-c${i}"><span class="rp-gem"></span><span>${e(d)}</span><span class="rp-blocks">${[1,2,3,4,5].map(k=>`<i class="${counts[i]>=k?'lit':''}"></i>`).join('')}</span><b>${counts[i]}</b></button>`).join('')}</div>
       </div>
       <div class="rp-focus">${current(idx)}</div>
       <details class="rp-help"><summary>图谱如何计算？</summary>每项记录计一格，图形最多显示五格，右侧保留实际数量。按维度统计未暂停的规则、对应环节的有效反馈轮次和待核历史归纳。每条历史归纳只计一次，确认后改计为规则，同一维度已提炼成规则的来源不重复计入。图谱只反映记录积累，未确认的归纳不会自动影响任务。</details>
      </section></div>`;
 }
 document.addEventListener('click',ev=>{
   const btn=ev.target.closest('[data-dim],[data-rp]');if(!btn||!btn.closest('.rp-hero'))return;
   if(btn.dataset.dim!==undefined){
     idx=Number(btn.dataset.dim);
     document.querySelectorAll('.rp-rows button').forEach((b,i)=>b.setAttribute('aria-pressed',String(idx===i)));
     document.querySelector('.rp-focus').innerHTML=current(idx);
   }
   if(btn.dataset.rp==='rename'){
     const dialog=document.createElement('dialog');dialog.className='ic tp-dialog';
     dialog.innerHTML=`<form><h2>修改角色名</h2><label>只保存在当前浏览器<input required maxlength="18" value="${e(name())}"></label><div class="ic-row"><button type="button">取消</button><button class="solid">保存</button></div></form>`;
     dialog.querySelector('button').onclick=()=>dialog.close();
     dialog.querySelector('form').onsubmit=ev=>{ev.preventDefault();localStorage.setItem(nameKey(),dialog.querySelector('input').value.trim());document.querySelector('.rp-name strong').textContent=name();dialog.close();};
     dialog.onclose=()=>dialog.remove();document.body.append(dialog);dialog.showModal();
   }
   if(btn.dataset.rp==='list'){
     document.querySelector('.tp-stages [data-tp=filter]').click();
     document.querySelectorAll('[data-rule-dim]').forEach(n=>n.hidden=n.dataset.ruleDim!==store.dimensions[idx]);
     document.querySelector('.rp-filter').textContent='当前维度 · '+store.dimensions[idx]+'　点击全部环节恢复';
     document.querySelector('.rp-log').scrollIntoView({block:'start'});
   }
 });
 return {panel,draft};
})();
