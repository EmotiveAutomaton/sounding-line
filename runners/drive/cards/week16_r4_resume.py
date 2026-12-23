"""Keep an authenticated R4 prefix and refine only a reproduced optimizer refusal.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
from pathlib import Path
import time
import numpy as np
import psutil
from runners.stage14.common import filehash,read,freeze,now,atomic,REPO
from .week15 import require,digest
from . import week16 as w,week16_r4_deep_banks as deep,week16_person_2_cal as p
from . import week16_person_2 as solver,week16_bank as bank

CAL='PERSON-2-cal'


def provenance(u):
    code=u[4:]
    home=w.RAW/u
    item=read(home/'RESERVATION.json')['review']
    rev=w.STATE/'reviews'/item['review']
    end=read(home/'FAILED.json')
    cost=read(home/'COST.json')
    require(end['unit']==u and end['review']==item['hash']==filehash(rev) and
            end['cost_sha256']==filehash(home/'COST.json') and
            cost['reservation_sha256']==filehash(home/'RESERVATION.json') and
            cost['usage_sha256']==filehash(home/'EXECUTE_JOB_USAGE.json') and
            (home/'execute.stderr.log').read_text(encoding='utf8').strip().endswith('ValueError: Tobit optimization'),
            'Not a recorded Tobit refusal')
    pins=read(rev)['pins']
    driver=pins[str((REPO/'tools/week16_block.py').resolve())]
    old=w.STATE/'reviews'/('week16_block-'+driver+'.py')
    if not old.exists():
        old=REPO/'tools/week16_block.py'
    require(filehash(old)==driver,'Launcher history')
    for path in [Path(deep.__file__),Path(p.__file__),Path(p.t.__file__),Path(bank.__file__),
                 w.DESIGN/(deep.UNIT+'.md')]:
        require(filehash(path)==pins[str(path.resolve())],'Original implementation changed')
    files=list(home.glob('cell-*.json'))
    seen={v.name for v in files}
    order=[f'cell-{k}-{i:04d}.json' for k in deep.BANKS for i in deep.stripe(code)]
    require(800<=len(files)<960 and seen==set(order[:len(files)]),'Missing or discontinuous prefix')
    return home,end['review'],len(files),files+[old,rev,*[home/k for k in
        ('RESERVATION.json','FAILED.json','COST.json','EXECUTE_JOB_USAGE.json','execute.stderr.log')]]


def inputs(u):
    return deep.inputs(u)+[Path(deep.__file__),Path(solver.__file__),Path(p.t.__file__),
        w.DESIGN/'R4_RECOVERY.md',w.DESIGN/'PERSON_2_CLOCK.md',*provenance(u)[3]]


def predict(x,pack,train,initial,log):
    try:
        return p.t.fit_predict(x,pack,train,initial)
    except ValueError as exc:
        if str(exc)!='Tobit optimization':
            raise
    # Same likelihood, coordinates, train mask, derivative and bounds.
    rows=np.repeat(train,np.diff(pack[0]))
    def objective(q):
        value,score,sd=p.t.integrate(q,x,pack,7)
        return -value[train].mean(),-np.r_[x.T@(score*rows),sd[train].sum()]/train.sum()
    coef=solver.stationary(objective,initial)
    val,grad=objective(coef)
    require(np.isfinite(val) and np.max(np.abs(grad))<.001,'Training check')
    y=p.t.integrate(coef,x,pack,7)[0][~train]
    require(np.isfinite(y).all(),'Held scores')
    log.append(True)
    return y,coef


def person_panel(i,n):
    log=[]
    def one(x,pack,f,base):
        result=np.empty(len(f))
        for hold in range(5):
            train=f!=hold
            initial=np.array([base,0.,.50,.125,0.,np.log(.65)])
            small,q=predict(x[:,:-1].copy(),pack,train,initial,log)
            large,_=predict(x,pack,train,np.insert(q,-1,0.),log)
            result[~train]=large-small
        return result
    out={}
    for key,dose in {**dict.fromkeys(p.NULLS,0.),**p.DOSES}.items():
        x,packs,fold=p.diary(i,n,key,dose)
        gain=sum(one(x,v,fold,p.level(a)) for v,a in zip(packs,p.TARGETS))
        est=bank.paired(gain,np.arange(n),bank.stream('PERSON2','persons',i))
        out[key]=bank.observed(est['point'],est['point']>=.005 and est['lo']>0)
        out[key]['floor']=[float(v[2].sum()/(v[2].sum()+v[3].sum())) for v in packs]
        out[key]['reports']=int(packs[0][2].sum()+packs[0][3].sum())
    return out,len(log)


def fixture(u):
    require(deep.fixture(u)['boundary'],'Original checks')
    # Identical responses and fold structure on an unselected synthetic probe.
    x,pack,fold=p.diary(-30,120,'level',0.)
    q=np.array([p.level(p.TARGETS[0]),0.,.50,.125,0.,np.log(.65)])
    args=(x[:,:-1].copy(),pack[0],fold!=0,q)
    original=p.t.fit_predict(*args)
    got=predict(*args,[])
    require(all(np.array_equal(a,b) for a,b in zip(original,got)),'Passing fit drift')
    return dict(passing_fit=True,coverage=True)


def assemble(u,d,token,replay=False):
    code=u[4:]
    home,first,cut,_=provenance(u)
    if not replay:
        n=0
        repairs=0
        for name in deep.BANKS:
            op=deep.module(name)
            for i in deep.stripe(code):
                file=f'cell-{name}-{i:04d}.json'
                if n<cut:
                    prior=read(home/file)
                    deep.read_panel(home/file,first,i,op)
                    freeze(d/file,dict(prior,token=token,source=filehash(home/file)))
                else:
                    require(name==CAL,'Unexpected panel')
                    atomic(d/'STAGE.json',dict(at=now(),stage=name,completed=n,target=960,ordinal=i))
                    start,wall=time.process_time(),time.perf_counter()
                    data,r=person_panel(i,p.prepare())
                    require(n!=cut or r>0,'First failed panel did not reproduce')
                    repairs+=r
                    freeze(d/file,dict(i=i,result=data,checksum=digest(data),token=token,refinements=r,
                           cpu=time.process_time()-start,wall=time.perf_counter()-wall,
                           rss=psutil.Process().memory_info().rss))
                n+=1
        freeze(d/'RECOVERY.json',dict(prefix=cut,refinements=repairs,source=first))
        if code==deep.PARTS[0]:
            import json
            audit=deep.history.assemble('F22-OVERLAY-precision',d,token,False)
            audit=json.loads(json.dumps(audit,allow_nan=False))
            freeze(d/'cell-history.json',dict(token=token,value=audit,checksum=digest(audit)))
    for k in home.glob('cell-*.json'):
        saved=read(d/k.name)
        require(saved['source']==filehash(k) and saved['result']==read(k)['result'],'Original prefix drift')
    return deep.partition(code,d,token,True)
