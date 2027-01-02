"""Measured local execution of isolated Week 18 synthetic work.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 6.
Gates, null/alternative/direction: under the null, reusing a draw as a
new panel gives false precision. Under the alternative, changing the
generator can conceal a missed recovery. The failure direction is a
false qualification or rejection. Check both index ranges and pin the
original operator. Preserve paired dose seeds.
Verdict bands per arm, exhaustive: reject a changed pin, overlap, invalid
indicator or missing record. An intact continuation is descriptive only.
Never use a later simulation to reverse an original control hold.
"""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
             'NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','ARROW_NUM_THREADS'):
    os.environ[name]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
from contextlib import ExitStack
from pathlib import Path
import subprocess
import sys
import time

from runners.drive.cards import week18_queue as w, week18_receipts as receipts
from runners.drive.cards import week18_block_receipt as marker

sha,read,live,need=w.filehash,w.read,w.is_same_live_process,w.require

PARTS=tuple(map(str, range(5)))


def place(card,part):
    need(part in PARTS,'Shard')
    folder=card.ROOT/('shard-'+part)
    return card.LABEL+'-'+part,folder,folder/'attempt01'


def pins(card):
    files = [Path(m.__file__) for m in (card,w,w.b,marker,receipts,w.q,w.q.K,
             w.q.R,w.q.old,receipts.x,receipts.recovery)]
    files.extend([Path(__file__),w.REPO/w.b.REG['sheet'],w.REPO/'runners/stage9/process_identity.py',
                  w.REPO/'runners/stage14/common.py',w.b.D/'REGISTRATION.json',
                  w.b.D/'GPT_PREFLIGHT_REVIEW.md',w.b.D/'FORMS.json',*card.FILES])
    return {f.resolve().relative_to(w.REPO).as_posix():sha(f) for f in files}


def review(card):
    need(__debug__ and marker.fixture(),'Fixture')
    plan=card.plan()
    need(plan['total']>0 and plan['total']==len(PARTS)*card.PER,'Plan size')
    return dict(unit=card.UNIT,pins=pins(card),threads=1,gpu=False,shards=5,
                plan=plan,host='W',python=sys.version,human_fold=False,
                release=False,ceiling=None,deadline=None,stop_ladder=None)


def verify(card,key):
    need(sha(card.PIN)==key and review(card)==read(card.PIN),'Review drift')


def child(card,part,key):
    name,folder,out=place(card,part)
    start=read(out/'START.json')
    need(start['review']==key and live(start['native']) and start['native']==read(folder/'LAUNCH.json')['native']
         and any(f.name==start['slot'] and read(f)['native']==start['native'] and
                 read(f)['attempt_root']==str(out) for f in w.q.R.lease_paths()),'Lease')
    w.q.apply_profile()
    verify(card,key)
    context=card.load()
    from threadpoolctl import threadpool_info
    need(all(x['num_threads']==1 for x in threadpool_info()),'Thread limits')
    w.freeze(out/'PROFILE.json',dict(native=w.native_identity(),at=w.now(),threads=1,gpu=False))

    def progress(done,**meta):
        w.check_stop()
        need(0<=done<=card.PER,'Progress')
        w.atomic(out/'SCAN.json',dict(at=w.now(),done=done,total=card.PER,
                                       phase='simulation' if done<card.PER else 'complete',**meta))
        if done>0 and done*20>=card.PER and not (out/'PREFIX.json').exists():
            w.freeze(out/'PREFIX.json',dict(at=w.now(),done=done,cpu=time.process_time(),review=key))
    progress(0)
    payload=card.compute(context,part,out,progress)
    need(all(x['num_threads']==1 for x in threadpool_info()),'Thread drift')
    verify(card,key)
    result=dict(unit='W18-'+name+'-bind',parent=card.UNIT,human_fold=False,release=False,
                review=key,part=part,payload=payload)
    need(payload==card.audit(part,out),'Checkpoint mismatch')
    w.freeze(out/'STRUCTURE.json',result)
    need(read(out/'STRUCTURE.json')==result,'Result drift')
    progress(card.PER)


