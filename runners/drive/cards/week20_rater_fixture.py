"""W20 CHECK20, independent implementation.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null of equivalent implementations differences vanish. Under
the alternative a scale, lag, coding or identity error yields a mismatch,
in either direction. Reversing coding can create false support. A misplaced
trial or incomplete sample can erase support or leak an adjacent choice.
Verdict bands per arm, exhaustive:
Require source, prior membership, bootstrap count and score dimensions to
agree exactly, and absolute numeric discrepancies strictly below 1e-8.
Any disagreement holds the row. Non-finite or partial draws are invalid.
"""
from .week20_run import HERE,LOCAL,read,sha,need,freeze
from . import week20_discrimination as extra
from . import week20_readback as remote
import hashlib

FILES=remote.FILES+['week20_readback.py','week20_discrimination.py',
                     '../../../docs/design/stage-15/week20/RATERS.md']
HUMAN=False
PEAK=1
TAIL="""
def run(k, report):
    require(k=='dices','Only DICES')
    p=Path.home()/'.local/share/sounding-line-archive/20261228-r49/dices-990/raw/ratings.csv'
    require(p.resolve(strict=True)==p and p.stat().st_size==20049458,'Physical source')
    a,b,c=frame(p,k)
    return supplemental(a,b,c,k,['midpoint','slope'],report)
"""


def source():
    # Compose the original restricted three-field reader with the measured
    # secondary instrument. No raw path or other data can enter the bundle.
    original=(HERE/'week20_dices.py').read_text(encoding='utf8')
    addition=(HERE/'week20_discrimination.py').read_text(encoding='utf8')
    one,sep,_=original.partition('def components(')
    _,mark,two=addition.partition('def code(')
    need(sep and mark and 'def frame(' in one and 'def fixture(' in two,'File order')
    return (one+mark+two+TAIL).encode('utf8')


def expected():
    t=remote.ticket('dices01')
    t['attempt']='dices02'
    t['files']['week20_dices.py']=hashlib.sha256(source()).hexdigest()
    return t


def prepare():
    fixture=remote.completed('rater-fixture')
    need(fixture['package']==expected()['files']['week20_dices.py'] and
         fixture['verified'],'Missing package fixture')
    d=remote.SPARK/'dices02'
    d.mkdir(exist_ok=False)
    with (d/'week20_dices.py').open('xb')as f:f.write(source())
    freeze(d/'TICKET.json',expected())
    need(sha(d/'week20_dices.py')==read(d/'TICKET.json')['files']['week20_dices.py'],'Staging error')
    return sha(d/'TICKET.json')


def fixture():return extra.fixture()
def review(args):
    need(args==['test'],'Fixture only')
    return dict(files=expected()['files'])


def execute(d,rec):
    # Exercise the exact bundled code with a small synthetic graph only.
    import importlib.util
    import numpy as np
    dest=d/'work/fixture.py'
    with dest.open('xb')as f:f.write(source())
    need(sha(dest)==rec['parameters']['files']['week20_dices.py'],'Source check')
    spec=importlib.util.spec_from_file_location('rater_fixture',dest)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    need(mod.fixture() and callable(mod.run),'Supplied instrument')
    a=np.repeat(np.arange(48),30);b=np.tile(np.arange(30),48)
    c=mod.connect(b,b)
    for mode in ('midpoint','slope'):
        x=mod.simulate(a,b,c,'dices',mode)
        y=extra.simulate(a,b,c,'dices',mode)
        for i in range(10):
            row=x(i)
            need(row==y(i) and len(row)==5 and set(row)<={0,1},'Measurement mismatch')
    return dict(verified=True,package=sha(dest),human_fold=False,release=False)
