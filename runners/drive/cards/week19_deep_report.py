"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Record only verified synthetic results, independent of any human scores."""
from .week19_deep_check import remote,replay,PARENTS,LOCAL,STAGE,sha,read,need
from .week19_release import PUB,install
import json

def collect(tags):
    need(set(tags)==set(PARENTS),'All seven W banks')
    table={}
    for k,tag in tags.items():
        r=replay(tag)
        need(k==r['source'] and sha(LOCAL/PARENTS[k]/'BLOCK_DONE.json')==r['parent'],'Gate ancestry')
        table[k]=r
    b=remote()
    return dict(workstation=table,spark=b,verified=True,prior=sha(STAGE/'HOLM.json'),
                pace=table['a1']['cleared']==[True],total_panels=1000,added=800)

def report(t):
    names={'sd':'SAPA','ami':'AMI ideal labels','a1':'July pace','c1':'C1','urai':'Urai',
           'direct-c1':'C1 direct','direct-urai':'Urai direct'}
    tab=[]
    def add(name,row,verdict):
        tab.append('| '+name+' | '+' | '.join(map(str,row))+' | '+('pass'if verdict else 'hold')+' |')
    for k in PARENTS:
        d=t['workstation'][k]
        for h,z,f in zip(d['endpoints'],d['total'],d['cleared']):
            add(names[k]+(' '+h if h!=k else ''),z,f)
    for k,r in t['spark'].items():add('Balanced '+names[k],r['total'],r['cleared'])
    data='\n'.join(tab)
    return f"""# W19-R1 · Extended measurement checks

## 1. Question and claim

Do the original passing banks still meet their numerical requirements after 800 fresh panels?

## 2. Sources and form

These results concern simulations only. We retained the original masks on W and used only dimensions and fresh simulated values for the balanced pupil checks on Spark B. No new human cell or subgroup was released.

## 3. Synthetic calibration and rivals

Counts per 1,000 panels after appending to the original 200. The null limits are 50 separately and 90 together. Require monotone recovery and the original source minimum multiplied by five. The [registration](../../design/stage-15/week19/REGISTRATION.json) identifies the ordered doses by source. [Reserve protocol](../../design/stage-15/week19/RESERVE_1.md).

| Measurement | Null 1 | Null 2 | Low | Middle | High | Result |
|---|---:|---:|---:|---:|---:|---|
{data}

## 4. Estimate and interval

The table reports the finite bank census. No human contrast or sampling interval was calculated for these synthetic checks.

## 5. Independent check

Each source's original gate and the 800 added indices were verified separately. A second calculation counted threshold crossings or recorded bootstrap decisions from the saved panels, then checked the combined totals. [Record](../../../results/phase_2_4_stage_15/WEEK19/DEEP.json) · [Verifier](../../../runners/drive/cards/week19_deep_check.py)

## 6. What changes in ToMpathy

No parameter changes. Keep numerical sensitivity distinct from an observed difference.

## 7. Hard limit

No later pass can clear an unavailable measurement or an invalid disclosure partition. A later failure bars dependent reserve tests. The earlier family record stays fixed.
"""
def publish(tags):
    t=collect(tags)
    dest=STAGE/'DEEP.json'
    install(dest,json.dumps(t,sort_keys=True,indent=2,allow_nan=False)+'\n')
    p=PUB/'W19-R1-DEEP-1000-CONTROLS.md'
    install(p,report(read(dest)))
    return sha(dest),sha(p)
if __name__=='__main__':
    print(publish({name:'deep-'+name for name in PARENTS}))
