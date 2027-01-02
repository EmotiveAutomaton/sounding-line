"""Week 21 archive intake monitor. No evaluation, transfers or owner timers.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
import subprocess
import sys
import time
from pathlib import Path
from . import week21_run as run
from . import week21_bind as bind
from .week21_run import R, LOCAL, STATE, native_identity, is_same_live_process, now, atomic, freeze, read, sha, need

ROOT=LOCAL.parent/'r51'
WATCH=ROOT/'PLAN.json'
BRIDGE=run.STAGE.parent/'WEEK20/private/spark/geometry02/handoff01'

def select(ready):
    need(ready['commission']=='DC-20261230-R51','Commission')
    for key,slug in R['conditional'].items():
        if ready['dispositions'].get(slug)=='promoted' and slug in ready['entries']:
            yield key, ready['entries'][slug]

def status():
    return read(bind.prior.path(bind.HANDOFF+'/READY.json'))

def fixture():
    k='life';v=R['conditional'][k]
    a=dict(commission='DC-20261230-R51',dispositions={v:'pending'},entries={v:{}})
    assert list(select(a))==[]
    a['dispositions'][v]='promoted'
    return list(select(a))==[(k,{})] and bind.fixture()

def active():
    h=BRIDGE/'HEALTH.json'
    if h.exists() and is_same_live_process(read(h)['native_owner']):return True
    for f in LOCAL.glob('*/OWNER.json'):
        if not (f.parent/'BLOCK_DONE.json').exists() and not (f.parent/'FAILED.json').exists() and is_same_live_process(read(f)['native']):
            return True
    return False

def loop(digest):
    freeze(ROOT/'OWNER.json',dict(at=now(),native=native_identity(),digest=digest))
    plan=read(WATCH)
    try:
        while True:
            need(digest==sha(WATCH) and plan['pins']==run.pins(bind) and plan['monitor']==sha(Path(__file__)),'Pin change')
            if run.q.stopped() or (LOCAL/'STOP').exists():break
            ready=status()
            states={}
            for k,entry in select(ready):
                tag='bind-'+k;d=LOCAL/tag
                if d.exists():
                    need(read(d/'REVIEW.json')['parameters']['entry']==entry,'Promotion changed')
                    states[k]='verified' if (d/'BLOCK_DONE.json').exists() else ('failed' if (d/'FAILED.json').exists() else 'queued')
                    continue
                st=read(bind.prior.pin(entry['status']))
                if st['status']!='promoted' or not st['ready']:continue
                if run.q.width()!=5:continue
                run.prepare(tag,'bind',[k])
                run.launch(tag)
                states[k]='submitted'
            atomic(ROOT/'HEALTH.json',dict(at=now(),admissions=states,dispositions=ready['dispositions']))
            if all(v in ('verified','failed') for v in states.values()) and (
                    all(v not in ('pending','in_progress') for v in ready['dispositions'].values()) or not active()):break
            time.sleep(90)
        freeze(ROOT/'DONE.json',dict(at=now(),review=digest))
    except BaseException as exc:
        freeze(ROOT/'FAILED.json',dict(at=now(),review=digest,reason=type(exc).__name__))
        raise

def start():
    run.validate()
    need(fixture() and not ROOT.exists() and active(),'Start conditions')
    ROOT.mkdir()
    freeze(WATCH,dict(at=now(),fixture=True,pins=run.pins(bind),monitor=sha(Path(__file__)),human_fold=False))
    with (ROOT/'monitor.log').open('xb') as log:
        child=subprocess.Popen([sys.executable,'-B','-m',run.MOD+'promotions',sha(WATCH)],cwd=run.REPO,
                      stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
                      creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
    return child.pid

if __name__=='__main__':loop(sys.argv[1])
