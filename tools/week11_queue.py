"""Run one of the two Week 11 lanes from a sealed, numbered six-hour block plan."""
import argparse
from datetime import datetime, timezone
import msvcrt
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.drive.cards import week11_income_gear as gear
from runners.stage14.common import atomic, freeze, read, filehash, now
from runners.stage9.process_identity import native_identity, is_same_live_process

STATE = ROOT/'.agent-state/drive-20261209/week11'
DESIGN = ROOT/'docs/design/stage-15/week11'
RETURN = ROOT/'docs/exchange/WEEK11_RETURN.md'
PUBLIC = ROOT/'results/phase_2_4_stage_15/WEEK11'
FINAL_STATES = {'complete','failed','held','void','paused'}
DATA_MARKERS = ('COMPLETE','FAILED','PAUSED')


def command(item):
    u,card=item['unit'],item['card']
    if not re.fullmatch('[A-Za-z0-9-]+',u) or card not in gear.CARDS:
        raise ValueError('Invalid unit or card')
    if card == 'MNP2' and u == 'MNP2-rochester':
        if item['lane'] != 'local':
            raise ValueError('The Rochester export is registered for local testing only')
        route = read(STATE / 'route-reviews' / (u+'.json'))
        if route['unit'] != u or route['card'] != card or route['source_class'] != 'P':
            raise ValueError('Rochester host review differs')
        if any(filehash(p) != digest for p,digest in route['pins'].items()):
            raise ValueError('Rochester host review pins differ')
        return [str(ROOT/'.venv/Scripts/python.exe'),'-B','tools/week11_rochester_run.py',card,u,'dispatch']
    if item['lane']=='Spark':
        if not gear.requires_seal(card, u):
            raise ValueError('Unregistered Spark row')
        return ['powershell.exe','-NoProfile','-File','tools/week11_spark.ps1','-Unit',u]
    if item['lane']!='local' or gear.requires_seal(card, u):
        raise ValueError('Wrong local row')
    entry='tools/week11_topup_run.py' if card in gear.TOPUP_CARDS | gear.ROUND44_CARDS else 'tools/week11_run.py'
    if card=='CAL4' and u in ('CAL4-ANG1-0057','CAL4-ANG1-0056','CAL4-RGE1-0057','CAL4-TRC1-0057','CAL4-GEN3-pws'):
        entry='tools/week11_calibration_run.py'
    cmd=[str(ROOT/'.venv/Scripts/python.exe'),'-B',entry,card,u,'dispatch']
    return cmd+['--attempt',u] if card=='TAUD' else cmd


def validate(plan):
    prior=set()
    roster={i['unit'] for i in plan['units']}
    for item in plan['units']:
        unit=item['unit']
        rev=STATE/'reviews'/(unit+'.json')
        if unit in prior or set(item['needs']) & (roster-prior):
            raise ValueError('Duplicate or unordered dependency: '+unit)
        for predecessor in set(item['needs'])-roster:
            if not successful(predecessor):
                raise ValueError('Prior block dependency is incomplete: '+predecessor)
        if item['command']!=command(item) or filehash(rev)!=item['review_sha256']:
            raise ValueError('Block command or review changed: '+unit)
        q=read(rev)
        if q['card']!=item['card'] or q['unit']!=unit or set(q.get('requires',[]))-set(item['needs']):
            raise ValueError('Dependency or identity missing from block')
        prior.add(unit)


def successful(unit):
    if not re.fullmatch('[A-Za-z0-9-]+',unit):
        raise ValueError('Invalid predecessor')
    path=gear.ROOT/unit/'COMPLETE.json'
    if not path.exists():
        return False
    data=read(path)
    return (data.get('verified') and data.get('unit')==unit and
            data.get('review_sha256',data.get('review'))==filehash(STATE/'reviews'/(unit+'.json')))


def event(plan, item, reason):
    path=STATE/'INTERRUPT.json'
    record={'block':plan['block'],'unit':item['unit'],'reason':reason}
    if not path.is_file() or read(path).get('block')!=plan['block']:
        atomic(path,dict(at=now(),**record))


