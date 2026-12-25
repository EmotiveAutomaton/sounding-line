"""Local DERIVE-2 comparison of paired room, session, diary and call fits.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, mismatched lexical and
voice holdouts bias gain in the positive direction. Under the alternative,
merging different horizons can conceal a real short-lived gain. Compare only
on the same clock, rival, and complete whole-group assignments.
Verdict bands per arm, exhaustive: refuse altered receipts. Exclude held terms,
including zero-width intervals. Rank the remaining terms descriptively.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,filehash,freeze,atomic,now
from .week15 import digest,require
from . import week17_comparisons as base,week17_dyad_forecast as dyad,week17_modal_signal as fusion
from . import week17_room_forecast as rooms,week17_room_signal as both,week17_turn_endpoint as lag
from . import week17_panel_series as diary,week17_observed_fit as fit
from . import week17_call_control as private
w,auth=base.w,base.auth
PARENTS=base.PARENTS
MEMORY,FORECAST=2,150
DOC=w.DESIGN/'SECOND_COMPARISONS.md'
ARMS={'dyad':[(dyad,'cell-forecast.json'),(fusion,'cell-modal-fit.json')],
      'room':[(rooms,'cell-forecast.json'),(both,'cell-jointfit.json')],
      'delay':[(lag,'cell-delay-forecast.json')],
      'diary':[(diary,'cell-episodes.json')],'call':[(fit,'cell-observed.json')]}
GRID={'W17-DERIVE-2-second-'+k:k for k in ARMS}
UNITS=list(GRID)


def inputs(u):
    paths=[DOC,REPO/'tools/week17_comparison_slots.py',REPO/'tests/test_week17_meeting_board.py',
           Path(base.__file__),Path(auth.__file__),Path(private.__file__),private.graph.CUSTODY]
    for op,name in ARMS[GRID[u]]:
        paths.append(Path(op.__file__))
        for v in op.UNITS:
            folder=auth.engineering(v)
            paths.extend(folder/p for p in ('COMPLETE.json','COST.json','CHECKS.json',name))
    return paths


def ready():
    private.home()
    for code in PARENTS:
        base.gate.authenticated(code)
    for u in UNITS:
        require(all(p.is_file() for p in inputs(u)),'Missing saved contribution')


def saved(op,name):
    for u in op.UNITS:
        d=auth.engineering(u)
        row=read(d/name)
        v=next(row[k] for k in ('checkpoint','data','record') if k in row)
        require(row['review']==read(d/'COMPLETE.json')['review'] and row['unit']==u and
                digest(v)==row['sha'],'Bad contribution')
        yield u,row,v


def paired(r,add):
    require(len(r)==len(add)>0,'Coverage changed')
    lookup={t['group']:t for t in add}
    require(len(lookup)==len(add) and set(lookup)=={v['group'] for v in r},'Different groups')
    output=[]
    for p in r:
        t=lookup[p['group']]
        require(t['n']==p['n'] and len(t['gain'])==2 and
                np.isclose(t['gain'][0],p['gain'][0],rtol=1.e-10,atol=1.e-12),'Unpaired rival')
        output.append(dict(p,gain=p['gain']+[t['gain'][1]]))
    return output


def conversations(k):
    grids=[]
    for op,name in ARMS[k]:
        parts={}
        for u,row,v in saved(op,name):
            key=op.GRID[u]
            if op is rooms:
                val,methods=v['result'],v['methods']
            else:
                val,methods=v,row['method' if op is both else 'methods']
            parts[key]=(methods,val)
        grids.append(parts)
    old,extra=grids
    require(old.keys()==extra.keys(),'Different clock grid')
    answer={}
    for i,arm in enumerate(sorted(set(key[:-1] for key in old))):
        name='-'.join(map(str,arm))
        ids=[(*arm,j) for j in range(4)]
        base_methods=old[ids[0]][0]
        require(all(old[q][0]==base_methods for q in ids) and 15 not in base_methods,'Method drift')
        if any('hold' in old[q][1] for q in ids):
            answer[name]=dict(hold='Missing reference partition')
            continue
        shared=all(extra[q][0]==[15] and 'hold' not in extra[q][1] for q in ids)
        rows=[]
        for key in ids:
            origin=old[key][1]['rooms']
            rows.extend(paired(origin,extra[key][1]['rooms']) if shared else origin)
        keys=[(v['group'],) for v in rows]
        n=[v['n'] for v in rows]
        sums=[np.asarray(v['gain'])*v['n'] for v in rows]
        answer[name]=base.aggregate(keys,n,sums,base_methods+([15] if shared else []),
                  17182610+10*int(k=='room')+i,equal=k=='room')
        answer[name]['paired_modal']=shared
    return answer


def unpack(measures,methods,fields):
    n=len(methods)
    require(n and len(measures)==2*n,'Pair count')
    keep=[i for i in range(n) if all('hold' not in measures[j] and
          not measures[j].get('withheld') for j in [i,n+i])]
    if not keep:
        return dict(hold='No estimable comparison')
    args=[[measures[i][tag] for i in keep+[j+n for j in keep]] for tag in fields]
    result=base.comparison([methods[j] for j in keep],*args)
    result['omitted']=[methods[i] for i in range(n) if i not in keep]
    return result


def compute(k):
    if k in ('room','dyad'):
        return conversations(k)
    op,name=ARMS[k][0]
    a=list(saved(op,name))
    if k=='call':
        (_,_,rec),=a
        require(not rec['release'],'Private disposition')
        return {h:(dict(hold='Insufficient coverage') if 'hold' in r else
                   unpack(r['paired'],rec['methods'][h],['side','lo','hi'])) for h,r in rec['data'].items()}
    answer={}
    if k=='delay':
        for i,role in enumerate(sorted(set(v['role'] for u,r,v in a))):
            items=[v for u,r,v in a if v['role']==role]
            meta=items[0]['meta']
            require(sorted(v['fold'] for v in items)==list(range(4)) and all(v['meta']==meta for v in items),
                    'Fold inconsistency')
            if not meta['methods']:
                answer[role]=dict(hold='No eligible method')
                continue
            rows=[t for v in items for t in v['rows']]
            require(sum(t['n'] for t in rows)==meta['schedule']['origins'],'Missing turn')
            answer[role]=base.aggregate([(t['group'],) for t in rows],[t['n'] for t in rows],
                [t['totals'] for t in rows],meta['methods'],17182630+i)
        return answer
    for u,r,v in a:
        for i,entry in enumerate(v['rows']):
            prefix=u+'-'+str(i)
            if 'hold' in entry:
                answer[prefix]=dict(hold=entry['hold'])
                continue
            require(entry['people']>=11 and entry['draws']==2000,'Diary support')
            t=entry['rows']
            for h in sorted({x.split('/')[0] for x in t if x.endswith('/axes')}):
                methods=sorted(int(x.split('/')[1][1:]) for x in t if x.startswith(h+'/') and x.endswith('/axes'))
                answers=[t[f'{h}/M{j}/{r}'] for r in ('drift','axes') for j in methods]
                answer[prefix+'-history-'+h]=unpack(answers,methods,['mean','low','high'])
    return answer


def fixture(u):
    x=[dict(n=2,group=0,gain=[.1,.22])]
    y=[dict(n=2,group=0,gain=[.1,.3])]
    require(paired(x,y)[0]['gain']==[.1,.22,.3],'Join')
    return dict(arm=GRID[u],release=False)


def assemble(u,d,token,replay=False):
    private.home()
    p=d/'cell-board.json'
    if not replay:
        atomic(d/'WORK.json',dict(at=now(),stage='Reaggregation'))
        a=compute(GRID[u])
        require(a and a==compute(GRID[u]),'Summary replay')
        freeze(p,dict(unit=u,review=token,data=a,sha=digest(a),release=False))
    r=read(p)
    require(not r['release'] and r['unit']==u and r['review']==token and digest(r['data'])==r['sha'],'Replay')
    return dict(unit=u,sample=len(r['data']),rows=[dict(replayed=True,release=False)],
                limit='Local paired summaries with separate clocks and no winner across unmatched scopes.')
