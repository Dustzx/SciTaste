'use strict';
window.SciComm=(()=>{
 const q=s=>document.querySelector(s);
 const esc=s=>String(s??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
 const endpoint='/api/taste-iteration/community';
 const button=(act,label,main=false,id='')=>`<button type="button" data-cm="${act}" class="${main?'st-main':''}" data-id="${id}">${label}</button>`;
 const time=t=>new Date(t*1000).toLocaleString('zh-CN',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'});
 const direction=d=>d==='keep'?'倾向采用':'希望避免';
 const picture=p=>SciStudio.image(p.look);
 let state={cards:[]},campus,timer,moveTimer,d,author,dimension='',position=[11,11],joined=false,requestId=0;
 const active=()=>!!q('.cm')&&location.hash.startsWith('#/community');
 const member=()=>state?.me;
 const roomNumber=()=>{
   const k=new URLSearchParams(location.hash.split('?')[1]||'').get('room');
   return /^[0-6]$/.test(k)?+k:-1;
 };
 const inRoom=()=>campus?.room!==undefined;
 let roomPos=[8,7],returnSpot=null,stayExpanded=false,lastRoom=-1;
 const locationData=()=>({room:inRoom()?campus.room:-1,x:(inRoom()?roomPos:position)[0],y:(inRoom()?roomPos:position)[1]});
 const nearby=()=>state.people.filter(p=>p.room===(inRoom()?campus.room:-1));
 function goToRoom(k){
   close();
   stayExpanded=!!q('.cm-map.is-expanded');
   if(k===roomNumber())return;
   location.hash=k<0?'#/community':'#/community?room='+k;
 }
 function localRole(){
   const suffix=SciTasteTaste.key().slice(0,20);
   const raw=localStorage.getItem('scitaste.character.'+suffix);
   const name=raw?.normalize('NFKC').trim().replace(/[^\p{L}\p{N}_ ·-]/gu,'').slice(0,24).trim()||'SciTaste 研究员';
   return {name,look:SciStudio.look()};
 }
 async function importLocalOnce(){
   if(member()?.local_pending){
     const {name,look}=localRole();
     await api('role-local',{name,look});
   }
 }
 const selectedRole=()=>member()?.roles.find(r=>r.id===member()?.id);
 function characters(){
   const me=member();
   if(!me)return auth(false,characters);
   const room=selectedRole();
   const dlg=modal('我的角色',`<p>每个角色有独立的署名、摊位和探索手册。切换角色时先隐身。科研偏好仍由当前浏览器管理。</p>
     <div class="rc-roles">${me.roles.map(r=>`<button data-cm="switch" data-id="${r.id}" aria-pressed="${r.id===me.id}" ${r.id===me.id?'disabled':''}>${picture(r)}<span><b>${esc(r.name)}</b><small>${r.id===me.id?'当前角色':'切换角色'} · ${r.stamps.length}/7 枚印章</small></span></button>`).join('')}</div>
     <div class="rc-atlas">${state.world.places.map(p=>`<button data-cm="travel" data-id="${p.index}" class="${room.stamps.includes(p.index)?'collected':''}"><strong>${IslandRooms.badge(p.index).slice(0,1)}</strong>${p.name}</button>`).join('')}</div>
     <small>进入地标完成挑战可获得印章。探索进度不参与科研评价。</small>
     <footer>${button('import-local','导入本地角色')}${button('create','＋ 创建角色',true)}</footer>`);
   dlg.classList.add('rc-list');
 }
 async function createCharacter(fromLocal){
   const info=localRole(),samples=(await IslandStarters.catalog()).profiles;
   const models=[info,...samples],uid=member().id;
   let which=fromLocal?0:1,v=[...models[which].look];
   const dlg=modal(fromLocal?'导入本地角色':'创建新角色',`
     <div class="rc-create">
     <div class="rc-picture"></div>
     <div><label>角色名字<input name="name" required maxlength="24" value="${esc(fromLocal?info.name:'')}" placeholder="输入一个新名字"></label>
     <label>造型起点<select name="model">${models.map((p,i)=>`<option value="${i}" ${which===i?'selected':''}>${i===0?'本地研究员':p.name}</option>`).join('')}</select></label></div></div>
     <div class="rc-config">${['外套','发色','肤色','眼镜','配饰'].map((key,i)=>`<label>${key}<select data-part="${i}">${[['莓紫','松绿','海蓝','枫红','琥珀','蔷薇'],['葡萄','墨黑','茶棕','雾灰'],['杏仁','小麦','棕糖','深棕'],['深框','浅框','无框'],['经典','绒帽','耳机','新芽']][i].map((t,j)=>`<option value="${j}">${t}</option>`).join('')}</select></label>`).join('')}</div>
     <p>只导入名字和形象。探索手册从空白开始，角色在现身或发表内容时可见。</p>`,'创建并切换',async({name},d)=>{
       if(member()?.id!==uid)throw Error('当前角色已变更，请重新打开角色列表');
       await api('role-create',{name,look:v});d.close();notice('已切换到 '+member().name);
     });
   const paint=()=>{
     dlg.querySelector('.rc-picture').innerHTML=SciStudio.image(v);
     dlg.querySelectorAll('[data-part]').forEach(b=>b.value=v[+b.dataset.part]);
   };
   dlg.querySelector('[name=model]').onchange=ev=>{v=[...models[+ev.target.value].look];paint();};
   dlg.querySelectorAll('[data-part]').forEach(b=>b.onchange=()=>{v[+b.dataset.part]=+b.value;paint();});
   paint();
 }
 function onScene(cmd,data){
   if(cmd==='move'){
     if(inRoom())roomPos=data;else position=data;
     if(joined){clearTimeout(moveTimer);moveTimer=setTimeout(()=>run(visit),100);}
   }else if(cmd==='author')meeting(data);
   else if(cmd==='preset')run(()=>IslandStarters.open(data));
   else if(cmd==='district')goToRoom(data.index);
   else if(cmd==='social')run(()=>district(data));
   else if(cmd==='travel')goToRoom(data);
   else if(cmd==='back')goToRoom(-1);
   else if(cmd==='booth')run(()=>booth(data));
   else if(cmd==='slot'){selecting=false;refresh();arrange(data,previousWork);}
   else if(cmd==='stamp'){
     if(member()?.id!==data.actor)return;
     api('stamp',data).catch(err=>campus?.fail?.('印章未保存，请重试。'+err.message));
   }else run(()=>action(cmd));
 }

 function notice(text){
   const el=q('.cm-info')||q('#tp-error');
   if(el)el.textContent=text;
 }
 async function api(action,values={}){
   const ticket=++requestId;
   const page=values.page||state?.page||1;
   const res=await fetch(action?endpoint:endpoint+'?page='+page+(values.focus?'&focus='+values.focus:''),{
     method:action?'POST':'GET',cache:'no-store',
     headers:action?{'Content-Type':'application/json','X-FastResearch-CSRF':state.csrf_token}:{},
     body:action?JSON.stringify({...values,page,actor:member()?.id,action}):undefined
   });
   const result=await res.json();
   if(!res.ok)throw Error(result.error||'社区暂时不可用');
   if(ticket<requestId&&!action)return;
   if(member()?.id!==result.me?.id){
     joined=false;author=null;clearTimeout(moveTimer);
     if(selecting){selecting=false;campus?.showSpots?.(false);}
   }
   state=result;
   if(active())refresh();
 }
 function close(){if(d?.open)d.close();}
 function modal(title,body,submit='确定',handler=null){
   close();
   const dialogActor=member()?.id;
   const dlg=document.createElement('dialog');d=dlg;
   dlg.className='cm-dialog';dlg.setAttribute('aria-label',title);
   dlg.innerHTML=`<form><header><div><small>SCITASTE　 /　 COMMUNITY</small><h2>${title}</h2></div>${button('cancel','×')}</header>
     ${body}<div role="alert"></div>${handler?`<footer>${button('cancel','取消')}<button class="st-main" type="submit">${submit}</button></footer>`:''}</form>`;
   document.body.append(dlg);
   dlg.onclose=()=>dlg.remove();
   dlg.querySelector('form').onsubmit=async ev=>{
     ev.preventDefault();
     if(!handler)return;
     if(dialogActor!==member()?.id){
       dlg.querySelector('[role=alert]').textContent='当前角色已切换，请重新打开并核对内容。';
       return;
     }
     const b=dlg.querySelector('[type=submit]');
     b.disabled=true;
     try{await handler(Object.fromEntries(new FormData(ev.target)),dlg);}
     catch(err){dlg.querySelector('[role=alert]').textContent=err.message;}
     finally{b.disabled=false;}
   };
   dlg.showModal();return dlg;
 }
 function auth(register=true,after){
   const dlg=modal(register?'注册研究员':'登录社区',`
    <p>账号管理角色、探索与公开内容。私人画像保留在原浏览器。${register?'':'测试账号首次登录会导入当前浏览器的角色名和装扮。'}</p>
    ${register?`<div class="cm-preview">${SciStudio.image(SciStudio.look())}<div>注册后使用这个形象<br><small>昵称与形象在分享或现身时可见</small></div></div>`:''}
    <label>登录名<input name="name" autocomplete="username" minlength="2" maxlength="20" required placeholder="2–20 个字，不含空格"></label>
    <label>密码<input type="password" name="password" autocomplete="${register?'new':'current'}-password" minlength="10" maxlength="128" required placeholder="至少 10 位，请使用独立密码"></label>
    <button type="button" class="cm-switch">${register?'已有账号，去登录':'没有账号，去注册'}</button>`,register?'注册并登录':'登录',
    async values=>{
      await api(register?'register':'login',register?{...values,look:SciStudio.look()}:values);
      if(!register)await importLocalOnce();
      dlg.close();if(after)after();else if(register&&active())welcome();
    });
   dlg.querySelector('.cm-switch').onclick=()=>auth(!register,after);
 }
 function compose(row={}){
   if(!member())return auth(true,()=>compose(row));
   const dims=state.dimensions;
   const dlg=modal('分享一条研究取舍',`
    <p>只公开下方选择的维度、方向和文字，以及你的社区昵称和形象。请先删掉私密信息。</p>
    <div class="cm-fields"><label>维度<select name="dimension">${dims.map(x=>`<option ${x===(row.dimension||dimension||'视觉设计')?'selected':''}>${x}</option>`).join('')}</select></label>
    <label>方向<select name="direction"><option value="keep">倾向采用</option><option value="avoid" ${row.direction==='avoid'?'selected':''}>希望避免</option></select></label></div>
    <label>什么情况下，你会怎样选择？<textarea rows="5" maxlength="400" name="rule" required placeholder="例如，比较两个方法的失败案例时，我会让两张图使用同一幅输入，并把差异标在同一位置。">${esc(row.rule)}</textarea></label>`,
    '预览',values=>{
      dlg.close();
      const uid=member().id;
       const preview=modal('确认公开内容',`<div class="cm-preview">${picture(member())}<b>${esc(member().name)}</b></div>
       <small>${values.dimension} · ${direction(values.direction)}</small><blockquote>${esc(values.rule)}</blockquote>
       <p>本服务上的访客也可阅读。撤回会移除这张卡及讨论，已被借鉴的私人副本会保留。</p>`,
       '发布到书屋',async(_,view)=>{
         if(uid!==member()?.id)throw Error('身份已改变，请重新预览');
         await api('post',values);view.close();dimension='';author=null;
         if(active()){refresh();shelf();}else location.hash='#/community';
       });
      preview.querySelector('footer [data-cm=cancel]').textContent='返回修改';
      preview.querySelector('footer [data-cm=cancel]').onclick=ev=>{ev.stopPropagation();compose(values);};
    });
 }
 async function share({dimension,direction,rule}){
   try{await api();compose({dimension,direction,rule});}catch(e){notice(e.message);}
 }
 function discuss(card){
   modal('书屋讨论',`<div class="cm-preview">${picture(card.author)}<b>${esc(card.author.name)}</b><small>${card.dimension} · ${direction(card.direction)}</small></div>
     <blockquote>${esc(card.rule)}</blockquote>${artifact(card)}
     <div class="cm-replies"></div>
     ${member()?'<label>公开回复<textarea required maxlength="240" rows="3" name="message" placeholder="你在哪种场景下做过不同的选择？"></textarea></label>':button('login','登录后回复')}`,
     '发布回复',member()?async(values,dlg)=>{
       await api('reply',{card:card.id,message:values.message});dlg.querySelector('textarea').value='';
       const list=dlg.querySelector('.cm-replies');list.scrollTop=list.scrollHeight;
     }:null).dataset.thread=card.id;
   thread();
 }
 function thread(){
   if(!d?.open||!d.dataset.thread)return;
   const card=state.cards.find(x=>x.id===+d.dataset.thread);
   const area=d.querySelector('.cm-replies');
   if(!card){area.textContent='分享已撤回或不在最近列表中';return;}
   const html=card.replies.map(r=>`<div><small>${esc(r.author.name)} · ${time(r.at)}</small> ${member()?.id===r.author.id?button('unreply','撤回',false,r.id):''}<p>${esc(r.message)}</p></div>`).join('')||'<small>还没有回复。</small>';
   if(area.innerHTML!==html)area.innerHTML=html;
 }
 function account(){
   const me=member();
   return me?`<div class="cm-account"><button type="button" class="rc-switch" data-cm="roles" title="切换或增加角色">${picture(me)}<b>${esc(me.name)}</b><span>角色 ▾</span></button>${button('logout','退出登录')}</div>`:
     `${button('login','登录')}${button('register','注册研究员',true)}`;
 }
 function filters(){
   return `<div class="cm-line"><h2>灵感书屋</h2>${button('post','＋ 分享',true)}</div>
    <div class="cm-filters"><select aria-label="按维度浏览" id="cm-dim"><option value="">全部维度</option>${state.dimensions.map(x=>`<option ${x===dimension?'selected':''}>${x}</option>`).join('')}</select>${author?button('reset','全部作者 ×'):member()?button('mine','我的分享'):''}</div>
    ${author?`<div class="cm-by">正在查看 ${esc(author.name)} 的分享</div>`:''}`;
 }
 function cards(){
   const items=state.cards.filter(x=>(!dimension||x.dimension===dimension)&&(!author||author.id===x.author.id));
   if(!items.length){
     if(dimension||author)return `<div class="cm-empty">这里还没有相关的分享。<br>${button('reset','查看全部')}</div>`;
     return `<div class="cm-empty"><div class="cm-sample">写法示例 · 视觉设计</div>
        <h3>你会怎样画一张对比图？</h3>
        <p>我会让两种方法使用同一个案例，保留相同视角和比例，让读者一眼看出差异在哪。</p>
        <div>书屋还没有分享</div>${button('post','写下我的取舍 →')}</div>`;
   }
   return items.map(x=>`<article><div class="cm-line">
      <button data-cm="author" data-id="${x.id}">${picture(x.author)}${esc(x.author.name)}</button><small>${time(x.at)}</small></div>
      <small>${x.dimension}　·　${direction(x.direction)}</small>
      <p>${esc(x.rule)}</p>${artifact(x)}<div class="cm-actions">${button('thread','讨论 '+x.replies.length,false,x.id)}
      ${member()?.id===x.author.id?button('remove','撤回',false,x.id)+(x.work?button('reopen','摆摊',false,x.id):''):button('borrow','借鉴到画像 ↗',false,x.id)}</div></article>`).join('');
 }
 function shelf(){
   if(q('.cm-map.is-expanded')){
     q('.cm-map').classList.remove('is-expanded');q('[data-cm=expand]').textContent='全屏';
   }
   q('.cm-shelf')?.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth',block:'nearest'});
   q('#cm-dim')?.focus({preventScroll:true});
 }
 function refresh(){
   const paint=(sel,html)=>{
     const el=q(sel);if(!el||el._html===html)return;
     el.innerHTML=html;el._html=html;
   };
   const me=member(),local=SciStudio.look();
   SciStudio.localScene(me?.look||null);
   paint('.cm-auth',account());
   paint('.cm-tools',selecting?`<strong>点地图上的 ＋ 选择摊位</strong>${button('cancel-pick','取消选址')}`:`
      <div class="cm-keys">${inRoom()?'WASD 移动 · E 互动 · 1 / 2 / 3 选工作台':'点击行走 · 拖动地图 · WASD 移动'}</div>
      <div class="cm-actions">
      ${button('dress','装扮工坊')}${me&&String(me.look)!==String(local)?button('sync','应用本地装扮'):''}
      ${joined?button('say','说句话'):''}
      ${me?button(joined?'leave':'visit',joined?'隐身':'在广场现身'):''}
      ${inRoom()?button('back','返回研究岛',true):button('booth',own()?'我的摊位':'＋ 摆摊',true)}</div>`);
   paint('.cm-live',`<i></i> ${state.people.length+(joined?1:0)} 人现身　·　${joined?'位置公开':me?'隐身中':'访客'}`);
   paint('.cm-filter',filters());paint('.cm-feed',cards());
   paint('.cm-pages',state.pages>1?`${state.page>1?button('previous','上一页'):''}<small>第 ${state.page} / ${state.pages} 页 · 按本页筛选</small>${state.page<state.pages?button('next','下一页'):''}`:'');
   campus?.update(nearby(),me?.look||local,state.stalls,me,state.people.filter(p=>p.room>=0));
   thread();visitors();
 }
 let selecting=false,previousWork=null;
 const own=()=>state.stalls.find(s=>s.author.id===member()?.id);
 const artifact=(card)=>card.work?`<section class="is-output"><h3>${esc(card.work.title)}</h3>${card.work.has_image?`<img src="${endpoint}-image?card=${card.id}" loading="lazy" alt="${esc(card.work.title)}">`:''}<div>${esc(card.work.output)}</div></section>`:'';
 async function focusCard(id){
   if(!state.cards.some(c=>c.id===id))await api(null,{focus:id});
   const card=state.cards.find(x=>x.id===id);
   if(!card)throw Error('这件作品已撤回');
   return card;
 }
 async function booth(stand){
   if(!stand)throw Error('该摊位已经收起');
   const c=await focusCard(stand.card);
   if(!state.stalls.some(s=>s.card===c.id))throw Error('这个摊位已更换，请刷新查看');
   const mine=member()?.id===stand.author.id;
   const view=modal(esc(stand.label)+' · 作品摊',`
    <div class="is-head">${SciCampus.canopy(stand.color)}<div><b>${esc(stand.author.name)}</b><br><small>${c.dimension} · ${direction(c.direction)}</small></div></div>
    <blockquote>${esc(c.rule)}</blockquote>${artifact(c)}
    <footer>${mine?button('refit','改招牌')+button('relocate','换位置')+button('pack','收摊')+button('renew','换展品'):button('borrow','借鉴判断',true,c.id)}${button('thread','讨论 '+c.replies.length,false,c.id)}</footer>`);
   view.classList.add('is-wide');
 }
 function chooseSpot(work=null){
   if(!member())return auth(true,()=>chooseSpot(work));
   if(inRoom()){returnSpot={work};goToRoom(-1);return;}
   close();
   if(state.stalls.length>=state.world.spots.length)throw Error('暂时没有空摊位');
   previousWork=work;selecting=true;
   campus.showSpots(true);refresh();
   q('.cm-map').scrollIntoView({block:'nearest'});
 }
 const palette=['紫藤','薄荷','湖蓝','朱红','蜂蜜','蔷薇'];
 function arrange(slot,old,values={}){
   const mine=own(),me=member();
   if(!me)return auth(false,()=>arrange(slot,old,values));
   const uid=me.id;
   const dims=state.dimensions;
   const dlg=modal(old?'调整摊位':'摆摊展示作品',`<div class="is-head"><div class="is-tent"></div><div><b>研究岛 · ${slot+1} 号摊位</b><br><small>${esc(me.name)}　·　每人一个摊位</small></div></div>
     <div class="cm-fields"><label>招牌<input name="label" required maxlength="12" value="${esc(values.label??mine?.label??'我的研究摊')}"></label>
     <label>棚顶颜色<select name="color">${palette.map((x,i)=>`<option value="${i}" ${i===Number(values.color??mine?.color??me.look[0])?'selected':''}>${x}</option>`).join('')}</select></label></div>
     ${old?`<p>展出《${esc(old.work.title)}》，沿用原作品和讨论。</p>`:`<div class="cm-fields"><label>聚集地<select name="dimension">${dims.map((s,i)=>`<option value="${s}" ${s===(values.dimension||dimension||dims[4])?'selected':''}>${state.world.places[i].name}</option>`).join('')}</select></label>
     <label>研究取舍<select name="direction"><option value="keep">倾向采用</option><option value="avoid" ${values.direction==='avoid'?'selected':''}>希望避免</option></select></label></div>
     <label>你做了什么选择，为什么？<textarea name="rule" maxlength="400" rows="2" placeholder="例如，为了看清变化，我统一了两幅图的比例尺。" required>${esc(values.rule)}</textarea></label>
     <label>作品标题<input name="title" required maxlength="60" placeholder="一张图、一个题目、一段文字或一份设计" value="${esc(values.title)}"></label>
     <label>产出样例<textarea name="output" maxlength="1200" rows="4" placeholder="放入可以公开的作品摘录、图注或方案。若为设想或示意，请标明。" required>${esc(values.output)}</textarea></label>
     <label>作品图片（可选，1 MB 内，可公开的静态图）<input type="file" name="asset" accept="image/png,image/jpeg,image/webp"></label>
     ${values.src?'<p>沿用刚才选的图片。<button type="button" data-forget>移除</button></p>':''}
     <p>作品也会在书屋公开。${mine?'换展后，旧作品仍可在书屋单独撤回。':''}请检查署名、授权和未公开信息。</p>`}`,
     old?'保存位置和招牌':'预览展出',async(form,dialog)=>{
       if(uid!==member()?.id)throw Error('请重新登录后核对');
       const stall={label:form.label,color:+form.color,slot};
       if(old){await api('place',{card:old.id,stall});dialog.close();return;}
       let src=values.src||'';
       if(form.asset.size){
         if(!['image/png','image/webp','image/jpeg'].includes(form.asset.type)||form.asset.size>1000000)throw Error('请选择不超过 1 MB 的 PNG、JPEG 或 WebP');
         src=await new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(r.result);r.onerror=()=>reject(Error('图片读取失败'));r.readAsDataURL(form.asset);});
       }
       const work={title:form.title,output:form.output,image:src.split(',')[1]};
       const payload={dimension:form.dimension,direction:form.direction,rule:form.rule,work,stall};
       dialog.close();
       const view=modal('确认公开展品',`<div class="is-head">${SciCampus.canopy(stall.color)}<b>${esc(stall.label)} · ${esc(me.name)}</b></div>
       <small>${slot+1} 号摊位　·　${payload.dimension}　·　${direction(payload.direction)}</small><blockquote>${esc(payload.rule)}</blockquote>
       <section class="is-output"><h3>${esc(work.title)}</h3>${src?`<img src="${src}" alt="本地预览">`:''}<div>${esc(work.output)}</div></section>
       <p>确认后同一服务的访客都可查看、讨论或借鉴。收摊后可在书屋单独撤回。已借鉴的副本会保留。</p>`,
       '确认摆摊',async(_,preview)=>{
         if(uid!==member()?.id)throw Error('请重新核对当前身份');
         await api('post',payload);preview.close();author=null;dimension='';refresh();
         notice('已在 '+(slot+1)+' 号摊位展出，点击招牌可进入。');
       });
       const back=view.querySelector('footer [data-cm=cancel]');
       back.textContent='返回修改';back.onclick=ev=>{ev.stopPropagation();arrange(slot,null,{...form,src});};
     });
   dlg.classList.add('is-wide');
   const sel=dlg.querySelector('[name=color]');
   sel.onchange=()=>{dlg.querySelector('.is-tent').innerHTML=SciCampus.canopy(+sel.value);};
   sel.onchange();
   const remove=dlg.querySelector('[data-forget]');
   if(remove)remove.onclick=()=>{values.src='';remove.parentElement.remove();};
 }
 async function district(p){
   const {profiles,question}=await IslandStarters.catalog();
   const k=p.index;
   const stands=state.stalls.filter(s=>s.dimension===p.dimension);
   const hear=state.people.filter(s=>s.room===k);
   const view=modal(p.name,`<div class="is-district"><b>${p.dimension}</b>　·　${hear.length} 位研究员在附近　·　${stands.length} 件在展</div>
      <div class="is-visitors"></div>
      <div class="is-actions">${button('here','分享取舍',true,k)}${button('put','在此展出',false,k)}${button('browse','浏览讨论',false,k)}</div>
      ${stands.length?`<div class="is-standlist">${stands.map(s=>button('stand',SciCampus.canopy(s.color)+esc(s.label),false,s.slot)).join('')}</div>`:''}
      <h3>同一问题，三种做法</h3><p>${esc(question)} · 教学示例</p>
      ${profiles.map((item,i)=>`<details ${i===0?'open':''}><summary>${item.name} · ${item.items[k].rule}</summary>${IslandStarters.preview(item,i,k)}${button('example','从这份样例开始',false,i*7+k)}</details>`).join('')}`);
   view.classList.add('is-wide');view.dataset.district=k;visitors();
 }
 function visitors(){
   if(!d?.open||!d.dataset.district)return;
   const p=state.world.places[+d.dataset.district];
   const nearby=state.people.filter(v=>v.room===p.index);
   const total=state.stalls.filter(v=>v.dimension===p.dimension).length;
   d.querySelector('.is-district').textContent=p.dimension+' · '+nearby.length+' 位研究员在附近 · '+total+' 件在展';
   const section=d.querySelector('.is-visitors');
   const markup=nearby.map(v=>button('meet',picture(v)+esc(v.name),false,v.id)).join('');
   if(section.dataset.markup!==markup){section.dataset.markup=markup;section.innerHTML=markup;}
 }
 function say(){
   if(!joined)return;
   modal('在广场说句话',`<p>同一服务上的访客可在你的头顶看到约 12 秒。短句不写入书屋。</p>
     <input name="saying" maxlength="36" required placeholder="最多 36 字">
     <div class="is-actions">${['欢迎来逛我的摊！','有人一起讨论吗？','喜欢这张对比图！'].map(s=>`<button type="button" data-quick>${s}</button>`).join('')}</div>`,'公开发言',async({saying},dlg)=>{
       if(!joined)throw Error('请先现身');
       await api('visit',{...locationData(),saying});campus.say(saying);dlg.close();
     }).querySelectorAll('[data-quick]').forEach(b=>b.onclick=()=>d.querySelector('input').value=b.textContent);
 }
 function meeting(p){
   const shop=state.stalls.find(s=>s.author.id===p.id);
   modal('广场上的研究员',`<div class="cm-preview">${picture(p)}<b>${esc(p.name)}</b></div>
      ${p.saying?`<blockquote>${esc(p.saying)}</blockquote>`:''}
      <footer>${button('greet','走到附近',false,p.id)}${shop?button('stand','去逛摊',true,shop.slot):''}${joined?button('say','打招呼'):''}${button('works','看分享',false,p.id)}</footer>`);
 }
 function welcome(){
   modal('欢迎来到研究岛',`<p>你可以从三套示例画像开始，也可以空手探索。点建筑找同好，点摊位看作品。</p>
     <div class="is-actions">${button('starters','选择起始画像',true)}${button('cancel','先逛逛')}</div>`);
 }

 function person(p){author=p;dimension='';refresh();shelf();}
 async function action(cmd,id){
   const card=state.cards.find(x=>x.id===id);
   switch(cmd){
     case 'cancel':return close();
     case 'back':return goToRoom(-1);
     case 'travel':return goToRoom(id);
     case 'roles':return characters();
     case 'self':return member()?characters():SciStudio.open();
     case 'create':return createCharacter(false);
     case 'import-local':return createCharacter(true);
     case 'switch':
       await api('role-switch',{role:id});close();notice('已切换到 '+member().name);return;
     case 'starters':close();return IslandStarters.open();
     case 'example':close();return IslandStarters.open(Math.floor(id/7),id%7);
     case 'stand':return booth(state.stalls.find(s=>s.slot===id));
     case 'booth':return own()?booth(own()):chooseSpot();
     case 'put':dimension=state.dimensions[id];return chooseSpot();
     case 'here':return compose({dimension:state.dimensions[id]});
     case 'browse':close();dimension=state.dimensions[id];author=null;refresh();return shelf();
     case 'works':{const p=state.people.find(x=>x.id===id);close();if(p)return person(p);return;}
     case 'say':return say();
     case 'refit':return arrange(own().slot,await focusCard(own().card));
     case 'meet':{const p=state.people.find(x=>x.id===id);if(p)return meeting(p);throw Error('这位研究员已经离开');}
     case 'greet':{const p=state.people.find(x=>x.id===id);if(!p)throw Error('这位研究员已经离开');close();return campus.greet(p);}
     case 'relocate':return chooseSpot(await focusCard(own().card));
     case 'reopen':return chooseSpot(card);
     case 'renew':return arrange(own().slot,null);
     case 'pack':if(confirm('收起摊位？作品会保留在书屋，可另行撤回。')){await api('pack');close();}return;
     case 'cancel-pick':selecting=false;campus.showSpots?.(false);refresh();return;

     case 'in':case 'out':case 'home':case 'follow':return campus.camera(cmd);
     case 'expand':{
       const folded=q('.cm-map').classList.toggle('is-expanded');
       q('[data-cm=expand]').textContent=folded?'退出':'全屏';return;
     }
     case 'login':return auth(false);
     case 'register':return auth();
     case 'logout':author=null;joined=false;selecting=false;campus.showSpots?.(false);return api('logout');
     case 'dress':return SciStudio.open();
     case 'sync':{
       const look=SciStudio.look();
       return modal('更新社区形象',`<div class="cm-preview">${SciStudio.image(look)}${esc(member().name)}</div><p>这将更新你的公开头像，包括过去发出的分享。私人画像和角色名不会同步。</p>`,'确认更新',async(_,dlg)=>{await api('outfit',{look});dlg.close();});
     }
     case 'visit':
       return modal('在广场现身','<p>同一服务的访客可以看到你的社区昵称、形象和所在位置。你可以随时隐身，停止更新 35 秒后会自动离场。</p>','确认现身',async(_,dlg)=>{
         await visit();joined=true;refresh();dlg.close();
       });
     case 'leave':joined=false;clearTimeout(moveTimer);return api('leave');
     case 'previous':case 'next':
       await api(null,{page:state.page+(cmd==='next'?1:-1)});return shelf();

     case 'post':return compose();
     case 'thread':return discuss(card);
     case 'author':return person(card.author);
     case 'mine':return person(member());
     case 'reset':author=null;dimension='';return refresh();
     case 'borrow':close();return SciTasteProfile.borrow(card);
     case 'remove':case 'unreply':
       if(confirm(cmd==='remove'?'撤回这条分享及其讨论？已保存的私人副本仍会保留。':'撤回这条回复？'))return api(cmd,{id});
   }
 }
 const visit=()=>api('visit',locationData());
 function run(job){
   Promise.resolve().then(job).catch(err=>{
     if(d?.open)d.querySelector('[role=alert]').textContent=err.message;
     else notice(err.message);
   });
 }
 document.addEventListener('click',ev=>{
   const b=ev.target.closest('[data-cm]');if(!b)return;
   run(()=>action(b.dataset.cm,+b.dataset.id));
 });
 document.addEventListener('change',ev=>{if(ev.target.id==='cm-dim'){dimension=ev.target.value;refresh();}});
 window.addEventListener('studiochange',()=>{if(active())refresh();});
 function stop(){
   clearInterval(timer);clearTimeout(moveTimer);campus?.destroy();campus=null;
 }
 window.addEventListener('hashchange',()=>{
   if(location.hash.startsWith('#/community')){stop();close();}
   else{
     if(joined){joined=false;api('leave').catch(()=>{});}
     stop();close();SciStudio.localScene(null);
   }
 });
 async function render(){
   try{await api();}
   catch(e){return `<section class="panel"><h2>研究社区</h2>${esc(e.message)}，请刷新重试。</section>`;}
   const target=roomNumber(),place=state.world.places[target];
   return `<div class="cm"><header>
      <div class="is-heading"><h1>${place?.name||'研究岛'}</h1><span>${place?'研究岛 · '+place.dimension:'本机社区'}</span></div>
      <div class="is-account">${button('starters','✦ 选择起始画像')}<div class="cm-auth"></div></div></header>
      <div class="cm-columns"><div><section class="cm-map" aria-label="方块研究岛">
      ${place?'<div class="rm-root"></div>':`<div class="cm-scene"><div class="cm-clouds"></div>
      <div class="cm-board"><canvas tabindex="0" aria-label="点击行走，方向键或 WASD 移动，拖动平移，点击建筑或摊位访问"></canvas><div class="cm-layer"></div></div>
      <div class="cm-live"></div>
      <div class="is-camera">${button('in','＋')+button('out','−')+button('home','全岛')+button('follow','跟随')+button('expand','全屏')}</div>
      <div class="is-map-index"><select aria-label="前往地标"><option value="">前往地标</option>${state.world.places.map(p=>`<option value="${p.index}">${p.name}</option>`).join('')}</select></div>
      </div>`}
      <div class="cm-info" role="status"></div><div class="cm-tools"></div></section>
      <div class="cm-caption">${place?'游戏路线是一种练习。印章只记录探索进度。':'点击地标入内探险，点摊位看作品。'}<a href="#/my-taste">我的科研画像 ↗</a> 保留在当前浏览器。</div></div>
      <section class="cm-shelf" aria-label="灵感书屋"><div class="cm-filter"></div><div class="cm-feed"></div><div class="cm-pages cm-line"></div></section>
    </div></div>`;
 }
 function mount(){
   stop();if(!active())return;
   selecting=false;
   const target=roomNumber();
   if(target>=0){
     dimension=state.dimensions[target];author=null;roomPos=[8,7];
     campus=IslandRooms.enter(q('.rm-root'),state.world.places[target],onScene,member());
   }else{
     if(lastRoom!==-1){position=[...state.world.places[lastRoom].door];if(!returnSpot)dimension='';}
     campus=SciCampus.create(q('.cm-scene'),position,state.world,onScene);
     q('.is-map-index select').onchange=ev=>{
       if(ev.target.value!=='')campus.visit(state.world.places[+ev.target.value]);ev.target.value='';
     };
   }
   lastRoom=target;
   if(stayExpanded){stayExpanded=false;action('expand');}
   refresh();
   if(joined)run(visit);
   if(target<0&&returnSpot){const {work}=returnSpot;returnSpot=null;chooseSpot(work);}
   if(!member()&&new URLSearchParams(location.hash.split('?')[1]).get('login')==='1'){
     auth(false);d.querySelector('[name=name]').value='研究岛测试员';d.querySelector('[name=password]').focus();
   }
   let n=0;
   timer=setInterval(()=>{
     if(!active())return stop();
     if(!document.hidden&&((++n%3===0)||joined||state.people.length))run(async()=>{
       if(joined&&n%5===0)await visit();else await api();
       if(active())notice('');
     });
   },1900);
 }
 document.addEventListener('keydown',ev=>{
   if(ev.key==='Escape'&&!q('dialog[open]')&&q('.cm-map.is-expanded'))action('expand');
 });
 return {render,mount,share};
})();
