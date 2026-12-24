"""Rebuild the sixth protected disposition from saved synthetic call bits only.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from pathlib import Path
from runners.stage14.common import freeze,read,filehash
from .week15 import require,digest
from . import week17 as w,week17_gate as gate


def inputs(u):
    return gate.protocol()+[w.DESIGN/'WASH_CONTROL.md',w.REPO/'tools/week17_pairs.py',
             w.REPO/'tools/week17_refusals.py',Path(gate.__file__)]+[
             w.completed('WASH-bind')/(f+'.json') for f in ('COMPLETE','RESULT','CHECKS','COST')]


LAYOUT=(('arm',0),('pupil',0),('small',.15),('medium',.30),('large',.45))


def decisions(counts):
    require(len(counts)==5 and all(isinstance(t,int) and 0<=t<=200 for t in counts),'Count range')
    return [counts[0]<11,counts[1]<11,sum(counts[:2])<19,counts[2:]==sorted(counts[2:])]


def tally(parts):
    next_index=0
    total=0
    for start,bits in parts:
        require(start==next_index and len(bits)=={0:1,1:9}.get(start,10),'Broken panel sequence')
        require(all(type(t) is bool for t in bits),'Missing binary call')
        next_index+=len(bits)
        total+=bits.count(True)
    require(next_index==200,'Incomplete world')
    return total


def fixture(u):
    require(u=='W17-CHECK17-WASH-1','Unregistered check')
    t=[(0,[True]),(1,[True]*9)]+[(j,[False]*10) for j in range(10,200,10)]
    require(tally(t)==10 and decisions([9,10,12,13,15])==[True,True,False,True] and
            decisions([10,8,1,1,1])==[True]*4 and not decisions([7,11,10,10,5])[1],'Threshold error')
    for broken in (t[:-1],t+t[-1:],t[:1]+t[2:],[(0,[1])]+t[1:]):
        try:
            tally(broken)
        except ValueError:
            continue
        raise ValueError('Invalid test accepted')
    return dict(rejected=4,worlds=len(LAYOUT),raw_human_reads=0)


def verify():
    directory=w.completed('WASH-1-cal')
    admission=read(directory/'COMPLETE.json')['review']
    files=read(directory/'CHECKS.json')['files']
    observed=set()
    matrix=[]
    for name,amount in LAYOUT:
        pieces=[]
        for p in sorted(directory.glob('cell-'+name+'-*.json')):
            require(files.get(p.name)==filehash(p),'Synthetic shard integrity')
            obj=read(p)
            require(obj['unit']=='W17-WASH-1-cal' and obj['label']==name and obj['dose']==amount
              and obj['token']==admission and p.name==f"cell-{name}-{obj['start']:03d}.json"
              and digest(obj['tests'])==obj['simulation_sha256'],'Changed panel')
            pieces.append((obj['start'],[r['call'] for r in obj['tests']]))
            observed.add(p.name)
        matrix.append([name,amount,200,tally(pieces)])
    require(set(files)==observed,'Spurious checkpoint')
    result=decisions([r[-1] for r in matrix])
    require(result[1] is False,'No qualifying refusal')
    bind=read(w.completed('WASH-bind')/'RESULT.json')
    selected={}
    for x in bind['rows']:
        if x['source'] in {'Urai','Hauser'}:
            require(x['source'] not in selected and x['clusters']>10,'Invalid population')
            selected[x['source']]=[x[f] for f in ['source','clusters','records','fold_hash']]
    people=digest([selected['Hauser'],selected['Urai']])
    proof=digest([filehash(directory/'COMPLETE.json'),matrix,result])
    return dict(lead='WASH-1',solver='independent',status='held',people=0,groups=0,
                membership=people,fold_hash=proof,requirements=False,kind='closed'),matrix


def assemble(u,d,token,replay=False):
    require(u=='W17-CHECK17-WASH-1','Wrong study')
    for name in w.CALS:
        w.completed(name)
    status,matrix=verify()
    f=d/'cell-audit.json'
    record=dict(review=token,reconstruction=matrix,primary=status)
    if not replay:
        freeze(f,record)
    require(read(f)==record,'Inconsistent recount')
    return dict(unit=u,sample=sum(r[2] for r in matrix),rows=matrix,primary=status,
                limit='Verification of failed synthetic control only. No human data analysis or effect interval.')
