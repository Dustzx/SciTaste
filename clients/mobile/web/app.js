'use strict';
const $ = sel => document.querySelector(sel);
const labels = {demo:'本地演示',codex:'Codex',acp:'ACP 助手'};
let key='', states={}, current;
const input=$('textarea');
function leave(){
  key='';states={};current=null;
  $('#messages').replaceChildren();
  $('#login').reset();$('#compose').reset();
  $('#leave').hidden=$('#chat').hidden=true;
  $('#pair').hidden=false;
}
async function request(path, data={}){
  const token=key;
  const res=await fetch(path,{method:'POST',headers:{Authorization:'Bearer '+token,
    'Content-Type':'application/json'},body:JSON.stringify(data)});
  const result=await res.json();
  if(token!==key) throw Error('连接已切换');
  if(res.status===401){leave();$('#error').textContent=result.error;}
  if(!res.ok) throw Error(result.error||'连接失败');
  return result;
}
function draw(){
  const s=current, list=$('#messages');
  list.replaceChildren();
  if(!s.items.length){
    const p=document.createElement('p');
    p.textContent=s.name==='demo'?'试发一条消息，演示模式不调用模型。':'工作站已配置此助手。发送首条消息后建立会话。';
    list.append(p);
  }
  for(const [mine,text] of s.items){
    const el=document.createElement('article');
    el.textContent=text;
    if(mine) el.className='mine';
    list.append(el);
  }
  $('#status').textContent=s.status;
  $('#reset').disabled=$('#compose button').disabled=s.busy;
  list.scrollTop=list.scrollHeight;
}
$('#login').onsubmit=async e=>{
  e.preventDefault();key=$('#key').value.trim();$('#error').textContent='';
  $('#login button').disabled=true;
  try{
    const agents=await request('/agents');
    $('#platform').replaceChildren();
    for(const name of agents){
      states[name]={name,items:[],busy:false,status:'',draft:''};
      $('#platform').add(new Option(labels[name],name));
    }
    current=states[agents[0]];$('#key').value='';
    $('#pair').hidden=true;$('#leave').hidden=$('#chat').hidden=false;draw();
  }catch(err){$('#error').textContent=err.message;}
  finally{$('#login button').disabled=false;}
};
$('#platform').onchange=e=>{
  current.draft=input.value;current=states[e.target.value];input.value=current.draft;draw();
};
async function run(reset){
  const s=current, text=input.value.trim();
  if(s.busy||(!reset&&!text))return;
  s.busy=true;s.status=reset?'正在重置…':'正在等待回复…';
  if(!reset){s.items.push([true,text]);input.value='';}
  draw();
  try{
    const result=await request(reset?'/reset':'/ask',{agent:s.name,text:reset?'':text});
    if(reset){s.items=[];s.draft='';if(s===current)input.value='';}
    else s.items.push([false,result.text]);
    s.status='';
  }catch(err){s.status=err.message+' 请先核对，消息不会自动重发。';}
  finally{s.busy=false;if(current===s)draw();}
}
$('#compose').onsubmit=e=>{e.preventDefault();run(false);};
$('#reset').onclick=()=>{if(confirm('结束当前助手会话并清空本页记录和草稿？'))run(true);};
$('#leave').onclick=()=>{if(confirm('清空本页并断开？工作站会话仍保留。'))leave();};
