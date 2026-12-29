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
      if(article.isConnected)feedback('已复制');
    }catch{
      if(!article.isConnected)return;
      const range=document.createRange();
      range.selectNodeContents(article);
      window.getSelection().removeAllRanges();
      window.getSelection().addRange(range);
      feedback('请使用系统复制');
    }
  });
  function insert(quote){
    const field=input;
    if(current.busy)return feedback('请等当前操作完成');
    let next=text;
    if(quote){
      const value=excerpt().trim().replace(/\r\n?/g,'\n');
      if(!value)return;
      if(value.length>6000)return feedback('引用过长，请先选中一段文字');
      if(field.value.startsWith('【引用 · '))return feedback('草稿中已有引用');
      const who=mine?'我的消息':'AI 回复';
      next='【引用 · '+who+'，仅作上下文】\n> '+value.replace(/\n/g,'\n> ')+'\n\n【本次消息】\n'+field.value;
    }else if(field.value && field.value!==text){
      return feedback('请先处理输入框中的草稿');
    }
    if(next.length>field.maxLength)return feedback('内容过长，请缩短后重试');
    field.value=next;
    field.dispatchEvent(new Event('input',{bubbles:true}));
    field.focus();
    field.setSelectionRange(next.length,next.length);
    field.scrollTop=field.scrollHeight;
    feedback('已放入输入框，确认后发送');
  }
  action('引用',()=>insert(true));
  if(mine)action('编辑',()=>insert(false));
}
function quoteOnly(value){
  return value.startsWith('【引用 · ') && value.trimEnd().endsWith('\n\n【本次消息】');
}
function feedback(value){$('#status').textContent=value}
const latest=document.createElement('button');
latest.type='button'; latest.className='latest'; latest.textContent='回到最新'; latest.hidden=true;
$('#compose').before(latest);
const feed=$('#messages');
const nearEnd=()=>feed.scrollHeight-feed.scrollTop-feed.clientHeight<90;
latest.onclick=()=>{feed.scrollTop=feed.scrollHeight};
feed.onscroll=()=>{latest.hidden=nearEnd()};
function draw(follow=true){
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
    messageActions(el,mine,text);
  }
  $('#status').textContent=s.status;
  $('#reset').disabled=$('#compose button').disabled=s.busy;
  if(follow)list.scrollTop=list.scrollHeight;
  latest.hidden=nearEnd();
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
  if(!reset && quoteOnly(text))return feedback('请填写本次消息');
  s.busy=true;s.status=reset?'正在重置…':'正在等待回复…';
  if(!reset){s.items.push([true,text]);input.value=s.draft='';}
  draw();
  try{
    const result=await request(reset?'/reset':'/ask',{agent:s.name,text:reset?'':text});
    if(reset){s.items=[];s.draft='';if(s===current)input.value='';}
    else s.items.push([false,result.text]);
    s.status='';
  }catch(err){
    if(!reset){
      s.items.pop();
      if(s===current && !input.value)input.value=text;
      else if(s!==current && !s.draft)s.draft=text;
      else s.items.push([true,text]);
    }
    s.status=err.message+' 请先核对，消息不会自动重发。';}
  finally{s.busy=false;if(current===s)draw(reset || nearEnd());}
}
$('#compose').onsubmit=e=>{e.preventDefault();run(false);};
$('#reset').onclick=()=>{if(confirm('结束当前助手会话并清空本页记录和草稿？'))run(true);};
$('#leave').onclick=()=>{if(confirm('清空本页并断开？工作站会话仍保留。'))leave();};
