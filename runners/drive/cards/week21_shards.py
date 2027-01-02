"""Index-addressed reserve slices with exact coverage and parent checks.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
import hashlib
from pathlib import Path

def require(cond, message):
    if not cond:raise ValueError(message)

def slices(keys,width=20):
    require(isinstance(width,int) and 0<width<=100 and (1800%width)==0,'Width')
    require(len(set(keys))==len(keys),'Repeated source')
    return [(key,i,i+width) for i in range(200,2000,width) for key in keys]

def complete(records,keys,width=20):
    expected=set(slices(keys,width))
    got=[(r['source'],r['start'],r['stop']) for r in records]
    require(len(got)==len(expected) and set(got)==expected,'Repeated or missing slice')
    for r in records:
        require(r['release'] is False and r['human_fold'] is False and r['stop']-r['start']==width,'Scope')
    return True

def fixture():
    keys=['c3b','crema']
    z=[dict(source=k,start=a,stop=b,human_fold=False,release=False) for k,a,b in slices(keys)]
    require(complete(z[::-1],keys),'Out of order')
    for corrupt in (z[:-1],z+[z[0]],z[:-1]+[z[0]],[dict(r,start=0) for r in z]):
        try:complete(corrupt,keys)
        except ValueError:continue
        raise ValueError('Corruption undetected')
    return True

def deep_slice(engine,depth,k,start,stop,sealed,stage,progress):
    require((k,start,stop) in slices(depth.SOURCES),'Shard identity')
    require(sealed['primaries_complete'] is True and sealed['source']==k and
            sealed['readback_verified'] is True and sealed['primary_verified'] is True,
            'Priority or primary hold')
    require(depth.digest(Path(engine.__file__))==depth.ENGINE,'Frozen engine')
    require(sealed['parent']['eligible'] and depth.decide(sealed['parent']['counts'],
            sealed['parent']['leakage'],200)['eligible'],'Prefix')
    stage.mkdir(parents=True,exist_ok=True)
    plan=[(0,0.),(1,0.)]+[(j,d) for j in (2,3) for d in engine.DOSES]
    def generate(p,i,arm):
        j,d=plan[arm]
        require(start<=i<stop and p.parent==stage and not p.exists(),'Write boundary')
        def pulse(f,m):
            progress(dict(index=i,arm=arm,fold=f,method=m))
        value=engine.panel(k,i,j,d,pulse)
        engine.persist(p,dict(code=depth.ENGINE,index=i,arm=arm,source=k,stats=value))
    counts=[0]*8
    fingerprint,peak=depth.collect(k,stage,start,stop,counts,0.,generate)
    return dict(source=k,start=start,stop=stop,counts=counts,leakage=peak,root=fingerprint,
                release=False,human_fold=False,parent=sealed['parent']['worlds'])

def merge(depth,k,parent,stage,rows):
    # Read the complete on-disk world stream twice. Preserve the existing
    # depth handoff format, including the order-sensitive byte digests.
    complete(rows,[k])
    for r in rows:
        counts=[0]*8
        root,peak=depth.collect(k,stage,r['start'],r['stop'],counts,0.)
        require(r['root']==root and r['counts']==counts and r['leakage']==peak
                and r['parent']==parent['worlds'],'Shard drift')
    counts=parent['counts'].copy();peak=parent['leakage']
    depths={'200':depth.decide(counts,peak,200)}
    roots={'200':parent['worlds']}
    for lo,hi in ((200,1000),(1000,2000)):
        roots[str(hi)],peak=depth.collect(k,stage,lo,hi,counts,peak)
        depths[str(hi)]=depth.decide(counts,peak,hi)
    return dict(source=k,depths=depths,roots=roots,parent=parent,panels=2000,
                eligible=all(v['eligible'] for v in depths.values()),release=False,human_fold=False)

def merge21(prefix,parts,power):
    k=prefix['source']
    complete(parts,[k])
    require(prefix['start']==0 and prefix['stop']==prefix['panels']==200 and prefix['eligible'],'Control hold')
    counts=list(prefix['counts'])
    out={}
    for part in sorted(parts,key=lambda r:r['start']):
        require(part['grid']==prefix['grid'] and part['power']==power and len(part['counts'])==len(counts)
                and part['panels']==20 and all(type(x)==int and 0<=x<=20 for x in part['counts']),'Wrong bank')
        counts=[x+y for x,y in zip(counts,part['counts'])]
        n=part['stop']
        if n in (1000,2000):
            p,q,*plants=counts
            ok=(20*max(p,q)<=n and 100*(p+q)<=9*n
                and all(a<=b<=c and b*200>=n*power for a,b,c in zip(plants[::3],plants[1::3],plants[2::3])))
            out[n]=dict(eligible=ok,counts=list(counts))
    return out
