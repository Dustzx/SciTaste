/* Explicit local preference evidence; generation tasks are executed by an assistant. */
window.SciTasteTaste = (() => {
  const e = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const labels = {idea:'Idea',protocol:'实验协议',method:'方法',writing:'论文写作',figure:'图表',review:'审稿',report:'科研汇报'};
  const states = {generation_pending:'生成任务待执行',awaiting_feedback:'等待用户挑选',feedback_recorded:'明确反馈已记录',feedback_withdrawn:'反馈已撤回'};
  const decisions = {select:'选择一个',mix:'混合多个',reject:'全部拒绝',withdraw:'撤回反馈'};
  let session, selected, latestTask, urls = [];
  function key() {
    let value = localStorage.getItem('scitaste.taste.user');
    if (!/^[0-9a-f]{64}$/.test(value || '')) {
      value = [...crypto.getRandomValues(new Uint8Array(32))].map(v=>v.toString(16).padStart(2,'0')).join('');
      localStorage.setItem('scitaste.taste.user', value);
    }
    return value;
  }
  async function api(endpoint, payload) {
    const headers = {'X-SciTaste-User':key()};
    if (payload) Object.assign(headers, {'Content-Type':'application/json','X-FastResearch-CSRF':session.csrf_token});
    const result = await fetch('/api/taste-iteration/' + endpoint, {method:payload?'POST':'GET',headers,body:payload?JSON.stringify(payload):undefined,cache:'no-cache'});
    const data = await result.json();
    if (!result.ok) throw new Error(data.error || '偏好资料暂不可读');
    return data;
  }
  function image(item) {
    if (!item.asset) return '';
    return item.asset.mime.startsWith('image/') ? `<button class="ti-zoom" data-ti-zoom aria-label="放大查看${e(item.title)}"><img class="ti-image" data-ti-asset="${e(item.asset.filename)}" alt="${e(item.title)}"><span>点击放大 · 查看原尺寸</span></button>` : `<button class="button" data-ti-pdf="${e(item.asset.filename)}">下载参考 PDF</button>`;
  }
  function itemHTML(item, choose=false) {
    return `<article class="ti-item ${item.difference?'ti-candidate':'ti-reference'}">${choose?`<label class="ti-pick"><input type="checkbox" name="ti-candidate" value="${e(item.id)}"> 将此候选加入本次反馈</label>`:''}<h3>${e(item.title)}</h3>${image(item)}${item.difference?`<p class="ti-difference"><b>实质差异：</b>${e(item.difference)}</p>`:''}${item.content?`<details><summary>${item.difference?'展开完整方案正文':'展开参考内容与借鉴点'} · ${item.content.length} 字符</summary><div class="ti-content">${e(item.content)}</div></details>`:''}<details><summary>来源与版本</summary><p>${e(item.source)}</p><code>${e(item.sha256)}</code></details></article>`;
  }
  function comparisonSummary(candidates) {
    return `<div class="ti-summary"><h3>方案取舍速览</h3>${candidates.map(c=>`<p><b>${e(c.title)}</b> — ${e(c.difference)}</p>`).join('')}</div>`;
  }
  function taskHTML(task) {
    return `<section class="panel"><h2>交给执行助手的下一轮任务</h2><p>本任务已绑定参考版本与当前范围内的明确反馈。模型尚未执行；执行助手产生实际候选后，通过受控本地导入接回本轮。</p><p>上下文 ${e(task.context_sha256)} · ${e(task.execution_status)}</p><textarea id="ti-task" rows="12" readonly>${e(JSON.stringify(task,null,2))}</textarea><button class="button" data-ti-copy>复制生成任务</button></section>`;
  }
  async function hydrate() {
    urls.forEach(url=>URL.revokeObjectURL(url)); urls=[];
    const nodes = [...document.querySelectorAll('[data-ti-asset]')];
    await Promise.allSettled(nodes.map(async node=>{
      const result = await fetch('/api/taste-iteration/asset?' + new URLSearchParams({filename:node.dataset.tiAsset}),{headers:{'X-SciTaste-User':key()}});
      if (!result.ok) { node.alt+='（素材不可读）'; return; }
      const url=URL.createObjectURL(await result.blob());urls.push(url);if(node.isConnected)node.src=url;
    }));
  }
  async function render(params) {
    session = await api('session');
    const provideReference = params.get('provide') === 'reference';
    selected = session.rounds.find(r=>r.round_id===params.get('round'));
    latestTask = selected ? await api('task?'+new URLSearchParams({round_id:selected.round_id})) : null;
    const profile = `<p class="ti-identity">本浏览器身份 ${e(session.owner_id.slice(0,12))} · 反馈默认限于同一项目、阶段和用途。<a href="#/my-taste">提炼偏好或调整适用环节 →</a> ${e(session.identity_note)}</p>`;
    const head = `<div class="page-title"><div><h1>参考与候选迭代</h1><p>给参考 → 比较不同方案 → 明确挑选与反馈 → 下一轮读取偏好证据</p></div><a class="button" href="#/inspiration">灵感选图 →</a></div>${profile}<p id="ti-status" role="status" aria-live="polite"></p>`;
    let body;
    if (selected) {
      const r=selected, fb=r.feedback;
      body=`<a class="back-link" href="#/taste-iteration">← 全部轮次与参考入口</a><section class="panel"><span class="tag">${e(states[r.status])}</span><h2>${e(r.title)}</h2><p>${e(r.project_id)} / ${e(labels[r.stage])} / ${e(r.scope)} · 第 ${r.revision} 版</p><p>${e(r.prompt)}</p><details><summary>本轮来源与绑定</summary><p>${e(JSON.stringify(r.provenance))}</p><p>候选版本 ${e(r.pack_sha256||'尚无候选')}</p><p>生成上下文 ${e(r.generation_context.context_sha256)} · ${e(r.generation_context_status)}</p><p>导入候选的上下文消费未经核验时，不标记为已消费用户偏好。</p></details></section><div class="ti-comparison"><section class="panel"><h2>实际参考</h2>${r.references.map(v=>itemHTML(v)).join('')}</section><section class="panel"><h2>不同候选</h2>${r.candidates.length?comparisonSummary(r.candidates):''}${r.candidates.length?r.candidates.map(v=>itemHTML(v,true)).join(''):'<p>任务待执行。暂无候选，不能记录选择。</p>'}</section></div>`;
      if (r.candidates.length) body+=`<section class="panel"><h2>本次明确反馈</h2>${fb?`<p>最近记录：${e(decisions[fb.decision])} · ${e(fb.selected_ids.join(', '))}</p><blockquote>${e(fb.notes)}</blockquote>${fb.preference?`<p>明确偏好：${e(fb.preference)}</p>`:''}`:'<p>尚无用户选择或审美偏好。可以保持待定；未提交不会成为拒绝或赞同。</p>'}<form id="ti-feedback"><label>反馈类型<select id="ti-decision" required><option value="">请选择反馈类型</option><option value="select">选择一个</option><option value="mix">混合多个（请说明各自保留部分）</option><option value="reject">全部拒绝</option>${fb?'<option value="withdraw">撤回本轮反馈</option>':''}</select></label><label>理由 / 修改方向（可选）<textarea id="ti-notes" rows="3" maxlength="8000" placeholder="请说明喜欢、拒绝或希望修改什么"></textarea></label><label>后续偏好（可选，仅当前项目/阶段/范围）<textarea id="ti-preference" rows="2" maxlength="4000" placeholder="只写希望下一轮继续采用的偏好；选择A不代表认可其所有细节"></textarea></label><button class="button primary" type="submit">保存明确反馈</button></form><details><summary>反馈历史（${r.events.length}）</summary><pre>${e(JSON.stringify(r.events,null,2))}</pre></details></section>`;
      body+=`<section class="panel"><h2>下一轮实际消费证据</h2><p>已有上下文只引用明确提交的反馈；空偏好不推断颜色、构图或科学主张。不同轮次的冲突保留，等待用户澄清；撤回后新任务不再采用本轮反馈。</p><button class="button" data-ti-context>查看当前范围的偏好证据</button> <button class="button primary" data-ti-next>准备下一轮生成任务</button><div id="ti-context"></div></section>${taskHTML(latestTask)}`;
    } else {
      body=`<section class="panel"><h2>本地候选包</h2><p>由执行助手根据真实参考产出并导入。先查看候选包，再显式开启自己的反馈轮次。</p>${session.packs.length?session.packs.map(p=>`<details class="ti-pack"${params.get('pack')===p.pack_sha256?' open':''}><summary>${e(p.title)} · ${e(p.project_id)} / ${e(labels[p.stage])} / ${e(p.scope)}</summary><p>${e(p.prompt)}</p>${comparisonSummary(p.candidates)}<div class="ti-comparison"><div><h3>参考</h3>${p.references.map(v=>itemHTML(v)).join('')}</div><div><h3>候选</h3>${p.candidates.map(v=>itemHTML(v)).join('')}</div></div><details><summary>生成来源与版本</summary><p>${e(JSON.stringify(p.provenance))}</p></details><button class="button primary" data-ti-start="${e(p.pack_sha256)}">用此版本开启我的反馈轮次</button></details>`).join(''):'<p>暂无实际候选。可先提交参考和目标，准备生成任务。</p>'}</section><section class="panel"><h2>我的轮次</h2>${session.rounds.length?session.rounds.map(r=>`<a class="ti-round" href="#/taste-iteration?round=${e(r.round_id)}"><b>${e(r.title)}</b><span>${e(states[r.status])} · ${e(labels[r.stage])} · ${e(r.scope)} · v${r.revision}</span></a>`).join(''):'<p>尚无轮次。</p>'}</section><details class="panel" id="ti-reference-intake"${provideReference?' open':''}><summary>提供参考，准备新任务</summary><p>可提供论文段落、图表说明或图片/PDF。此操作保存参考和生成任务，等待执行助手产出真实候选。</p><form id="ti-prepare" class="ti-form"><label>项目 ID<input name="project_id" required maxlength="100" pattern="[A-Za-z0-9_-]+" placeholder="项目登记ID"></label><label>阶段<select name="stage">${Object.entries(labels).map(([id,name])=>`<option value="${id}"${provideReference&&params.get('stage')===id?' selected':''}>${e(name)}</option>`).join('')}</select></label><label>具体适用范围<input name="scope" required maxlength="200" placeholder="例如：introduction-opening 或 teaser"></label><label>任务标题<input name="title" required maxlength="2000"></label><label>目标<textarea name="prompt" required maxlength="12000" rows="3"></textarea></label><label>参考标题<input name="reference_title" required maxlength="2000"></label><label>参考来源（论文链接/版本/用户材料来源）<input name="reference_source" required maxlength="2000"></label><label>参考内容 / 借鉴点<textarea name="reference_content" maxlength="24000" rows="4"></textarea></label><label>实际参考文件（可选，≤3MiB，PNG/JPEG/WebP/PDF）<input name="reference_file" type="file" accept="image/png,image/jpeg,image/webp,application/pdf"></label><button class="button primary" type="submit">保存参考并准备生成任务</button></form></details>`;
    }
    setTimeout(()=>{
      hydrate();
      if (provideReference && !selected) document.getElementById('ti-reference-intake')?.scrollIntoView({block:'start'});
    },0);
    return `<div class="ti-workflow">${head}${body}</div>`;
  }
  function refresh(rid) {
    const hash='#/taste-iteration'+(rid?'?round='+encodeURIComponent(rid):'');
    if(location.hash===hash)window.dispatchEvent(new HashChangeEvent('hashchange'));else location.hash=hash;
  }
  function status(message) {const node=document.getElementById('ti-status');if(node)node.textContent=message;}
  document.addEventListener('submit',async event=>{
    if(!['ti-feedback','ti-prepare'].includes(event.target.id))return;
    event.preventDefault();const button=event.target.querySelector('button[type="submit"]');button.disabled=true;
    try{
      let record;
      if(event.target.id==='ti-feedback')record=await api('feedback',{round_id:selected.round_id,expected_revision:selected.revision,pack_sha256:selected.pack_sha256,decision:document.getElementById('ti-decision').value,selected_ids:[...document.querySelectorAll('[name="ti-candidate"]:checked')].map(n=>n.value),notes:document.getElementById('ti-notes').value,preference:document.getElementById('ti-preference').value});
      else {
        const data=new FormData(event.target),ref={id:'reference-1',title:data.get('reference_title'),content:data.get('reference_content'),source:data.get('reference_source')},file=data.get('reference_file');
        if(file.size){if(file.size>3*1024*1024)throw new Error('参考文件不能超过3MiB');ref.asset_base64=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=reject;reader.readAsDataURL(file);});}
        record=await api('prepare',{...Object.fromEntries(['project_id','stage','scope','title','prompt'].map(k=>[k,data.get(k)])),references:[ref]});
      }
      refresh(record.round_id);
    }catch(error){status(error.message);}finally{button.disabled=false;}
  });
  document.addEventListener('click',async event=>{
    const node=event.target.closest('[data-ti-start],[data-ti-next],[data-ti-context],[data-ti-copy],[data-ti-pdf],[data-ti-zoom]');if(!node)return;
    node.disabled=true;
    try{
      if(node.hasAttribute('data-ti-start'))refresh((await api('start',{pack_sha256:node.dataset.tiStart})).round_id);
      if(node.hasAttribute('data-ti-next'))refresh((await api('next',{round_id:selected.round_id,expected_revision:selected.revision})).round_id);
      if(node.hasAttribute('data-ti-context')){const ctx=await api('context?'+new URLSearchParams({project_id:selected.project_id,stage:selected.stage,scope:selected.scope}));document.getElementById('ti-context').innerHTML=`<p>${e(ctx.preferences_status)} · ${ctx.preference_evidence.length} 条明确反馈</p><pre>${e(JSON.stringify(ctx,null,2))}</pre>`;}
      if(node.hasAttribute('data-ti-copy')){await navigator.clipboard.writeText(document.getElementById('ti-task').value);status('生成任务已复制；尚未调用模型');}
      if(node.hasAttribute('data-ti-zoom')){const source=node.querySelector('img');if(!source?.src)return;const dialog=document.createElement('dialog');dialog.className='ti-lightbox';const close=document.createElement('button');close.className='button';close.textContent='关闭大图';close.addEventListener('click',()=>dialog.close());const image=document.createElement('img');image.src=source.src;image.alt=source.alt;dialog.append(close,image);document.body.append(dialog);dialog.addEventListener('close',()=>dialog.remove());dialog.showModal();}
      if(node.hasAttribute('data-ti-pdf')){const response=await fetch('/api/taste-iteration/asset?'+new URLSearchParams({filename:node.dataset.tiPdf}),{headers:{'X-SciTaste-User':key()}});if(!response.ok)throw new Error('PDF不可读');const url=URL.createObjectURL(await response.blob());urls.push(url);const a=document.createElement('a');a.href=url;a.download=node.dataset.tiPdf;a.click();}
    }catch(error){status(error.message);}finally{node.disabled=false;}
  });
  return {render,key};
})();
