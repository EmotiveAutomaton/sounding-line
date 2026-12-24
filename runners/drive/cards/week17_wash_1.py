"""The joint drug and pupil comparison has a failed calibration. No human score.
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


def summarize(rows):
    require([(v['world'],v['dose'],v['panels']) for v in rows]==[
        ('arm',0,200),('pupil',0,200),('small',.15,200),('medium',.30,200),('large',.45,200)],
        'Changed artificial panel design')
    a,p,x,y,z=[t['calls'] for t in rows]
    require(all(type(k) is int and 0<=k<=200 for k in (a,p,x,y,z)),'Corrupt decision count')
    return [a<=10,p<=10,a+p<=18,x<=y<=z]


def fixture(u):
    require(u=='W17-WASH-1','Wrong case')
    def trial(values):
        return summarize([dict(world=k,dose=d,panels=200,calls=v) for k,d,v in
                          zip(('arm','pupil','small','medium','large'),(0,0,.15,.30,.45),values)])
    require(all(trial((8,10,3,4,4))) and trial((8,11,3,4,5))==[True,False,False,True]
            and trial((10,9,3,4,2))==[True,True,False,False],'Control boundaries')
    return dict(decisions=4,unscored=True,worlds=5)


def refusal():
    a=gate.audit('WASH-1')
    require(not a['passed'] and a['panels']==1000,'No valid refusal')
    table=read(w.completed('WASH-1-cal')/'RESULT.json')['rows']
    flags=summarize(table)
    require(not flags[1],'Pupil refusal not certified')
    roster=read(gate.authenticated('WASH-bind')[0]/'RESULT.json')['rows']
    support=[[v['source'],v['clusters'],v['records'],v['fold_hash']] for v in roster
             if v['source'] in ('Hauser','Urai')]
    require(len(support)==2 and min(t[1] for t in support)>=11,'Invalid bind')
    panel_map=[[r['world'],r['dose'],r['panels'],r['calls']] for r in table]
    return dict(lead='WASH-1',solver='primary',status='held',people=0,groups=0,
        membership=digest(support),fold_hash=digest([a['receipt'],panel_map,flags]),
        requirements=False,kind='closed'),panel_map


def assemble(u,d,token,replay=False):
    require(u=='W17-WASH-1' and not gate.barrier()['WASH-1']['passed'],'No refusal authority')
    summary,panels=refusal()
    check=dict(token=token,report=summary,panels=panels)
    f=d/'cell-refusal.json'
    if not replay:
        freeze(f,check)
    require(read(f)==check,'Changed refusal')
    return dict(unit=u,sample=1000,primary=summary,rows=panels,
                limit='Synthetic refusal only. Both human sources and all three between-arm contrasts remain unscored.')
