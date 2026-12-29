"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Tier 2 local filing. No permission to upload or acknowledge events."""
import json
import numpy as np
from .week19_release import PUB,STAGE,LOCAL,install,b,rc,read,sha,need,F
from .week19_grid_primary import verified_masks
from .week19_deep_report import collect as banks,PARENTS
UNIT='W19-R2-LEAVE-ONE-SITE-AND-CLOCK-GRIDS'
LABELS={'bullet':'At most 60 seconds','blitz':'180 to 300 seconds','strict':'Strict upper bound'}
TERMS=['early','difference']
ORIGINAL={'SPILL_PACE':'07c59b2f47976049199844c7d3b4c9e913a693c94f5aa514fc6b07a92dad5226',
          'SPILL-1_CONTROLS':'931ecbc19ebf4f72e3b64bb0cfa06089b0ed9f9502e730d0bcd62be51cc82d9d',
          'DERIVE-1_CONTROLS':'7a1e9987161d2d4631e2aa22c9276e47a1cf5eea964b21f525c5511ab8bf004e',
          'HOLM':'11e5e4ab17931a1de11842ef9d7e08abef13bd059fe7546fd483f95f6000235f'}

def parents():
    need(all(sha(STAGE/(k+'.json'))==v for k,v in ORIGINAL.items()),'Changed initial record')
    need(not read(STAGE/'SPILL-1_CONTROLS.json')['Stack Exchange']['pass_gate']
         and not read(STAGE/'DERIVE-1_CONTROLS.json')['VIVAE']['pass_gate'],'Changed transfer gate')
    rows=read(STAGE/'DEEP.json')
    need(rows==banks({k:'deep-'+k for k in PARENTS}),'Recheck reserve inventory')
    return rows['pace']

def parity(a,c,allowed,n):
    names={k+'-'+s for k in allowed for s in TERMS}
    for v in (a,c):
        need(v['human_fold'] and not v['release'] and v['target']=='universe' and v['n']==n
             and set(v['summary'])==names and set(v['flags'])==set(allowed),'Grid roster')
        for key in allowed:
            flags=v['flags'][key]
            need(len(flags)==2 and all(type(x)==bool for x in flags),'Decision vector')
    need(a['flags']==c['flags'],'Grid decisions')
    for k in names:
        x,y=[np.asarray(s['summary'][k],float) for s in (a,c)]
        need(x.shape==y.shape==(3,) and x[1]<=x[2] and y[1]<=y[2] and
             np.all(np.isfinite([x,y])) and np.array_equal(np.sign(x),np.sign(y)) and
             np.max(abs(x-y))<1e-8,'Grid estimate mismatch')

def select(n,rows):
    need(F['forms'][UNIT]['target']=='universe' and 'a1' in F['forms'][UNIT]['sources'],'No registered form')
    u=frozenset(range(n));seen=(u,)
    need(b.gate.strict(u,seen,[u]),'Historical atom')
    out={}
    with b.gate.support() as (_,second,forms):
        for key,(mu,lo,hi) in rows.items():
            v=dict(n=n,estimate=mu,lower=lo,upper=hi)
            tab=[(1,'summary',[second.Entry(v,u)])]
            first=forms.choose(dict(fine=[],coarse=[],summary=tab),u,seen)
            other,_=second.decide(tab,u,seen)
            need(first==other and first.get('summary')==[v],'R48 check')
            out[key]=first['summary'][0]
    return out

def collect():
    ok=parents()
    out=dict(parents=ORIGINAL,deep=sha(STAGE/'DEEP.json'),pace=ok,controls={},verified={},terminals={})
    if not ok:return out
    eligibility=verified_masks('grid-cal')
    out['terminals']['grid-cal']=eligibility['terminal']
    meta=read(LOCAL/'grid-cal/STRUCTURE.json')
    n=meta['universe']
    need(n==read(STAGE/'SPILL_PACE.json')['verified']['early']['n'] and set(meta['rows'])==set(LABELS),'Grid source')
    for k,v in meta['rows'].items():
        out['controls'][k]=dict(support=v['support'],passed=v['passed'],
                               counts=v['decision']['counts'] if v['support'] else None)
    keys=eligibility['grids']
    if not keys:return out
    results=[]
    for t,m in [('grid-primary','grid_primary'),('grid-check','grid_check')]:
        d=LOCAL/t
        out['terminals'][t]=rc.local(t)['terminal']
        r=read(d/'REVIEW.json')
        need(r['module']==m and r['args']==['grid-cal'],'Wrong reader')
        results.append(read(d/'RESULT.json'))
    a,c=results
    parity(a,c,keys,n)
    out['verified']=select(n,a['summary'])
    out['flags']=a['flags']
    return out

