'use strict';
window.IslandStarters=(()=>{
 const esc=s=>String(s??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
 const stages={idea:'选题',method:'方法',protocol:'实验',writing:'写作',figure:'配图',review:'审稿',report:'汇报'};
 let data;
 async function catalog(){
   if(!data){
     const r=await fetch('/api/taste-iteration/community-starters',{cache:'no-store'});
     if(!r.ok)throw Error('示例暂不可用');
     data=await r.json();
   }
   return data;
 }
 function figure(i){
   const small=(x,mode)=>`<g transform="translate(${x} 4)">
    <path d="M14 10v78h126M14 50h124" stroke="#becbd9" fill="none"/>
    <path d="M21 67 65 54 102 24 137 13" stroke="#367ac6" stroke-width="3" fill="none"/>
    <path d="M21 20 65 36 102 58 137 71" stroke="#d46444" stroke-width="3" ${mode==='dash'?'stroke-dasharray="6 4"':''} fill="none"/>
    ${mode==='dash'?[21,65,102,137].map((a,n)=>`<circle cx="${a}" cy="${[67,54,24,13][n]}" r="4" fill="#367ac6"/><rect x="${a-4}" y="${[16,32,54,67][n]}" width="8" height="8" fill="#d46444"/>`).join(''):''}
    ${mode==='first'?'<circle cx="137" cy="13" r="9" fill="none" stroke="#542583" stroke-width="2"/>':mode==='zoom'?'<circle cx="78" cy="44" r="20" fill="none" stroke="#542583" stroke-width="2"/><path d="M94 58l19 19" stroke="#542583" stroke-width="4"/>':''}
    ${mode==='legend'?'<text x="24" y="12" fill="#367ac6">━ A</text><text x="56" y="12" fill="#d46444">━ B</text>':'<text x="142" y="18" fill="#367ac6">A</text><text x="142" y="76" fill="#d46444">B</text>'}</g>`;
   const labels=[['图例','直接标名'],['定位目标','追踪交点'],['仅颜色','颜色 + 线型']][i];
   return `<svg class="ps-fig" role="img" aria-label="教学示意图，非实测数据" viewBox="0 0 340 120" font-size="12" font-weight="600">${small(2,['legend','first','direct'][i])}${small(172,['direct','zoom','dash'][i])}<text x="81" y="112" text-anchor="middle">${labels[0]}</text><text x="250" y="112" text-anchor="middle">${labels[1]}</text></svg>`;
 }
 const preview=(profile,i,k)=>`<div class="ps-output">${k===4?figure(i):''}<div>${esc(profile.items[k].output)}</div></div>`;
 async function open(index=0,dimension=4){
   const {profiles,question}=await catalog();
   const profile=await SciTasteProfile.snapshot();
   const d=document.createElement('dialog');
   d.className='cm-dialog ps-dialog';d.setAttribute('aria-label','起始科研画像');
   const chosen=Array(7).fill(-1);
   let view=index,k=dimension;
   document.body.append(d);
   d.onclose=()=>d.remove();
   const top=title=>`<header><div><small>SCITASTE　 /　 STARTERS</small><h2>${title}</h2></div><button type="button" data-ps="close" aria-label="关闭">×</button></header>`;
   function draw(){
     d.innerHTML=top('选择起始画像')+`<p>同一问题的三种取舍。下方是编写好的示例，图线仅作示意。</p>
       <section class="ps-question">${esc(question)}</section>
       <div class="ps-chars">${profiles.map((p,i)=>`<button data-ps="pick" data-i="${i}" aria-pressed="${view===i}">${SciStudio.image(p.look)}<span>${p.name}<small>${p.title}</small></span></button>`).join('')}</div>
       <div class="ps-tabs">${profiles[0].items.map((a,i)=>`<button data-ps="tab" data-i="${i}" aria-pressed="${k===i}">${a.dimension}${chosen[i]!==-1?' ✓':''}</button>`).join('')}</div>
       <section class="ps-view"><div><small>${profiles[view].name} · ${profiles[view].items[k].dimension}</small>
       <h3>${profiles[view].items[k].rule}</h3>${preview(profiles[view],view,k)}</div>
       <div class="ps-controls"><button data-ps="one">${chosen[k]===view?'取消这个维度':chosen[k]!==-1?'改用这个版本':'选这个维度'}</button><button data-ps="all">整套选入</button></div></section>
       <footer><small>已选 ${chosen.filter(x=>x!==-1).length} / 7 · 可混搭</small><button data-ps="review" class="st-main" ${chosen.every(x=>x===-1)?'disabled':''}>核对并设置范围 →</button></footer>`;
   }
   function review(){
     d.innerHTML=top('核对个人偏好')+`<p>当前画像有 ${profile.rules.length} 条规则。下面只追加勾选的判断，可修改。示例图文和装扮不会写入任务。</p>
     <form>${chosen.map((j,i)=>{
       if(j<0)return '';
       const a=profiles[j].items[i];
       return `<section class="ps-rule" data-row="${i}"><div class="cm-line"><b>${a.dimension} · ${profiles[j].name}</b><select aria-label="${a.dimension}适用环节">${Object.entries(stages).map(([s,t])=>`<option value="${s}" ${s===a.stage?'selected':''}>${t}</option>`).join('')}</select></div><textarea required maxlength="400" rows="2">${esc(a.rule)}</textarea></section>`;
     }).join('')}
       <label>适用项目<input required name="project" pattern="[a-zA-Z0-9_\\-]{1,100}" placeholder="填写项目 ID"></label>
       <label class="ps-scope"><input type="checkbox" name="all"> 允许所有项目沿用</label>
       <div role="alert"></div>
       <footer><button data-ps="back" type="button">返回选择</button><button class="st-main" type="submit">保存到我的画像</button></footer></form>`;
     d.scrollTop=0;
     const form=d.querySelector('form');
     form.elements.all.onchange=()=>form.elements.project.disabled=form.elements.all.checked;
     form.onsubmit=async ev=>{
       ev.preventDefault();
       const items=[...form.querySelectorAll('[data-row]')].map(el=>{
         const i=+el.dataset.row,p=profiles[chosen[i]];
         return {template:p.id,dimension:p.items[i].dimension,stage:el.querySelector('select').value,rule:el.querySelector('textarea').value};
       });
       const save=form.querySelector('[type=submit]');save.disabled=true;
       try{
         await SciTasteProfile.initialize(profile,form.elements.all.checked?'*':form.elements.project.value.trim(),items);
         d.close();
         if(location.hash==='#/my-taste')window.dispatchEvent(new HashChangeEvent('hashchange'));else location.hash='#/my-taste';
       }catch(err){d.querySelector('[role=alert]').textContent=err.message;save.disabled=false;}
     };
   }
   d.onclick=ev=>{
     const b=ev.target.closest('[data-ps]');if(!b)return;
     const i=+b.dataset.i;
     switch(b.dataset.ps){
       case 'close':return d.close();
       case 'pick':view=i;break;
       case 'tab':k=i;break;
       case 'one':chosen[k]=chosen[k]===view?-1:view;break;
       case 'all':chosen.fill(view);break;
       case 'review':return review();
     }
     draw();
   };
   draw();d.showModal();
 }
 return {catalog,preview,open};
})();
