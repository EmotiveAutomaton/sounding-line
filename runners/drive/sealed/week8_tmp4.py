"""TMP4 returns only counts of distinct authors, using the installed disclosure gate."""
from pathlib import Path
from tempfile import TemporaryDirectory
from independent_release import Entry, decide
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure, write_tables
from runners.drive.sealed import week8_dp_source as source
from runners.drive.sealed import week8_tmp2_source as dj
from runners.drive.sealed.r48_forms import choose


def forms(universe, groups):
    # DJ step 6 also forbids neighboring released totals. Apply it before
    # selecting the registered form. All counts and n have the same unit.
    entries = []
    counts = []
    for i, name in enumerate(source.MEASURES, 1):
        people = frozenset(groups[name])
        n = len(people)
        if n >= 11 and all(abs(n-previous)>=11 for previous in counts):
            entries.append(Entry(dict(measure=i, count=n, n=n), people))
            counts.append(n)
    fine = [(1,'counts',entries)] if entries else []
    allowed, _ = decide(fine, universe, [])
    complete = {r['measure'] for r in allowed.get('counts',[])}
    visible = [e for e in entries if e.fields['measure'] in complete]
    coarse = [e for e in visible if e.fields['measure'] in (1,10,11)]
    # This form reports the exact eligible census. Both endpoints are that
    # count because the quantity is a file total with no sampling uncertainty.
    retained = frozenset(groups['kept'])
    n = len(retained)
    summary = [Entry(dict(estimate=n,lower=n,upper=n,n=n),retained)] if n>=11 else []
    return choose(dict(fine=[(1,'counts',visible)] if visible else [],
                       coarse=[(1,'counts',coarse)] if coarse else [],
                       summary=[(1,'summary',summary)] if summary else []),universe,[])


def run(root, out, config):
    if config['real_image']:
        dj.check_image()
    dj.verify(root,config['files'])
    with TemporaryDirectory() as scratch:
        universe, groups = source.repair(root, config['files'], Path(scratch))
        result = forms(universe, groups)
        if result != forms(set(universe), {k:set(v) for k,v in groups.items()}):
            raise SealedFailure(14,'Count replay differs')
    write_tables(out,result)
