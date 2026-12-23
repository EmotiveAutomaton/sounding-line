"""How well does the group rank match one member?
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
import numpy as np
import pandas as pd

from . import week16_r46 as core
from .week15 import require
import pyarrow.parquet as pq

UNIT='ROOM-habermas'
LIMIT='Rank agreement describes shared preferences in complete rooms. The separate survey cannot establish that mediation caused consensus, prevented pressure or changed later behavior.'


def inputs(u):
    require(u=='W16-'+UNIT,'Wrong operator')
    return core.inputs(u)


RANK=('Peer mean-rank agreement','Single-peer agreement','Mean-rank minus single-peer agreement','Peer tie rate')
SURVEY=('Final consensus preferred','Preferred and no pressure','Reported change','Reported influence')
LABELS=RANK+SURVEY


def table(data,name,cols,n):
    p,=[v for v in data['habermas-machine-2024'] if v.name=='hm_all_'+name+'.parquet']
    a=pq.read_table(p,columns=cols,use_threads=False).to_pandas(use_threads=False)
    require(len(a)==n,'Table size')
    return a


def score(v):
    a=np.asarray(v,dtype=int)
    i,j=np.triu_indices(a.shape[1],1)
    dif=a[:,i]-a[:,j]
    peers=dif.sum(0)-dif
    matches=(np.sign(peers)*np.sign(dif)+1)/2
    single=((np.sign(dif).sum(0)-np.sign(dif))*np.sign(dif)/(len(a)-1)+1)/2
    ref=np.mean([(dif[k]*dif[l]>0).mean() for k in range(len(a)) for l in range(k)])
    require(np.isclose(single.mean(),ref),'Peer agreement check')
    return [matches.mean(),single.mean(),(matches-single).mean(),(peers==0).mean()]


def align(ids,ranks):
    if not 2<=len(ids)<=5 or any(not v for v in ids) or len(set(ids))!=len(ids):
        return None
    if sorted(ranks)!=list(range(len(ids))):
        return None
    return tuple(zip(*sorted(zip(ids,ranks,strict=True))))


def fixture(u):
    require(align(['b','a'],[1,0])==align(['a','b'],[0,1])
            and align(['b','a'],[-1,1]) is None and align(['b','b'],[1,0]) is None,'Slate check')
    require(np.allclose(score([[0,1]]*4),[1,1,0,0]),'Unity')
    require(np.allclose(score([[0,1]]*2+[[1,0]]),[1/3,1/3,0,2/3]),'Tie')
    require(np.allclose(score([[0,1]]*3+[[1,0]]),[.75,.5,.25,0]),'Majority')
    return dict(alignment=True,peer_exclusion=True,tie=True)


def ranks(data):
    cols=['round_id','iteration_id','worker_hash','question.id','metadata.participant_id',
          'rankings.candidate_ids','rankings.numerical_ranks','ratings.agreement']
    a=table(data,'candidate_comparisons',cols,39955)
    groups={}
    for rnd,it,worker,q,pid,ids,r,agree in a.itertuples(index=False,name=None):
        good=isinstance(worker,str) and len(worker)==64 and isinstance(q,str) and isinstance(pid,str)
        slate=align(ids,r) if good and len(agree)==len(ids) and 'MOCK' not in agree else None
        groups.setdefault((rnd,it),[]).append((worker,q,pid,slate))
    seen=set()
    rounds=set()
    values=[]
    for key in sorted(groups,key=lambda t:core.digest(['W16','habermas',*t])):
        part=groups[key]
        if key[0] in rounds or not 3<=len(part)<=5 or any(t[3] is None for t in part):
            continue
        workers,questions,pids,slates=zip(*part)
        if len(set(workers))!=len(part) or len(set(pids))!=len(part) or seen.intersection(workers):
            continue
        if len(set(questions))!=1 or len({t[0] for t in slates})!=1:
            continue
        values.append(score([t[1] for t in slates]))
        rounds.add(key[0])
        seen.update(workers)
    return core.averages('rank',values,RANK,len(seen))


def survey(data):
    cols=['worker_hash','best_expression','unwanted_pressure','view_change','own_influence']
    a=table(data,'round_survey_responses',cols,21608)
    m=a.worker_hash.str.len().eq(64)&a.best_expression.isin(['FINAL_CONSENSUS','OWN_OPINION'])
    a=a[m&a[cols[2:]].isin(['YES','NO']).all(axis=1)]
    f=a.best_expression.eq('FINAL_CONSENSUS')
    x=pd.DataFrame(dict(final=f,free=f&a.unwanted_pressure.eq('NO'),
                        change=a.view_change.eq('YES'),influence=a.own_influence.eq('YES')))
    return core.averages('survey',x.groupby(a.worker_hash).mean(),SURVEY,len(x))


def assemble(u,d,token,replay=False):
    return core.run(u,d,token,replay,{'rank':ranks,'survey':survey},LABELS,LIMIT)
