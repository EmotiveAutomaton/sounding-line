"""Week 16 dependency order and local evidence roots.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from runners.stage14.common import REPO, filehash, read
from runners.drive.cards.week15 import require

DESIGN = REPO/'docs/design/stage-15/week16'
SHEET = DESIGN/'SHEET_2026-12-22.md'
STATE = REPO/'.agent-state/drive-20261222/week16'
RAW = REPO/'results/phase_2_4_stage_15/raw/drive-week16-20261222'
PUB = RAW.parents[1]/'WEEK16'
FAMILIES = 'SPEECH WASH PERSON ROOM REPAIR'.split()
BINDS = ['BIND']+[x+'-bind' for x in FAMILIES]
CALS = [x+'-cal' for x in 'SPEECH SPEECH-2 SPEECH-3 WASH-1 WASH-2 WASH-3 PERSON-1 PERSON-2 ROOM-1 REPAIR-1'.split()]
LEADS = 'PERSON-1 WASH-1 WASH-2a ROOM-1 SPEECH-1 PERSON-2'.split()
HOLM = 'CHECK16-holm'
PAIRS = [i for x in LEADS for i in (x,'CHECK16-'+x)]
WAVE3 = 'SPEECH-2 SPEECH-3 SPEECH-candor WASH-2b WASH-2c WASH-3 PERSON-0076 PERSON-seamless ROOM-meetings REPAIR-1'.split()
CONDITIONAL = 'WASH-urai REPAIR-cheng WASH-habit-prune PERSON-0075 ROOM-habermas COOL-costello WASH-pharmaco PERSON-ghost-bounds'.split()
# December 23 curator instruction applies only to the six received sources.
WHILE_CANDOR = ('WASH-urai','REPAIR-cheng','WASH-habit-prune','PERSON-0075','ROOM-habermas','WASH-pharmaco')
RESERVE = 'R1-PERSON-aspects R2-WASH-diurnal-atus R3-SPEECH-chunk-overwriting R4-DEEP-BANKS'.split()
BEFORE_ATTENTION = ('COOL-costello', *RESERVE)
BASE = BINDS + CALS + PAIRS + [HOLM] + WAVE3 + RESERVE
assert len(set(BASE)) == len(BASE) == 43


def completed(unit):
    dirs = [p.parent for p in RAW.glob('W16-'+unit+'*/COMPLETE.json')
            if read(p)['unit']=='W16-'+unit]
    require(len(dirs)==1, 'Missing or ambiguous parent '+unit)
    d = dirs[0]
    rec = read(d/'COMPLETE.json')
    require(rec['verified'] and all(rec[k+'_sha256']==filehash(d/(k.upper()+'.json'))
                                   for k in ['cost','result','checks']), 'Parent changed')
    checks = read(d/'CHECKS.json')
    require(checks['replayed'] and checks['files'] and
            all(filehash(d/p)==h for p,h in checks['files'].items()),'Parent checkpoints')
    return d


def parents(u):
    if u=='BIND':
        return []
    if u in BINDS:
        return ['BIND']
    if u in CALS:
        return BINDS
    if u in LEADS:
        return CALS
    if u in PAIRS:
        return [u.removeprefix('CHECK16-')]
    if u==HOLM:
        return PAIRS
    if u in WAVE3:
        return [HOLM]
    if u in WHILE_CANDOR:
        return [k for k in WAVE3 if k!='SPEECH-candor']+list(WHILE_CANDOR[:WHILE_CANDOR.index(u)])
    if u in BEFORE_ATTENTION:
        return ([k for k in WAVE3 if k!='SPEECH-candor']+list(WHILE_CANDOR)
                +list(BEFORE_ATTENTION[:BEFORE_ATTENTION.index(u)]))
    if u in CONDITIONAL:
        return WAVE3
    raise ValueError(u)
