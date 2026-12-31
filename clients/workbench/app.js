'use strict';
const $ = id => document.getElementById(id);
const store = sessionStorage;
const note = text => $('status').textContent = text;
let readOnly = true;
let token = store.token || '', tool = '', account = '', threads = [];
let id = '', base = '', cursor = '', busy = false, ready = false, request = '';
let generation=0, syncing=false, olderLoaded=false, loadedStamp, followUp=false;
function disconnect(message=''){
  generation++;
  photos.clear();choices.clear();store.clear();
  const paired=!!token;
  token = '';
  $('app').hidden = true;
  $('gate').hidden = false;
  $('err').textContent = message;
  $('messages').replaceChildren();
  $('list').replaceChildren();
  $('text').value = '';
  if(paired)location.replace('/');
}
async function api(op,data={}){
  const res = await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-Session':token},
    body:JSON.stringify({op,tool,...data})});
  const result = await res.json();
  if(res.status===401) disconnect(result.error);
  if(!res.ok) throw Error(result.error || '请求失败');
  return result;
}
function controls(){
  sharedControls();
  $('extras').inert=busy||encoding||readOnly;
  for(const k of ['new','older','tool','mode','logout']) $(k).disabled=busy||encoding;
  $('refresh').disabled=encoding || busy && !request;
  $('text').disabled=busy || encoding || readOnly;
  $('send').disabled=readOnly || encoding || (busy ? !request : !ready || !account || !$('text').value.trim());
  $('send').textContent=request?'停止':'发送 ↑';
  $('list').inert=busy||encoding;
}
const toolName = name=>name==='qwen'?'Qwen Code':'Codex';
const otherTool = name=>name==='qwen'?'codex':'qwen';
function displayedPairs(){
  const pairs=[];
  let question='';
  for(const el of $('messages').querySelectorAll('article.user, article.assistant, article.info')){
    if(el.matches('.user'))question=el.textContent;
    if(el.matches('.info'))question='';
    if(el.matches('.assistant')&&question){
      pairs.push([question,el.dataset.speaker||tool,el.textContent]);
      question='';
    }
  }
  return pairs.slice(-12);
}
function sharedControls(){
  const shared=tool==='shared', collab=shared && $('mode').value==='review';
  $('carry').hidden=readOnly||shared||$('mode').hidden||!id;
  $('carry').disabled=busy||!ready;
  const separate=$('tool').querySelector('optgroup');
  if(separate)separate.hidden=readOnly||shared||!id;
  for(const option of $('tool').children){
    if(option.tagName==='OPTION')option.textContent=toolName(option.value)+
      (separate&&!separate.hidden&&option.value!==tool?' · 接续当前对话':'');
  }
  $('review').hidden=$('merge').hidden=readOnly||!collab;
  $('review').disabled=$('merge').disabled=!id||busy||!ready;
  $('scopeHint').hidden=!shared;
  $('scopeHint').textContent=shared?(collab?'协作 · ':'共享 · ')+toolName($('tool').value)+' 接收本条，发送前可选历史':'';
  $('empty').querySelector('p').textContent=readOnly?'请在对话列表中选择一条记录。':
    shared?'在顶部选择本轮助手。切换助手保留同一条对话，发送前可预览历史。':'新对话使用独立工作目录，也可以选择左侧的原会话继续。';
}
function reviewTask(merge){
  const pairs=displayedPairs();
  if(!pairs.length)return note('需要一轮完整问答');
  if($('text').value.trim())return note('请先处理当前草稿');
  const last=pairs[pairs.length-1][1];
  $('tool').value=store.target=otherTool(last);
  $('text').value=merge?'请综合之前的回答和复核意见，说明分歧、证据与最终建议。':
    '请独立复核 '+toolName(last)+' 上一条回答，指出具体错误、缺失证据，并给出修正建议。';
  $('text').dispatchEvent(new Event('input'));
  $('text').focus();
}
$('review').onclick=()=>reviewTask(false);
$('merge').onclick=()=>reviewTask(true);
function previewTurn(text){
  const target=$('tool').value, pairs=displayedPairs();
  const modal=$('shareDialog'), count=$('shareCount');
  $('recipient').textContent='发送给 '+toolName(target);
  $('shareText').textContent=text;
  count.replaceChildren();
  for(let n=pairs.length;n>=0;n--)count.add(new Option(n?'最近 '+n+' 轮':'仅本条消息',String(n)));
  count.value=String(Math.min(pairs.length,6));
  let selected;
  count.onchange=()=>{
    selected=pairs.slice(pairs.length-Number(count.value));
    $('shareHistory').textContent=selected.map(([q,s,a])=>'我\n'+q+'\n\n'+toolName(s)+'\n'+a).join('\n\n');
    $('shareHistory').hidden=!selected.length;
    const tooLong=JSON.stringify(selected).length+text.length+128+selected.length*28>64000;
    $('shareBody').scrollTop=0;
    $('shareOK').disabled=tooLong;
    $('shareNote').textContent=tooLong?'内容过长，请减少轮数或缩短本次消息。':
      '将发送下列文字并保存到工作站共享对话。已配对设备按原权限访问。请检查敏感内容，调用可能计费。';
  };
  count.onchange();
  return new Promise(resolve=>{
    modal.returnValue='';
    modal.onclose=()=>{
      const ok=modal.returnValue==='send';
      $('shareHistory').textContent=$('shareText').textContent='';
      modal.onclose=count.onchange=null;
      resolve(ok?{target,context:JSON.stringify(selected),consent:target}:null);
    };
    modal.showModal();
    $('shareCancel').focus();
  });
}
$('shareCancel').onclick=()=>$('shareDialog').close();
$('shareOK').onclick=()=>$('shareDialog').close('send');

