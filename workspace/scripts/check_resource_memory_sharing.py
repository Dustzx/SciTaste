"""Synthetic opt-in colocation checks. No actual resource registry or SSH."""
import contextlib,datetime as dt,hashlib,json,tempfile,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
import project_runtime as runtime
import resource_coordinator as rc

def main():
 checks=[]
 def rejects(fn,label):
  try:fn()
  except (ValueError,KeyError,StopIteration):checks.append(label)
  else:raise AssertionError(label)
 with tempfile.TemporaryDirectory() as tmp,patch.object(rc,'HOME',Path(tmp)/'resources'):
  rc.HOME.mkdir();root=Path(tmp)/'project';root.mkdir();authority=root/'AUTHORITY.json'
  authority.write_text(json.dumps(dict(project_id='example',allowed_resource_ids=['pool'],user_instruction='Allow sharing within existing memory budgets.',allow_colocation_with_existing_budgeted_claims=True)))
  ref=dict(path=authority.name,sha256=hashlib.sha256(authority.read_bytes()).hexdigest())
  (rc.HOME/'registry.json').write_text(json.dumps(dict(schema_version=1,resources=[dict(resource_id='pool',availability='long_term')],storage_pools=[])))
  def stamp():return dt.datetime.now(dt.UTC).isoformat()
  def obs(free=80000,occupied=False):return dict(resource_id='pool',observed_at=stamp(),machine_id='machine',devices=[dict(uuid='GPU-example',total_memory_mb=100000,free_memory_mb=free,occupied=occupied)])
  def req(name,peak=30000,head=8000,shared=True):
   p=dict(request_id=name,resource_id='pool',project_id='example',run_id=name,owner='owner',authorization_ref='AUTHORITY.json',main_table_ref='T1',device_uuids=['GPU-example'],peak_memory_mb=peak,headroom_mb=head,expected_seconds=1000,buffer_seconds=100,priority=20)
   if shared:p.update(sharing_mode='memory_budgeted',sharing_authorization=ref)
   return p
  with patch.object(runtime,'project',return_value=dict(source_root=str(root))),patch.object(runtime,'admission',side_effect=lambda r:contextlib.nullcontext()),patch.object(runtime,'preflight'):
   for name,explicit in [('default-exclusive',False),('explicit-exclusive',True)]:
    rc.observe(obs(100000,False));old=req(name,20000,4000,False)
    if explicit:old['sharing_mode']='exclusive'
    rc.enqueue(old);rc.acquire(name,'owner');rc.observe(obs(70000,True))
    incoming=req('against-'+name,10000,2000);rc.enqueue(incoming)
    rejects(lambda:rc.acquire(incoming['request_id'],'owner'),'shared acquire respects '+name+' even when full memory budgets fit');rc.cancel(incoming['request_id'],'owner')
    intent=dict(incoming);intent.pop('request_id');intent.pop('resource_id');intent.pop('device_uuids');intent.update(run_id='select-'+name,allowed_resource_ids=['pool'],device_count=1)
    v=rc.reserve_idle(intent);assert v['status']=='waiting_no_verified_fit';checks.append('selector also preserves '+name)
    proof=dict(observed_at=stamp(),observer='test',run_id=name,machine_id='machine',device_uuids=['GPU-example'],owned_process_absent=True);rc.finish(name,'owner',proof)
   rc.observe(obs());legacy=req('legacy',20000,4000,True);rc.enqueue(legacy);rc.acquire('legacy','owner')
   with rc.transaction(readonly=True) as db:before=db.execute("select record from claims where id='legacy'").fetchone()[0]
   rc.observe(obs(70000,True));rc.enqueue(req('exclusive',1000,1000,False));rejects(lambda:rc.acquire('exclusive','owner'),'default exclusive still rejects an occupied or reserved card');rc.cancel('exclusive','owner')
   bad=req('missing');bad.pop('sharing_authorization');rejects(lambda:rc.enqueue(bad),'sharing requires an explicit pinned user source')
   bad=req('wrongscope');bad['sharing_authorization']=dict(ref,sha256='0'*64);rejects(lambda:rc.enqueue(bad),'changed or fabricated authority digest is rejected')
   for n in ['one','two']:rc.enqueue(req(n))
   def acquire(n):
    try:return rc.acquire(n,'owner')['claim_id']
    except ValueError:return None
   with ThreadPoolExecutor(2) as pool:winners=list(pool.map(acquire,['one','two']))
   assert sum(x is not None for x in winners)==1;checks.append('simultaneous shared requests cannot overcommit aggregate budgets')
   winner=next(x for x in winners if x);loser=next(n for n in ['one','two'] if n!=winner);rc.cancel(loser,'owner')
   with rc.transaction(readonly=True) as db:
    assert db.execute("select record from claims where id='legacy'").fetchone()[0]==before
    record=json.loads(db.execute('select record from claims where id=?',(winner,)).fetchone()[0]);assert record['colocated_claim_ids']==['legacy']
   checks.append('existing explicitly shared reservation is unchanged and coexistence is recorded')
   runtime.inspect_launch(record);checks.append('begin-launch rechecks shared budgets instead of requiring an empty card')
   rc.observe(obs(60000,True));rc.enqueue(req('over',1000,1000));rejects(lambda:rc.acquire('over','owner'),'all old full peaks and margins are retained on top of current usage');rc.cancel('over','owner')
   proof=dict(observed_at=stamp(),observer='test',run_id=winner,machine_id='machine',device_uuids=['GPU-example'],owned_process_absent=True);rc.finish(winner,'owner',proof)
   assert len(rc.snapshot()['claims'])==1;checks.append('release only removes the owning shared reservation')
   intent=req('selector',10000,2000);intent.pop('request_id');intent.pop('resource_id');intent.pop('device_uuids');intent.update(allowed_resource_ids=['pool'],device_count=1)
   rc.observe(obs(70000,True));v=rc.reserve_idle(intent);assert v['status']=='reserved_not_started' and not v['launch_allowed'];checks.append('project-side selector admits explicit sharing but never starts a process')
 print(json.dumps(dict(passed_checks=len(checks),checks=checks,model_calls=0,remote_calls=0)))
if __name__=='__main__':main()