def native_code(item, directory):
    # The route exposes the exit of our own registered command. Return no data
    # on a failed release. Only code 13 is an urgent safety interrupt.
    submitted=directory/'SUBMITTED.json'
    if not submitted.exists():
        return None
    data=read(submitted)
    name='w11-'+item['unit'].lower()
    if data['job'] != name or not re.fullmatch(r'w11-[a-z0-9-]+',name):
        raise ValueError('Submitted job identity differs')
    result=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=12','spark',
        "grep -F 'name="+name+" ' /var/log/sealed-runs.log | cut -d' ' -f1-5,7"],capture_output=True,text=True)
    match=re.fullmatch(r'\S+ name='+re.escape(name)+r' source=\S+ job='+re.escape(data['entry'][:16])+
                       r' exit=(\d+) gate=\w+',result.stdout.strip())
    if result.returncode or not match:
        return None
    return int(match[1])


def lifecycle(item, blockdir):
    unit=item['unit']
    out=gear.ROOT/unit
    for name in DATA_MARKERS:
        if (out/(name+'.json')).is_file():
            return name.lower()
    if (blockdir/(unit+'.hold.json')).exists():
        return 'held'
    res=out/'RESERVATION.json'
    if res.is_file():
        return 'running' if is_same_live_process(read(res)['native']) else 'orphan'
    claim=blockdir/(unit+'.start.json')
    if claim.exists() and is_same_live_process(read(claim)['native']):
        return 'starting'
    return 'queued'


def headroom(q):
    leases=gear.resources.lease_paths()
    snap=gear.resource_snapshot()
    available=min(snap['commit_headroom_GiB'],snap['ram_available_GiB'])
    if snap['disk_free_GiB']<20:
        return 'disk'
    if len(leases)>=gear.shared_slot_limit():
        return 'slots'
    peak=q.get('peak',.5)
    if snap['ram_available_GiB']<6 or gear.resources.memory_reserve(leases)+peak+6>available-8:
        return 'memory'
    total,rows,calls=gear.balance()
    if total+q['cap']>gear.CEILING or rows.get(q['card'],0)+q['cap']>gear.ROW_LIMITS[q['card']]:
        return 'budget'
    if 'tables' in q and calls>=gear.SEALED_LIMIT:
        return 'sealed allowance'
    return None


