"""Shared functions used by the Week 19 implementation.

DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2, 3 and 5 and CONTROLS §6.
Gates, null/alternative/direction: under the null leakage or reuse can give a false gain.
Under the alternative a broken join or collapsed fit can erase the planted gain.
Test each control in its own direction, exhaust the bank and preserve failures.
Verdict bands per arm, exhaustive: missing support holds that arm, a failed control
voids its dependent comparison, otherwise require independent verification before release.
"""
from collections import Counter
from pathlib import Path
from contextlib import contextmanager
import os
import sys


@contextmanager
def support():
    here=Path(__file__).resolve().parent
    sealed=here.parent/'sealed'
    paths=[here,sealed,sealed/'week6-sm-science']
    orig=sys.path[:]
    try:
        sys.path[:0]=list(map(str,paths))
        import week6_sealed_support_v1 as base
        import independent_release as independent
        import r48_forms
        for mod,folder in ((base,here),(independent,paths[2]),(r48_forms,sealed)):
            if Path(mod.__file__).resolve().parent!=folder or base.MIN_N!=11:
                raise RuntimeError('Wrong release implementation')
        yield base,independent,r48_forms
    finally:
        sys.path[:]=orig


def strict(universe,known,new):
    if not universe or any(not group or not group<=universe for group in new):
        return False
    # Include known-only people and all complements. An unsafe history does
    # not permit an exception even on an already released roster.
    domain=universe.union(*known)
    counts=Counter(tuple(p in g for g in (universe,*known,*new)) for p in domain)
    return bool(counts) and min(counts.values())>=11