const slot = () => 'draft:'+JSON.stringify([tool,account,id]);
$('text').oninput=()=>{store.setItem(slot(),$('text').value);controls()};
$('text').onkeydown=e=>{
  if(e.key==='Enter' && !e.shiftKey && !e.isComposing && !busy && (store.shortcut!=='ctrl'||e.ctrlKey||e.metaKey)){
    e.preventDefault();
    $('send').click();
  }
};
// Binary drafts stay in this window. Text files become visible, editable text.
const photos=new Map(), choices=new Map();
let capabilities=[], encoding=false;
const currentSlot=()=>JSON.stringify(['current',tool,account]);
function rememberThread(){
  store.current=id;
  store.setItem(currentSlot(),id);
}
function updateTools(){
  $('attach').hidden=!capabilities.includes('pictures') || readOnly;
  $('modelLoad').hidden=!capabilities.includes('models') || readOnly;
  const pref=choices.get(slot());
  $('model').hidden=!pref;
  $('effort').hidden=!pref?.efforts?.length;
  $('modelLoad').textContent=pref?'刷新模型':'选择模型';
  $('model').replaceChildren(new Option('默认模型',''));
  $('effort').replaceChildren(new Option('默认深度',''));
  if(pref){
    for(const row of pref.rows)$('model').add(new Option(row.name||row.model,row.model));
    $('model').value=pref.model;
    for(const name of pref.efforts)$('effort').add(new Option(name,name));
    $('effort').value=pref.effort;
  }
  const selected=photos.get(slot())||[];
  $('tray').replaceChildren();
  selected.forEach((photo,i)=>{
    const b=document.createElement('button');
    b.type='button';b.title='移除 '+photo.name;
    b.textContent='图片 '+(i+1)+' ×';
    b.onclick=()=>{
      if(busy||encoding)return;
      selected.splice(i,1);
      if(!selected.length)photos.delete(slot());
      updateTools();
    };
    $('tray').append(b);
  });
}
$('modelLoad').onclick=async()=>{
  const key=slot(), serial=generation;
  $('modelLoad').disabled=true;
  try{
    const {models}=await api('models',{account});
    if(serial!==generation||key!==slot()||readOnly||busy)return;
    if(!models.length)return note('当前账号没有可选模型');
    const old=choices.get(key);
    const row=models.find(x=>x.model===old?.model);
    choices.set(key,{rows:models,model:row?.model||'',efforts:row?.efforts||[],
      effort:row?.efforts.includes(old?.effort)?old.effort:''});
    updateTools();note('模型设置从下一条消息生效');
  }catch(e){if(serial===generation)note(e.message)}
  finally{$('modelLoad').disabled=false}
};
$('model').onchange=()=>{
  const pref=choices.get(slot());
  pref.model=$('model').value;
  pref.efforts=pref.rows.find(r=>r.model===pref.model)?.efforts||[];
  pref.effort='';updateTools();
};
$('effort').onchange=()=>{choices.get(slot()).effort=$('effort').value};
$('attach').onclick=()=>$('files').click();
$('files').onchange=()=>{
  addFiles(Array.from($('files').files));$('files').value='';
};
$('text').addEventListener('paste',e=>{
  const files=Array.from(e.clipboardData.files).filter(f=>f.type.startsWith('image/'));
  if(files.length&&capabilities.includes('pictures')){e.preventDefault();addFiles(files)}
});
async function addFiles(files){
  if(readOnly||busy||encoding||!files.length||!capabilities.includes('pictures'))return;
  const key=slot(),serial=generation, selected=[...(photos.get(key)||[])];
  let text=$('text').value;
  encoding=true;controls();
  try{
    for(const f of files){
      if(/\.(txt|md|csv|json|log|py|tex)$/i.test(f.name)){
        if(f.size>192000)throw Error('文本附件过大');
        const value=new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer());
        if(value.includes('\0'))throw Error('仅支持 UTF-8 文本');
        text+=(text?'\n\n':'')+'【附件 · '+f.name+'】\n'+value;
        if(text.length>64000)throw Error('附件与正文超过 64000 字符');
        continue;
      }
      if(!['image/jpeg','image/png','image/webp'].includes(f.type))throw Error('请选择图片或 UTF-8 文本');
      if(selected.length>=6||f.size>16000000)throw Error('最多六张图片，单张不超过 16 MB');
      const img=await createImageBitmap(f);
      try{
        const scale=Math.min(1,1600/Math.max(img.width,img.height));
        const canvas=document.createElement('canvas');
        canvas.width=Math.max(1,Math.round(img.width*scale));
        canvas.height=Math.max(1,Math.round(img.height*scale));
        const ctx=canvas.getContext('2d');
        ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,canvas.height);
        ctx.drawImage(img,0,0,canvas.width,canvas.height);
        selected.push({name:f.name,url:canvas.toDataURL('image/jpeg',0.82)});
      }finally{img.close()}
    }
    if(selected.map(x=>x.url).join('|').length>2400000)throw Error('图片总量过大，请减少图片或缩小尺寸');
    if(key!==slot()||serial!==generation||!token)return;
    if(text!==$('text').value){store.setItem(key,text);$('text').value=text}
    if(selected.length)photos.set(key,selected);
    updateTools();note('请核对附件和正文后发送，图片仅暂存于当前窗口');
  }catch(e){if(serial===generation)note(e.message)}
  finally{encoding=false;controls()}
}

