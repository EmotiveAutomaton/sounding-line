"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from pathlib import Path
import zipfile
import pandas as pd
from .week20_controls import *
from .week20_controls import fixture as basics
from .week20_source import entries,pin,gate
from .week20_frames import ITEM,KEY
from .week20_timer import slope,FILES as TIMER
FILES=TIMER+['../../../results/phase_2_4_stage_15/WEEK20/BURST_CHECKS.json','week20_frames.py','week20_timer.py','../../../docs/design/stage-15/week20/LATENCY.md']
PEAK=4
HUMAN=True
N=1015341
def authorize():
    lock=admissible('rt')
    need(read(LOCAL.parents[1]/'BURST_CHECKS.json')['fixture'],'Preflight')
    result=completed('rt01')
    need(result['source']=='rt' and result['eligible'] and result['panels']==200,'Unqualified')
    records=[]
    for i,digest in enumerate(result['chunks']):
        p=LOCAL/'rt01/work'/f'{i*10:04}.json'
        need(sha(p)==digest,'Altered bank')
        records.extend(read(p))
    a,b,c,d,e=map(sum,zip(*records))
    need(len(records)==200 and a<=10 and b<=10 and a+b<=18 and c<=d<=e and d>=180,'Invalid gate')
    need(completed('timer01')['checks']['rt']['n']==N,'Source count')
    return True
def review(args):
    need(args==['rt'],'Scope')
    return dict(bind=admissible('rt'),source=entries('rt')[0]['sha256'],control=sha(LOCAL/'rt01/RESULT.json'))
def eligible(x,t,ipc):
    return (ipc==1)&((x>=1)&(x<=5)&(x==np.floor(x))).all(1)&((t>=100)&(t<=60000)).all(1)
def sample(ids,total=N,size=10000):
    picked=[]
    for j in range(10):
        ix=ids[(10*ids//total)==j]
        need(len(ix)>=size,'Insufficient clean stratum')
        picked.append(rng('rt','frame',j).choice(ix,size,replace=False))
    return np.concatenate(picked)
def fixture():
    n=2000;ids=np.arange(n)
    picked=sample(ids,n,125)
    x=np.full((n,50),3.);t=x*500
    t[:3,4]=[100,60000,0]
    ok=eligible(x,t,np.ones(n))
    return basics() and len(set(picked))==1250 and bool(ok[0]and ok[1] and not ok[2])
def execute(d,rec):
    src=pin(entries('rt')[0])
    # Only response, duration and single-submission flag. No demographics.
    timer=[t+'_E'for t in ITEM]
    retained=[]
    with zipfile.ZipFile(src)as z,z.open('IPIP-FFM-data-8Nov2018/data-final.csv')as f:
        columns=ITEM+timer+['IPC']
        seen=0
        for frame in pd.read_csv(f,sep='\t',usecols=columns,chunksize=20000):
            v=frame[columns].to_numpy(float)
            valid=eligible(v[:,:50],v[:,50:100],v[:,100])
            retained.append((np.flatnonzero(valid)+seen,v[valid,:100]))
            seen+=len(v);tick(d,'timer eligibility',seen)
    need(seen==N,'Count')
    ids=np.concatenate([x for x,_ in retained]);sel=sample(ids)
    # Single pooled form, including the excluded-complement check before fitting.
    universe=frozenset(range(N));group=frozenset(map(int,sel))
    need(history(universe,[],[group]),'Unsafe timer frame')
    idx=np.searchsorted(ids,sel)
    need(np.array_equal(ids[idx],sel),'Selection order')
    a=np.concatenate([v for _,v in retained])[idx]
    del retained
    x=a[:,:50]-3
    sign=np.array([1 if i in KEY[t]else -1 for t in KEY for i in range(1,11)])
    need(np.array_equal(np.abs(x*sign),abs(x)),'Direction invariance')
    score=slope(x,-np.log(a[:,50:]/1000.))
    need(np.isfinite(score).all() and len(score)==100000,'Person slopes')
    draws=np.zeros(2000)
    r=rng('rt','whole-bootstrap')
    for i in range(2000):
        draws[i]=score[(r.integers(10000,size=(10,10000))+np.arange(10)[:,None]*10000)].mean()
        if (i+1)%200==0:tick(d,'respondent bootstrap',i+1)
    interval=np.quantile(draws,[.025,.975])
    v=dict(n=len(score),estimate=float(score.mean()),lower=float(interval[0]),upper=float(interval[1]))
    with gate.support()as (_,second,selector):
        tab=[(1,'summary',[second.Entry(v,group)])]
        allowed=selector.choose(dict(fine=[],coarse=[],summary=tab),universe,[])
        direct,_=second.decide(tab,universe,[])
        need(direct==allowed and allowed['summary']==[v],'Release check')
    freeze(d/'CANDIDATE.json',v)
    return dict(source='rt',release=False,human_fold=True,draws=len(draws),candidate=sha(d/'CANDIDATE.json'),
                eligible_rows=len(ids),passes_form=True,requires='CHECK20')
