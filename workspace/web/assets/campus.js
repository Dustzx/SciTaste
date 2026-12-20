'use strict';
// A hand-built isometric island. Only the avatars move, the landscape is cached.
window.SciCampus=(()=>{
 const w=1440,h=831;
 const point=(x,y,z=0)=>[720+(x-y)*30,135+(x+y)*14-z*28];
 const id=(x,y)=>x+23*y;
 const hue=['#9368df','#42b695','#429ce7','#ef7357','#e9af39','#e670ae'];
 const ground=(world,x,y)=>world.ground[y]?.[x]||' ';
 const free=(world,x,y)=>['.','+'].includes(ground(world,x,y));
 function landscape(canvas,world){
   const {places,trees,lamps}=world;
   const land=(x,y)=>ground(world,x,y)!==' ';
   const wet=(x,y)=>ground(world,x,y)==='~';
   const path=(x,y)=>ground(world,x,y)==='+';
   const busy=(x,y)=>ground(world,x,y)==='#';
   const c=canvas.getContext('2d');
   c.scale(canvas.width/w,canvas.height/h);
   const shadow='#37594e37';
   function poly(points,fill){
     c.beginPath();points.forEach(([a,b],i)=>i?c.lineTo(a,b):c.moveTo(a,b));
     c.closePath();c.fillStyle=c.strokeStyle=fill;c.lineWidth=.75;c.fill();c.stroke();
   }
   function tint(col,k){
     const n=parseInt(col.slice(1),16);
     return 'rgb('+[16,8,0].map(t=>Math.floor(((n>>t)&255)*k)).join(',')+')';
   }
   function block(x,y,z,a,b,t,top,l=tint(top,.86),r=tint(top,.68)){
     const p=(u,v,m)=>point(x+u,y+v,z+m);
     if(t>0){
       poly([p(0,b,0),p(a,b,0),p(a,b,t),p(0,b,t)],l);
       poly([p(a,0,0),p(a,b,0),p(a,b,t),p(a,0,t)],r);
     }
     poly([p(0,0,t),p(a,0,t),p(a,b,t),p(0,b,t)],top);
   }
   const shade=(x,y,a,b)=>block(x,y,.01,a,b,0,shadow);
   const center=(x,y,z,d,t,col)=>block(x-d/2,y-d/2,z,d,d,t,col);
   const rand=(x,y)=>(x*41+y*23+x*y*5+23)%17;
   const stone=['#c39168','#dda16e','#bb8061','#a37667','#b68767','#ad7761'];
   const grass=['#a8d579','#b2de80','#96cc75','#a8d879','#a0d77a','#afdc78'];
   const water=['#53c6d0','#42b8cf','#6ed7dd'];
   const tile=['#ffe1ab','#f6d69d','#f8dda8','#ffeabb'];
   const tiles=[];
   for(let d=0;d<=44;d++)for(let x=0;x<23;x++){
     const y=d-x;if(!land(x,y))continue;
     const n=rand(x,y);
     tiles.push([x,y]);
     const depth=1.05+n%4*.2;
     const wetTile=wet(x,y);
     block(x-.5,y-.5,-depth-.35,1,1,.37,'#796572');
     block(x-.5,y-.5,-depth,1,1,depth-.22,stone[n%6]);
     if(wetTile){
       block(x-.5,y-.5,-.26,1,1,.21,water[n%3]);
       if(n%2)block(x-.2,y-.1,-.03,.42,.065,0,'#baf2ec');
       if(y===22){
         for(let a=0;a<6;a++){
           const len=1.5+a*.12+(a%2)*.33;
           block(x-.5+a/6,y+.46,-len,1/6,.23,len-.06,water[a%3],'#80e6e9','#49c2df');
           block(x-.41+a/6,y+.51,-len-.24,.09,.14,.13,'#e7fffc');
         }
       }
     }else if(path(x,y)){
       block(x-.5,y-.5,-.24,1,1,.24,tile[n%4]);
       block(x-.36,y-.42,.01,.8,.04,0,'#ffefcd');
       if(n%3===1)block(x-.11,y+.21,.01,.18,.1,0,'#ddb982');
     }else{
       block(x-.5,y-.5,-.24,1,1,.24,grass[n%6]);
       if(!busy(x,y)){
         if(n%3===0)block(x-.22,y+.09,.02,.33,.12,0,'#81bb65');
         if(n%5===1||n===7){
           for(let i=0;i<3;i++){
             let a=x-.26+i*.18,b=y+(i%2)*.25;
             block(a,b,0,.07,.07,.2,'#408751');
             block(a-.04,b-.04,.2,.14,.14,.11,['#ffbe44','#ff7670','#fffadb'][i]);
           }
         }
       }
     }
   }
   function tree(x,y){
     const n=rand(x,y),t=n%3*.22;
     shade(x-.36,y-.38,1.26,1);
     center(x,y,0,.35,1.45,'#985d45');
     const leaves=n%4===1?['#f39992','#ffb2a3','#ffccbb']:['#459965','#67b86b','#98d767'];
     for(let i=0;i<3;i++)center(x,y,.83+t+i*.47,1.42-i*.31,.56,leaves[i]);
     block(x+.44,y+.15,1.25+t,.4,.36,.47,leaves[1]);
     block(x-.13,y+.55,1.59+t,.36,.35,.22,leaves[2]);
   }
   function building(p){
     const {x,y}=p;
     const shop=p.index===1||p.index===4,obs=p.index===0;
     shade(x-1,y-1,3.25,3.04);
     center(x,y,0,3.15,.3,'#d8bda2');
     center(x,y,.3,2.8,1.82,obs?'#ede9ff':'#ffe4b8');
     const wood=obs?'#4f5f95':'#93554a';
     for(let i of [-1.38,1.16]){
       block(x+i,y+1.28,.26,.19,.17,1.89,wood);
       block(x+1.29,y+i,.26,.18,.19,1.89,wood);
     }
     block(x-.43,y+1.39,.32,.86,.09,1.46,wood);
     block(x-.32,y+1.46,.32,.64,.04,1.3,obs?'#575e98':'#b97447');
     block(x+.12,y+1.51,.91,.1,.04,.12,'#ffcf4a');
     for(let i of [-1.07,.56]){
       block(x+i,y+1.42,.93,.52,.04,.73,wood);
       block(x+i+.06,y+1.47,1,.4,.04,.57,'#ffdc84','#fff0a5');
       block(x+i-.04,y+1.48,.86,.61,.15,.1,wood);
     }
     block(x+1.42,y-1.04,.74,.05,2.1,.99,wood);
     if(p.index===3||p.index===1){
       for(let i=0;i<9;i++)block(x+1.46,y-.96+i*.216,.81,.09,.155,.54+(i%3)*.116,
          ['#df644d','#519ea8','#ffbf47','#f2f5d9'][i%4]);
     }else{
       for(let i=0;i<3;i++)block(x+1.47,y-.95+i*.67,.83,.05,.55,.81,'#ffec8b','#ffdc73','#ffd273');
     }
     center(x,y,2.13,3.35,.2,wood);
     if(obs){
       for(let i=0;i<4;i++)center(x,y,2.33+i*.34,2.72-i*.49,.37,['#8e9fe2','#9bb9f5','#abcafa','#ecf6ff'][i]);
       for(let i=0;i<4;i++)center(x+.39+i*.32,y-.3,3.22+i*.23,.46,i===3?.71:.5,i===3?'#fec957':'#4f477b');
       center(x+1.38,y-.31,4.13,.28,.18,'#93ecfb');
     }else if(p.index===2||p.index===5){
       center(x,y,2.3,3.25,.25,p.roof);
       if(p.index===2){
         for(let i=0;i<3;i++){
           const a=x-.81+i*.83;
           center(a,y,2.51,.75,.98,'#a3e9f9');
           center(a,y,2.55,.8,.42+i*.12,['#72cdbf','#48bde7','#e6a0af'][i]);
           center(a,y,3.43,.57,.16,'#feffff');
           center(a,y,3.56,.37,.23,'#a4704a');
         }
       }else{
         for(let a=0;a<4;a++)block(x-1.5+a*.88,y+1.44,.34,.23,.24,1.83,'#fff0ce');
         for(let i=0;i<5;i++)block(x-1.66+i*.27,y-1.69,2.54+.2*i,3.32-.54*i,3.38,.22,p.roof);
         center(x,y+1.86,2.92,.39,.36,'#ffd75f');
       }
     }else{
       const roof=p.roof;
       for(let i=0;i<5;i++){
         block(x-1.7+i*.314,y-1.68,2.32+i*.255,3.4-.628*i,3.36,.27,roof);
       }
       block(x-.21,y-1.76,3.6,.42,3.52,.17,wood);
       block(x-.93,y-.94,2.9,.49,.49,.95,'#ae6952');
       block(x-1,y-1,3.8,.63,.63,.16,'#ffd3a9');
       if(shop)for(let i=0;i<7;i++)block(x-1.33+i*.38,y+1.41,1.85,.38,.65,.21,i%2?'#fff2c5':p.roof);
       else for(let i=0;i<2;i++)block(x-.65+i*.65,y+1.72,2.51,.62,.12,.65,'#fff4d1');
     }
     if(p.index===6){
       block(x+1,y-.6,2.87,.11,.11,1.96,'#644853');
       block(x+1,y-.6,4.17,1.04,.11,.59,'#ff714b');
     }
     if(p.index===4)for(let i=0;i<4;i++)block(x+1.49,y+.46-i*.49,.75,.09,.45,.79,['#b479c7','#4bb397','#f4bd48','#ff776f'][i]);
     block(x-.62,y+1.5,0,1.24,.5,.18,'#efd6b1');
   }
   for(const [x,y] of tiles){
     if(trees.some(([i,j])=>x===i&&y===j))tree(x,y);
     places.filter(p=>x===p.x&&y===p.y).forEach(building);
     if(lamps.some(([a,b])=>x===a&&y===b)){
       shade(x-.16,y-.16,.75,.52);
       center(x,y,0,.37,.25,'#82605e');center(x,y,.23,.12,.96,'#74514c');
       center(x,y,1.17,.39,.46,'#ffde6c');center(x,y,1.63,.55,.11,'#7b5553');
       center(x,y,1.73,.27,.14,'#925d45');
     }
     if((x>=5&&x<=8&&y===21)||(x===21&&y>=6&&y<=8)){
       const side=x===21;
       center(x,y,0,.18,.62,'#995f41');
       for(let a of [.18,.46])block(x-.045,y-.045,a,side?.1:1,side?1:.1,.11,'#ebb374');
     }
     if(x===18&&y===19||x===20&&y===18){
       center(x,y,.01,.52,.07,'#70b865');
       center(x-.08,y-.07,.08,.26,.15,'#ffacb0');
     }
   }
 }
 function canopy(color){
   return `<svg class="cm-awning" viewBox="0 0 56 42" shape-rendering="crispEdges" aria-hidden="true">
     <path fill="#603f4a" d="M4 16h48v25H4z"/><path fill="#ffe2a3" d="M7 19h42v11H7z"/>
     <path fill="#a25742" d="M2 30h52v11H2z"/><path fill="#ebb269" d="M3 31h50v3H3zM6 36h44v3H6z"/>
     <path fill="#67434d" d="M7 1h42v4h4v6h3v9H0v-9h3V5h4z"/>
     <path fill="${hue[color]}" d="M8 3h40v4h3v5h3v6H2v-6h3V7h3z"/>
     <path fill="#ffefce" d="M13 3h6v7h-2v9H9v-8h2V7h2zM24 3h8v16h-8zM37 3h6v4h2v4h2v8h-8v-9h-2z"/>
     <path fill="#664441" d="M16 25h6v5h-6zM34 22h10v8H34z"/><path fill="#52a976" d="M14 24h4v-4h3v3h3v3H14z"/>
     <path fill="white" d="M35 23h8v5h-8z"/><path fill="${hue[color]}" d="M36 24h5v3h-5z"/></svg>`;
 }
 function create(root,start,world,callback){
   const layer=root.querySelector('.cm-layer'),canvas=root.querySelector('canvas'),board=root.querySelector('.cm-board');
   canvas.width=w*2;canvas.height=h*2;landscape(canvas,world);
   let current=start.slice(),frame=0,standing=true,stopped=false,occupied=[],picking=false;
   const reduced=matchMedia('(prefers-reduced-motion:reduce)').matches;
   const isOpen=(x,y)=>free(world,x,y)&&!occupied.some(([a,b])=>a===x&&b===y);
   let zoom=1,shift=[0,0],follow=false,drag;
   const clamp=(v,r)=>Math.min(r,Math.max(-r,v));
   function viewport(center=false){
     const box=root.getBoundingClientRect(),width=Math.min(box.width,box.height*w/h)*zoom,height=width*h/w;
     const [x,y]=point(...current);
     if(center)shift=[(.5-x/w)*width,(.5-y/h)*height];
     shift=[clamp(shift[0],Math.max(0,(width-box.width)/2)),clamp(shift[1],Math.max(0,(height-box.height)/2))];
     board.style.width=width+'px';
     board.style.transform=`translate(calc(-50% + ${shift[0]}px),calc(-50% + ${shift[1]}px))`;
     root.dataset.zoom=zoom.toFixed(2);
   }
   const resize=new ResizeObserver(()=>viewport(follow));
   resize.observe(root);
   function camera(cmd){
     if(cmd==='home'){zoom=1;shift=[0,0];follow=false;}
     else if(cmd==='follow'){zoom=Math.max(2.1,zoom);follow=true;}
     else zoom=Math.max(1,Math.min(4,zoom*(cmd==='in'?1.4:1/1.4)));
     viewport(follow||cmd==='in');canvas.focus({preventScroll:true});
   }
   root.onpointerdown=ev=>{
     if(ev.target!==canvas||ev.button!==0)return;
     drag={x:ev.clientX,y:ev.clientY,a:shift[0],b:shift[1],moved:false};
     canvas.setPointerCapture(ev.pointerId);
   };
   root.onpointermove=ev=>{
     if(!drag||!canvas.hasPointerCapture(ev.pointerId))return;
     const x=ev.clientX-drag.x,y=ev.clientY-drag.y;
     if(Math.abs(x)+Math.abs(y)>6)drag.moved=true;
     if(drag.moved){follow=false;shift=[drag.a+x,drag.b+y];viewport();}
   };
   root.onpointercancel=()=>drag=null;
   function position(el,x,y,z=0){
     const [a,b]=point(x,y,z);el.style.left=a/w*100+'%';el.style.top=b/h*100+'%';
   }
   function button(cls,title){
     const el=document.createElement('button');el.className=cls;el.type='button';
     el.setAttribute('aria-label',title);layer.append(el);return el;
   }
   function bubble(el,msg){
     el.querySelector('em')?.remove();
     if(!msg)return;
     const b=document.createElement('em');b.textContent=msg;el.append(b);
     setTimeout(()=>b.remove(),12000);
   }
   function actor(name,look,mine,onSelect){
     const el=button('cm-person'+(mine?' cm-self':''),name);
     el.innerHTML=SciStudio.image(look)+'<span></span>';
     el.querySelector('span').textContent=name;el.onclick=onSelect;
     return el;
   }
   const self=actor('我',SciStudio.look(),true,()=>callback('self'));
   position(self,...current);
   function walk(tx,ty,when){
     if(!isOpen(tx,ty))return;
     const queue=[[...current,[]]],seen=new Set();
     let route;
     while(queue.length){
       const [x,y,steps]=queue.shift();
       if(seen.has(id(x,y)))continue;
       seen.add(id(x,y));
       if(x===tx&&y===ty){route=steps;break;}
       for(const [a,b] of [[x+1,y],[x-1,y],[x,y+1],[x,y-1]])if(isOpen(a,b))queue.push([a,b,[...steps,[a,b]]]);
     }
     if(!route)return;
     cancelAnimationFrame(frame);
     let origin=performance.now();
     standing=false;
     const done=()=>{
       current=[tx,ty];position(self,tx,ty);
       standing=true;self.classList.remove('cm-walking');
       if(follow)viewport(true);
       callback('move',current);when?.();
     };
     if(reduced||!route.length)return done();
     self.classList.add('cm-walking');
     const duration=Math.min(124,1300/route.length);
     const tick=now=>{
       if(stopped)return;
       const [a,b]=route[0],f=Math.max(0,Math.min((now-origin)/duration,1));
       position(self,current[0]+(a-current[0])*f,current[1]+(b-current[1])*f,.1*Math.sin(Math.PI*f));
       if(f>=1){current=route.shift();origin=now;if(follow)viewport(true);}
       if(route.length)frame=requestAnimationFrame(tick);else done();
     };
     frame=requestAnimationFrame(tick);
   }
   const visit=p=>walk(...p.door,()=>callback('district',p));
   function greet(p){
     const door=[[1,0],[0,1],[-1,0],[0,-1],[0,0]].map(([x,y])=>[x+p.x,y+p.y]).find(pt=>isOpen(...pt));
     if(!door)return;
     camera('follow');walk(...door);
   }
   for(const p of world.places){
     const el=button('cm-place',p.name);
     el.textContent=p.name;el.dataset.place=p.index;position(el,p.x,p.y,p.index===0?4.9:4.2);
     el.onclick=()=>visit(p);
   }
   function stall(pt,title,color,act,example=false){
     const el=button('cm-booth'+(example?' cm-demo':' cm-real'),title);
     el.innerHTML=canopy(color)+'<span></span>';
     el.querySelector('span').textContent=title;el.title=title;
     position(el,...pt);el.onclick=act;
   }
   world.samples.forEach((pt,i)=>stall(pt,['证据','叙事','制图'][i]+' · 示例',[2,3,1][i],()=>callback('preset',i),true));
   canvas.onclick=ev=>{
     if(drag?.moved)return;
     const r=canvas.getBoundingClientRect(),a=((ev.clientX-r.left)*w/r.width-720)/60,b=((ev.clientY-r.top)*h/r.height-135)/28;
     const x=Math.round(b+a),y=Math.round(b-a);
     const p=world.places.find(p=>{
       const [u,v]=point(p.x,p.y),dx=Math.abs((ev.clientX-r.left)*w/r.width-u),dy=v-(ev.clientY-r.top)*h/r.height;
       return (Math.abs(x-p.x)<2&&Math.abs(y-p.y)<2)||(dx<67&&dy>10&&dy<98-dx*.25);
     });
     if(p)visit(p);else walk(x,y);
     canvas.focus({preventScroll:true});
   };
   canvas.onkeydown=ev=>{
     const move=({ArrowUp:[-1,-1],w:[-1,-1],ArrowRight:[1,-1],d:[1,-1],ArrowDown:[1,1],s:[1,1],ArrowLeft:[-1,1],a:[-1,1]})[ev.key];
     if(!move)return;
     ev.preventDefault();if(standing)walk(current[0]+move[0],current[1]+move[1]);
   };
   let previous='',standKey='',stands=[];
   function showSpots(on){
     picking=on;layer.classList.toggle('is-picking',on);
     layer.querySelectorAll('.cm-slot').forEach(el=>el.remove());
     if(!on)return;
     camera('home');
     world.spots.forEach((pt,i)=>{
       if(stands.some(s=>s.slot===i))return;
       const b=button('cm-slot','选择摊位 '+(i+1));b.textContent='＋';position(b,...pt);
       b.onclick=()=>{showSpots(false);callback('slot',i);};
     });
   }
   function update(people,look,stalls,user,inside=[]){
     if(standKey!==JSON.stringify(stalls)){
       stands=stalls;standKey=JSON.stringify(stalls);occupied=stands.map(s=>world.spots[s.slot]);
       layer.querySelectorAll('.cm-real').forEach(el=>el.remove());
       for(const s of stalls)stall(world.spots[s.slot],s.label,s.color,()=>callback('booth',s));
       if(picking)showSpots(true);
     }
     const key=JSON.stringify([people,look,user?.name,inside.map(r=>r.room)]);
     if(previous===key)return;
     for(const p of world.places){
       const n=inside.filter(s=>s.room===p.index).length;
       layer.querySelector(`[data-place="${p.index}"]`).textContent=p.name+(n?' · '+n:'');
     }
     previous=key;self.querySelector('img').src=SciStudio.sprite(look);self.querySelector('span').textContent=user?.name||'我';
     layer.querySelectorAll('.cm-person:not(.cm-self)').forEach(el=>el.remove());
     const grouped=new Map();
     people.forEach(p=>{
       const el=actor(p.name,p.look,false,()=>callback('author',p));
       const [x,y]=isOpen(p.x,p.y)?[p.x,p.y]:[11,11],k=id(x,y),i=grouped.get(k)||0;
       grouped.set(k,i+1);position(el,x+.86+(i%3)*1.1,y-.86-Math.floor(i/3)*1.4);
       bubble(el,p.saying);
     });
   }
   viewport();
   return {update,visit,greet,camera,showSpots,say:msg=>bubble(self,msg),destroy(){stopped=true;resize.disconnect();cancelAnimationFrame(frame);}};
 }
 return {create,canopy,hue};
})();
