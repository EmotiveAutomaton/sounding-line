"""DERIVE-2. Require both unmasked and observation-matched controls before the sensitivity fit.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: Failure direction: the null can spuriously gain from observing both participants.
The alternative can attenuate if useful measurements drop out. Require both nested controls,
identical held rows and a paired component bootstrap. No complete-data reinterpretation.
Verdict bands per arm, exhaustive: reject changed or incomplete control banks. Hold a horizon
on any scale failure, withhold a null failure, retain other estimates as private descriptions.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,atomic,now,read,freeze,filehash
from .week15 import require,digest
from . import week17_observed_bank as op
from tools import week17_observed_slots as slots, week17_dyad_review as prior

w,c,signal=op.w,op.c,op.signal
PARENTS=op.PARENTS
MEMORY,FORECAST=5,300
UNITS=['W17-DERIVE-2-observed-fit']
DOC=w.DESIGN/'CALL_OBSERVED_FIT.md'
FIELDS=('mean','equal')


def sources():
    return op.inputs(op.UNITS[0])+[Path(x.__file__) for x in (op,prior,prior.hand,prior.old)]+[
            DOC,REPO/'tests/test_week17_observed_fit.py',REPO/'tools/week17_observed_successor.py']


def folder():
    return w.STATE/'blocks'/read(w.RAW/op.UNITS[0]/'RESERVATION.json')['block']


def record():
    return w.STATE/'inspections'/('observed-verified-'+folder().name+'.json')


def inputs(u):
    require(u in UNITS,'Unknown sensitivity')
    return sources()+[record(),folder()/'BLOCK_DONE.json',folder()/'PLAN.json']+[
            w.RAW/unit/file for unit in op.UNITS for file in
            ['RESERVATION.json','COST.json','RESULT.json','CHECKS.json','COMPLETE.json']]


def summarize(parts,earlier,prefix):
    require(len(parts)==len(op.UNITS)==5 and all(len(t)==len(op.GRID)==20 for t in parts),
            'Missing partition')
    keep={h:list(earlier[str(h)]) for h in (1,5)}
    lookup={}
    for j,(h,label,dose) in enumerate(op.GRID):
        rows=[b[j] for b in parts]
        tag=label.split('-')[1]
        require(all((r['h'],r['label'],r['dose'],r['n'])==(h,label,dose,40) and
                    0<=r['held']<=40 for r in rows),'Grid mismatch')
        keys=[r['prefix'] for r in rows]
        require(len(set(keys))==5 and keys==prefix[j],'Unpaired or repeated prefix')
        if any(r['held'] for r in rows):
            keep[h]=[]
        for field in FIELDS:
            a=np.array([r[field]['calls'] for r in rows])
            z=np.array([r[field]['total'] for r in rows])
            require(a.shape==(5,len(c.METHODS)) and a.dtype.kind in 'iu' and (a>=0).all()
                    and (a<=np.array([40-r['held'] for r in rows])[:,None]).all()
                    and z.shape==(5,len(c.METHODS)+1) and np.isfinite(z).all(),'Control values')
            if tag in ('axes','smooth'):
                keep[h]=[k for k,v in zip(c.METHODS,a.sum(0),strict=True) if v<=10 and k in keep[h]]
            elif not any(r['held'] for r in rows):
                lookup[h,tag,dose,field]=z.sum(0)[1:]/200
    diagnostics={}
    for tag in ('k4','k8','k10','k14'):
        diagnostics[tag]={}
        for field in FIELDS:
            if all((h,tag,z,field) in lookup for h in (1,5) for z in (.35,.85)):
                a=np.array([[lookup[h,tag,z,field] for z in (.35,.85)] for h in (1,5)])
                diagnostics[tag][field]=dict(high_minus_low=(a[:,1]-a[:,0]).tolist(),
                                             late_minus_early=(a[1]-a[0]).tolist())
            else:
                diagnostics[tag][field]=dict(hold='Missing planted support')
    return dict(eligible={str(k):v for k,v in keep.items()},diagnostics=diagnostics,release=False)


def original():
    pairs=[]
    for u in c.GRID:
        d=w.RAW/u
        result=read(d/'RESULT.json')['rows'][0]
        values=[r['prefix'] for k in range(0,200,5) for r in read(d/f'cell-call-{k:03d}.json')['data']]
        require(len(set(values))==len(values)==200 and digest(values)==result['histories'],'Changed seeds')
        pairs.append([digest(values[i:i+40]) for i in range(0,200,40)])
    return pairs


def inspect():
    c.home()
    slots.register('observed_bank')
    earlier=op.ready()
    evidence=prior.verify(op)
    parts=[]
    for unit in op.UNITS:
        d=w.RAW/unit
        r=read(d/'RESERVATION.json')
        require(r['block']==folder().name,'Mixed parent')
        slots.b.validate(r['review'])
        actual=op.assemble(unit,d,r['review']['hash'],replay=True)
        require(actual==read(d/'RESULT.json'),'Panel replay')
        parts.append(actual['rows'])
    return dict(block=folder().name,terminal=filehash(folder()/'BLOCK_DONE.json'),evidence=evidence,
                review=filehash(Path(__file__)),**summarize(parts,earlier,original()))


def ready():
    data=inspect()
    require(data==read(record()) and any(data['eligible'].values()),'No qualified fit')


def forecast(x,ids,keep,tick):
    require(x.shape==(len(ids),21,4) and np.isin(x[:,:,3],[0.,1.]).all()
            and not np.isinf(x).any() and set(keep)=={'1','5'},'Support')
    results={}
    for h in (1,5):
        methods=keep[str(h)]
        require(methods==[j for j in c.METHODS if j in methods],'Order changed')
        if not methods:
            results[str(h)]=dict(hold='No eligible method')
            continue
        src=c.pack(x[:,:16],x[:,15+h])
        rows=[op.estimate(src,ids,f,methods,lambda j:tick(h,f,j)) for f in range(5)]
        results[str(h)]=signal.reduce_folds(rows,ids,methods)
    return results


def fixture(u):
    require(u in UNITS,'Unknown fit')
    op.fixture(op.UNITS[0])
    ids=np.repeat(np.arange(50),4)[:,None]
    data=c.generate(ids,'dialog1-k8-low',.35,10)
    data[:,:,3]=(data[:,:,3]>.01)
    data[::4,::2,0]=np.nan
    out=forecast(data,ids,{'1':[c.METHODS[0]],'5':[]},lambda *x:None)
    require('hold' in out['5'] and len(out['1']['paired'])==2,'Paired result')
    return dict(sides=200,groups=50,passes=2,release=False)


def compute(d):
    c.home()
    ids=c.layout()
    keep=read(record())['eligible']
    x,charged=op.measure(ids)
    def tick(h,f,j):
        atomic(d/'WORK.json',dict(at=now(),horizon=h,outer=f,inner=j))
    return dict(data=forecast(x,ids,keep,tick),charged=charged,methods=keep,release=False)


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Invalid forecast')
    path=d/'cell-observed.json'
    if not replay:
        a=compute(d)
        require(compute(d)==a,'Private paired replay differed')
        freeze(path,dict(unit=u,review=token,sha=digest(a),checkpoint=a))
    cell=read(path)
    v=cell['checkpoint']
    require(cell['unit']==u and cell['review']==token and digest(v)==cell['sha']
            and not v['release'] and 0<2*v['charged']<=c.graph.sealed.MAX_READ_BYTES
            and v['methods']==read(record())['eligible'],'Changed private checkpoint')
    return dict(unit=u,sample=1,rows=[dict(release=False,passes=2,charged=2*v['charged'])],
                limit='Conditional description only. Original complete-data hold stands. No public cells.')
