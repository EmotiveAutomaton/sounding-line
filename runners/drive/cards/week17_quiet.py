"""Qualify joint acoustic coverage of ICSI word gaps before contextual analysis.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a missing microphone can increase
apparent quiet. Under the alternative, rounding edges can lower measured coverage.
Test shifted onsets, a competing signal, a flat channel and clipped observations.
Verdict bands per arm, exhaustive: reject drift or disagreement. Preserve short
and uncovered measurements separately. No gap is certified as a matched control.
"""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from runners.stage14.common import REPO, read, now, filehash, freeze, atomic
from .week15 import require, digest
from . import week17 as w, week17_activity as activity, week17_dialogue as dialogue
from . import week17_quiet_grid as grid, week17_pointers as ptr

PARENTS=activity.PARENTS
UNITS=['W17-ICSI-quiet-'+str(n) for n in range(1,6)]
PRIOR=[('1798136072765923300','ea09b4a9c6b73ee8922110b4f836e86459fb64dd90a7ea7ea4d725e2cce5b1c1',activity),
       ('1798137454647020900','8cc9a5e282bd2c9f78bbc2f5ea9e6db2bded1be7962177d1c2d4a7c2a68547c6',dialogue)]


def previous():
    files=[]
    for key,sha,op in PRIOR:
        folder=w.STATE/'blocks'/key
        plan=read(folder/'PLAN.json')
        end=read(folder/'BLOCK_DONE.json')
        require(digest(plan['items'])==plan['approval']==sha and end['plan']==filehash(folder/'PLAN.json')
                and end['states']==dict.fromkeys(op.UNITS,'complete'),'Incomplete prerequisite')
        files.extend([folder/'PLAN.json',folder/'BLOCK_DONE.json'])
        for item in plan['items']:
            if op is dialogue and item['unit']!=op.UNITS[1]:
                continue
            d=w.RAW/item['attempt']
            signed=w.STATE/'reviews'/item['review']
            term=read(d/'COMPLETE.json')
            require(term['review']==filehash(signed)==item['hash'] and term['verified']
                    and read(d/'RESERVATION.json')['review']==item,'Prerequisite identity')
            for k in ('checks','cost','result'):
                require(filehash(d/(k.upper()+'.json'))==term[k+'_sha256'],'Changed terminal')
            cells=read(d/'CHECKS.json')['files']
            require(cells=={p.name:filehash(p) for p in d.glob('cell-*.json')},'Changed checkpoint')
            require(op.assemble(item['unit'],d,item['hash'],True)==read(d/'RESULT.json'),'Replay')
            files.append(signed)
            files.extend(d/name for name in (*cells,'COST.json','RESULT.json','CHECKS.json','COMPLETE.json',
                                             'EXECUTE_JOB_USAGE.json','RESERVATION.json','WORK.json'))
    return files


def original():
    activity.original()
    dialogue.original()
    previous()


def inputs(u):
    require(u in UNITS,'Unknown group')
    return [*previous(),*activity.inputs(activity.UNITS[UNITS.index(u)]),
            *dialogue.inputs(dialogue.UNITS[1]),Path(activity.__file__),Path(dialogue.__file__),
            Path(ptr.__file__),Path(grid.__file__),w.DESIGN/'ICSI_JOINT_SUPPORT.md',
            w.DESIGN/'MEETING_SUPPORT.md',REPO/'tools/week17_quiet.py',REPO/'tests/test_week17_quiet.py']


def fixture(u):
    require(u in UNITS,'Source unavailable')
    a=np.ones(8000,dtype='<i2')
    a[:320]=15000
    b=a.copy()
    b[4000:4050]=28000
    q=grid.quiet(a,8000)
    r=grid.quiet(b,8000)
    require(q.any() and not grid.quiet(a*0,8000).any(),'Quiet or dropout')
    stats=grid.qualify(grid.combine(q,r),[q,r],[(.115,.265),(.23,.379999),(.4,.6),(.9,1.05)])
    require(stats==dict(gaps=3,covered=2,low=1),'Coverage gate')
    return dict(check=dict(stats),release=False)


def measure(u,d):
    original()
    rooms,partition=activity.layout()
    group=partition[UNITS.index(u)]
    totals=Counter(rooms=0,decoded=0,gaps=0,covered=0,low=0)
    with ZipFile(activity.ch.CORE) as z:
        speakers=activity.ch.sources.speakers(z,False)
        for room in group:
            joint=None
            channels=[]
            gaps=[]
            for track,path,item,clock in rooms[room]:
                samples,hz=activity.cc.native.decode_sphere(path,item,activity.cc.DECODER)
                require((len(samples),hz)==clock,'Changed native clock')
                state=grid.quiet(samples,hz)
                del samples
                channels.append(state)
                joint=grid.combine(joint,state)
                person=speakers[tuple(Path(track).name.split('.')[:2])]
                gaps.extend(grid.candidates(z,track,person))
                totals['decoded']+=1
                atomic(d/'WORK.json',dict(at=now(),reviewed=totals['decoded'],meetings=totals['rooms']))
            require(len(channels)==len(rooms[room]),'Partial room')
            totals.update(grid.qualify(joint,channels,gaps))
            totals['rooms']+=1
    ref=read(w.RAW/activity.UNITS[UNITS.index(u)]/'cell-activity.json')['data']
    require(ref['group']==digest(group) and ref['partition']==digest(partition) and
            all(totals[k]==ref['counts'][k] for k in ('rooms','decoded')),'Source partition changed')
    return dict(counts=dict(totals),group=digest(group),partition=digest(partition))


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Unknown group')
    p=d/'cell-quiet.json'
    if not replay:
        data=measure(u,d)
        freeze(p,dict(unit=u,token=token,data=data,seal=digest(data),public=False))
    row=read(p)
    data=row['data']
    counts=data['counts']
    require(row['unit']==u and row['token']==token and not row['public'] and row['seal']==digest(data)
            and set(counts)=={'rooms','decoded','gaps','covered','low'}
            and 0<counts['rooms']*2<=counts['decoded']<=333 and counts['gaps']>0
            and 0<=counts['low']<=counts['covered']<=counts['gaps'],'Invalid support receipt')
    return dict(unit=u,sample=counts['decoded'],rows=[dict(checked=True,release=False)],
                limit='Joint low energy on the original clock only. No human contrast, classified silence or release.')
