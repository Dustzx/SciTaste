const setMode=local=>{
  $('standalone').hidden=!local;$('remote').hidden=local;
  $('local').setAttribute('aria-pressed',String(local));
  $('linked').setAttribute('aria-pressed',String(!local));
  $('err').textContent='';
};
$('linked').onclick=()=>setMode(false);
$('local').onclick=()=>setMode(true);
$('openLocal').onclick=async()=>{
  $('openLocal').disabled=$('linked').disabled=true;
  $('err').textContent='';
  target='';
  try{
    const data=await api('standalone');
    token=store.token=data.token;
    await init();
  }catch(e){
    if(token){try{await api('logout')}catch{}store.clear();token=''}
    $('err').textContent=e.message;
  }finally{$('openLocal').disabled=$('linked').disabled=false}
};
const transport=$('transport'), host=$('host'), port=$('port');
let target='', hasSSH=true, attempt=0;
function showTransport(){
  const ssh=transport.value!=='forward';
  $('hostBox').hidden=!ssh;
  host.required=ssh;
  port.disabled=!ssh;
  $('missing').hidden=!ssh||hasSSH;
  $('connectNow').disabled=ssh&&!hasSSH;
  $('help').textContent={
    login:'在弹出的系统窗口核对主机指纹，按提示登录 Linux。登录后保留系统窗口，切回工作台继续。',
    key:'使用已验证的主机指纹和免交互密钥。端口留空时沿用 SSH 配置。',
    forward:'请保持已有隧道运行，工作台将检查本机 127.0.0.1:18768。'
  }[transport.value];
}
transport.onchange=()=>{$('err').textContent='';showTransport()};
async function detect(){
  try{hasSSH=(await api('environment')).ssh;showTransport()}
  catch(e){$('err').textContent=e.message}
}
$('detect').onclick=detect;
showTransport();
if(!token)window.addEventListener('load',detect);
function waiting(active){
  $('local').disabled=active||!$('finish').hidden;
  host.disabled=transport.disabled=port.disabled=active;
  $('cancel').hidden=!active;
  $('connectNow').disabled=active;
  $('connectNow').textContent=active?'正在检查连接…':'连接并检查　→';
  if(!active)showTransport();
}
$('connect').onsubmit=async e=>{
  e.preventDefault();
  const current=++attempt;
  target=transport.value==='forward'?'':[transport.value,host.value.trim(),port.value].join('|');
  $('err').textContent='';
  waiting(true);
  try{
    await api('prepare');
    if(current!==attempt)return;
    $('verified').textContent='已连接 · '+(target?host.value.trim()+(port.value?':'+port.value:''):'本地隧道');
    $('start').hidden=true;$('finish').hidden=false;
    $('second').parentElement.classList.add('ready');
    $('code').focus();
  }catch(e){if(current===attempt)$('err').textContent=e.message}
  finally{if(current===attempt)waiting(false)}
};
$('back').onclick=$('cancel').onclick=async()=>{
  ++attempt;
  $('err').textContent=$('code').value='';
  try{await api('back')}catch(e){$('err').textContent=e.message}
  target='';
  $('start').hidden=false;$('finish').hidden=true;
  $('second').parentElement.classList.remove('ready');
  waiting(false);
};
async function api(op,data={}){
  if(!window.go?.main?.Client) throw Error('桌面连接组件尚未就绪，请重试。');
  if(op==='pair'){
    $('err').textContent='';
    $('pairNow').disabled=$('back').disabled=true;
  }
  try {
    const response=await window.go.main.Client.Call(target,JSON.stringify({op,tool,...data}));
    const result=JSON.parse(response.body);
    if(response.status===401&&op!=='pair')disconnect(result.error);
    if(response.status!==200)throw Error(result.error||'工作台请求失败');
    return result;
  } finally {
    if(op==='pair'){
      $('pairNow').disabled=$('back').disabled=false;
      $('code').value='';
    }
  }
}
