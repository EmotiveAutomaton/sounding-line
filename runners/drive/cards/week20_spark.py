"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

os.umask(0o077)
for k in ('OPENBLAS_NUM_THREADS','BLIS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS',
          'ARROW_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1')
HERE=Path(__file__).resolve().parent
OUT=HERE/'control'
LOCK=Path.home()/'sounding-line-week18'/'worker.lock'
def need(ok,reason):
    if not ok:raise RuntimeError(reason)

def put(p,v):
    t=p.with_suffix('.tmp')
    t.write_text(json.dumps(v,sort_keys=True,allow_nan=False)+'\n')
    t.replace(p)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def identity(pid):
    f=Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()
    return dict(pid=pid,start_ticks=int(f[19]),cpu=int(f[11])+int(f[12]),threads=int(f[17]))

def sensor():
    query='power.draw,clocks_event_reasons.hw_thermal_slowdown,clocks_event_reasons.sw_thermal_slowdown'
    power,a,b=subprocess.check_output(['nvidia-smi','--query-gpu='+query,'--format=csv,noheader,nounits'],text=True).strip().split(', ')
    slow=any(int((d/'cur_state').read_text())>0 for d in Path('/sys/class/thermal').glob('cooling_device*')
             if (d/'type').read_text().strip().lower()=='processor')
    need(not slow and a==b=='Not Active','Thermal stop')
    memory=int(next(x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')).split()[1])/2**20
    disk=shutil.disk_usage(HERE).free/2**30
    need(memory>4 and disk>20,'Hardware floor')
    return dict(at=time.time(),watts=float(power),avail=memory,disk=disk,load=os.getloadavg()[0])

def verify(digest):
    ticket=HERE/'TICKET.json'
    need(sha(ticket)==digest,'Receipt')
    t=json.loads(ticket.read_text())
    need(t['batch'] in ('dices','geometry') and set(t['files'])=={'week20_spark.py','week20_'+t['batch']+'.py'}
         and t['jobs']==(['dices'] if t['batch']=='dices' else ['c3','c3b','ravdess','crema','a2'])
         and t['outcomes'] is False and t['gear']==2
         and t['attempt']==HERE.name and t['threads']==1 and t['panels']==200 and t['gpu'] is False,'Ticket')
    for name,v in t['files'].items():need(sha(HERE/name)==v,'Pin')
    return t

def worker(mod,src,digest):
    p=OUT/src
    def report(v):
        ident=identity(os.getpid())
        need(ident['threads']==1,'Extra threads')
        put(p/'PROGRESS.json',dict(at=time.time(),worker=ident,**v))
    report(dict(completed=0))
    data=mod.run(src,report)
    verify(digest)
    put(p/'RESULT.json',data)

def serve(t,mod,digest):
    with LOCK.open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        OUT.mkdir(exist_ok=False)
        jobs=t['jobs'].copy()
        need(not any((HERE.parent/p/'control/STATE.json').exists() and
                     not any((HERE.parent/p/'control'/v).exists() for v in ['BLOCK_DONE.json','FAILED.json'])
                     for p in ('dices01','geometry01') if p!=HERE.name),'Predecessor still present')
        active={}
        final={}
        put(OUT/'START.json',dict(ticket=digest,jobs=jobs,owner=identity(os.getpid()),at=time.time()))
        try:
            while jobs or active:
                sensors=sensor()
                for src,p in list(active.items()):
                    pid,status,usage=os.wait4(p.pid,os.WNOHANG)
                    if not pid:continue
                    p.returncode=os.waitstatus_to_exitcode(status)
                    result=OUT/src/'RESULT.json'
                    item=dict(exit=p.returncode,cpu_seconds=usage.ru_utime+usage.ru_stime,at=time.time(),
                              peak_kib=usage.ru_maxrss,result=sha(result) if result.is_file() else None)
                    final[src]=item
                    del active[src]
                    put(OUT/src/('FAILED.json' if p.returncode else 'EXIT.json'),item)
                while jobs and len(active)<5 and sensors['avail']>16 and sensors['load']<.88*len(os.sched_getaffinity(0)):
                    src=jobs.pop(0)
                    dest=OUT/src
                    dest.mkdir()
                    with (dest/'worker.log').open('xb') as h:
                        proc=subprocess.Popen([sys.executable,'-I','-B',__file__,'child',digest,src],
                                              stdout=h,stderr=subprocess.STDOUT)
                    active[src]=proc
                    put(dest/'START.json',dict(at=time.time(),native=identity(proc.pid)))
                put(OUT/'STATE.json',dict(telemetry=sensors,pending=jobs,live={k:identity(p.pid)for k,p in active.items()},finished=final))
                if jobs or active:time.sleep(5)
            verify(digest)
            need(all(v['exit']==0 and v['result']for v in final.values()),'Child')
            put(OUT/'BLOCK_DONE.json',dict(exits=final,at=time.time(),release=False,ticket=digest))
        except BaseException as e:
            for job,p in active.items():
                if p.poll() is None:p.terminate()
                p.wait()
            put(OUT/'FAILED.json',dict(reason=str(e),at=time.time(),exits=final,release=False))
            raise

if __name__=='__main__':
    mode,digest,*args=sys.argv[1:]
    t=verify(digest)
    sys.path.insert(0,str(HERE))
    if t['batch']=='dices':import week20_dices as wash
    else:import week20_geometry as wash
    need(wash.fixture() and identity(os.getpid())['threads']==1,'Known answers')
    if mode=='check':
        print(digest,identity(os.getpid()),sensor())
    elif mode=='serve':serve(t,wash,digest)
    elif mode=='child' and len(args)==1 and args[0] in t['jobs']:worker(wash,args[0],digest)
    else:raise ValueError('Operation')
