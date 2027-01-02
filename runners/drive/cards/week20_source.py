"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import json
import os
from pathlib import Path
from .week20_run import R, REPO, DESIGN, LOCAL, need, now, sha, read, atomic, freeze
from . import week18_disclosure as gate

BASE=['week20_run.py','week20_source.py','week18_disclosure.py',
      '../sealed/r48_forms.py','../sealed/week6-sm-science/independent_release.py','week6_sealed_support_v1.py']
PINS=read(DESIGN/'SOURCE_PINS.json')
def path(rel):
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT']).resolve(strict=True)
    assert os.name=='nt' and root.is_absolute()
    need(not any(x in str(rel).lower() for x in ('sapa-sd7sve','sapa-gu70ev','openesm-0057','pandora')),'Closed')
    p=(root/rel).resolve(strict=True)
    need(p.is_relative_to(root),'Outside archive')
    return p

def meta(k,name='SOURCE.json'):
    name=('v2/' if k=='a2' else '')+name
    p=path(R['sources'][k]+'/'+name)
    digest,n=PINS[k][name]
    need(p.stat().st_size==n and sha(p)==digest,'Source version changed')
    return read(p)

def pin(e):
    p=path(e['path'])
    need(p.stat().st_size==e['bytes'] and sha(p)==e['sha256'],'Input identity')
    return p

def entries(k):
    s=meta(k)
    need(s['status']=='held','Source status')
    rows=s['local_files']
    allow={'rt':('IPIP-FFM-data-8Nov2018.zip',),'ravdess':('Audio_Speech_',),
           'c2b':('selfw','peerw'),'c2':('Selection_Study_',),'a2':('features_v2_spectral16.csv',),
           'chess':('games_clock_termination_summary.parquet',)}
    if k.isdigit():rows=[e for e in rows if e['path'].endswith('_ts.tsv')]
    if k in allow:rows=[e for e in rows if Path(e['path']).name.startswith(allow[k])]
    need(rows and all(e['path'].startswith(R['sources'][k]+'/')for e in rows),'Out of scope')
    return rows

def tick(d,stage,n):
    atomic(d/'STEP.json',dict(at=now(),stage=stage,completed=int(n)))

def history(u,known,targets,coarse=False):
    u=frozenset(u)
    old=tuple(frozenset(x) for x in known)
    new=tuple(frozenset(x) for x in targets)
    if coarse and (len(new)!=2 or new[0]&new[1] or new[0]|new[1]!=u):return False
    if not gate.strict(u,old,new):return False
    with gate.support() as (base,second,selector):
        key='coarse' if coarse else 'summary'
        tab=[(1,key,[second.Entry(dict(n=len(t),estimate=0.,lower=0.,upper=0.),t) for t in new])]
        forms=dict(fine=[],coarse=[],summary=[])
        forms[key]=tab
        chosen=selector.choose(forms,u,old)
        direct,_=second.decide(tab,u,old)
        return chosen==direct and len(chosen.get(key,[]))==len(new)

def controls():
    u=set(range(50))
    return (history(u,[u],[u]) and history(u,[u],[set(range(11)),u-set(range(11))],True)
       and not history(u,[u],[set(range(10)),u-set(range(10))],True)
       and not history(u,[set(range(11))],[set(range(12)),u-set(range(12))],True)
       and not history(u,[],[set(range(22)),set(range(21,50))],True))

def completed(tag,name='RESULT.json'):
    d=LOCAL/tag
    terminal=read(d/'BLOCK_DONE.json')
    need(terminal['tag']==tag and terminal['result']==sha(d/'RESULT.json') and
         terminal['usage']==sha(d/'EXECUTE_JOB_USAGE.json') and terminal['review']==sha(d/'REVIEW.json')
         and read(d/'EXECUTE_JOB_USAGE.json')['exit_code']==0 and not (d/'FAILED.json').exists(),'Terminal')
    return read(d/name)
