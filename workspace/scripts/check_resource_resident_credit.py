"""Budget accounting fixtures; no actual registry, SSH or GPU."""
from copy import deepcopy
from datetime import datetime,timezone,timedelta
import resource_coordinator as r
now=datetime.now(timezone.utc).isoformat()
req=dict(project_id='p',owner='o',peak_memory_mb=25000,headroom_mb=4000,credit_own_resident_memory=True)
proof=dict(observed_at=now,run_id='old',machine_id='m',boot_id='b',owned_process_present=True,execution_processes=[dict(pid=20,start_ticks=123,gpu_uuid='g')])
claim=dict(project_id='p',owner='o',run_id='old',sharing_mode='memory_budgeted',physical_devices=['g'],peak_memory_mb=38000,headroom_mb=12000,execution_proof=proof)
sample=dict(observed_at=now,machine_id='m',boot_id='b',processes=[dict(uuid='g',pid=1000,namespace_pid=20,start_ticks=123,used_memory_mb=27000)])
gpu=dict(uuid='g',total_memory_mb=81920,free_memory_mb=54000,occupied=True,_sample=sample)
checks=[]
def check(value,name):assert value,name;checks.append(name)
check(r.device_fits(gpu,req,[claim],True),'full old50000+new29000 fits after crediting27000 already in used memory')
check(not r.device_fits(gpu,{**req,'credit_own_resident_memory':False},[claim],True),'old uncredited default stays conservative')
check(not r.device_fits(gpu,req,[claim],False),'exclusive policy remains unchanged')
for name,mutation in [('foreign',lambda c:c.update(project_id='other')),('owner',lambda c:c.update(owner='other')),('boot',lambda c:c['execution_proof'].update(boot_id='newboot')),('pid_reuse',lambda c:c['execution_proof']['execution_processes'][0].update(start_ticks=999)),('stale',lambda c:c['execution_proof'].update(observed_at=(datetime.now(timezone.utc)-timedelta(minutes=10)).isoformat()))]:
 c=deepcopy(claim);mutation(c);check(r.resident_credit(gpu,req,[c])==0,name+' receives no resident credit')
x=deepcopy(gpu);x['_sample']['processes'][0]['namespace_pid']=None;check(r.resident_credit(x,req,[claim])==0,'unknown namespace no credit')
x=deepcopy(gpu);x['_sample']['processes'][0]['used_memory_mb']=None;check(r.resident_credit(x,req,[claim])==0,'unknown usage no credit')
check(r.resident_credit(gpu,req,[claim,claim])==27000,'same process never counted twice')
check(not r.device_fits(gpu,{**req,'peak_memory_mb':30000},[claim],True),'remaining old full allocation and headroom still block overcommit')
x=deepcopy(gpu);x['_sample']['processes'][0]['used_memory_mb']=90000;check(r.resident_credit(x,req,[claim])==27920,'credit bounded by old peak and total actually used')
print({'passed':len(checks),'checks':checks})