def serve(card,part,key):
    UNIT,D,OUT = place(card,part)
    verify(card,key)
    me = w.native_identity()
    w.freeze(D/'LAUNCH.json',dict(native=me,at=w.now(),review=key))
    lease = None
    try:
        while not lease:
            w.check_stop()
            if not w.prior():
                try:
                    lease = w.claim(OUT, UNIT, key)
                except w.q.R.AccountingReadError as e:
                    if OUT.exists() or not isinstance(e.__cause__, FileNotFoundError):
                        raise
            if not lease:
                w.atomic(D/'STATUS.json',dict(at=w.now(),phase='waiting',native=me,admitted=True))
                time.sleep(2)
        w.check_stop()
        verify(card,key)
        with w.q.K.measured_child(OUT,'execute',[sys.executable,'-B','-m',card.MOD,'child',part,key]) as proc:
            while proc.poll() is None:
                w.check_stop()
                s=w.q.old.resource_snapshot()
                w.require(s['disk_free_GiB']>=20 and s['ram_available_GiB']>=4 and
                          s['commit_headroom_GiB']>=6, 'Hardware floor')
                w.atomic(D/'STATUS.json',dict(at=w.now(),phase='bank',native=me,cpu=w.q.K.job_cpu(proc)))
                time.sleep(2)
            w.require(proc.poll()==0, 'Simulation worker exit')
        job=w.read(OUT/'EXECUTE_JOB_USAGE.json')
        w.require(job['exit_code']==0 and job['cpu_seconds']==job['measured_cpu_seconds']>0 and
                  job['includes_all_descendants_and_exited_processes'] is True and
                  not w.read(OUT/'STRUCTURE.json')['release'],'Receipt')
        w.atomic(D/'STATUS.json',dict(at=w.now(),phase='shard complete',native=me,cpu=job['cpu_seconds']))
        w.freeze(D/'EXIT.json',dict(at=w.now(),structure=w.filehash(OUT/'STRUCTURE.json'),
                 usage=w.filehash(OUT/'EXECUTE_JOB_USAGE.json'),review=key,status='COMPLETE',release=False))
    except Exception as exc:
        w.freeze(D/'FAILED.json',dict(at=w.now(),status='FAILED',reason=type(exc).__name__))
        raise
    finally:
        if lease:
            w.q.old.release_slot(*lease)




def aggregate(card,key):
    verify(card,key)
    records=[]
    pieces={}
    for p in PARTS:
        name,folder,out=place(card,p)
        rr=receipts.operational_exit(folder/'EXIT.json',out,card.PIN,folder,'W18-'+name+'-bind')
        need(rr['review']==key and not live(rr['owner']) and not live(rr['worker'])
             and not any(read(f)['native']==rr['owner'] for f in w.q.R.lease_paths()),'Live worker')
        data=read(out/'STRUCTURE.json')
        prefix=read(out/'PREFIX.json')
        need(card.PER>=prefix['done']>0 and prefix['review']==key and
             0<prefix['cpu']<=rr['cpu_seconds'] and read(out/'SCAN.json')['done']==card.PER,
             'Timing prefix')
        need(data['part']==p and data['parent']==card.UNIT and data['payload']==card.audit(p,out),
             'Bad output')
        pieces[p]=data['payload']
        records.append(rr)
    return dict(receipts=records,unit=card.UNIT,review=key,human_fold=False,release=False,
                cpu_seconds=sum(r['cpu_seconds'] for r in records),
                coverage=card.combine(pieces),gate_authority=False)


def launch(card,key):
    ROOT=card.ROOT
    w.check_stop()
    verify(card,key)
    need(not (ROOT/'LAUNCH.json').exists() and not any(place(card,p)[1].exists() for p in PARTS),
         'Prior run')
    me=w.native_identity()
    w.freeze(ROOT/'LAUNCH.json',dict(native=me,at=w.now(),review=key))
    jobs={}
    try:
        with ExitStack() as stack:
            for part in PARTS:
                w.check_stop()
                _,folder,_=place(card,part)
                folder.mkdir()
                files=[stack.enter_context(open(folder/f,'xb')) for f in ('launch.out','launch.err')]
                jobs[part]=subprocess.Popen([sys.executable,'-B','-m',card.MOD,'serve',part,key],
                    stdin=subprocess.DEVNULL,stdout=files[0],stderr=files[1],
                    creationflags=subprocess.CREATE_NO_WINDOW)
            while True:
                status={part:p.poll() for part,p in jobs.items()}
                h={part:dict(phase='launch',done=0) for part in PARTS}
                for part,code in status.items():
                    _,folder,out=place(card,part)
                    if code is not None and code!=0:
                        if not (folder/'FAILED.json').exists():
                            w.freeze(folder/'FAILED.json',dict(at=w.now(),exit=code,status='FAILED'))
                        h[part]['phase']='failed'
                    elif (out/'SCAN.json').exists():
                        h[part]=read(out/'SCAN.json')
                    elif (folder/'STATUS.json').exists():
                        h[part]['phase']=read(folder/'STATUS.json')['phase']
                w.atomic(ROOT/'STATUS.json',dict(at=w.now(),native=me,shards=h,exit=status))
                if None not in status.values():
                    break
                time.sleep(5)
            need(all(code==0 for code in status.values()),'Failed part')
            result=aggregate(card,key)
            marker.seal(ROOT/'BLOCK_DONE.json',result,key,len(PARTS))
    except Exception as exc:
        w.freeze(ROOT/'FAILED.json',dict(at=w.now(),status='FAILED',reason=type(exc).__name__))
        raise



def main(card,args):
    if args==['review']:
        record=review(card)
        card.fixture()
        need(record==review(card),'Inputs drifted')
        w.freeze(card.PIN,record)
        print(sha(card.PIN))
    elif len(args)==2 and args[0]=='launch':
        launch(card,args[1])
    elif len(args)==3 and args[0] in ('serve','child'):
        (serve if args[0]=='serve' else child)(card,*args[1:])
    elif len(args)==2 and args[0]=='verify':
        body=aggregate(card,args[1])
        saved=read(card.ROOT/'BLOCK_DONE.json')
        need(saved==dict(at=saved['at'],**marker.terminal(body,args[1],len(PARTS))),'Terminal')
        print(body['cpu_seconds'])
    else:
        raise SystemExit(2)
