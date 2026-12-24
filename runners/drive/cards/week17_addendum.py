"""Amendments LD and LE. Separate snapshot, graph, manifests, and family.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
from runners.stage14.common import REPO,read,filehash
from . import week17 as base
from .week15 import require

RAW,DESIGN,PUB,poll=base.RAW,base.DESIGN,base.PUB,base.poll
STATE=base.STATE/'LDLE'
SHEET=DESIGN/'ADDENDUM_2026-12-23.md'
PREFLIGHT=STATE/'review'/base.PREFLIGHT.relative_to(REPO)
LEADS=['NONFUNG-3','NONFUNG-4']
BINDS=[x+'-bind' for x in LEADS]
OTHER='NONFUNG-2b'
CALS=[x+'-cal' for x in LEADS+[OTHER]]
PAIRS=[v for k in LEADS for v in (k,'CHECK17-'+k)]
HOLM='CHECK17-addendum-holm'
BASE=BINDS+CALS+PAIRS+[HOLM,OTHER]


def parents(k):
    require(k in BASE,'Unregistered addendum unit')
    if k in BINDS:
        return []
    if k in CALS:
        return BINDS
    if k==HOLM:
        return PAIRS
    return BINDS+CALS


def status():
    return {k:read(completed(k)/'RESULT.json')['decision']['passed'] for k in CALS}


def materialize():
    from runners.stage14.common import freeze,now
    meta=read(STATE/'T0.json')
    require(meta['sheet']==filehash(SHEET) and meta['preflight_base']==filehash(base.PREFLIGHT),'Review drift')
    target=base.PREFLIGHT.read_bytes()+b'\n'+(DESIGN/'LD_LE_PREFLIGHT.md').read_bytes()
    PREFLIGHT.parent.mkdir(exist_ok=True,parents=True)
    if not PREFLIGHT.exists():
        with PREFLIGHT.open('xb') as f:
            f.write(target)
    require(PREFLIGHT.read_bytes()==target,'Review was changed')
    if not (STATE/'AUDIT.json').exists():
        freeze(STATE/'AUDIT.json',dict(at=now(),merged=filehash(PREFLIGHT),original=meta['preflight_base'],
               sheet=meta['sheet'],units=BASE,base_leads=len(base.LEADS),supplemental=len(LEADS)))
    return read(STATE/'AUDIT.json')


def completed(code):
    require(code in BASE,'Unknown unit')
    name='W17-'+code
    matches=[p.parent for p in RAW.glob(name+'*/COMPLETE.json')
             if (p.parent.name==name or p.parent.name.removeprefix(name+'-repair').isdigit())]
    require(len(matches)==1,'Expected one complete '+name)
    d=matches[0]
    done=read(d/'COMPLETE.json')
    require(done['unit']==name and done['verified'] and not (d/'FAILED.json').exists(),'Not verified')
    for f,k in [('RESULT','result'),('COST','cost'),('CHECKS','checks')]:
        require(filehash(d/(f+'.json'))==done[k+'_sha256'],'Terminal hash mismatch')
    return d
