"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""A1 only. Bind the complete July edition before evaluating pace."""
from .week19_run import need,now,sha,read,freeze,atomic,LOCAL,REPO
from .week19_reconcile import local
from .week19_history import publications,release_check
from .week19_cal import dependency
from .week19_bind import FILES as inputs
from .week19_chess_cal import D,PIN
FILES=inputs+['week19_reconcile.py','week19_kernel.py','week19_cal.py','week19_history.py',
             'week19_chess_match.py','week19_chess_layout.py','week19_chess_cal.py','week19_clocks.py']
PEAK=5
HUMAN=False
PREV=REPO/'docs/exchange/r48/W17-R2-FULL-CHESS-AND-SPEECH-SWEEP.md'
def review(args):
    need(args==['a1'],'Scope')
    a=local('chess-cal-pace')
    need(a['terminal']=='503d2b3ea50939bd64afa114fbbeba6f565473cbf100adc5b02f10cfa3fc6caf' and a['eligible'],'A1 controls')
    return dict(bind=dependency('spill-rebind','a1'),mask=PIN,cal=a['terminal'],reports=publications(),
        prior_report=sha(PREV),edition='2026-07',form='summary',target='universe')
def fixture():
    return release_check(range(11),[])and not release_check(range(10),[])
def execute(d,rec):
    need('May and June 2017' in PREV.read_text('utf8'),'Different prior months')
    n=read(D/'STRUCTURE.json')['universe']
    need(n==read(LOCAL/'chess-layout'/'STRUCTURE.json')['players'] and
         read(LOCAL/'chess-clocks'/'RESULT.json')['games']==89288421,'Census')
    matches=[]
    for p in PREV.parent.iterdir():
        if not p.is_file() or p.name.startswith('W19-') or p.suffix not in ('.md','.json'):continue
        text=p.read_text('utf8').lower()
        if any(t in text for t in ['lichess-2026-07','lichess july','july lichess','89,288,421','89288421']) or (
             'lichess' in text and 'july 2026' in text and p.suffix=='.md'):matches.append(sha(p))
    ok=not matches and release_check(range(n),[])
    return dict(n=n,known_edition='July 2026. No prior publication per sheet. May and June 2017 distinct.',
                matched_candidates=matches,eligible=bool(ok),human_fold=False,release=False)
