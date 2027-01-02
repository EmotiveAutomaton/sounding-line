"""Dimension-only paired controls on W, with no private rows or keys.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Under the null leakage or polarity errors inflate calls. Under a planted
alternative a weak, missigned or over-shrunk instrument loses recovery.
Require both nulls <=10/200 and sum <=18, nondecreasing recovery and the
registered middle minimum. Incomplete, nonfinite or other failures hold
this arm. No human admission from an engineering test.
"""
from . import week21_natural as transfer,week21_bank as bank
from .week21_run import LOCAL,sha,need
FILES=transfer.FILES+['week21_natural.py']
HUMAN=False
PEAK=3
def review(args):
    need(args[0]=='candor','Only this target')
    n=bank.receipt('candor-components')['groups']
    need(type(n) is int and 11<=n<=1656,'Coverage')
    return dict(**bank.review_slice(args),inventory=sha(LOCAL/'candor-components/BLOCK_DONE.json'),groups=n,
                layout='equal simulated panels per component',human_admission=False)

fixture=transfer.fixture
execute=transfer.execute
