"""Stage 15 W20-DERIVE-1 measurement and synthetic controls
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Both smooth elliptical noise and within-speaker independent shifts should
lack the paired gain and gap together. Too many calls mean optimistic bias.
Under the alternative the two planted geometries should show greater
joint recovery as the dose increases. A weak
middle dose or reversal means sensitivity is inadequate. Unremoved nuisance
can inflate both. Actor or script leakage invalidates the fold in either world.
Verdict bands per arm, exhaustive:
Require 200 finite panels, each null <=10, joint <=18, held nuisance cosine
strictly below .10, both ordered recovery sequences and both middle counts
>=185. Only that intersection qualifies the next check. Any threshold miss
holds this instrument. Missing fits, empty groups and nonfinite inputs are
execution errors. Never replace a failed panel or discard a null.
"""
from .week20_gate import *
from . import week20_geometry as g
FILES=DEF+['week20_geometry.py','../../../docs/design/stage-15/week20/GEOMETRY.md']
HUMAN=False
PEAK=2
def review(args):
    need(args==['test'],'scope')
    return dict(bind=sha(DESIGN/'BIND_VERIFIED.json'))
def fixture():return g.fixture()
def execute(d,rec):
    # Deliberately off-roster, no registered panel and no human observations.
    r=g.stream('geometric integration fixture')
    person=np.repeat(np.arange(16),60)
    script=np.tile(np.arange(6),160)
    clip=np.arange(len(person))
    x=r.normal(size=(len(clip),16))
    z=r.normal(size=(len(clip),4))
    tr,te=next(g.split('crema',person,script))
    done=[]
    def progress(i):
        tick(d,'fixture method',i)
        done.append(i)
    row=g.runfold('crema',x,z,person,script,clip,tr,te,r,progress)
    need(done==list(range(1,25))and np.isfinite(row['loggain']).all()and
         0<=row['corner']<=1.000001 and 0<=row['corner_tail']<=1 and
         np.isfinite(row['void']) and row['order'] in g.RANKS,'Fixture')
    return dict(methods=len(done),ranks=len(g.RANKS),starts=16,limit=150,matched=1000,
                panels=0,tested=True,human_fold=False,release=False)