def step(plan,lane,blockdir):
    items=plan['units']
    states={i['unit']:lifecycle(i,blockdir) for i in items}
    for dep in {k for i in items for k in i['needs']}-states.keys():
        states[dep]='complete' if successful(dep) else 'held'
    listed=[i for i in items if not i['filler']]
    for item in items:
        if item['lane']!=lane:
            continue
        u=item['unit']
        out=gear.ROOT/u
        state=states[u]
        if state=='failed':
            floor=out/'RESOURCE_FLOOR.json'
            if floor.exists() and read(floor)['resources']['disk_free_GiB']<20:
                event(plan,item,'disk below 20 GiB at stop')
            if lane=='Spark':
                codefile=blockdir/(u+'.exit.json')
                if not codefile.exists() and (out/'SUBMITTED.json').is_file():
                    code=native_code(item,out)
                    if code is not None:
                        freeze(codefile,{'native':code,'at':now()})
                if codefile.exists() and read(codefile)['native']==13:
                    event(plan,item,'sealed native exit 13')
        if state=='orphan':
            atomic(blockdir/(u+'.hold.json'),{'at':now(),'reason':'Reservation owner exited without terminal; reconcile before retry'})
            states[u]='held'
        elif state=='queued' and any(states[k] in (FINAL_STATES-{'complete'}) for k in item['needs']):
            atomic(blockdir/(u+'.hold.json'),{'at':now(),'reason':'Required predecessor did not complete'})
            states[u]='held'
    finished=all(states[i['unit']] in FINAL_STATES for i in listed)
    snap=dict(block=plan['block'],at=now(),native=native_identity(),states=states)
    atomic(blockdir/(lane+'-status.json'),snap)
    if finished and listed and lane=='local' and not (blockdir/'done-record.json').exists():
        marker={'block':plan['block'],'at':now(),'states':{i['unit']:states[i['unit']] for i in listed}}
        atomic(STATE/'BLOCK_DONE.json',marker)
        freeze(blockdir/'done-record.json',marker)
    if datetime.now(timezone.utc)>=min(gear.FREEZE,datetime.fromisoformat(plan['deadline'])):
        return False
    if (STATE/'INTERRUPT.json').is_file() and read(STATE/'INTERRUPT.json').get('block')==plan['block']:
        return False
    for item in items:
        u=item['unit']
        # Plans list every primary before any filler. A successful launch
        # already returned. A smaller audit can use headroom that none of the
        # preceding qualified studies could use, under the same memory guard.
        filler_waits = item['filler'] and not finished and item['card'] not in ('TAUD', 'UNUL')
        if item['lane']!=lane or states[u]!='queued' or filler_waits:
            continue
        if not all(states[k]=='complete' for k in item['needs']):
            continue
        serial = lane == 'Spark' or (STATE/'LOCAL_GEAR1.json').is_file()
        if serial and any(states[k['unit']] in ('running','starting') for k in items if k['lane']==lane):
            continue
        rev=STATE/'reviews'/(u+'.json')
        if filehash(rev)!=item['review_sha256']:
            raise ValueError('Reviewed launch changed')
        limit=headroom(read(rev))
        if limit=='disk':
            event(plan,item,'disk below 20 GiB at admission')
            return False
        if limit in ('budget','sealed allowance'):
            # A pending reservation can settle for less than its cap.
            if not any(s in ('running','starting') for s in states.values()):
                atomic(blockdir/(u+'.hold.json'),{'at':now(),'reason':limit})
            continue
        if limit:
            continue
        mark=blockdir/(u+'.start.json')
        if mark.exists():  # pre-admission child exited
            log=(blockdir/(u+'.log')).read_bytes()[-2400:].decode('utf8','replace')
            transient=('headroom','slots occupied','All slots claimed','Shared reservation changed','Post-claim','holds the shared lane')
            if not any(term in log for term in transient):
                atomic(blockdir/(u+'.hold.json'),{'at':now(),'reason':'Dispatch exited before admission; see local log'})
                continue
        with (blockdir/(u+'.log')).open('ab') as log:
            p=subprocess.Popen(command(item),cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        native=native_identity(p.pid)
        if native:
            atomic(mark,{'at':now(),'native':native})
        else:
            atomic(blockdir/(u+'.hold.json'),{'at':now(),'reason':'Dispatch exited before native identity was captured'})
        return True
    return False


def clock():
    current=datetime.now(timezone.utc)
    folder=gear.ROOT.parent/'drive-calendar-20261209-week11'
    for name,when in [('CLOSING_TABLE_DUE',gear.CLOSING_TABLE),('FINAL_START_FREEZE',gear.FREEZE),
                      ('DRAIN_DUE',gear.DRAIN),('FINAL_ADDENDUM_DUE',gear.FINAL)]:
        marker=folder/(name+'.json')
        if current>=when and not marker.exists():
            settle,_,calls=gear.balance()
            freeze(marker,dict(campaign=gear.CAMPAIGN,at=now(),scheduled=when.isoformat(),
                               reserved_or_charged_cpu_seconds=settle,sealed_calls=calls))


def run(lane):
    with (STATE/(lane+'.lock')).open('a+b') as guard:
        if not guard.tell():
            guard.write(b'x'); guard.flush()
        guard.seek(0)
        msvcrt.locking(guard.fileno(),msvcrt.LK_NBLCK,1)
        if lane=='local' and (STATE/'LOCAL_GEAR1.json').exists():
            # Persist the owner's workstation setting across dispatcher restarts.
            import ctypes
            from ctypes import wintypes
            profile=read(STATE/'LOCAL_GEAR1.json')
            mask=profile['affinity_mask']
            if profile['gear']!=1 or not isinstance(mask,int) or mask<=0 or mask.bit_count()>2:
                raise ValueError('Invalid workstation Gear 1 profile')
            api=ctypes.WinDLL('kernel32',use_last_error=True)
            api.GetCurrentProcess.restype=wintypes.HANDLE
            handle=api.GetCurrentProcess()
            api.SetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.c_size_t]
            api.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD]
            if not api.SetProcessAffinityMask(handle,mask) or not api.SetPriorityClass(handle,0x4000):
                raise ctypes.WinError(ctypes.get_last_error())
            os.environ['CUDA_VISIBLE_DEVICES']=''
        current=None
        while True:
            if lane=='local':
                clock()
            if datetime.now(timezone.utc)>=gear.FINAL:
                return
            active=read(STATE/'active.json')
            folder=STATE/('block-'+str(int(active['block'])))
            path=folder/'plan.json'
            digest=filehash(path)
            if digest!=active['sha256']:
                raise ValueError('Active block pin differs')
            if current!=digest:
                plan=read(path)
                validate(plan)
                current=digest
            try:
                launched=step(plan,lane,folder)
            except gear.resources.AccountingReadError:
                launched=False
            time.sleep(4 if launched else 20)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('lane',choices=['local','Spark'])
    run(parser.parse_args().lane)
