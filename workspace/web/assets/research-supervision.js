/* Management projection: current research sources stay authoritative. */
window.ResearchSupervision = (() => {
  const e=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const names={needs_successor:'证据已同步 · 待合法后继',progressing:'已核验产出推进',attention:'需项目端处理',waiting:'等待后继/资源',awaiting_review:'实验结束 · 待验收',source_only:'有来源记录 · 运行待核',unknown:'推进状态待核实',queued:'已签收 · 尚未启动',submitted:'已交接 · 待实际产出',running:'已核验进程',completed:'执行完成 · 非科学门通过',failed:'失败已保留',cancelled:'已取消',launch_uncertain:'启动结果待核实'};
  const reasons={waiting_gpu:'等待显卡',waiting_predecessor_gate:'等待前驱证据门',suspected_stall:'疑似停滞，不自动杀进程',gpu_access_blocked:'GPU认证/传感器受阻',project_not_active:'项目未启用自动接续',output_coverage_incomplete:'产出覆盖未达到契约',awaiting_evidence_review:'待评分/科学验收',evidence_or_identity_unconfirmed:'状态或进程身份待核',waiting_post_exit_gpu_probe:'等待终态后的显卡核验',contract_or_authorization_changed:'入口/授权变更，暂停启动',progressing:'有真实计数增量',running_no_increment:'运行中，尚无计数增量',process_missing_requires_review:'进程缺失，等待复核'};
  let data=null,busy=false;
  function mount(){
    if(!data)return;const main=document.getElementById('main');if(!main?.querySelector('h1'))return;
    const parts=location.hash.split('?')[0].replace(/^#\/?/,'').split('/'),query=new URLSearchParams(location.hash.split('?')[1]||'');
    main.querySelectorAll('[data-lab-project]').forEach(card=>{
      const item=data.projects.find(p=>p.project_id===card.dataset.labProject);let badge=card.querySelector('[data-management-badge]');
      if(!item||['unknown','source_only'].includes(item.state)){badge?.remove();return;}
      if(!badge){badge=document.createElement('small');badge.dataset.managementBadge='';badge.className='rc-binding';const foot=card.querySelector('.card-foot');if(foot)foot.before(badge);else card.append(badge);}
      const label='项目运行管理：'+(names[item.state]||item.state);if(badge.textContent!==label)badge.textContent=label;
    });
    const global=parts[0]==='resources',pid=parts[0]==='experiments'?parts[1]:null;
    if(!global&&(!pid||!['project-progress','resources','run-stage-explorer'].includes(query.get('view')||'project-progress')))return;
    const target=global?main.querySelector('[data-resource-coordination]'):main.querySelector('[data-main-experiment]')?.closest('.panel')||main.querySelector('section.panel');
    if(!target)return;
    let host=target.querySelector('[data-supervisor-view]');const revision=data.revision+'|'+location.hash;
    if(host?.dataset.revision===revision)return;
    if(!host){host=document.createElement(global?'section':'details');host.dataset.supervisorView='';host.className='rs-management';target.append(host);}
    host.dataset.revision=revision;
    if(data.state==='disabled'){
      host.innerHTML='<p class="rc-muted">管理端自动协调已关闭。当前由项目端主动核验、选择并预约空闲卡，执行、退出释放后接续；管理端开关自动化后续再启用。</p>';
      return;
    }
    const projects=data.projects.filter(p=>!pid||p.project_id===pid),tasks=data.tasks.filter(t=>!pid||t.project_id===pid);
    host.innerHTML=`${global?'<h3>项目推进与GPU管理端</h3>':'<summary>项目运行管理 · '+e(names[projects[0]?.state]||'待核实')+'</summary>'}<p class="rc-muted">${data.state==='healthy'?'常驻服务已连接':'管理端 '+e(data.state)} · ${e(projects.length)}个项目 · ${e(tasks.filter(t=>['submitted','running'].includes(t.phase)).length)}项执行交接 · ${e(tasks.filter(t=>t.phase==='queued').length)}项等待。<a href="#/skills/research-progress-supervision">管理技能 →</a></p>${global?`<div class="rs-projects">${projects.map(p=>`<a href="#/experiments/${encodeURIComponent(p.project_id)}?origin=fastresearch&view=project-progress"><b>${e(p.project_id)}</b><span>${e(names[p.state]||p.state)} · ${p.mode==='active'?'可接续':p.mode==='paused'?'已暂停':'仅监听'}</span></a>`).join('')}</div>`:''}${tasks.length?`<div class="table-wrap"><table class="research-table"><thead><tr><th>项目 / run</th><th>实际状态</th><th>已核计数</th><th>接续或交接原因</th></tr></thead><tbody>${tasks.map(t=>`<tr><th>${e(t.project_id)} / ${e(t.run_id)}</th><td>${e(names[t.phase]||t.phase)}</td><td>${t.progress??'待产出'}</td><td>${e(reasons[t.reason]||t.reason||'等待检查')}</td></tr>`).join('')}</tbody></table></div>`:'<p class="rc-muted">尚无已签收的自动接续任务。已有项目可能仍在推进；需要项目端提供真实运行状态和有授权的后继契约，管理端不会据空闲另开实验。</p>'}<p class="rc-muted">${data.dispatch_enabled?'已启用逐项契约接续':'自动接续未启用'}。常驻服务执行固定任务；研究决策与科学验收仍由项目助手负责。设备占用每入口最短60秒检查。</p>`;
  }
  async function refresh(){if(busy||document.hidden||!/^#\/?(resources|experiments)([/?]|$)/.test(location.hash))return;busy=true;try{const r=await fetch('/api/research-supervisor',{cache:'no-cache'});if(r.ok){data=await r.json();mount();}}finally{busy=false;}}
  document.addEventListener('DOMContentLoaded',()=>{new MutationObserver(mount).observe(document.getElementById('main'),{childList:true,subtree:true});refresh().catch(()=>{});});
  window.addEventListener('hashchange',()=>{mount();refresh().catch(()=>{});});setInterval(()=>refresh().catch(()=>{}),15000);
  return {refresh,mount};
})();
