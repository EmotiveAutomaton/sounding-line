"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Only fresh synthetic panels. Original local or Spark observations stay in place."""
from .week19_run import read,sha,LOCAL,STAGE,need,now,atomic,freeze,R,DESIGN
from . import week19_wash_exact as exact,week19_wash_direct as direct,week19_wash as wash
from . import week19_chess_cal as chess,week19_modes as modes,week19_model as model
from . import week19_wash_primary as original,week19_direct_primary as branch
from .week19_kernel import rng
from .week19_reconcile import local
import numpy as np
FILES=sorted(set(exact.FILES+direct.FILES+chess.FILES+modes.FILES+original.FILES+[
    'week19_model.py','week19_chess_cal.py','week19_modes.py','week19_direct_primary.py',
    'week19_wash_primary.py','week19_wash_direct.py','../../../docs/design/stage-15/week19/RESERVE_1.md']))
PEAK=4
HUMAN=False
PARENTS={'ami':'mode-support-ami','sd':'model-cal-sd','a1':'chess-cal-pace',
         'c1':'wash-local-c1','urai':'wash-local-urai','direct-c1':'wash-direct-cal-c1','direct-urai':'wash-direct-cal-urai'}
def dependencies(k):
    p=PARENTS[k]
    tag=LOCAL/p
    a=local(p)
    v=read(tag/'RESULT.json')
    if k in ('sd','ami','a1'):
        need(a['eligible'],'Control did not pass')
        prev=[a['control']]
        names=[k]
        spec=R['arms'][v['arm']]
    else:
        src=k.split('-')[-1]
        spec=R['arms']['WASH-1-'+src]
        if k in ('c1','urai'):
            need(original.review([src])['local']==a['terminal'],'Exact bank')
            names=['interaction']
            prev=[v['counts']]
        else:
            passed=branch.controls(src)
            names=passed['endpoints']
            prev=[passed['totals'][direct.LABELS[src].index(key)] for key in names]
    need(names and len(names)==len(prev),'No passing parents')
    return dict(source=k,terminal=a['terminal'],names=names,parent=prev,rule=spec)
def review(args):
    k,=args
    gate=STAGE/'HOLM.json'
    a=read(gate)
    need(a['verified'] and a['m']==5 and a['positions']==R['holm'] and
         a['inputs']=={s:sha(STAGE/s) for s in a['inputs']} and 'SPILL_PACE.json' in a['inputs'],'Primary checks first')
    return dict(holm=sha(gate),bank=dependencies(k),span=[200,1000])
def generator(k,spec,names):
    if k=='sd':
        x=model.geometry(k)
        def panel(i):return [model.panel(k,x,i,spec['doses'])]
    elif k=='a1':
        x=chess.prepare()
        def panel(i):return [chess.panel(x,i,spec)]
    elif k=='ami':
        x=modes.support(k)
        def panel(i):
            return [[t for world in ('single','yoke','plant') for t in modes.panel(k,x,i,world,spec['doses'])]]
    else:
        src=k.split('-')[-1]
        data=exact.bind(src)
        groups=exact.prepare(data,src)
        def panel(i):
            row=[]
            for world in ('drift','shift','plant'):
                a=exact.synthetic(data,src,i,world) if k==src else direct.generate(data,src,i,world)
                for dose in (wash.DOSES if world=='plant' else (0.,)):
                    if k==src:
                        interaction=a[0]*(a[4]*data['drug'] if src=='c1' else a[1])
                        y=(*a[:-1],a[-1]-dose*interaction)
                        vals=[exact.effects(src,groups,y)]
                        def seed():return rng(src,i,world,'exact-student')
                    else:
                        scores=direct.estimates(src,groups,direct.planted(data,src,a,dose))
                        vals=[scores[:,direct.LABELS[src].index(name)] for name in names]
                        def seed():return rng('direct',src,i,world)
                    calls=[]
                    for v in vals:
                        _,lo,hi=wash.interval(v,seed())
                        calls.append(int(lo>0 or (dose==0 and hi<0)))
                    row.append(calls)
            return np.array(row).T
    return panel
def calls(k,arr):
    x=np.asarray(arr,float)
    need(x.ndim==2 and x.shape[1]==5 and np.isfinite(x).all(),'Control width')
    if k in ('sd','ami','a1'):return (x>1.959963984540054).astype(int)
    need(np.isin(x,[0,1]).all(),'Call indicator')
    return x.astype(int)
def reference(k,names):
    r=read(LOCAL/PARENTS[k]/'work/0000.json')
    if k in ('sd','ami','a1'):return [r['statistics']]
    if k.startswith('direct-'):return [r['calls'][direct.LABELS[k[7:]].index(t)]for t in names]
    return [r['calls']]
def qualifies(row,spec):
    n,m,*v=row
    d=spec['doses'].index(spec['gate_dose'])
    return bool(max(n,m)<=50 and n+m<=90 and v==sorted(v) and v[d]>=5*spec['recovery'])
def fixture():
    s=R['arms']['WASH-1-c1']
    return (qualifies([40,50,870,900,960],s) and not qualifies([41,50,870,900,960],s)
            and not qualifies([30,30,870,899,990],s) and not qualifies([2,0,900,980,979],s)
            and calls('sd',[[1.,2.,2.,2.,2.]]).tolist()==[[0,1,1,1,1]])
def execute(d,rec):
    params=rec['parameters']
    bank=params['bank'];k=bank['source']
    names=bank['names'];spec=bank['rule']
    gen=generator(k,spec,names)
    need(np.allclose(reference(k,names),gen(0),rtol=1.e-9,atol=1.e-8),'Frozen origin replay')
    counts=np.asarray(bank['parent'],int)
    ledger=[]
    for i in range(*params['span']):
        raw=np.asarray(gen(i),float)
        current=calls(k,raw)
        need(current.shape==counts.shape,'Endpoint mapping')
        dest=d/'work'/f'{i:04d}.json'
        freeze(dest,dict(panel=i,values=raw.tolist()))
        ledger.append(sha(dest))
        counts+=current
        if i%5==4:atomic(d/'STEP.json',dict(at=now(),completed=i+1,source=k))
    return dict(source=k,human_fold=False,release=False,fresh=800,ledger=ledger,
                totals=counts.tolist(),passes=[qualifies(x,spec)for x in counts.tolist()])
