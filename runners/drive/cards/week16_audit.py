"""Week 16 immutable input and checkpoint protocol. Contains no feature or estimator code.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import math
from pathlib import Path

from runners.stage14.common import filehash, freeze, read
from . import week16 as w
from .week15 import digest, require
from .week16_inventory import locate, safe


def source(key, pattern):
    folder=locate(key)
    files=[p for p in (folder/'raw').glob(pattern)
           if safe(p.relative_to(folder)) and p.is_file()]
    require(len(files)==1 and files[0].resolve().is_relative_to(folder),'Unresolved source '+key)
    return files[0]


def registered(unit, files):
    """Chain each consumed file back to the actual review of the successful bind."""
    d=w.completed(unit)
    item=read(d/'RESERVATION.json')['review']
    review=w.STATE/'reviews'/item['review']
    require(review.parent==w.STATE/'reviews' and
            filehash(review)==read(d/'COMPLETE.json')['review']==item['hash'],
            'Bind review not authenticated')
    rec=read(review)
    require(rec['unit']=='W16-'+unit and rec['attempt']==d.name,'Wrong bind receipt')
    for f in files:
        require(filehash(f)==rec['pins'].get(str(f.resolve())),'Drift since bind')
    return [Path(__file__),w.DESIGN/'WAVE2.md',review,d/'COMPLETE.json',d/'RESULT.json',*files]


def persist(d, token, replay, build):
    f=d/'cell-contrast.json'
    if not replay:
        data=build()
        freeze(f,dict(token=token,data=data,sha=digest(data)))
    r=read(f)
    require(r['token']==token and r['sha']==digest(r['data']),'Contrast checkpoint mismatch')
    return r['data']


def valid(value):
    return type(value) in (int,float) and math.isfinite(value)


def validate(x):
    require(set(x)=={'sample','counts','statistics','tail_count','rows','limit','support'},
            'Unexpected contrast schema')
    require(type(x['sample'])==int and x['sample']>0 and x['counts'] and
            all(type(i)==int and i>=0 for i in x['counts'].values()),'Invalid private counts')
    require(x['rows']==[{'field':k,'count':v} for k,v in sorted(x['counts'].items())]
            and bool(x['limit']),'Count manifest')
    s=x['statistics']
    if x['support'] in ('insufficient','calibration held'):
        require(s=={} and x['tail_count'] is None,'Unsupported contrast leaked scores')
    else:
        require(x['support']=='scored' and {'point','lo','hi'}<=s.keys() and
                all(valid(i) for i in s.values()) and s['lo']<=s['hi'] and
                type(x['tail_count'])==int and 0<=x['tail_count']<=2000,'Invalid paired contrast')
    return x


def record(n,counts,limit,stats=None,tail=None,screen_held=False):
    return validate(dict(sample=n,counts=counts,statistics={} if stats is None else stats,
        support='calibration held' if screen_held else 'insufficient' if stats is None else 'scored',tail_count=tail,
        rows=[dict(field=k,count=v) for k,v in sorted(counts.items())],limit=limit))


def parity(left,right):
    for item in [left,right]:
        validate(item)
    same=all(left[key]==right[key] for key in ['sample','counts','support','tail_count'])
    a,b=left['statistics'],right['statistics']
    return same and a.keys()==b.keys() and all(format(a[k],'.3g')==format(b[k],'.3g')
        or a[k]==b[k] for k in a)
