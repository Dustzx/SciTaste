"""Read-only GPU/process sensor over an existing key-based SSH connection."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

REMOTE = r"""
import hashlib,json,re,subprocess,os,time
from pathlib import Path
def query(columns,kind):
    p=subprocess.run(['nvidia-smi','--query-'+kind+'='+columns,'--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=12,check=True)
    return [[x.strip() for x in line.split(',')] for line in p.stdout.splitlines() if line.strip()]
identity=''
for p in [Path('/sys/class/dmi/id/product_uuid'),Path('/etc/machine-id')]:
    try: identity=p.read_text().strip()
    except OSError: continue
    if identity: break
if not identity:raise ValueError('Unknown machine identity')
boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
gpus=query('uuid,memory.total,memory.free','gpu')
# Driver PIDs may belong to a parent PID namespace. Resolve with kernel
# sched identity; never assume /proc/<driver_pid> identifies the same task.
namespace={}
for proc in Path('/proc').iterdir():
    if not proc.name.isdigit():continue
    try:
        match=re.search(r'\((\d+), #threads:',(proc/'sched').read_text().splitlines()[0])
        stat=(proc/'stat').read_text().rsplit(') ',1)[1].split()
        if match and stat[0]!='Z':namespace[int(match[1])]=(int(proc.name),int(stat[19]))
    except (OSError,ValueError,IndexError):pass
processes=[]
for uuid,pid in query('gpu_uuid,pid','compute-apps'):
    ns,ticks=namespace.get(int(pid),(None,None))
    processes.append({'uuid':uuid,'pid':int(pid),'namespace_pid':ns,'start_ticks':ticks})
try:
    activity={uuid:int(float(value)) for uuid,value in query('uuid,utilization.gpu','gpu')}
except (ValueError,subprocess.SubprocessError):activity={}
try:
    memory={(uuid,int(pid)):int(float(value)) if value.replace('.','',1).isdigit() else None
        for uuid,pid,value in query('gpu_uuid,pid,used_gpu_memory','compute-apps')}
except (ValueError,subprocess.SubprocessError):memory={}
processes=[{**p,'used_memory_mb':memory.get((p['uuid'],p['pid']))} for p in processes]
try:
    metadata={uuid:{'index':int(index),'name':name} for uuid,index,name in query('uuid,index,name','gpu')}
except (ValueError,subprocess.SubprocessError):metadata={}
host={}
try:
    def ticks():
        values=[int(v) for v in Path('/proc/stat').read_text().splitlines()[0].split()[1:9]]
        return sum(values),values[3]+(values[4] if len(values)>4 else 0)
    a,ai=ticks();time.sleep(0.2);b,bi=ticks()
    host['cpu_utilization_percent']=round(max(0,min(100,100*(1-(bi-ai)/(b-a)))),1) if b>a else None
    host['logical_cpu_count']=os.cpu_count()
except (OSError,ValueError,IndexError):pass
try:
    mem={line.split(':',1)[0]:int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines()}
    host.update(memory_total_mb=mem['MemTotal']/1024,memory_available_mb=mem.get('MemAvailable')/1024 if 'MemAvailable' in mem else None)
except (OSError,ValueError,KeyError,IndexError):pass
print(json.dumps({'machine_id':'host-'+hashlib.sha256(identity.encode()).hexdigest()[:32],'boot_id':boot,
    'devices':[{'uuid':uuid,'total_memory_mb':int(float(total)),'free_memory_mb':int(float(free)),
        'occupied':any(p['uuid']==uuid for p in processes), 'gpu_utilization_percent':activity.get(uuid), **metadata.get(uuid,{})} for uuid,total,free in gpus], 'processes':processes, 'host':host}))
"""


def probe(entry):
    conn = entry.get("connection", {})
    if conn.get("transport") == "local":
        if not conn.get("expected_local_machine_id") or not conn.get("expected_device_uuids"):
            raise ValueError("Local sensor requires explicit machine and device inventory")
        response = subprocess.run([sys.executable, "-"], input=REMOTE.encode(),
                                  capture_output=True, timeout=25, check=True)
        if len(response.stdout) > 256 * 1024:
            raise ValueError("Oversized sensor output")
        result = json.loads(response.stdout)
        if (not isinstance(result, dict)
            or result.get("machine_id") != conn["expected_local_machine_id"]
            or {d["uuid"] for d in result.get("devices", [])} != set(conn["expected_device_uuids"])):
            raise ValueError("Bound local physical inventory changed")
        return {**result, "resource_id": entry["resource_id"],
                "_resource_sha256": hashlib.sha256(json.dumps(
                    entry, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest(),
                "observed_at": dt.datetime.now(dt.UTC).isoformat()}
    if conn.get("transport", "ssh") != "ssh":
        raise ValueError("Unknown resource transport")
    key = conn.get("identity_file")
    alias = conn.get("ssh_alias")
    askpass = conn.get("askpass_path")
    if not alias and (
        not (key or askpass) or not conn.get("host") or not conn.get("user")
    ):
        raise ValueError("Existing SSH key or alias required")
    command = [
        "ssh",
        "-o",
        "BatchMode=no" if askpass else "BatchMode=yes",
        "-o",
        "StrictHostKeyChecking=yes",
        "-o",
        "ConnectTimeout=8",
    ]
    env = os.environ.copy()
    if conn.get("known_hosts_file"):
        command += ["-o", "UserKnownHostsFile=" + conn["known_hosts_file"]]
    if askpass:
        path = Path(askpass)
        if not path.is_file() or hashlib.sha256(
            path.read_bytes()
        ).hexdigest() != conn.get("askpass_sha256"):
            raise ValueError("Credential helper changed or unavailable")
        command = [
            "setsid",
            "-w",
            *command,
            "-T",
            "-o",
            "PreferredAuthentications=password",
            "-o",
            "PubkeyAuthentication=no",
            "-o",
            "NumberOfPasswordPrompts=1",
        ]
        env.update(
            SSH_ASKPASS=str(path),
            SSH_ASKPASS_REQUIRE="force",
            DISPLAY=env.get("DISPLAY", ":0"),
        )
    if key:
        command += ["-i", str(Path(key).expanduser()), "-o", "IdentitiesOnly=yes"]
    if alias:
        if alias.startswith("-"):
            raise ValueError("Invalid SSH alias")
        command += [alias]
    else:
        host, user = conn["host"], conn["user"]
        if (
            any(c.isspace() for c in host + user)
            or host.startswith("-")
            or user.startswith("-")
        ):
            raise ValueError("Invalid SSH identity")
        command += ["-p", str(int(conn["port"])), user + "@" + host]
    command += ["python3", "-"]
    response = subprocess.run(
        command,
        input=REMOTE.encode(),
        capture_output=True,
        timeout=25,
        check=True,
        env=env,
    )
    if len(response.stdout) > 256 * 1024:
        raise ValueError("Oversized sensor output")
    result = json.loads(response.stdout)
    if not isinstance(result, dict):
        raise ValueError("Invalid sensor result")  # noqa: TRY004 - uniform sensor rejection
    if conn.get("physical_machine_id"):
        if set(conn.get("expected_device_uuids", [])) != {
            d["uuid"] for d in result["devices"]
        }:
            raise ValueError("Bound physical device inventory changed")
        result["reported_machine_id"] = result["machine_id"]
        result["machine_id"] = conn["physical_machine_id"]
    return {
        **result,
        "_resource_sha256": hashlib.sha256(
            json.dumps(
                entry, ensure_ascii=False, sort_keys=True, allow_nan=False
            ).encode()
        ).hexdigest(),
        "resource_id": entry["resource_id"],
        "observed_at": dt.datetime.now(dt.UTC).isoformat(),
    }
