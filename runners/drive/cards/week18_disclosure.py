"""Fail closed on small historical joint partitions before estimates are computed.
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


def allowance(used,additional):
    return type(used) is int and type(additional) is int and 0<=used<5 and 0<additional<=5-used


def pooled_precheck(source,people,universe,history,used=None,number=1):
    if os.name!='nt':
        raise RuntimeError('Workstation required')
    with support() as (base,independent,form):
        def deny():
            raise base.SealedFailure(12,'Hold pooled release')
        if history is None or source not in ('CANDOR','MIDUS','PANDORA'):
            deny()
        people,universe=frozenset(people),frozenset(universe)
        known=tuple(frozenset(g) for g in history)
        if source=='PANDORA' and (len(people)!=868 or not allowance(used,number)):
            deny()
        if not strict(universe,known,[people]):
            deny()
        # Values are fixed sentinels in process memory only. The real writer
        # must repeat the partition test against authenticated actual rosters.
        row=independent.Entry(dict(n=len(people),estimate=0.,lower=0.,upper=0.),people)
        tables=[(1,'summary',[row])]
        forms=dict(fine=[],coarse=[],summary=tables)
        safe=form.choose(forms,universe,known)
        second,_=independent.decide(tables,universe,known)
        if safe!=second or len(safe.get('summary',[]))!=1:
            deny()
        return True


def fixture():
    with support() as (base,_,_):
        u=set(range(44))
        assert pooled_precheck('CANDOR',u,u,[set(range(22))])
        assert pooled_precheck('MIDUS',range(11),u,[])
        assert pooled_precheck('PANDORA',range(868),range(890),[],4)
        # Includes a singleton intersection even though the marginal cells pass.
        bad=[('CANDOR',range(10),u,[],None),
             ('MIDUS',range(34),u,[],None),
             ('CANDOR',range(12),u,[set(range(11,33))],None),
             ('CANDOR',u,u,[set(range(10))],None),
             ('PANDORA',range(868),range(890),[],5),
             ('PANDORA',range(868),range(890),[],None),
             ('PANDORA',range(870),range(890),[],1)]
        for args in bad:
            try:
                pooled_precheck(*args)
            except base.SealedFailure as e:
                assert e.code==12
            else:
                raise AssertionError('Invalid release allowed')
        assert not allowance(4,2) and not allowance(True,1)
    return '3 eligible fixtures, 7 guarded holds, 2 invalid budgets'


if __name__=='__main__':
    print(fixture())
