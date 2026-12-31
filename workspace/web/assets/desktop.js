'use strict';
window.SciDesk=(()=>{
 const q=s=>document.querySelector(s);
 const e=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const defaults=['my-taste','progress','skills','inspiration','experiments','shortlist'];
 const paths={
  workbench:'M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-6 4v-4a2 2 0 0 1-1-2V6a2 2 0 0 1 2-2z M7 9h10 M7 13h6',
  community:'M2 7l6-3 6 3 6-3 2 1v14l-7 3-6-3-7 3zM9 6v13m6-12v15',
  desktop:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  overview:'M3 10 12 3l9 7v11h-7v-7h-4v7H3Z',
  progress:'M3 3v17h18 M6 15l5-6 4 3 6-8 M16 4h5v5',
  experience:'M3 6q5-3 9 0 4-3 9 0v14q-5-3-9 0-4-3-9 0z M12 6v14',
  skills:'M11 3Q10 11 3 12q7 1 8 9 1-8 8-9-7-1-8-9z M19 2v5m-2.5-2.5h5',
  'figure-assets':'M3 3h18v18H3z M3 16l6-6 5 5 3-3 4 4 M15 7h1v1h-1z',
  'my-taste':'M12 3 22 10 12 21 2 10z M2 10h20 M8 10l4 11 4-11-4-7z',
  inspiration:'M9 18c0-3-4-4-4-9a7 7 0 1 1 14 0c0 5-4 6-4 9z M10 21h4 M12 18v-6L9 9m3 3 3-3',
  'taste-iteration':'M4 10a8 8 0 0 1 14-4l2 3M20 4v5h-5 M20 14a8 8 0 0 1-14 4l-2-3M4 20v-5h5',
  race:'M5 3v10l14 4v4M19 3v6L5 13v8 M16 6l3-3 3 3M2 6l3-3 3 3',
  benchmarks:'M3 4h18v16H3zM3 10h18 M3 15h18 M9 10v10m6-10v10',
  scores:'M5 20v-7h3v7zM11 20V4h3v16zM17 20V9h3v11z',
  methods:'M3 3h7v6H3z M14 15h7v6h-7z M7 9v9h7M17 4v6M14 7h6',
  resources:'M5 5h14v14H5zM8 2v3m8-3v3M8 19v3m8-3v3M2 8h3m-3 8h3M19 8h3m-3 8h3 M9 9h6v6H9z',
  experiments:'M8 3h8M10 3v6l-7 11q0 1 1 1h16q1 0 1-1L14 9V3M7 14h10',
  program:'M3 6h18v15H3z M7 3v6m10-6v6 M3 11h18M8 16h3',
  hotspots:'M12 2q8 7 8 13a8 7 0 0 1-16 0q0-4 4-7l1 3q4-4 3-9z',
  ideas:'M4 19h6l11-11-6-6L4 13zM12 5l6 6M3 22h18',
  shortlist:'M12 2l3 7h7l-5 5 1 7-6-3-6 3 1-7-5-5h7z',
  evidence:'M3 12l4 4 12-12M7 19l3 3 12-12',
  link:'M9 15l6-6M9 8l3-3a5 5 0 0 1 7 7l-3 3 M15 16l-3 3a5 5 0 0 1-7-7l3-3',
 };
 const icons=['desktop','skills','experiments','ideas','program','shortlist','methods','link'];
 const icon=(id,color)=>`<span class="sd-icon sd-t${color}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[id]||paths.desktop}"/></svg></span>`;
 const storage=()=> 'scitaste.desktop.v1.'+SciTasteTaste.key().slice(0,20);
 const load=()=>{try{const d=JSON.parse(localStorage.getItem(storage()));if(Array.isArray(d?.pins)&&Array.isArray(d?.apps))return d;}catch{}return {pins:[...defaults],apps:[]};};
 const save=d=>localStorage.setItem(storage(),JSON.stringify(d));
 let base=[],state,all=[],active,manage=false;
 function safe(raw){
   let value=String(raw||'').trim();
   if(value.startsWith(location.origin+'/#/'))value=value.slice(location.origin.length+1);
   if(/^#\/[a-z][a-z0-9-]*(?:[/?][^\s\\]*)?$/.test(value)&&base.some(x=>x.id===value.slice(2).split(/[/?]/)[0]))return value;
   try{const u=new URL(value);if(u.protocol==='https:'&&!u.username&&!u.password)return u.href;}catch{}
   return '';
 }
 function read(){
   state=load();all=base.concat(state.apps.map(x=>({...x,personal:true,url:x.mode==='link'?safe(x.target):'#/workspace/'+x.id})));
   state.pins=[...new Set(state.pins.filter(id=>get(id)))];
 }
 const get=id=>all.find(x=>x.id===id);
 const row=x=>`href="${e(x.url)}" ${x.url.startsWith('https:')?'target="_blank" rel="noopener noreferrer"':''}`;
 const action=(name,text,id='',cls='')=>`<button type="button" data-desk="${name}" data-id="${e(id)}" class="${cls}">${text}</button>`;
 const drawers=()=>`<div class="sd-nav-hd">常用应用${action('manage',manage?'完成':'整理')}</div>`;
 function navLink(x,selected){
   return `<a class="nav-link ${selected?'active':''}" ${row(x)} ${selected?'aria-current="page"':''}>${icon(x.icon,x.color)}<span>${e(x.title)}</span></a>`;
 }
 function controls(id){
   const i=state.pins.indexOf(id),n=state.pins.length;
   return `<div class="sd-controls">${i? action('up','↑',id):''}${i<n-1?action('down','↓',id):''}${action('unpin','移出',id)}</div>`;
 }
 function workbench(side){
   if(!['http://127.0.0.1:8765','http://localhost:8765'].includes(location.origin))return '';
   return `<a class="${side?'nav-link':''}" href="http://127.0.0.1:18768/" target="_blank" rel="noopener noreferrer">${side?icon('workbench',4):''}<span>工作台</span></a>`;
 }
 function side(){
   const library=active==='desktop'&&location.hash.includes('all=1');
   const item=get(active);
   q('#navigation').innerHTML=`<div class="sd-nav-fixed">${navLink({title:'我的桌面',url:'#/desktop',icon:'desktop',color:2},active==='desktop'&&!library)}
      ${workbench(true)}
      ${navLink({title:'全部应用',url:'#/desktop?all=1',icon:'methods',color:3},library)}</div>
     ${drawers()}<div class="sd-nav-list">${state.pins.map(id=>`<div class="sd-row" data-pin="${id}" draggable="true">${navLink(get(id),active===id)}${manage?controls(id):''}</div>`).join('')||'<a href="#/desktop?all=1" class="nav-link">＋ 添加常用应用</a>'}</div>
     ${item&&!state.pins.includes(active)?`<div class="sd-nav-hd">正在使用${action('pin','＋ 常用',active)}</div>${navLink(item,true)}`:''}
     ${action('new','＋　新建应用','','sd-add')}`;
   q('#breadcrumb').textContent=item?.title||(active==='desktop'?(library?'全部应用':'我的桌面'):'研究文档');
 }
 function navigation(nav,current){
   base=nav.map(([id,,title],i)=>({id,title,icon:id,url:'#/'+id,color:[3,1,4,0,3,5,2,1,0,4,5,1,3,4,0,2,5,2,1][i]??2}));
   active=current==='workspace'?location.hash.split('/')[2]?.split('?')[0]:current;
   read();side();
 }
 function tile(x,pin,inside=false){
   const pinned=state.pins.includes(x.id);
   return `<article class="sd-tile" ${pin?`data-pin="${x.id}" draggable="true"`:''} data-app="${e(x.id)}">
    <a ${row(x)}>${icon(x.icon,x.color)}<strong>${e(x.title)}${x.url.startsWith('https:')?' ↗':''}</strong></a>
    ${inside?'':`<div class="sd-opts">${pin?controls(x.id):action(pinned?'unpin':'pin',pinned?'✓ 已添加':'＋ 常用',x.id,pinned?'sd-on':'')}${x.personal?action('edit','编辑',x.id):''}</div>`}</article>`;
 }
 function desktop(filter){
   const library=filter.get('all')==='1';
   return `<div class="sd-page"><header><div><div class="sd-eyebrow">SCITASTE　/　${library?'LIBRARY':'DESKTOP'}</div>
    <h1>${library?'全部应用':'我的桌面'}</h1><p>${library?'把常用工具放到桌面和侧栏。也可以把几个工具组合成自己的工作区。':'拖动图标或使用箭头排序，侧栏同步更新。移出桌面的应用仍在全部应用里。'}</p></div>
    <div class="sd-btns">${workbench(false)}<a href="${library?'#/desktop':'#/desktop?all=1'}">${library?'← 我的桌面':'全部应用'}</a>${action('new','＋ 新建应用','','sd-primary')}</div></header>
    ${library?`<label class="sd-search"><input type="search" placeholder="搜索应用名称" aria-label="搜索应用名称"></label>
      ${all.some(x=>x.personal)?`<h2>我创建的</h2><div class="sd-grid">${all.filter(x=>x.personal).map(x=>tile(x,false)).join('')}</div>`:''}
      <h2>研究工具</h2><div class="sd-grid">${base.map(x=>tile(x,false)).join('')}</div><p id="sd-none" hidden>没有匹配的应用。</p>`:
    `<div class="sd-grid sd-pins">${state.pins.map(x=>tile(get(x),true)).join('')}<a href="#/desktop?all=1" class="sd-more">＋<span>添加应用</span></a></div>`}
    <div class="sd-foot">布局、自建应用、笔记和清单保存在当前浏览器。${action('reset','恢复默认常用应用')}</div></div>`;
 }
 function workspace(id){
   const x=get(id);
   if(!x||x.mode!=='tools')return '<p>此浏览器中没有这个工作区。<a href="#/desktop">回到桌面</a></p>';
   return `<section class="sd-page" data-space="${id}"><header><div><a href="#/desktop">← 我的桌面</a><h1>${icon(x.icon,x.color)} ${e(x.title)}</h1></div>${action('edit','编辑应用',id)}</header>
    <div class="sd-grid">${x.tools.map(get).filter(Boolean).map(x=>tile(x,false,true)).join('')}</div>
    <div class="sd-widgets"><section><h2>工作笔记</h2><textarea aria-label="工作笔记" rows="9" maxlength="16000" placeholder="在这里记下想法，自动保存在本浏览器。">${e(x.notes)}</textarea><small role="status"></small></section>
    <section><h2>待办清单</h2><form id="sd-check"><input placeholder="添加一项待办" maxlength="140" required><button class="sd-primary">添加</button></form>${(x.items||[]).map((v,i)=>`<div class="sd-task"><label><input type="checkbox" data-task="${i}" ${v.done?'checked':''}> ${e(v.text)}</label>${action('remove-task','移除',i)}</div>`).join('')}</section></div></section>`;
 }
 function repaint(){
   read();side();
   const main=q('#main .sd-page');
   if(!main)return;
   const filter=q('.sd-search input')?.value;
   main.outerHTML=active==='desktop'?desktop(new URLSearchParams(location.hash.split('?')[1])):workspace(active);
   if(filter&&q('.sd-search input')){q('.sd-search input').value=filter;search(filter);}
 }
 function form(id){
   const old=id?get(id):null;
   if(id&&!old?.personal)return;
   const root=document.createElement('dialog');root.className='sd-edit';
   root.innerHTML=`<form><div class="sd-between"><h2>${old?'编辑':'新建'}应用</h2>${action('close','关闭')}</div>
     <label>名称<input required name="title" maxlength="22" placeholder="例如 论文精读室" value="${e(old?.title)}"></label>
     <fieldset><legend>应用图标</legend><div class="sd-icons">${icons.map((v,i)=>`<label><input type="radio" name="ico" value="${v}" ${v===(old?.icon||'desktop')?'checked':''}>${icon(v,i%6)}</label>`).join('')}</div></fieldset>
     <fieldset><legend>类型</legend><div class="sd-modes"><label><input type="radio" name="mode" value="tools" ${old?.mode!=='link'?'checked':''}> 组合工作区</label><label><input type="radio" name="mode" value="link" ${old?.mode==='link'?'checked':''}> 链接快捷方式</label></div></fieldset>
     <div id="sd-options"><p>选择要放在一起的工具，另配独立笔记和待办清单。</p><div class="sd-tools">${base.map(x=>`<label><input type="checkbox" name="tools" value="${x.id}" ${old?.tools?.includes(x.id)?'checked':''}> ${e(x.title)}</label>`).join('')}</div></div>
     <label id="sd-link">目标地址<input name="target" maxlength="1024" value="${e(old?.target)}" placeholder="https://… 或 #/skills/research-report"><small>外部 HTTPS 网站将在新标签页打开。站内入口可含项目和页面参数。</small>${safe(location.hash)?action('use-page','使用当前页面'):''}</label>
     <p role="alert"></p><div class="sd-between">${old?action('delete','删除应用',id,'sd-danger'):'<small>保存后自动加入常用。</small>'}<button class="sd-primary">保存应用</button></div></form>`;
   document.body.append(root);
   const f=root.querySelector('form');
   const change=()=>{const link=f.elements.mode.value==='link';q('#sd-link').hidden=!link;q('#sd-options').hidden=link;};
   f.onchange=change;change();
   f.onsubmit=ev=>{
     ev.preventDefault();const data=new FormData(f),title=data.get('title').trim(),mode=data.get('mode'),target=safe(data.get('target')),ico=data.get('ico');
     const error=f.querySelector('[role=alert]');
     if(!title||mode==='link'&&!target){error.textContent='请填写名称，并使用有效的站内地址或 HTTPS 链接。';return;}
     read();
     const k=id||'mine-'+crypto.randomUUID();
     if(id&&!get(k)){error.textContent='应用已在其他窗口删除。';return;}
     const item={...(get(k)||{}),id:k,title,mode,icon:ico,color:icons.indexOf(ico)%6,tools:data.getAll('tools'),target};
     delete item.url;delete item.personal;
     if(id)state.apps=state.apps.map(x=>x.id===k?item:x);
     else{state.apps.push(item);state.pins.push(k);}
     try{save(state);}catch{error.textContent='本机存储不可写，请检查空间。';return;}
     root.close();repaint();
     if(mode==='tools')location.hash='#/workspace/'+k;
     else if(active===k)location.hash='#/desktop';
   };
   root.onclose=()=>root.remove();root.showModal();
 }
 function search(word){
   let n=0;
   for(const x of document.querySelectorAll('[data-app]')){
     x.hidden=!get(x.dataset.app).title.toLowerCase().includes(word.trim().toLowerCase());
     if(!x.hidden)n++;
   }
   q('#sd-none').hidden=n!==0;
 }
 function updateSpace(fn){
   const s=load(),x=s.apps.find(x=>x.id===active);
   if(x){fn(x);save(s);}
 }
 document.addEventListener('input',ev=>{
   const el=ev.target;
   if(el.matches('.sd-search input'))search(el.value);
   if(el.matches('[data-space] textarea')){
     const message=el.nextElementSibling;
     try{updateSpace(x=>x.notes=el.value);message.textContent='已保存在当前浏览器';}
     catch{message.textContent='保存失败，请检查存储空间。';}
   }
   if(el.matches('[data-task]')&&el.closest('[data-space]')){
     updateSpace(x=>x.items[+el.dataset.task].done=el.checked);
   }
 });
 document.addEventListener('submit',ev=>{
   if(ev.target.id!=='sd-check')return;
   ev.preventDefault();const text=ev.target.querySelector('input').value.trim();
   if(text){updateSpace(x=>(x.items??=[]).push({text,done:false}));repaint();q('#sd-check input').focus();}
 });
 document.addEventListener('click',ev=>{
   const b=ev.target.closest('[data-desk]');if(!b)return;
   const {desk:a,id}=b.dataset;
   read();
   if(a==='new'||a==='edit'){form(id);return;}
   if(a==='use-page'){q('#sd-link input').value=location.hash;return;}
   if(a==='close'){b.closest('dialog').close();return;}
   if(a==='manage'){manage=!manage;side();return;}
   if(a==='remove-task'){updateSpace(x=>x.items.splice(+id,1));repaint();return;}
   if(a==='delete'){
     if(!get(id)?.personal||!confirm('删除这个自建应用及其本地笔记和待办？内置工具会保留。'))return;
     state.apps=state.apps.filter(x=>x.id!==id);state.pins=state.pins.filter(x=>x!==id);
     b.closest('dialog').close();if(active===id)location.hash='#/desktop';
   }
   if(a==='pin'&&get(id)&&!state.pins.includes(id))state.pins.push(id);
   if(a==='unpin')state.pins=state.pins.filter(x=>x!==id);
   if(a==='reset'&&confirm('恢复常用应用的默认顺序？自建应用仍在全部应用里。'))state.pins=[...defaults];
   if(a==='up'||a==='down'){
     const i=state.pins.indexOf(id),j=i+(a==='up'?-1:1);
     if(i>=0&&j>=0&&j<state.pins.length)state.pins.splice(j,0,...state.pins.splice(i,1));
   }
   save(state);repaint();
 });
 let drag;
 document.addEventListener('dragstart',ev=>{drag=ev.target.closest('[data-pin]')?.dataset.pin;if(drag){ev.dataTransfer.setData('text/plain',drag);ev.dataTransfer.effectAllowed='move';}});
 document.addEventListener('dragover',ev=>{if(drag&&ev.target.closest('[data-pin]'))ev.preventDefault();});
 document.addEventListener('drop',ev=>{
   const to=ev.target.closest('[data-pin]')?.dataset.pin;
   if(!drag||!to)return;
   ev.preventDefault();read();
   const i=state.pins.indexOf(drag),j=state.pins.indexOf(to);
   if(i>=0&&j>=0){state.pins.splice(j,0,...state.pins.splice(i,1));save(state);repaint();}
   drag=null;
 });
 window.addEventListener('dragend',()=>drag=null);
 window.addEventListener('hashchange',()=>{manage=false;q('dialog.sd-edit')?.close();});
 return {navigation,desktop,workspace};
})();
