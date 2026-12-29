"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
from .week19_run import read,need,sha,LOCAL,STAGE,F,REPO
from . import week19_reconcile as rc,week19_bind as b
import json
import numpy as np

PUB=REPO/'docs/exchange/r48'

def install(file,data):
    if file.exists():
        need(file.read_text('utf8')==data,'Frozen release differs')
    else:
        with file.open('x',encoding='utf8',newline='\n') as f:f.write(data)

def paired(k):
    rows=[]
    receipts=[]
    for tag in ('wash-primary-'+k,'wash-check-'+k):
        info=rc.local(tag)
        rows.append(read(LOCAL/tag/'RESULT.json'))
        receipts.append(info['terminal'])
    primary,check=rows
    need(all(primary[t]==check[t]for t in ('source','n','target','support')) and primary['target']=='universe'
         and primary['n']==read(LOCAL/('history-'+k)/'RESULT.json')['n'] and k in F['forms']['W19-WASH-1']['sources'],'Roster')
    need(max(abs(x-y) for x,y in zip(primary['summary'],check['summary']))<1.e-8,'Replay')
    mu,lo,hi=primary['summary']
    need(lo<=mu<=hi and np.isfinite([lo,hi,mu]).all(),'Bounds')
    # The complete subject universe and all earlier groups on these two
    # arms are whole rosters, as verified in the separate history receipts.
    u=frozenset(range(primary['n']))
    hist=(u,) if k=='urai' else ()
    need(b.gate.strict(u,hist,[u]),'Historical atom')
    with b.gate.support() as (_,ind,form):
        row=ind.Entry(dict(n=len(u),estimate=mu,lower=lo,upper=hi),u)
        tab=[(1,'summary',[row])]
        full=form.choose(dict(fine=[],coarse=[],summary=tab),u,hist)
        independent,_=ind.decide(tab,u,hist)
        need(full==independent and len(full['summary'])==1,'Independent release')
        result=full['summary'][0]
    return dict(**result,receipts=receipts)

def publishable():
    banks=rc.bcheck()['sources']
    r={}
    for k in ['c1','urai']:
        a=paired(k)
        d=LOCAL/('wash-local-'+k)
        rc.local(d.name)
        r[k]=dict(summary=a,balanced=banks[k]['control'],design=read(d/'RESULT.json')['counts'])
    r['c1b']=dict(balanced=banks['c1b']['control'],held=not banks['c1b']['eligible'])
    need(r['c1b']['held'],'Hold changed')
    return r

def numbers(row):
    return ' | '.join(map(str,row))

def report(data):
    t=[]; vals=[]
    for k,label in [('c1','C1'),('urai','Urai'),('c1b','C1b')]:
        info=data[k]
        t.append('| '+label+' balanced | '+numbers(info['balanced'])+' |')
        if 'summary' in info:
            t.append('| '+label+' actual trial design | '+numbers(info['design'])+' |')
            a=info['summary']
            vals.append(f"| {label} | {a['n']} | {a['estimate']:+.6f} | [{a['lower']:+.6f}, {a['upper']:+.6f}] |")
    return """# W19-WASH-1 · History and pupil interactions

## 1. Question and claim

Does a higher tonic state weaken the association between pupil variation and a change in choice? The two interaction checks are descriptive. Positive estimates point toward attenuation. The broader questions about mean pupil shifts, feedback and credit assignment require separate evidence.

## 2. Source, sample and whole-universe form

C1 uses the [de Gee et al. trial archive](https://zenodo.org/records/16779024). Urai uses [Urai, Braun and Donner, edition 8](https://doi.org/10.6084/m9.figshare.4300043.v8). Both are public under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We derived trial lags, participant slopes and intervals. Each summary covers the entire source population. Both release implementations agreed. No trial records are included.

## 3. Synthetic calibration

Each entry counts detections among 200 panels. Balanced controls used simulated visit schedules. The second screen used actual block boundaries and availability masks with synthetic endpoints. Require at most 10 calls in either null and 18 combined, ordered recovery and at least 180 at the middle dose.

| Source and design | Drift | Shift | .25 | .30 | .40 |
|---|---:|---:|---:|---:|---:|
"""+'\n'.join(t)+"""

## 4. Interactions and studentized 95% intervals

C1 subtracts the drug slope from the placebo slope for signed choice on the interaction between within-visit pupil and previous choice, with response mapping controlled. Urai reverses the interaction slope for a current response switch on standardized baseline and decision pupil. The scales differ. Each subject enters once, keeping visits together across 2,000 resamples.

| Archive | People | Estimate | Interval |
|---|---:|---:|---|
"""+'\n'.join(vals)+"""

## 5. Independent CHECK19 replay

The second implementation reconstructed valid trials, lags and groups from the source and fit the nuisance space by truncated SVD. Both support counts matched. Both estimates and all four endpoints agreed within 0.00000001. See the [released table and receipt hashes](../../../results/phase_2_4_stage_15/WEEK19/WASH_INTERACTIONS.json).

## 6. What changes in ToMpathy

No engine parameter changes. Keep the within-visit response and current switch measures separate. Neither directly measures a hidden stress state.

## 7. Hard limit

Choice timing and mapping complicate a mechanistic interpretation. The Urai interaction is contemporaneous. The [C1b hold](W19-WASH-1-hold.md) prevents a claim about multi-step credit assignment. This partial companion report has no protected-family weight.
"""

def hold(data):
    return """# W19-WASH-1 · C1b hold

1. The question concerns whether baseline pupil shortens the time over which a surprising outcome changes a choice.
2. The Lehmann pupil and learning archive (4979354) has a whole-cell summary registration. No human observation entered the test.
3. The drift and shift nulls and three planted doses produced """+', '.join(map(str,data['c1b']['balanced']))+""" calls respectively in 200 panels each. The drift and joint null limits failed.
4. There is no eligible human estimate or interval.
5. Independent recount of all simulated calls verified the disposition. No human replay was authorized by this screen.
6. No change to credit assignment follows.
7. The control failure applies only to this arm. An event order alone also cannot locate physiological time zero.
"""

if __name__=='__main__':
    r=publishable()
    target=STAGE/'WASH_INTERACTIONS.json'
    install(target,json.dumps(r,sort_keys=True,allow_nan=False,indent=2)+'\n')
    for p,make in [('W19-WASH-1.md',report),('W19-WASH-1-hold.md',hold)]:
        install(PUB/p,make(read(target)))
        print(p,sha(PUB/p))
