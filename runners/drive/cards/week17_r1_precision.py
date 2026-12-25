"""Independent, descriptive R1 precision review for the unchanged control worlds.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: conditioning inclusion on the first 200 calls can
understate false calls under the null and inflate sensitivity under the alternative.
Report the independent 800 separately. A short or duplicated chunk biases either way.
Verdict bands per arm, exhaustive: hold on any incomplete, changed or repeated row.
Show pointwise exact intervals and tested-dose brackets only. No new test or release.
"""
from math import isfinite
from scipy.stats import beta
from .week15 import require,digest
from . import week17_reserve_bank as source


def interval(count,n):
    require(type(count) is int and type(n) is int and 0<=count<=n and n>0,'Invalid call count')
    return dict(calls=count,panels=n,rate=count/n,
                low=float(beta.ppf(.025,count,n-count+1)) if count else 0.,
                high=float(beta.ppf(.975,count+1,n-count)) if count<n else 1.)


def summarize(unit,first,added,record):
    k,label,dose=source.GRID[unit]
    require(len(first)==200 and len(added)==800,'Incomplete world')
    require(all(type(x.get('call')) is bool and x.keys()==first[0].keys()
                for x in first+added),'Changed call schema')
    a=sum(row['call'] for row in first)
    b=sum(row['call'] for row in added)
    require(record['unit']==unit and record['sample']==1000 and len(record['rows'])==1,'Wrong receipt')
    row=record['rows'][0]
    require(row['world']==label and row['dose']==dose and row['retained']==digest(first)
            and row['added']==800 and row['calls']==a+b,'Mismatched continuation')
    methods={}
    if k=='DERIVE-2':
        for j in range(1,16):
            tag=f'M{j:02d}_call'
            require(all(type(x.get(tag)) is int and x[tag] in (0,1) for x in first+added),
                    'Missing method calls')
            m=sum(x[tag] for x in first)
            n=sum(x[tag] for x in added)
            methods[tag]=dict(selected=interval(m,200),independent=interval(n,800),
                              combined=interval(m+n,1000))
    return dict(bank=k,world=label,dose=dose,methods=methods,selected=interval(a,200),
                independent=interval(b,800),combined=interval(a+b,1000))


def bracket(points,target=.80):
    """Bound the first observed crossing on the tested grid. Never extrapolate."""
    require(0<target<1 and points and all(isfinite(x) and isfinite(y) and
            x>0 and 0<=y<=1 for x,y in points),'Bad grid')
    points=sorted(points)
    require(len(set(x for x,y in points))==len(points),'Duplicate dose')
    if any(a[1]>b[1] for a,b in zip(points,points[1:])):
        return dict(status='nonmonotone',lower=None,upper=None)
    for i,(x,y) in enumerate(points):
        if y>=target:
            return dict(status='bracketed' if i else 'at or below first',
                        lower=points[i-1][0] if i else None,upper=x)
    return dict(status='above last',lower=points[-1][0],upper=None)


def curves(rows):
    groups={}
    for r in rows:
        if not r['dose']:
            continue
        if r['bank']=='DERIVE-2':
            family=r['world'].rsplit('-',1)[0]
            for method,values in r['methods'].items():
                groups.setdefault(f'DERIVE-2-{family}-{method}',[]).append(
                    (r['dose'],values['independent']['rate']))
        else:
            groups.setdefault(r['bank'],[]).append((r['dose'],r['independent']['rate']))
    require(len(groups)==8+6*4*15 and all(len(v)==(2 if k.startswith('DERIVE-2-') else 3)
            for k,v in groups.items()),'Incomplete dose curves')
    return {k:bracket(v) for k,v in groups.items()}


def review_world(unit,attempt):
    """Check one concrete attempt. Permit a repaired world only with its own receipt."""
    from pathlib import Path
    from runners.stage14.common import filehash,read
    from . import week17 as w
    require(unit in source.GRID and (attempt==unit or (attempt.startswith(unit+'-repair') and
            attempt[len(unit+'-repair'):].isdigit())), 'Mismatched attempt')
    d=w.RAW/attempt
    done=read(d/'COMPLETE.json')
    require(not (d/'FAILED.json').exists() and done['unit']==unit and
            done['verified'] is True,'Incomplete continuation')
    for name in ('RESULT','CHECKS','COST'):
        require(filehash(d/(name+'.json'))==done[name.lower()+'_sha256'],'Changed terminal')
    cost=read(d/'COST.json')
    require(isfinite(cost['cpu_seconds']) and cost['cpu_seconds']>=0 and
            cost['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json') and
            cost['reservation_sha256']==filehash(d/'RESERVATION.json'),'Missing charge')
    ticket=read(d/'RESERVATION.json')
    item=ticket['review']
    require(item['unit']==ticket['unit']==unit and item['attempt']==attempt and
            str(ticket['block']).isdigit() and Path(item['review']).name==item['review'] and
            item['hash']==done['review']==filehash(w.STATE/'reviews'/item['review']),'Admission mismatch')
    permit=read(w.STATE/'reviews'/item['review'])
    require(permit['unit']==unit and permit['attempt']==attempt and permit['threads']==1 and
            permit['ceiling'] is None and permit['pins'][str(Path(source.__file__).resolve())]==
            filehash(Path(source.__file__)), 'Changed reserve law')
    root=w.STATE/'blocks'/str(ticket['block'])
    final=read(root/'BLOCK_DONE.json')
    plan=read(root/'PLAN.json')
    require(final['plan']==filehash(root/'PLAN.json') and plan['approval']==digest(plan['items'])
            and final['states'][unit]=='complete' and plan['items'].count(item)==1,'No released block')
    checks=read(d/'CHECKS.json')
    expected={f'cell-extra-{j:03d}.json' for j in range(200,1000,10)}
    require(checks['replayed'] is True and set(checks['files'])==expected and
            {p.name:filehash(p) for p in d.glob('cell-*.json')}==checks['files'],'Checkpoint inventory')
    k,label,dose=source.GRID[unit]
    first=source.prefix(k,label,dose)
    more=[]
    for j in range(200,1000,10):
        more.extend(source.segment(d,item['hash'],unit,j,None,True))
    return dict(summarize(unit,first,more,read(d/'RESULT.json')),
                terminal=filehash(d/'COMPLETE.json'),attempt=attempt)


def review_grid(attempts):
    require(set(attempts)==set(source.UNITS) and len(attempts)==len(set(attempts.values())),
            'Missing or duplicated continuation')
    rows=[review_world(u,attempts[u]) for u in source.UNITS]
    return dict(worlds=rows,curves=curves(rows))
