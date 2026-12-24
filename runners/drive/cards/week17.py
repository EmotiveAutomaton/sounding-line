"""Week 17 immutable campaign identity and dependencies.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
from pathlib import Path
import os
from runners.stage14.common import REPO, read, filehash
from .week15 import require

STATE = REPO/'.agent-state/drive-20261223/week17'
RAW = REPO/'results/phase_2_4_stage_15/raw/drive-week17-20261223'
PUB = RAW.parents[1]/'WEEK17'
DESIGN = REPO/'docs/design/stage-15/week17'
SHEET = DESIGN/'SHEET_2026-12-23.md'
PREFLIGHT = DESIGN/'GPT_PREFLIGHT_REVIEW.md'
FAMILIES = dict(DERIVE=2, SOCIAL=4, PERSON=6, NONFUNG=2, WASH=2)
BINDS = ['BIND']+[k+'-bind' for k in FAMILIES]
STUDIES = [f'{k}-{i+1}' for k,n in FAMILIES.items() for i in range(n)]
CALS = [k+'-cal' for k in STUDIES]
LEADS = 'DERIVE-1 SOCIAL-1 SOCIAL-2 PERSON-1 NONFUNG-1 WASH-1'.split()
CHECKS = ['CHECK17-'+k for k in LEADS]
PAIRS = [v for pair in zip(LEADS,CHECKS) for v in pair]
HOLM = 'CHECK17-holm'
COMPANIONS = [k for k in STUDIES if k not in LEADS]+['DERIVE-candor']
RESERVE = ['R1-DEEP-1000-BANKS','R2-FULL-CHESS-AND-SPEECH-SWEEP','R3-LEAVE-ONE-COHORT-OUT-AND-REPLAY','R4-GPT-EXTENSIONS']
EXTRA = ['EXT-'+x for x in 'VOICE PLAY HALO GAP PUPIL'.split()]
BASE = BINDS+CALS+PAIRS+[HOLM]+COMPANIONS+RESERVE[:3]+EXTRA+RESERVE[3:]
REQUEST = 'DC-20261223-R47'
CONDITIONAL = {
    'DERIVE-emogator':'emogator-vocal-bursts',
    'WASH-oddball-pupil':'lc-pupil-oddball-ds006480 lc-ganesalience-ds002011',
    'RLHF-5arena-human':'realhumaneval multipref dices-350 community-alignment xstest-overrefusal or-bench-overrefusal sycophancyeval-sharma elephant-sycophancy-2025 flipflop-multi-turn mediq-interactive-inquiry sotopia-episodes',
    'DERIVE-cremad':'crema-d-wav-multimodal',
    'PERSON-bfas-beh':'blain-deyoung-apophenia-osf atco2',
    'PERSON-ghost-v39':''
}


def poll():
    """An intake signal is a request for hash and semantics review only."""
    path=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])/'_handoffs/repo-requests'/REQUEST/'READY.json'
    doc=read(path) if path.is_file() else {}
    if doc:
        require(doc.get('commission')==REQUEST and isinstance(doc.get('slugs'),list),'Wrong R47 format')
    slugs=set(doc.get('slugs',[]))
    ghosts=[any((REPO/'docs/exchange/NS1/G'/stamp).glob('02-close*')) for stamp in ['dec22a','dec23a']]
    return dict(receipt=filehash(path) if doc else None, slugs=sorted(slugs),
                candidates=[k for k,v in CONDITIONAL.items() if (set(v.split())<=slugs if v else all(ghosts))],
                ghost=ghosts)


def completed(code):
    require(code in BASE or code in CONDITIONAL,'Unknown unit')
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


def parents(k):
    if k in BINDS:
        return []
    if k in CALS:
        return BINDS
    if k in PAIRS:
        return CALS
    if k==HOLM:
        return PAIRS
    if k in COMPANIONS:
        return [HOLM]
    if k in CONDITIONAL or k==RESERVE[0]:
        return COMPANIONS
    if k in EXTRA:
        return [RESERVE[2]]
    if k==RESERVE[-1]:
        return EXTRA
    return [RESERVE[RESERVE.index(k)-1]]
