"""Fixed six-slot family. CHECK16 disagreements never reduce multiplicity.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
from . import week16 as reg, week16_audit as audit
from .week15 import require
from runners.stage14.common import read

FAMILY=('SPEECH-1','WASH-1','WASH-2a','PERSON-1','PERSON-2','ROOM-1')
BANKS=('SPEECH-cal','WASH-1-cal','WASH-2-cal','PERSON-1-cal','PERSON-2-cal','ROOM-1-cal')


def inputs(u):
    return [Path(audit.__file__)]+[reg.completed(k)/'RESULT.json' for k in BANKS]


def adjust(counts):
    """Step down in increasing order. Missing or withheld tests have p=1."""
    require(set(counts)==set(FAMILY),'Changed the registered family')
    require(all(type(k)==int and 0<=k<=2000 for k in counts.values()),'Invalid draw count')
    numerator=0
    out={}
    for i,k in enumerate(sorted(FAMILY,key=counts.__getitem__)):
        numerator=max(numerator,min(2001,(6-i)*(1+counts[k])))
        out[k]=dict(p=(counts[k]+1)/2001,adjusted=numerator/2001,
                    passes=numerator*20<2001)
    return out


def decision(k, stats, passed):
    floor=.02 if k.startswith('WASH-') else .005
    if k=='PERSON-2':
        if stats['B_minus_A']<0 and stats['hi']<.001:
            return 'against'
    elif stats['hi']<0:
        return 'against'
    extra=(stats['hcp_gain']>0 if k=='PERSON-1' else
           stats['rotations_below']>=190 and stats['point']>stats['rotation95']
           if k=='PERSON-2' else True)
    if passed and extra and stats['point']>=floor and stats['lo']>0:
        return 'met'
    return 'missed' if stats['hi']<floor else 'could not say'


def family(pairs, screens):
    require(set(pairs)==set(screens)==set(FAMILY) and all(type(v)==bool for v in screens.values()),
            'Missing lead or calibration')
    counts={}
    rows=[]
    for k in FAMILY:
        first,second=pairs[k]
        parity=audit.parity(first,second)
        scored=first['support']=='scored'
        clock_held=k=='PERSON-2' and scored and first['counts'].get('scheduled_keys',0)==0
        eligible=parity and screens[k] and scored and not clock_held
        counts[k]=first['tail_count'] if eligible else 2000
        rows.append(dict(unit=k,parity=parity,qualified=screens[k],eligible=eligible,
                         reason=('disagreement' if not parity else 'calibration' if first['support']=='calibration held'
                                 else 'insufficient support' if not scored
                                 else 'scheduled adjacency unavailable' if clock_held
                                 else 'calibration' if not screens[k] else 'eligible')))
    for k,x in adjust(counts).items():
        row=next(r for r in rows if r['unit']==k)
        stats=pairs[k][0]['statistics']
        row.update(**x,word=(decision(k,stats,x['passes']) if row['eligible'] else
                             'quarantined' if not row['parity'] else 'could not say'))
    return dict(sample=6,rows=rows,limit='An ineligible test retains a place at one and carries no positive claim.')


def fixture(u):
    counts=dict(zip(FAMILY,[0,0,26,26,1500,2000]))
    z=adjust(counts)
    require(z[FAMILY[0]]['adjusted']==6/2001 and z[FAMILY[1]]==z[FAMILY[0]] and
            not z[FAMILY[2]]['passes'] and z[FAMILY[-1]]['adjusted']==1,'Holm family drift')
    return dict(positions=6,draws=2000,plus_one=True,ties=True)


def run():
    def data(k):
        return read(reg.completed(k)/'RESULT.json')
    pairs={k:(data(k),data('CHECK16-'+k)) for k in FAMILY}
    return family(pairs,{k:data(b)['qualified'] for k,b in zip(FAMILY,BANKS)})


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,run)