def report(data):
    gates=[]
    for k,v in data['controls'].items():
        label=LABELS[k]
        status='pass' if v['passed'] else 'hold'
        counts=' | '.join(map(str,v['counts'])) if v['support'] else '— | — | — | — | —'
        gates.append(f'| {label} | {counts} | {status} |')
    table=('\n'.join(['| Rule | Stationary | Prior game | 0.15 | 0.25 | 0.40 | Gate |',
                      '|---|---:|---:|---:|---:|---:|---|',*gates]) if gates else
           'The expanded July bank missed its gate. No clock grid was opened.')
    values=[];notes=[]
    for k,(decreasing,adjusted) in data.get('flags',{}).items():
        for s,label in zip(TERMS,['Early','Early minus late']):
            a=data['verified'][k+'-'+s]
            values.append(f"| {LABELS[k]} | {label} | {a['estimate']:+.8g} | [{a['lower']:+.8g}, {a['upper']:+.8g}] |")
        notes.append(LABELS[k]+(' used change scores' if adjusted else ' used subsequent pace')+
                     (', with decreasing estimates.' if decreasing else ', without a monotone decrease.'))
    if values:
        n=a['n']
        scope=f'All {n:,} player accounts remain in each average. Accounts without a pair contribute zero.'
        estimates='\n'.join(['| Rule | Contrast | Estimate | 95% interval |','|---|---|---:|---:|',*values,'',' '.join(notes)])
        comparison='The independent reader rebuilt time windows, clock increments, account means, lag and lead flags and 2,000 shared whole-player resamples. Signs agree and the largest allowed absolute difference was below 0.00000001. Both disclosure selectors admitted the whole roster.'
    else:
        scope='No human contrast was admitted.'
        estimates='Withheld. No rule qualified for an estimate or interval.'
        comparison='The independent panel recount checked the gate. There was no eligible human estimate to reproduce.'
    return f"""# W19-R2 · Sensitivity to game clocks

## 1. Question and claim

Does the July opening pace contrast depend on time control or on how we rule out overlapping games? Descriptive sensitivity only. The original family stays fixed.

## 2. Source, sample and form

[Lichess, July 2026](https://database.lichess.org/), Class O, CC0 1.0. Use both sides of each original pair and the [registered clock rules](../../design/stage-15/week19/CLOCK_GRIDS.md). {scope} No subgroup totals are released.

## 3. Synthetic calibration and rivals

Each eligible layout uses 200 panels. At most ten calls per null and eighteen combined are allowed. Monotone recovery must reach 185 at 0.25. A dash means insufficient support.

{table}

## 4. Estimate and interval

Acute minus outplayed in prior-game pace standard deviations. Positive means faster play. Early covers 1 to under 5 minutes and late covers 15 to 30 minutes.

{estimates}

## 5. Independent check

{comparison} [Verified table](../../../results/phase_2_4_stage_15/WEEK19/CLOCK_GRIDS.json) · [Verifier](../../../runners/drive/cards/week19_grid_release.py)

## 6. What changes in ToMpathy

Keep clock assumptions explicit. No engine changes.

## 7. Hard limit

Return times are self-selected. The [five-site control](W19-SPILL-1-hold.md) and [VIVAE control](W19-DERIVE-1-hold.md) did not pass, so neither the leave-site-out nor the SUBESCO transfer study qualifies.
"""

def publish():
    payload=collect()
    dst=STAGE/'CLOCK_GRIDS.json'
    install(dst,json.dumps(payload,sort_keys=True,indent=2,allow_nan=False)+'\n')
    out=PUB/(UNIT+'.md')
    install(out,report(read(dst)))
    return sha(dst),sha(out)
