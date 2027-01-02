"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from . import week20_bipartite as primary
from . import week20_discrimination as additional
from .week20_gate import DEF,completed,need,admissible,LOCAL,sha,controls,tick
from .week20_source import entries,pin

FILES=DEF+['week20_bipartite.py','week20_discrimination.py',
           '../../../docs/design/stage-15/week20/RATERS.md']
HUMAN=False
PEAK=2
def fixture():return controls() and additional.fixture()
def review(args):
    need(args==['multipico'] and completed('cmp-multi')['panels']==200,'Separate threshold')
    return dict(first=sha(LOCAL/'cmp-multi/BLOCK_DONE.json'),source=admissible('multipico'),
                entries=[r['sha256'] for r in entries('multipico')])
def execute(d,rec):
    k,=rec['args']
    row,=[r for r in entries(k) if r['path'].endswith('/ratings.csv')]
    a,b,c=primary.frame(pin(row),k)
    return additional.supplemental(a,b,c,k,['slope'],lambda r:tick(d,r['measure'],r['completed']))
