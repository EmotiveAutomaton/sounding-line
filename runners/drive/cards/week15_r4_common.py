"""R4 independent reconstruction from a pinned source.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, misordered records
can mimic a difference. Under the alternative, fixed masks, support,
sign and three decimals survive an independent implementation.
The failure direction of reusing predictions is false agreement.
Verdict bands per arm, exhaustive: quarantine a discrepancy, stop on
missing inputs, otherwise verify the technical comparison only.
"""

import csv, hashlib, json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
FOLDER=ROOT/'docs/design/stage-15/week15'
RAW=ROOT/'results/phase_2_4_stage_15/raw/drive-week15-20261221'
LIST=FOLDER/'R4.csv'
def check(ok,why):
    if not ok:raise ValueError(why)

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def gen(*args):
    data=json.dumps([0,*args],sort_keys=True).encode()
    return np.random.default_rng(int(hashlib.sha256(data).hexdigest()[:16],16))

def table(u):
    return ROOT/'docs/exchange/r48'/('W14-'+u[3:]+'.csv')

def sources(u,file):
    with LIST.open(encoding='utf8') as f:
        r,=[r for r in csv.DictReader(f) if r['week14']=='W14-'+u[3:] and not r['prior_refit']]
    return {LIST:'f3d130a40830fccfca1ececf7971b4cc3f6210acc974fc1027bbd211363990d9',
         table(u):r['table_sha256'],FOLDER/'REPLAY.md':None,Path(__file__):None,Path(file):None,
         ROOT/'tools/week15_replay.py':None}

def interval(v,key):
    arr=np.array(v,dtype=float)
    means=gen('panel',key).choice(arr,(2000,len(arr))).mean(1)
    return np.quantile(means,[.025,.975]).tolist()

def compare(u,sample,procedure,estimates,counts,extra=''):
    # Read reference numbers only after the independent run.
    with table(u).open(encoding='utf-8-sig') as f:
        ref={r['quantity']:r for r in csv.DictReader(f)}
    needed={k for k,v in ref.items() if v['lower'] and v['upper'] and float(v['lower'])*float(v['upper'])>0}
    check(needed and needed.issubset(estimates),'Incomplete interval inventory')
    rows=[];ci={};sizes={};fault=[]
    for k,n in counts.items():
        if float(ref[k]['estimate'])!=n:fault.append(k)
        rows.append([k,int(n),ref[k]['unit']])
    for k,(v,a,n) in estimates.items():
        check(n>=11 and np.isfinite([v,*a]).all(),'Invalid release')
        target=ref[k]
        ok=int(float(target['size']))==n and all(np.sign(x)==np.sign(float(target[t])) and round(x,3)==round(float(target[t]),3)
            for x,t in zip([v,*a],('estimate','lower','upper')))
        rows.append([k,float(v),target['unit']])
        ci[k]=[float(q) for q in a]
        sizes[k]=int(n)
        if not ok:fault.append(k)
    rows.insert(0,['Quantities differing at registered precision',len(fault),'quantities'])
    limit=('Quarantine. First discrepancy at '+fault[0]+'. ' if fault else 'Support, signs and rounded interval estimates agree. ')+extra+' This is a technical check on a reused source.'
    return dict(question='Does an independent implementation recover the Week 14 '+u[3:]+' comparison?',
        sample=sample,method=procedure,rows=rows,intervals=ci,sizes=sizes,limit=limit.strip(),reading='Description',
        gate='closed' if fault else 'open',discrepancies=fault,reference=hashlib.sha256(table(u).read_bytes()).hexdigest())
