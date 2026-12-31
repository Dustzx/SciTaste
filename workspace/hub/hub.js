'use strict';
const $=id=>document.getElementById(id);
function el(tag,text,cls=''){
  const n=document.createElement(tag); n.textContent=text; n.className=cls; return n;
}
function action(text,fn){
  const b=el('button',text); b.type='button'; b.onclick=fn; return b;
}
const storage=sessionStorage;
let token=storage.hub||'', me='', updates=[], read=0, skills=[], dimensions=[];
let displayedNodes='', watching=false;
let device=JSON.parse(storage.node||'null'), ticket='', revision=0;
if(location.hostname==='127.0.0.1')$('env').textContent='SCITASTE　 /　本机或隧道接入';
function reset(){
  token=me=''; read=0; device=null;
  delete storage.hub; delete storage.node;
  clearInterval(countdown);ticket='';
  $('modal').close(); $('inputs').replaceChildren();
  $('nodes').replaceChildren(); $('welcome').textContent='从这里开始你的研究';
  $('account').textContent='登录 / 注册';
}
async function api(op,data={},key=token){
  const headers={'Content-Type':'application/json'};
  if(key)headers.Authorization='Bearer '+key;
  const res=await fetch('/v1/'+op,{method:'POST',headers,body:JSON.stringify(data)});
  const reply=await res.json();
  if(!res.ok){
    if(res.status===401&&key&&key===token){reset();showNodes([])}
    throw Error(reply.error||'服务暂不可用');
  }
  return reply;
}
function show(tab){

  for(const b of document.querySelectorAll('nav button'))b.setAttribute('aria-current',String(b.dataset.tab===tab));
  for(const s of document.querySelectorAll('.view'))s.hidden=s.id!==tab;
  if(tab==='devices'&&me)watchDevices();
  if(tab==='feed')feed().catch(report);
  if(tab==='skills')catalog().catch(report);
}
for(const b of document.querySelectorAll('nav button'))b.onclick=()=>show(b.dataset.tab);
function report(e){$('status').textContent=e.message}
const modal=$('modal');
let countdown;
function dismiss(){
  clearInterval(countdown);
  modal.close(); $('inputs').replaceChildren();
  if(ticket){api('cancel',{invite:ticket}).catch(report);ticket=''}
}
$('close').onclick=dismiss;
modal.oncancel=e=>{e.preventDefault();dismiss()};
function form(title,submit,fn,alt,other){
  $('title').textContent=title; $('inputs').replaceChildren(); $('error').textContent='';
  $('submit').textContent=submit; $('alt').hidden=!alt; $('alt').textContent=alt||''; $('alt').onclick=other||null;
  $('form').onsubmit=async e=>{
    e.preventDefault();$('submit').disabled=true;
    try{if(await fn()===false)return;dismiss();await refresh()}catch(err){$('error').textContent=err.message}
    finally{$('submit').disabled=false}
  };
  if(!modal.open)modal.showModal();
}
function input(name,type='text',max=32){
  const label=el('label',name),field=document.createElement(type==='select'?'select':type==='textarea'?'textarea':'input');
  if(field.tagName==='INPUT')field.type=type;
  field.required=true;if(type!=='select')field.maxLength=max;
  label.append(field);$('inputs').append(label);return field;
}
function hint(text){$('inputs').append(el('p',text))}
function login(create=false){
  const title=create?'注册研究岛账号':'登录研究岛';
  form(title,create?'注册':'登录',async()=>{
    const data=await api(create?'register':'login',{name:user.value,password:pass.value},'');
    token=storage.hub=data.session; me=data.name;
  },create?'已有账号':'注册账号',()=>login(!create));
  hint('使用本实例的研究岛账号。无需输入模型密钥或工作站密码。');
  const user=input('昵称','text',20),pass=input('密码 · 10 至 128 位','password',128);
  pass.minLength=10;pass.autocomplete=create?'new-password':'current-password';user.autocomplete='username';user.focus();
}
$('account').onclick=()=>token?form('退出当前账号？','退出',async()=>{
  if(device)await revoke(device.node);
  await api('logout');reset()
}):login();
function empty(title,body,button){
  const box=el('div','','empty');box.append(el('h3',title),el('p',body));if(button)box.append(button);return box;
}
async function revoke(node){
  await api('revoke',{node});
  if(device?.node===node){delete storage.node;device=null}
}
function showNodes(nodes){
  const snapshot=JSON.stringify([me,nodes]);
  if(snapshot===displayedNodes)return;
  displayedNodes=snapshot;
  const box=$('nodes');box.replaceChildren();
  if(!me){box.append(empty('登录后查看你的设备','也可以先逛研究岛、下载技能或浏览服务通知。',action('浏览公开技能',()=>show('skills'))));return}
  if(!nodes.length)box.append(empty('还没有登记设备','可以先登记当前浏览器，也可以为个人工作站生成连接码。'));
  const online=nodes.filter(n=>n.kind==='station'&&n.online);
  if(online.length){
    box.append(el('p','已发现 '+online.length+' 台本人在线工作站。已启用扫码的工作站可在电脑配对页为每台手机生成独立二维码。'));
  }
  for(const n of [...online,...nodes.filter(n=>!online.includes(n))]){
    const row=el('div','','row'),main=el('div','');
    main.append(el('h3',n.label),el('small',(n.kind==='browser'?'浏览器':'工作站')+' · 最近在线 '+new Date(n.seen*1000).toLocaleString()));
    row.append(main,el('span',n.online?'在线':'离线',n.online?'tag online':'tag'),action('移除',()=>{
      form('移除「'+n.label+'」？','移除登记',()=>revoke(n.id));hint('停止该设备的状态上报。已有的工作台访问权限请在工作站撤销。');
    }));
    if(n.online&&n.connectable){
      const link=action('连接工作台',()=>connect(n));
      link.className='primary';row.append(link);
    }
    box.append(row);
  }
}
function connect(n){
  if(location.protocol==='http:'&&location.hostname!=='127.0.0.1'){
    report(Error('当前私网入口只支持服务中心。请在有工作台连接的电脑上打开服务中心，或使用手机应用扫码配对。'));
    return;
  }
  form('连接「'+n.label+'」','打开工作台',async()=>{
    const result=await api('connect',{node:n.id});
    if(!/^[0-9a-f]{32}$/.test(result.request))throw Error('工作站请求无效');
    location.assign('http://127.0.0.1:18768/#connect='+result.request);
    return false;
  });
  hint('请在工作站本机操作，或先建立到该工作站 18768 端口的可信转发。');
  hint('下一页显示 8 位确认码。两分钟内在本人工作站终端输入，即可查看历史并对话，最长 8 小时。');
}
function add(station=false){
  if(!me)return login();
  if(station&&location.protocol==='http:'&&location.hostname!=='127.0.0.1'){
    dismiss();
    report(Error('请在工作站电脑使用本机隧道或 HTTPS 服务中心生成登记码。手机应用请扫描电脑配对页。'));
    return;
  }
  form(station?'登记个人工作站':'登记此浏览器',station?'生成连接码':'确认登记',async()=>{
    if(station){
      const deadline=Date.now()+120000;
      const result=await api('invite',{label:name.value});
      if(!modal.open||!name.isConnected){
        await api('cancel',{invite:result.invite});
        return false;
      }
      ticket=result.invite;
      form('连接码 · 两分钟有效','完成并关闭',async()=>{});
      countdown=setInterval(()=>{
        const left=Math.ceil((deadline-Date.now())/1000);
        if(left>0){$('title').textContent='连接码 · 剩余 '+left+' 秒';return}
        clearInterval(countdown);
        $('title').textContent='连接码已过期';
        code.value='';
        $('error').textContent='请关闭窗口，重新生成连接码。';
      },1000);
      hint('需要查看历史和对话时，在 Linux 工作站解压目录运行第一条命令。保持此窗口打开，按提示输入下方连接码。');
      const launch=input('Linux · 连接工作台并逐次确认', 'text', 256);
      launch.value='python3 start.py --station --origin '+location.origin;launch.readOnly=true;
      hint('手机和电脑同步近期文字可改用新版配对程序。在程序所在目录执行下方命令，仅向服务中心报告在线状态。重启请复用同一名称。');
      const paired=input('扫码工作站 · 本机保存文字','text',256);
      paired.value='python3 SciTaste-Station.pyz --history personal --hub-origin '+location.origin;paired.readOnly=true;
      hint('以下两条只登记在线状态，不能用于对话。Windows 和 macOS 请使用完整源码。');
      for(const [os,script] of [['Windows · PowerShell','.\\workspace\\scripts\\station_link.ps1'],['Linux / macOS','python3 workspace/scripts/station_link.py']]){
        const cmd=input(os);cmd.value=script+' '+location.origin;cmd.readOnly=true;
      }
      const code=input('一次性连接码');code.value=ticket;code.readOnly=true;code.select();
      if(location.hostname==='127.0.0.1')hint('本机预览地址只适用于同一台电脑或已建立对应转发的设备。');
      return false;
    }
    if(device)throw Error('此标签页已登记，请先移除原登记。');
    device=await api('browser',{label:name.value});storage.node=JSON.stringify(device);
  },station?'登记浏览器':'登记工作站',()=>add(!station));
  const name=input('设备别名');name.placeholder=station?'例如 研究工作站':'例如 个人笔记本';
  hint(station?'以工作站终端确认为准。服务中心不接收聊天内容或模型密钥。':'此标签页每 30 秒上报在线状态，关闭后 90 秒内显示离线。');
}
$('add').onclick=()=>add();
async function feed(){
  const data=await api('feed');dimensions=data.dimensions;$('cards').replaceChildren();
  if(!data.cards.length)$('cards').append(empty('暂时没有分享','公开分享将显示在这里。'));
  for(const c of data.cards){
    const a=el('article','');a.append(el('span',c.topic,'tag'),el('p',c.text),el('small',c.author));$('cards').append(a);
  }
}
$('share').onclick=()=>{
  if(!me)return login();
  form('公开分享到研究岛','确认公开发布',async()=>{await api('post',{dimension:dim.value,rule:body.value});await feed()});
  const dim=input('主题','select'),body=input('公开内容','textarea',400);
  for(const d of dimensions)dim.append(el('option',d));
  hint('所有访客都可查看。请勿填写私有研究数据。');
};
async function catalog(){
  if(!skills.length)skills=(await api('skills')).skills;
  const q=$('search').value.trim().toLowerCase();$('catalog').replaceChildren();
  for(const s of skills.filter(s=>[s.name,s.id,s.description].join(' ').toLowerCase().includes(q))){
    const a=el('article',''),link=el('a','下载 ZIP ↓');link.href='/skills/'+s.id+'.zip';link.download=s.id+'.zip';
    a.append(el('small','v'+s.version),el('h3',s.name),el('p',s.description),link);$('catalog').append(a);
  }
  if(!$('catalog').children.length)$('catalog').append(empty('未找到匹配的技能','试试其他关键词。'));
}
$('search').oninput=()=>catalog().catch(report);
function news(){
  $('events').replaceChildren();$('dot').hidden=!updates.some(u=>u.id>read);
  $('read').disabled=$('dot').hidden;
  if(!updates.length)$('events').append(empty('暂无通知','页面打开时会自动检查更新。'));
  for(const u of updates){
    const row=el('div','','row'),info=el('div','');
    info.append(el('h3',u.title),el('small',new Date(u.at*1000).toLocaleString()));
    row.append(el('span',u.kind,'tag'),info);if(u.id>read)row.append(el('small','未读'));$('events').append(row);
  }
}
$('read').onclick=async()=>{
  if(!me)return login();
  try{await api('read',{id:String(updates[0].id)});await refresh()}catch(e){report(e)}
};
async function refresh(){
  const v=++revision,key=token;
  try{
    const data=await api(key?'home':'news');
    if(v!==revision||key!==token)return;
    me=data.name||'';updates=data.news;read=data.read||0;
    $('account').textContent=me?'退出登录':'登录 / 注册';
    $('welcome').textContent=me?'你好，'+me:'从这里开始你的研究';
    if(device&&!data.nodes?.some(n=>n.id===device.node)){device=null;delete storage.node}
    showNodes(data.nodes||[]);news();$('status').textContent='';
  }catch(e){report(e)}
}
// Only active device views need quick discovery. Heartbeats keep their own cadence.
async function watchDevices(){
  if(watching||!token||document.hidden||$('devices').hidden||modal.open)return;
  watching=true;
  try{await refresh()}finally{watching=false}
}
async function pulse(){
  if(device)try{await api('heartbeat',{node:device.node,protocol:'1'},device.key)}catch(e){report(e)}
  await refresh();
}
if('EventSource' in window){
  const stream=new EventSource('/v1/events');
  stream.onmessage=e=>{if(Number(e.data)>(updates[0]?.id||0))refresh()};
}
show('devices');pulse();setInterval(pulse,30000);
setInterval(watchDevices,5000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