function stamp(rows,key){
  const row=rows.find(t=>t.id===key);
  return row && JSON.stringify([row.updated,row.title]);
}
function syncLabel(message='',needsRefresh=false){
  $('sync').hidden=false;
  $('sync').textContent=message||('已同步 '+threads.length+' 个对话 · '+new Date().toLocaleTimeString('zh-CN',{hour12:false}));
  $('sync').classList.toggle('pending',needsRefresh);
}
const baseTitle=document.title;
document.addEventListener('visibilitychange',()=>{if(!document.hidden)document.title=baseTitle});
function signalReply(){
  if(!document.hidden||store.alerts!=='on')return;
  document.title='收到新回复 · '+baseTitle;
  try{if(window.Notification?.permission==='granted')new Notification('SciTaste',{body:'有一条新回复',tag:'scitaste-reply'})}catch{}
}
$('me').onclick=()=>{
  $('myAccount').textContent='当前账号　'+($('account').textContent||'暂未选择');
  $('myGrant').textContent=$('access').textContent;
  $('alerts').checked=store.alerts==='on';
  $('shortcut').value=store.shortcut||'enter';
  $('shortcut').disabled=readOnly;
  $('setModel').hidden=readOnly||!capabilities.includes('models');
  $('setModel').disabled=busy||encoding;
  $('settings').showModal();
};
$('doneSettings').onclick=()=>$('settings').close();
$('shortcut').onchange=()=>{store.shortcut=$('shortcut').value};
$('alerts').onchange=async()=>{
  store.alerts=$('alerts').checked?'on':'off';
  $('alertState').textContent='';
  if(store.alerts==='on'){
    let allowed=false;
    try{allowed=await Notification.requestPermission()==='granted'}catch{}
    if(store.alerts==='on')$('alertState').textContent=allowed?'通知不显示消息内容':'当前环境仅在页面标题提示';
  }
};
$('setModel').onclick=()=>{
  $('settings').close();$('rail').classList.remove('show');
  if($('model').hidden)$('modelLoad').click();else $('model').focus();
};
$('starsOnly').onclick=()=>{
  store.filterStars=store.filterStars==='yes'?'no':'yes';list();
};
function list(){
  $('list').replaceChildren();
  const term=$('search').value.trim().toLowerCase();
  const favorites=store.filterStars==='yes';
  $('starsOnly').setAttribute('aria-pressed',String(favorites));
  for(const t of threads){
    const k='star:'+JSON.stringify([tool,account,t.id]);
    if(favorites&&!store.getItem(k))continue;
    if(!t.title.toLowerCase().includes(term)) continue;
    const button=document.createElement('button');
    button.textContent=button.title=t.title;
    button.classList.toggle('active',t.id===id);
    button.onclick=()=>openThread(t.id);
    const row=document.createElement('div'),star=document.createElement('button');
    row.className='threadRow';star.className='star';
    const saved=!!store.getItem(k);
    star.textContent=saved?'★':'☆';star.setAttribute('aria-pressed',String(saved));
    star.setAttribute('aria-label',(saved?'取消收藏 ':'收藏 ')+t.title);
    star.onclick=()=>{if(saved)store.removeItem(k);else store.setItem(k,'1');list()};
    row.append(button,star);$('list').append(row);
  }
}
async function refresh(){
  generation++;
  applyList(await api('list'));
}
function applyList(data){
  threads=data.threads;
  syncLabel();
  account=data.account;
  $('account').textContent=tool==='shared'?'共享文字对话':account || '请在桌面版选择账号';
  list();
}
// Match Android's plain-text quote envelope. Only an explicit send submits it.
function messageActions(article, mine, text){
  const row=document.createElement('div');
  row.className='message-actions'+(mine?' own':'');
  article.after(row);
  function action(label,run){
    const b=document.createElement('button');
    b.type='button'; b.textContent=label;
    b.onmousedown=e=>e.preventDefault();
    b.onclick=run;
    row.append(b);
  }
  function excerpt(){
    const s=window.getSelection();
    return s && !s.isCollapsed && article.contains(s.anchorNode) && article.contains(s.focusNode)
      ? s.toString() : text;
  }
  action('复制',async()=>{
    const value=excerpt();
    try{
      await navigator.clipboard.writeText(value);
      if(article.isConnected)note('已复制');
    }catch{
      if(!article.isConnected)return;
      const range=document.createRange();
      range.selectNodeContents(article);
      window.getSelection().removeAllRanges();
      window.getSelection().addRange(range);
      note('请使用系统复制');
    }
  });
  if(readOnly)return;
  function insert(quote){
    const field=$('text');
    if(busy || encoding || readOnly)return note('请等当前操作完成');
    let next=text;
    if(quote){
      const value=excerpt().trim().replace(/\r\n?/g,'\n');
      if(!value)return;
      if(value.length>6000)return note('引用过长，请先选中一段文字');
      if(field.value.startsWith('【引用 · '))return note('草稿中已有引用');
      const who=mine?'我的消息':'AI 回复';
      next='【引用 · '+who+'，仅作上下文】\n> '+value.replace(/\n/g,'\n> ')+'\n\n【本次消息】\n'+field.value;
    }else if(field.value && field.value!==text){
      return note('请先处理输入框中的草稿');
    }
    if(next.length>field.maxLength)return note('内容过长，请缩短后重试');
    field.value=next;
    field.dispatchEvent(new Event('input',{bubbles:true}));
    field.focus();
    field.setSelectionRange(next.length,next.length);
    field.scrollTop=field.scrollHeight;
    note('已放入输入框，确认后发送');
  }
  action('引用',()=>insert(true));
  if(mine)action('编辑',()=>insert(false));
}
function quoteOnly(value){
  return value.startsWith('【引用 · ') && value.trimEnd().endsWith('\n\n【本次消息】');
}
function append(role,text,parent=$('messages'),speaker='',imported=false){
  const a=document.createElement('article');
  const mine=['user','user-phone','user-computer'].includes(role);
  a.className=mine?'user':role;
  if(speaker && role==='assistant'){
    a.dataset.speaker=speaker;
    const label=document.createElement('div');
    label.className='author '+speaker;
    label.textContent=toolName(speaker)+(imported==='pending'?' · 待确认':imported?' · 已带入':'');
    parent.append(label);
  }
  a.textContent=text;
  if(role==='activity'||role==='progress'){
    let log=parent.lastElementChild;
    if(!log || !log.matches('details.activity-log')){
      log=document.createElement('details');
      log.className='activity-log';
      const title=document.createElement('summary');
      title.textContent='查看执行过程';
      log.append(title);
      parent.append(log);
    }
    log.append(a);
  }else{
    parent.append(a);
    if(mine||role==='assistant')messageActions(a,mine,text);
  }
  $('empty').hidden=true;
}
const latest=document.createElement('button');
latest.type='button';latest.className='latest';latest.textContent='回到最新';latest.hidden=true;
$('status').before(latest);
latest.onclick=()=>{bottom();if($('sync').classList.contains('pending'))$('sync').click()};
$('feed').addEventListener('scroll',()=>{
  const f=$('feed');
  latest.hidden=f.scrollHeight-f.scrollTop-f.clientHeight<90;
});
function bottom(){$('feed').scrollTop=$('feed').scrollHeight}
async function loadHistory(older){
  const page=await api('history',{id,cursor:older?cursor:''});
  const frag=document.createDocumentFragment();
  for(const [role,text,speaker,imported] of page.messages)append(role,text,frag,speaker,imported);
  const old=$('feed').scrollHeight;
  $('messages').prepend(frag);
  cursor=page.cursor;
  $('older').hidden=!cursor;
  if(older){olderLoaded=true;$('feed').scrollTop+=$('feed').scrollHeight-old}
  else {base=page.base;ready=true;bottom()}
}
async function openThread(next, resume=false){
  if(busy)return;
  generation++;
  olderLoaded=false; followUp=false;
  loadedStamp=stamp(threads,next);
  busy=true; ready=false; id=next; base=cursor='';
  rememberThread();
  $('rail').classList.remove('show');
  $('messages').replaceChildren();
  $('empty').hidden=!!id;
  $('older').hidden=$('live').hidden=true;
  $('text').value=store.getItem(slot())||'';
  updateTools();controls(); list(); note(id?'正在读取对话…':'');
  try{
    if(id && !(resume && store.job)) await loadHistory(false);
    ready=true; note('');
  }catch(e){note(e.message)}
  busy=false;controls();
  if(resume && store.job){
    await monitor(store.job);
    if(!busy && id){
      const outcome=$('status').textContent;
      await openThread(id);
      if(ready)note(outcome);
    }
  }
}
let polling=false;
async function monitor(key,initial){
  if(polling)return;
  polling=true;busy=true;request=key;controls();
  let shown=false, followLatest=true;
  try{
    let data=initial || await api('status',{request:key});
    while(true){
      if(data.turn && !shown){
        shown=true;
        if($('text').value){append('user',$('text').value);bottom()}
        const previous=slot(), pref=choices.get(previous);
        photos.delete(previous);
        store.removeItem(previous);
        $('text').value='';
        id=data.id;rememberThread();
        base=data.turn;
        if(previous!==slot()&&pref){choices.delete(previous);choices.set(slot(),pref)}
        updateTools();
      }
      const follow=$('feed').scrollHeight-$('feed').scrollTop-$('feed').clientHeight<90;
      $('live').hidden=!data.partial;
      $('live').textContent=data.partial;
      followLatest=follow;
      if(follow)bottom();
      if(!data.running)break;
      note(data.progress||(data.turn?'正在回复…':'正在核对会话…'));
      await new Promise(done=>setTimeout(done,750));
      data=await api('status',{request:key});
    }
    $('live').hidden=true;
    if(data.answer){append('assistant',data.answer,$('messages'),data.speaker);signalReply()}
    if(data.error && data.turn)append('info',data.error);
    note(data.error || '已完成');
    if(followLatest)bottom();
    delete store.job;
    request='';
    ready=!data.error || !data.turn;
    try{
      await refresh();
      if(tool==='shared' && id){
        const outcome=$('status').textContent;
        busy=false;
        await openThread(id);
        if(ready)note(outcome);
      }
    }finally{busy=false}
    loadedStamp=stamp(threads,id);
  }catch(e){
    note(e.message+' · 请刷新核对，未自动重发');
    if(!token){busy=false;request=''}
  }finally{polling=false;controls()}
}
$('send').onclick=async()=>{
  if(readOnly)return;
  if(request){
    try{await api('stop',{request});note('已请求停止')}catch(e){note(e.message)}
    return;
  }
  const text=$('text').value.trim();
  if(!text||busy||encoding||!ready)return;
  if(quoteOnly(text))return note('请填写本次消息');
  busy=true;controls();
  const sharing=tool==='shared'?await previewTurn(text):{};
  if(!sharing){busy=false;controls();note('已取消，未发送');return}
  note('正在发送…');
  const key=store.job=crypto.randomUUID();
  try{
    const extras={}, pref=choices.get(slot());
    if(pref?.model){extras.model=pref.model;extras.effort=pref.effort}
    if(photos.has(slot()))extras.pictures=photos.get(slot()).map(item=>item.url).join('|');
    const initial=await api('send',{request:key,id,base,text,account,...extras,...sharing});
    await monitor(key,initial);
  }catch(e){
    busy=false; delete store.job; ready=false;
    note(e.message+' · 请先刷新核对历史');controls();
  }
};
$('older').onclick=async()=>{
  busy=true;controls();
  try{await loadHistory(true)}catch(e){note(e.message)}
  finally{busy=false;controls()}
};
$('refresh').onclick=async()=>{
  if(request)return monitor(request);
  if(busy)return;
  busy=true;controls();
  try{
    const {tools,shared}=await api('tools');
    if(!!shared!==!$('mode').hidden || tools.map(t=>t.id).join()!==Array.from($('tool').querySelectorAll(':scope > option'),o=>o.value).join()){
      await init();
      return;
    }
    const previous=account;
    await refresh();busy=false;await openThread(account===previous?id:'');
  }
  catch(e){busy=false;controls();note(e.message)}
};
$('new').onclick=()=>openThread('');
$('search').oninput=list;
$('menu').onclick=()=>$('rail').classList.toggle('show');
$('logout').onclick=async()=>{
  try{await api('logout')}catch{}finally{disconnect()}
};
async function init(){
  const {pairing}=await api('access');
  readOnly=pairing.scope!=='chat';
  $('access').textContent=pairing.kind==='standalone'?'本机 · 独立使用':(pairing.kind==='private'?'私有工作站':'本机')+' · '+
    (readOnly?'只读':'可对话')+' · '+pairing.id.slice(-6)+'\n有效至 '+
    new Date(pairing.expires*1000).toLocaleString('zh-CN',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'});
  $('viewOnly').hidden=!readOnly;
  $('new').hidden=readOnly;
  document.querySelector('.composer').hidden=readOnly;
  if(readOnly){
    $('empty').querySelector('h1').textContent='查看历史会话';
    $('empty').querySelector('p').textContent='从对话列表中选择一条记录。';
  }
  const {tools,defaultTool,shared}=await api('tools');
  $('mode').hidden=!shared;
  $('toolHint').textContent=pairing.kind==='standalone'?'本机模式仅支持 Codex。':'在 Linux 桌面「设备与连接 → AI 工具」配置助手后，点击顶部「刷新」。';
  $('availableTools').textContent=tools.map(t=>t.title+(t.id===defaultTool?'（默认）':'')).join(' · ');
  $('tool').replaceChildren(...tools.map(t=>new Option(t.title,t.id)));
  if(shared&&!readOnly){
    const separate=document.createElement('optgroup');
    separate.label='打开独立会话列表';
    for(const t of tools)separate.append(new Option(t.title,'solo-'+t.id));
    $('tool').append(separate);
  }
  const saved=store.tool||defaultTool||'codex';
  $('mode').value=shared&&saved==='shared'?(store.mode==='review'?'review':'shared'):'solo';
  if(store.job && !(saved==='shared'&&shared) && !tools.some(t=>t.id===saved)){
    delete store.job;
    store.current='';
    $('err').textContent='原助手已停用，请在工作站核对上一轮结果。';
    throw Error($('err').textContent);
  }
  if(saved==='shared' && shared)$('tool').value=store.target||'codex';
  else if(tools.some(t=>t.id===saved))$('tool').value=saved;
  else if(defaultTool)$('tool').value=defaultTool;
  async function activate(resume,carry=null,draft=""){
    const next=$('mode').value==='solo'?$('tool').value:'shared';
    busy=true;controls();generation++;
    try{
      // Commit the selection only after the new list arrives. A failed switch
      // leaves the old thread, draft, attachments and capabilities together.
      const data=await api('list',{tool:next});
      if(draft && store.getItem('draft:'+JSON.stringify([next,data.account,'']))){
        throw Error('共享对话已有草稿，请先处理');
      }
      tool=store.tool=next;
      store.mode=$('mode').value;
      store.target=$('tool').value;
      capabilities=tools.find(t=>t.id===tool)?.capabilities||[];
      $('search').value='';
      applyList(data);
      busy=false;
      const last=store.getItem(currentSlot())||'';
      await openThread(carry?'':resume && store.job ? store.current||'' : last,resume);
      if(carry){
        if(draft){
          $('text').value=draft;
          $('text').dispatchEvent(new Event('input'));
        }
        for(const [q,s,a] of carry){
          append('user',q);
          append('assistant',a,$('messages'),s,'pending');
        }
        note('已暂存最近 '+carry.length+' 轮。发送前可选轮数，原对话不变。');
        bottom();
      }
    }catch(e){
      $('tool').value=store.target||tool;
      $('mode').value=store.mode||'solo';
      busy=false;controls();
      if(resume)throw e;
      note('切换失败 · '+e.message);
    }
  }
  $('tool').onchange=()=>{
    const selected=$('tool').value;
    if(selected.startsWith('solo-')){
      $('tool').value=selected.slice(5);
      return activate(false);
    }
    if(tool!=='shared'){
      if(readOnly||!shared||!id||selected===tool)return activate(false);
      if(photos.get(slot())?.length){
        $('tool').value=tool;
        return note('跨平台仅支持文字，请先处理待发送图片');
      }
      const pairs=displayedPairs();
      if(!ready||!pairs.length){
        $('tool').value=tool;
        return note('没有可接续的完整问答，可选择独立会话列表');
      }
      $('mode').value='shared';
      return activate(false,pairs,$('text').value);
    }
    store.target=$('tool').value;
    sharedControls();
  };
  $('mode').onchange=()=>{
    if(tool==='shared'&&$('mode').value!=='solo'){
      store.mode=$('mode').value;sharedControls();return;
    }
    return activate(false);
  };
  $('carry').onclick=()=>{
    const pairs=displayedPairs();
    if(!pairs.length)return note('当前没有可带入的完整文字问答');
    $('mode').value='shared';$('tool').value=otherTool(tool);
    return activate(false,pairs);
  };
  $('gate').hidden=true;$('app').hidden=false;
  try{await activate(true)}
  catch(e){$('gate').hidden=false;$('app').hidden=true;throw e}
}
$('pair').onsubmit=async e=>{
  e.preventDefault();
  try{
    const data=await api('pair',{code:$('code').value.trim()});
    $('code').value='';
    token=store.token=data.token;
    await init();
  }catch(err){$('err').textContent=err.message}
};
async function connectStation(request){
  window.history.replaceState(null,'',location.pathname);
  $('pair').hidden=$('manualPair').hidden=true;
  const status=$('err');
  try{
    const {code,check}=await api('station-begin',{request});
    $('stationCheck').textContent=check;
    $('stationPrompt').hidden=false;
    for(let i=0;i<60;i++){
      await new Promise(resolve=>setTimeout(resolve,2000));
      const result=await api('station-finish',{request,code});
      if(!result.token)continue;
      token=store.token=result.token;
      status.textContent='';
      await init();return;
    }
  }catch(e){
    if(token){status.textContent=e.message;return}
  }finally{
    $('stationPrompt').hidden=true;$('stationCheck').textContent='';
    $('pair').hidden=$('manualPair').hidden=false;
  }
  status.textContent='连接未确认或已过期。请检查工作站与转发后重新发起。';
}
const stationRequest=/^#connect=([0-9a-f]{32})$/.exec(location.hash);
if(stationRequest&&!token&&$('stationPrompt'))connectStation(stationRequest[1]);
if(token)init().catch(e=>$('err').textContent=e.message);

// Read through to the selected computer. Never persist or replay a transcript.
async function syncThreads(){
  if(!token || document.hidden || busy || encoding || syncing || $('app').hidden)return;
  syncing=true;
  const serial=generation, key=id;
  const stale=()=>serial!==generation || !token || busy || encoding || key!==id || document.hidden;
  try{
    const data=await api('list');
    if(stale())return;
    if(account!==data.account){
      ready=false;controls();syncLabel('账号已变化 · 点击刷新',true);return;
    }
    if(JSON.stringify(threads)!==JSON.stringify(data.threads)){
      threads=data.threads;
      list();
    }
    const next=stamp(threads,key);
    const atEnd=()=>$('feed').scrollHeight-$('feed').scrollTop-$('feed').clientHeight<90;
    if(key && !next){
      ready=false;controls();syncLabel('会话已移出最近列表 · 刷新',true);return;
    }
    if(key && (loadedStamp!==next || followUp)){
      if(!ready)return;
      if(olderLoaded || !atEnd()){
        syncLabel('对话已更新 · 点击查看最新消息',true);return;
      }
      const page=await api('history',{id:key,cursor:''});
      if(stale())return;
      if(!atEnd()){syncLabel('对话已更新 · 点击查看',true);return}
      // A second pass covers the last write of a turn on second-resolution stations.
      followUp=loadedStamp!==next;
      loadedStamp=next;
      if(page.base!==base && $('text').value.trim()){
        ready=false;controls();syncLabel('有新消息 · 刷新核对后再发送',true);return;
      }
      const frag=document.createDocumentFragment();
      for(const [role,text,speaker,imported] of page.messages)append(role,text,frag,speaker,imported);
      $('messages').replaceChildren(frag);
      base=page.base;cursor=page.cursor;$('older').hidden=!cursor;
      bottom();
    }
    if(ready || !id)syncLabel();
  }catch(e){if(!stale())syncLabel('同步暂时中断 · 点击重试',true)}
  finally{syncing=false}
}
$('sync').onclick=()=>$('refresh').click();
document.addEventListener('visibilitychange',syncThreads);
window.addEventListener('focus',syncThreads);
setInterval(syncThreads,6000);
