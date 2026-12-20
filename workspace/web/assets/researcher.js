'use strict';
window.SciStudio=(()=>{
 const q=s=>document.querySelector(s);
 // Coat, action, dark ink, muted text, paper, tint and trim.
 const themes=[
  ['莓紫','#8852ba','#7040a0','#352147','#70637d','#f8f6fc','#efe7fb','#fba139'],
  ['松绿','#29987c','#15725f','#143a37','#516f69','#f2f8f5','#ddf3e8','#e8ab45'],
  ['海蓝','#448be0','#2562a9','#192f50','#586b85','#f4f8fe','#e1eefa','#fb975a'],
  ['枫红','#d26850','#a73b34','#4a252b','#7f6360','#fff7f3','#fce4dc','#ffbd47'],
  ['琥珀','#ce8b30','#91580f','#432e24','#816a57','#fcf8ef','#ffedc9','#59b9a0'],
  ['蔷薇','#ca6596','#a3316c','#452342','#7f5b74','#fdf6fb','#fae0ee','#7abfe7']
 ];
 const hair=['#541348','#31243d','#925333','#697e9a'],skin=['#ffe0b9','#f1b587','#bf795d','#79483a'];
 const classic=[0,0,0,0,0],sizes=[themes.length,hair.length,skin.length,3,4];
 const key=()=> 'scitaste.outfit.v1.'+SciTasteTaste.key().slice(0,20);
 const valid=v=>Array.isArray(v)&&v.length===5&&v.every((x,i)=>Number.isInteger(x)&&x>=0&&x<sizes[i]);
 function look(){try{const d=JSON.parse(localStorage.getItem(key()));if(valid(d))return d;}catch{}return [...classic];}
 function sprite(values,step=0){
   const [t,h,s,g,hat]=valid(values)?values:classic;
   const [,coat,shade,ink,,,,trim]=themes[t],a=hair[h],b=skin[s];
   const lens=g===1?'#fff8d0':ink;
   let r='';
   function blocks(color,...boxes){
     for(const [x,y,w,l] of boxes)r+=`<rect x="${x}" y="${y}" width="${w}" height="${l}" fill="${color}"/>`;
   }
   blocks(ink,[9,31+step,6,4],[18,31-step,6,4],[8,33+step,7,2],[18,33-step,7,2],
     [9,20,14,13],[6,22,19,9],[5,24,22,5]);
   blocks(coat,[8,23,16,8],[6,25,20,3],[10,22,11,10]);
   blocks(shade,[9,28,14,3],[6,27,4,2]);
   blocks(trim,[10,21,10,2],[10,23,3,3],[13,31,7,1]);
   blocks(a,[10,4,11,1],[7,5,17,2],[5,7,21,3],[4,10,24,4],[2,13,24,2],[4,15,22,3],
     [6,18,20,2],[9,20,14,1],[8,19,2,3],[23,17,5,2],[25,12,5,2],
     [10,2,2,3],[11,1,3,1],[13,0,3,1]);
   blocks(b,[13,8,2,2],[12,10,5,1],[11,11,9,9],[10,12,15,6],[12,18,11,2],
     [7,14,3,3],[8,17,1,1],[14,20,6,1]);
   blocks('#ac5961',[17,18,2,1]);
   blocks('#e69278',[11,17,2,1],[23,17,2,1]);
   if(g!==2){
     for(const x of [11,20]){
       blocks(lens,[x,12,6,1],[x,16,6,1],[x-1,13,1,3],[x+6,13,1,3]);
       blocks('#fff8e6',[x,13,6,3]);
     }
     blocks(lens,[17,14,3,1],[8,13,3,1]);
   }
   blocks('#251b2d',[14,13,2,3],[22,13,2,3]);
   blocks('#fff',[14,13,1,1],[22,13,1,1]);
   blocks(ink,[15,24,10,8],[14,26,1,6],[16,23,8,1]);
   blocks('#fff4cf',[16,25,8,6],[15,28,1,3]);
   blocks(trim,[20,25,3,2]);
   blocks(shade,[17,28,5,1],[17,29,3,1]);
   blocks(b,[22,28,4,3],[23,27,2,1],[7,25,4,3]);
   blocks(ink,[9,23,6,4],[8,24,2,2]);
   blocks('#ff862b',[10,23,4,3],[9,24,1,1]);
   blocks('#fff',[10,22,4,1]);
   if(hat===1){
     blocks(shade,[6,5,19,3],[8,3,14,3],[11,2,9,1],[5,7,22,2]);
     blocks(coat,[8,4,14,3],[11,3,9,1],[5,7,22,1]);
     blocks(trim,[14,0,4,2],[13,1,6,1],[18,6,3,3]);
   }else if(hat===2){
     blocks(ink,[6,6,3,2],[8,4,4,2],[12,3,9,2],[21,5,3,2],[23,7,3,5],[5,8,2,6],[3,12,6,6],[26,12,3,5]);
     blocks(coat,[4,13,4,4],[27,13,2,3],[12,3,9,1]);
     blocks(trim,[5,14,2,2]);
   }else if(hat===3){
     blocks('#267757',[16,2,1,4],[17,2,2,1],[19,1,4,2],[18,3,4,1],[12,1,3,2],[14,3,2,1]);
     blocks('#9bdb69',[19,1,4,1],[12,1,3,1],[17,3,2,1]);
   }
   return 'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 36" shape-rendering="crispEdges">${r}</svg>`);
 }
 const image=(v,cls='st-sprite')=>`<img class="${cls}" src="${sprite(v)}" alt="研究员形象">`;
 function apply(v,custom=true){
    const [,coat,main,ink,muted,bg,soft,trim]=themes[v[0]];
    const root=document.documentElement;
    root.dataset.studio=v[0];
    const vars={coat,accent:main,ink,muted,bg,soft,trim,green:main,'green-soft':soft,text:ink,nav:ink,'sd-ink':ink,'sd-violet':main,'sd-faint':soft,
      line:'color-mix(in srgb,var(--ink) 12%,white)',shadow:'0 5px 22px color-mix(in srgb,var(--ink) 5%,transparent)'};
    Object.entries(vars).forEach(([k,c])=>root.style.setProperty('--'+k,c));
    q('meta[name="theme-color"]').content=ink;
    q('#st-user').innerHTML=image(v);
    const photo=q('.rp-photo');
    if(photo)photo.classList.toggle('classic',!custom);
    if(photo)photo.src=custom?sprite(v):'/assets/scitaste-mascot-cropped.png';
 }
 function portrait(){
   return localStorage.getItem(key())?image(look(),'rp-photo'):'<img class="rp-photo classic" src="/assets/scitaste-mascot-cropped.png" alt="捧着咖啡和笔记本的 SciTaste 像素研究员">';
 }
 let sceneLook=null;
 function localScene(v){if(String(v)===String(sceneLook))return;sceneLook=v;apply(v||look(),!!v||!!localStorage.getItem(key()));}
 function open(){
   if(q('.st-dialog'))return;
   let v=look(),saved=false;
   const d=document.createElement('dialog');
   d.className='st-dialog';
   d.setAttribute('aria-label','装扮研究员');
   const sets=[['外套',themes.map(x=>x[0]),themes.map(x=>x[1])],['发色',['葡萄','墨黑','茶棕','雾灰'],hair],['肤色',['杏仁','小麦','棕糖','深棕'],skin],
     ['眼镜',['深框','浅框','无框']],['配饰',['经典','绒帽','耳机','新芽']]];
   d.innerHTML=`<form><header><div><small>SCITASTE　 /　 STUDIO</small><h2>装扮研究员</h2></div><button type="button" data-cancel aria-label="关闭">×</button></header>
    <div class="st-layout"><div class="st-portrait"><div class="st-stage"></div><b></b><small>全站跟随外套色系</small></div>
    <div class="st-tools">${sets.map(([name,labels,colors],i)=>`<fieldset><legend>${name}</legend>${labels.map((label,j)=>`<button type="button" data-choice="${i}-${j}" title="${label}" aria-label="${label}" class="${colors?'st-swatch':''}">${colors?'<i></i>':label}</button>`).join('')}</fieldset>`).join('')}</div></div>
    <footer><button type="button" data-reset>恢复经典</button><button type="button" data-cancel>取消</button><button class="st-main">保存到本机</button></footer></form>`;
   document.body.append(d);
   const paint=()=>{
     apply(v);
     d.querySelector('.st-stage').innerHTML=image(v);
     d.querySelector('b').textContent=themes[v[0]][0]+' · '+sets[4][1][v[4]];
     d.querySelectorAll('[data-choice]').forEach(b=>{
       const [i,j]=b.dataset.choice.split('-').map(Number);
       b.setAttribute('aria-pressed',String(v[i]===j));
       if(b.firstChild.nodeName==='I')b.firstChild.style.background=sets[i][2][j];
     });
   };
   d.onclick=ev=>{
     const b=ev.target.closest('button');if(!b)return;
     if(b.hasAttribute('data-cancel'))return d.close();
     if(b.hasAttribute('data-reset'))v=[...classic];
     if(b.dataset.choice){
       const [i,j]=b.dataset.choice.split('-').map(Number);v[i]=j;
     }
     paint();
   };
   d.querySelector('form').onsubmit=ev=>{
     ev.preventDefault();
     if(v.every(n=>!n))localStorage.removeItem(key());else localStorage.setItem(key(),JSON.stringify(v));
     saved=true;d.close();
   };
   d.onclose=()=>{
     d.remove();apply(sceneLook||look(),!!sceneLook||!!localStorage.getItem(key()));
     if(q('.rp-photo'))q('.rp-photo').outerHTML=portrait();
     if(saved)window.dispatchEvent(new Event('studiochange'));
   };
   paint();d.showModal();
 }
 document.addEventListener('click',ev=>{if(ev.target.closest('[data-dress]'))open();});
 window.addEventListener('storage',ev=>{if(ev.key===key()&&!q('.st-dialog'))apply(look(),!!ev.newValue);});
 apply(look(),!!localStorage.getItem(key()));
 return {look,portrait,image,sprite,open,localScene};
})();
