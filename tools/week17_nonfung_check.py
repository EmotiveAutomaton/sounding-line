"""Compare every fallback row before any release. A passed match never authorizes disclosure."""
from pathlib import Path
import argparse
import time
import math
from runners.stage14.common import read,freeze,filehash,now
from runners.drive.cards import week17 as w,week17_gate as gate,week17_check_holm as h
from runners.drive.cards.week15 import require,digest


def match(left,right):
    require(len(left)==len(right)==24 and len({tuple(z['key']) for z in left})==24,'Incomplete grid')
    compared=0
    for a,b in zip(left,right):
        require((a['key'],a['status'])==(b['key'],b['status']),'Changed support')
        if a['status']=='unsupported':
            require(set(a)==set(b)=={'key','status'},'Estimate on unsupported cell')
            continue
        require(a['status']=='descriptive' and a['support']==b['support'] and a['fold']==b['fold']
                and min(a['support'][:2])>=11,'Missing membership or cluster floor')
        for z in (a,b):
            require(len(z['draws'])==2000 and all(math.isfinite(v) for v in z['draws'])
                    and z['upper']>z['lower'],'Invalid bootstrap')
            ranks=sorted(z['draws'])
            for field,spot in [('lower',49.975),('upper',1949.025)]:
                lo=int(spot)
                require(abs(z[field]-ranks[lo]-(ranks[lo+1]-ranks[lo])*(spot-lo))<=1.e-8,'Incorrect bound')
        require(all(abs(a[t]-b[t])<=1.e-6 for t in ('estimate','lower','upper'))
                and max(abs(p-q) for p,q in zip(a['draws'],b['draws']))<=1.e-6,'Solver disagreement')
        compared+=1
    return compared


def fixture():
    from runners.drive.cards import week17_nonfung_map as m,week17_nonfung_1 as p,week17_check_nonfung_1 as q
    for rare in (False,True):
        df=m.fake(seed=28+int(rare))
        if rare:
            df['prompt']['int_relaxed']=float('nan')
            df['couple'].loc[df['couple']['couple'].astype(int)>=10,'speak']=float('nan')
            df['day']['gaming_progress']=float('nan')
        first=p.trial(df)
        second=q.trial({k:d.to_dict('records') for k,d in df.items()})
        n=match(first,second)
        require(n==24 if not rare else 0<n<24,'Support guard')
        if not rare:
            second[0]['draws'][100]+=1.
            try:
                match(first,second)
            except ValueError:
                pass
            else:
                raise ValueError('Divergent draw accepted')
        print('Invented inputs, matched',n,'descriptions and',24-n,'withholdings')


def check():
    require(gate.barrier()['NONFUNG-1']['passed'],'Unsafe comparison')
    inputs=[gate.authenticated(k)[0]/'RESULT.json' for k in ('NONFUNG-1','CHECK17-NONFUNG-1')]
    left,right=map(read,inputs)
    require(left['primary']['status']=='unsupported' and h.pair('NONFUNG-1',left['primary'],right['primary'])==2000,
            'Cannot claim full registered index')
    n=match(left['rows'],right['rows'])
    step=dict(matched=n,withheld=24-n,sources=[filehash(f) for f in inputs],checker=filehash(Path(__file__)),
               disclosure='pending, require joint intersection and complement review',public=False)
    loc=w.STATE/'nonfung-subtable-review.json'
    if not loc.exists():
        freeze(loc,step)
    require(read(loc)==step,'Unverified revision')


if __name__=='__main__':
    try:
        p=argparse.ArgumentParser()
        p.add_argument('--fixture',action='store_true')
        fixture() if p.parse_args().fixture else check()
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),dict(at=now(),
               kind='independent diary comparison',cpu_seconds=time.process_time()))
