"""Registered PERSON-1 input layout, test populations and checkpoint protocol.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, training leakage can create a false
positive. Under the alternative, a broken join or an omitted cluster can hide a gain
in either direction. Verify support, fold separation, control decisions and replay.
Verdict bands per arm, exhaustive: hold an invalid control, mark inadequate support,
otherwise require independent agreement and the six-place Holm check before a reading.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read, freeze
from . import week17 as w, week17_gate as gate, week17_bind as bind
from .week15 import digest, require

KEY='PERSON-1'
ASPECT='intel indust volatil enthus compass open order withdraw assert polite'.split()
SAPA='intel industry volatile enthus comp open order withdraw assert polite'.split()
SOURCES=['sapa-sd7sve','sapa-gu70ev']
# Signed pairs within Big Five domain in weight, sister, third order.
ITEMS=[(-10,25),(-8,23),(-14,29),(-1,16),(2,-17),
       (5,-20),(-3,18),(4,-19),(6,-21),(-7,22),
       (15,-30),(13,-28),(9,-24),(11,-26),(12,-27)]
ITEMCOL=['bfi2s_'+str(i) for i in range(1,31)]
POMP=[k+'_POMP' for k in 'GRO MAS AUT P ACC A PUR M REL R N'.split()]
FIELDS=ASPECT+POMP
OBS=['id','created_esm','interaction']
SOC='status_admired status_respected status_criticised status_ignored comfort int_success int_anxious'.split()
TASK='intellectual done overwhelmed motivated concentrated occup_success occup_anxious'.split()
ENDS=['occPrestige','occIncomeEst','education','relstatus','marstatus']
MODELS=['A','AB','B','C','D']
SEED=2026122304
PEN=(float('inf'),1000.,250.,50.,10.,1.)


def sources():
    return ([bind.one('sun-kaufman-smillie-bfas','*'+s+'.csv') for s in ('Sample1','Sample2','CombinedPOMP')]
        +[bind.one('openesm-0057',p) for p in ('*static.tsv','*ts.tsv')]
        +[bind.one(SOURCES[0],'superKey696.csv')]
        +[bind.one(k,'sapaTemp*.csv') for k in SOURCES]
        +[bind.one(k,'ItemInfo696.csv') for k in SOURCES]
        +[bind.one(k,'demographic codes.txt') for k in SOURCES])


def inputs():
    return [*gate.protocol(),Path(__file__),Path(bind.__file__),Path(gate.__file__),
            w.REPO/'tools/week17_pairs.py',w.REPO/'tools/week17_forward.py',
            w.DESIGN/'PERSON_1.md',*sources()]


def artificial():
    r=np.random.default_rng(820)
    x=r.normal(size=(120,10))
    c=r.normal(size=(120,5))
    y=(x[:,1]+2*c[:,2]*x[:,7]+.12*r.normal(size=120))[:,None]
    g=np.repeat(np.arange(40),5)
    a=np.repeat(r.normal(size=(40,15)),5,axis=0)
    u=r.normal(size=(200,5))
    t=np.maximum(0.,.65*a[:,1]+.8*u[:,2]*a[:,7]+r.normal(size=40)[g]*.4+r.normal(size=200)-.7)
    return (x,c,y,np.arange(120),np.arange(120)%5),(a,u,t[:,None],g,g%5)


def assemble(u,d,token,replay,solver,run):
    require(u=='W17-'+('CHECK17-' if solver=='independent' else '')+KEY,'Operator identity')
    decision=gate.barrier()[KEY]
    dest=d/'cell-person.json'
    if not replay:
        if not decision['passed']:
            # No reader is invoked in this branch. A failed calibration keeps its Holm position.
            rows=[dict(test=KEY,reason=s) for s in decision['reasons']]
            primary=dict(lead=KEY,solver=solver,status='held',people=0,groups=0,
                         membership=digest(decision),fold_hash=decision['receipt'],
                         kind='iterative',requirements=False)
        else:
            primary,rows=run()
        freeze(dest,dict(token=token,primary=primary,rows=rows,gate=decision,checksum=digest([primary,rows])))
    obj=read(dest)
    require(obj['gate']==decision and obj['token']==token and obj['primary']['solver']==solver and
            obj['checksum']==digest([obj['primary'],obj['rows']]),'PERSON checkpoint')
    return dict(unit=u,primary=obj['primary'],rows=obj['rows'],sample=obj['primary']['people'] or decision['panels'],
                limit=('Paired whole-person held scores. Trait and occupation associations are observational.'
                       if decision['passed'] else 'Synthetic gate failed. No human outcome was scored.'))

# Source labels, in codebook order. Occupational variables are bins.
CODES=[
    'lessThan30 30to35 35to40 40to45 45to50 50to55 55to60 60to65 65to70 moreThan70'.split(),
    'lessThan20k 20to30k 30to40k 40to50k 50to60k 60to70k 70to80k 80to90k 90to100k moreThan100k'.split(),
    'less12yrs HSgrad CurrentInUniv SomeCollege CollegeDegree InGradOrProSchool GradOrProDegree'.split(),
    ['notCommitted','committed'],['neverMarried','divOrWidow','married','domesticPrtnr']]


def response(k):
    return {label:(int(i>=2) if k==4 else i) for i,label in enumerate(CODES[k])}
