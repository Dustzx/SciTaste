'use strict';
window.IslandRooms=(()=>{
 const tasks=[
  ['点亮问题星座','星图章',0,[1,0,2],['提出解释','观察现象','设计验证'],
   ['先找到让人意外的现象。','曲线交叉后，模型认错了 A。接下来，找出可能的原因。','它可能没把线和图例对应起来。怎样区分不同解释？'],
   '星图接通！只移动图例的位置，再看错误是否随之变化。','先看现象，再找解释，最后设计能推翻解释的验证。'],
  ['让齿轮咬合','齿轮章',2,[2,0,1],['跟踪曲线','读出数值','定位年份'],
   ['先找到问题指定的横坐标。','年份已定位。现在追踪 A 穿过交点后的走向。','曲线已锁定。沿纵轴读出对应的高度。'],
   '齿轮转起来了！你组装了一条可以逐步检查的读图路径。','定位年份 → 跟踪曲线 → 读出数值。观察每一步需要什么输入。'],
  ['配好对照实验','试剂章',0,[0,2,1],['锁定样本','配对统计','改变线型'],
   ['两组图先固定哪些东西？先把同一批图送入实验台。','样本已经配对。只改变一种视觉编码。','现在比较相同问题在两个版本中的回答。'],
   '试管已配齐！同时保留答对变答错、答错变答对和两种不变。','先锁定样本，再改变线型，最后配对统计。这是教学示意。'],
  ['拼出论文开头','羽笔章',1,[2,1,0],['提出问题','点出矛盾','讲述场景'],
   ['从读者能想象的具体场景开始。','两条曲线在同一年交叉。接下来，指出意外之处。','数值读对了，系列名却认反了。让读者看到核心疑问。'],
   '书页完成！两条曲线相交以后，模型还能认出哪条是 A 吗？','这是叙事练习的一种写法。先讲场景，再点出矛盾，最后提问。'],
  ['修复灰度图例','色谱章',2,[1,2,0],['线尾标名','添加点型','区分线型'],
   ['两条线只有颜色不同。先给采样位置加上不同形状的标记。','圆点和方块能区分采样点了。再让线段本身也有区别。','实线和虚线已分开。最后把 A、B 直接写在线尾。'],
   '图版完成！切到灰度模式，试试看能不能沿着 A 走过交点。','先加点型，再区分线型，最后线尾标名。点击灰度开关检查效果。'],
  ['平衡审稿天平','天平章',0,[0,1,2],['核对主张','寻找反例','补充对照'],
   ['作者说直标能改善图例绑定。先确认要评估的是哪条结论。','直标也缩短了阅读距离。哪一步能暴露这个竞争解释？','只找反例还不够，怎样提出一个能区分两者的比较？'],
   '天平平衡！加一组距离相同、对应关系改变的标签来检验解释。','先核对主张，寻找反例，再给出能区分解释的对照。'],
  ['投递协作包','信笺章',1,[2,0,1],['同伴复核','交付归档','封存版本'],
   ['寄出样图前，先明确双方看的是否是同一版。','版本已固定。请另一位研究员叠图检查轴刻度和数据点。','复核完成。将变更说明和这一版的图一起交付。'],
   '邮件送达！游戏中的协作包已完成，实际项目没有发出任何消息。','封存版本、同伴复核、交付归档。每个节点都要知道接收的版本。']
 ];
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const badge=i=>tasks[i][1];
 const stations=[[4,4],[8,3],[12,4]],guide=[2,2],gallery=[14,2];
 const point=([x,y])=>[240+28*(x-8),110+(y-1)*21];
 const same=(a,b)=>a[0]===b[0]&&a[1]===b[1];
 const distance=(a,b)=>Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1]);
 const ok=(x,y)=>x>=1&&x<=15&&y>=1&&y<=8&&![...stations,guide,gallery].some(p=>same(p,[x,y]));
 const start=[8,7],guestKey='scitaste.island.visitor.stamps';
 function guest(){try{return JSON.parse(localStorage.getItem(guestKey)||'[]');}catch{return [];}}
 function enter(root,p,callback,me){
   const i=p.index,[title,mark,helper,order,names,text,finish,hint]=tasks[i];
   const colors=IslandArt.palettes[i],reduced=matchMedia('(prefers-reduced-motion:reduce)').matches;
   let current=start.slice(),pending=[],playing=true,frame=0,mode=0,activeRole=me?.id,done=false,progress=[],visitors='',earned=[];
   const guides=[['证据侦探',[2,1,0,0,2]],['叙事建筑师',[3,2,1,0,1]],['结构制图师',[1,0,2,0,3]]];
   const [guideName,guideLook]=guides[helper];
   root.classList.add('rm-view');root.dataset.room=i;
   root.innerHTML=`<div class="rm-layout">
     <div class="rm-game"><div class="rm-stage">
       <canvas width="480" height="288" tabindex="0" aria-label="${p.name}。点击地面或用方向键移动，靠近工作台按 E 或空格操作。"></canvas>
       <div class="rm-overlay"></div>
       <button class="rm-home" data-room-act="back">← 返岛</button>
       <button class="rm-expand" data-cm="expand">全屏</button>
       <button class="rm-door" data-room-act="exit">出口 ↓</button>
       <div class="rm-award" hidden></div>
     </div></div>
     <aside class="rm-quest">
       <div class="rm-eyebrow">${String(i+1).padStart(2,'0')}　/　${p.dimension}</div>
       <div class="rm-title">${title}</div>
       <div class="rm-meter"></div>
       <div class="rm-msg" role="status"></div>
       <div class="rm-picks">${names.map((name,j)=>`<button data-station="${j}"><span>${j+1}</span>${name}<b></b></button>`).join('')}</div>
       <div class="rm-options"><button data-room-act="guide">向导提示</button>${i===4?'<button data-room-act="gray" aria-pressed="false">灰度</button>':''}<button data-room-act="reset">重玩</button></div>
       <div class="rm-passport"><div><strong>探索手册</strong><span></span></div><nav aria-label="七个地标"></nav></div>
       <div class="rm-social"><button data-room-act="social">同好与作品 →</button><button data-cm="here" data-id="${i}">分享取舍</button></div>
     </aside>
   </div>`;
   const q=s=>root.querySelector(s),layer=q('.rm-overlay'),canvas=q('canvas');
   root.style.setProperty('--rm-ink',colors[0]);root.style.setProperty('--rm-hue',colors[3]);root.style.setProperty('--rm-gold',colors[4]);
   const paint=()=>IslandArt.paint(canvas,i,progress.length,progress.at(-1)??-1,mode);
   function put(el,pt,jump=0){
     const [x,y]=point(pt);el.style.left=x/4.8+'%';el.style.top=(y-jump)/2.88+'%';
   }
   function add(cls,pos,name,go){
     const el=document.createElement('button');el.className=cls;el.type='button';el.setAttribute('aria-label',name);
     layer.append(el);put(el,pos);
     el.onclick=ev=>{ev.stopPropagation();go();};return el;
   }
   function actor(cls,label,pos,look,go){
     const el=add('rm-actor '+cls,pos,label,go);
     el.innerHTML=`<span>${esc(label)}</span>${SciStudio.image(look)}`;return el;
   }
   function speech(el,msg){
     el.querySelector('em')?.remove();if(!msg)return;
     const b=document.createElement('em');b.textContent=msg;el.append(b);
     setTimeout(()=>b.remove(),12000);
   }
   const hero=actor('rm-self','我',current,me?.look||SciStudio.look(),()=>callback('self'));
   actor('rm-guide','向导 · '+guideName,guide,guideLook,()=>walkNear(guide,help));
   const shelf=add('rm-board',gallery,'同好与作品',()=>walkNear(gallery,()=>callback('social',p)));
   shelf.innerHTML='<span>同好与作品</span><i>✦</i>';
   const benches=stations.map((s,j)=>{
     const el=add('rm-bench',s,names[j],()=>choose(j));
     el.innerHTML=`<span>${j+1}　${names[j]}</span>`;return el;
   });
   const msg=(str,flag='')=>{q('.rm-msg').textContent=str;q('.rm-msg').dataset.state=flag;};
   const help=()=>{msg(guideName+'　'+hint,'hint');};
   function score(){
     q('.rm-meter').innerHTML=`<span>${done?'已完成':('步骤 '+(progress.length+1)+' / 3')}</span>${order.map((_,k)=>`<i class="${k<progress.length?'is-on':''}"></i>`).join('')}`;
     benches.forEach((el,j)=>{
       const used=progress.includes(j);
       el.classList.toggle('is-lit',used);
       const b=q(`[data-station="${j}"]`);b.querySelector('b').textContent=used?'✓':'';
       b.classList.toggle('is-lit',used);
     });
     paint();
   }
   function passport(){
     q('.rm-passport span').textContent=earned.length+' / 7';
     q('.rm-passport nav').innerHTML=tasks.map((a,k)=>`<button data-route-room="${k}" class="${earned.includes(k)?'is-stamp':''}" title="${a[1]} · ${a[0]}" aria-label="${a[0]}" aria-current="${k===i}">${['星','齿','剂','笔','彩','衡','信'][k]}</button>`).join('');
   }
   function reset(){
     done=false;progress=[];q('.rm-award').hidden=true;
     score();msg(text[0]);passport();
   }
   function operate(j){
     if(done){msg(finish,'done');return;}
     if(progress.includes(j)){msg('这一步已经完成。'+text[progress.length]);return;}
     if(j!==order[progress.length]){
       msg('再试一次。'+text[progress.length],'retry');
       if(!reduced)benches[j].animate([{marginLeft:'-5px'},{marginLeft:'5px'},{marginLeft:'0'}],{duration:230});return;
     }
     progress.push(j);done=progress.length===3;score();
     if(!reduced)benches[j].animate([{filter:'brightness(1.8)'},{filter:'brightness(1)'}],{duration:440});
     msg(done?finish:text[progress.length],done?'done':'');
     if(!done)return;
     const award=q('.rm-award');
     award.textContent='✦　'+mark+'　·　完成';award.hidden=false;
     if(activeRole)callback('stamp',{room:i,sequence:[...progress],actor:activeRole});
     else{
       earned=[...new Set([...guest(),i])];localStorage.setItem(guestKey,JSON.stringify(earned));passport();
     }
     if(!reduced)for(let n=0;n<26;n++){
       const t=document.createElement('i');t.className='rm-spark';layer.append(t);
       t.style.left=(7+n*19%87)+'%';t.style.background=[colors[4],colors[3],'#fff'][n%3];
       t.animate([{transform:'translateY(0) rotate(0)'},{transform:'translateY('+layer.clientHeight+'px) rotate(450deg)'}],{duration:1200+n%7*111,delay:n*19}).onfinish=()=>t.remove();
     }
   }
   function walkNear(pt,fn){
     const targets=[[pt[0],pt[1]+1],[pt[0]+1,pt[1]],[pt[0]-1,pt[1]],[pt[0],pt[1]-1]].filter(v=>ok(...v));
     if(distance(current,pt)===1)walk(current,fn);
     else if(targets.length)walk(targets[0],fn);
   }
   const choose=j=>walkNear(stations[j],()=>operate(j));
   function walk(goal,fn){
     if(!ok(...goal))return;
     const seen=new Set(),queue=[[current,[]]];
     let route;
     while(queue.length){
       const [pos,path]=queue.shift(),[x,y]=pos,code=x+20*y;
       if(seen.has(code))continue;
       seen.add(code);if(same(pos,goal)){route=path;break;}
       for(const n of [[x+1,y],[x-1,y],[x,y+1],[x,y-1]])if(ok(...n))queue.push([n,[...path,n]]);
     }
     if(!route)return;
     cancelAnimationFrame(frame);pending=route;canvas.focus({preventScroll:true});
     const stop=()=>{
       pending=[];current=[...goal];put(hero,current);hero.classList.remove('rm-walk');callback('move',current);
       fn?.();
     };
     if(!pending.length||reduced){stop();return;}
     hero.classList.add('rm-walk');
     let begin=performance.now();const speed=Math.min(95,850/route.length);
     const tick=now=>{
       if(!playing)return;
       const a=Math.max(0,Math.min((now-begin)/speed,1));
       const next=pending[0];
       put(hero,[current[0]+(next[0]-current[0])*a,current[1]+(next[1]-current[1])*a],1.7*Math.sin(Math.PI*a));
       if(a>=1){current=pending.shift();begin=now;}
       if(pending.length)frame=requestAnimationFrame(tick);else stop();
     };
     frame=requestAnimationFrame(tick);
   }
   function interact(){
     const j=stations.findIndex(s=>distance(current,s)===1);
     if(j>=0)operate(j);
     else if(distance(current,guide)===1)help();
     else if(distance(current,gallery)===1)callback('social',p);
     else if(same(current,[8,8]))callback('back');
     else msg('靠近工作台、向导或作品栏，再按 E。也可以直接点它们。','hint');
   }
   function keys(ev){
     if(!playing||document.querySelector('dialog[open]')||ev.target.closest('input,textarea,select,[contenteditable]')||ev.metaKey||ev.ctrlKey||ev.altKey)return;
     const k=ev.key.toLowerCase();
     const delta=({arrowup:[0,-1],w:[0,-1],arrowright:[1,0],d:[1,0],arrowdown:[0,1],s:[0,1],arrowleft:[-1,0],a:[-1,0]})[k];
     if(delta){ev.preventDefault();if(!pending.length)walk([current[0]+delta[0],current[1]+delta[1]]);}
     else if(k==='e'||k===' '&&!ev.target.closest('button,a')){ev.preventDefault();if(!ev.repeat&&!pending.length)interact();}
     else if(['1','2','3'].includes(k)&&!ev.repeat)choose(+k-1);
   }
   document.addEventListener('keydown',keys);
   canvas.onclick=ev=>{
     const r=canvas.getBoundingClientRect(),x=Math.round((ev.clientX-r.left)*480/r.width/28-240/28)+8,y=Math.round(((ev.clientY-r.top)*288/r.height-110)/21)+1;
     const j=stations.findIndex(s=>same(s,[x,y]));
     if(j>=0)choose(j);
     else if(y>8&&Math.abs(x-8)<=1)callback('back');
     else walk([x,y]);
   };
   root.onclick=ev=>{
     const b=ev.target.closest('button');if(!b)return;
     if(b.dataset.station!==undefined)return choose(+b.dataset.station);
     if(b.dataset.routeRoom!==undefined)return callback('travel',+b.dataset.routeRoom);
     switch(b.dataset.roomAct){
       case 'back':callback('back');break;
       case 'exit':walk([8,8],()=>callback('back'));break;
       case 'guide':help();break;
       case 'reset':cancelAnimationFrame(frame);pending=[];put(hero,current);hero.classList.remove('rm-walk');reset();break;
       case 'gray':b.setAttribute('aria-pressed',String(canvas.classList.toggle('rm-gray')));break;
       case 'social':callback('social',p);break;
     }
   };
   function update(people,look,stands,user){
     if(user?.id!==activeRole){
       activeRole=user?.id;cancelAnimationFrame(frame);current=start.slice();pending=[];put(hero,current);reset();
     }
     const src=SciStudio.sprite(look);
     if(hero.querySelector('img').getAttribute('src')!==src)hero.querySelector('img').src=src;
     hero.querySelector('span').textContent=user?.name||'我';
     const stamps=user?user.roles.find(r=>r.id===user.id)?.stamps||[]:guest();
     if(String(stamps)!==String(earned)){earned=stamps;passport();}
     q('.rm-social button').textContent=`同好 ${people.length} · 作品 ${stands.filter(s=>s.dimension===p.dimension).length} ↗`;
     const key=JSON.stringify(people);
     if(key===visitors)return;
     visitors=key;layer.querySelectorAll('.rm-visitor').forEach(el=>el.remove());
     people.forEach((v,n)=>{
       const el=actor('rm-visitor',v.name,[Math.max(1,Math.min(15,v.x+.88+(n%2)*.37)),v.y],v.look,()=>callback('author',v));
       speech(el,v.saying);
     });
   }
   reset();
   const ticker=reduced?null:setInterval(()=>{if(!document.hidden&&playing&&(i===1||i===2)){mode=(mode+1)%10;paint();}},300);
   return {update,room:i,fail:err=>msg(err,'retry'),say:str=>speech(hero,str),greet:other=>walkNear([other.x,other.y]),destroy(){playing=false;clearInterval(ticker);cancelAnimationFrame(frame);root.onclick=null;document.removeEventListener('keydown',keys);}};
 }
 return {enter,badge,guest};
})();
