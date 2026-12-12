"""Week 11, SOC1-rules. Each rule varies alone in the same seeded invented worlds.

DESIGN CHECK (LESSONS 2–5). A new random stream or a changed comparison grid
can reverse a ranking by chance. Pair each cell with the original seed and
hold the original people count, rounds, weights and ability distribution fixed.
"""
import difflib
import importlib.util
from pathlib import Path
import tempfile

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle


SWITCHES = {'all_contests':{'every_outcome':True}, 'belief_decay':{'decay_belief':True},
            'step_four':{'step_multiplier':4}, 'step_eight':{'step_multiplier':8}}


def changes(source):
    substitutions = [
        ('pride_step=STATUS_STEP, fear_step=FEAR_STEP):',
         'pride_step=STATUS_STEP, fear_step=FEAR_STEP, *, every_outcome=False, decay_belief=False, step_multiplier=1):'),
        ('    N, T, R = int(n_agents)', '    pride_step *= step_multiplier\n    N, T, R = int(n_agents)'),
        ('        s[rr, A] += (fight & wAf) * (pride_step * PRIDE[rr, A]) - loseA * (pride_step * SHAME[rr, A])',
         '        status_win_a, status_win_b = (winA, winB) if every_outcome else (fight & wAf, fight & ~wAf)\n'
         '        s[rr, A] += status_win_a * (pride_step * PRIDE[rr, A]) - status_win_b * (pride_step * SHAME[rr, A])'),
        ('        s[rr, B] += (fight & ~wAf) * (pride_step * PRIDE[rr, B]) - loseB * (pride_step * SHAME[rr, B])',
         '        s[rr, B] += status_win_b * (pride_step * PRIDE[rr, B]) - status_win_a * (pride_step * SHAME[rr, B])'),
        ('        s *= (1.0 - DECAY)', '        if decay_belief:\n            b *= (1.0 - DECAY)\n        s *= (1.0 - DECAY)')]
    for old, new in substitutions:
        if source.count(old) != 1:
            raise ValueError('The supplied social model differs from the reviewed source')
        source = source.replace(old, new)
    return source


def local_module(directory):
    original = (bundle.BASE/'social_world.py').read_text('utf8')
    changed = changes(original)
    path = directory/'social_world_rules.py'
    diff = ''.join(difflib.unified_diff(original.splitlines(True), changed.splitlines(True),
                                        fromfile='bundle/social_world.py', tofile=path.name))
    for dest, text in ((path, changed), (directory/'rules.diff', diff)):
        if dest.is_file() and dest.read_bytes() != text.encode():
            raise ValueError('Different rule source in this work directory')
        if not dest.exists():
            dest.write_bytes(text.encode())
    spec = importlib.util.spec_from_file_location('week11_pinned_social_rules', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixture(original):
    with tempfile.TemporaryDirectory() as folder:
        changed = local_module(Path(folder))
        args = dict(n_agents=12, n_rounds=120, n_rep=8, seed=42, k=0)
        base = original.measures(original.simulate(**args))
        def matches(left, right):
            return all(np.array_equal(left[k], right[k], equal_nan=True) for k in original.MEASURE_KEYS)
        assert matches(base, changed.measures(changed.simulate(**args)))
        for options in SWITCHES.values():
            assert not matches(base, changed.measures(changed.simulate(**args, **options)))
        for off, switch in [('status','all_contests'), ('fear','belief_decay'), ('status','step_eight')]:
            control = original.measures(original.simulate(**args, **{off:False}))
            modified = changed.measures(changed.simulate(**args, **{off:False}, **SWITCHES[switch]))
            assert matches(control, modified)
    return dict(default_matches=True, four_one_at_a_time_runs=True, disabled_channels_match=True)


def run(directory, plan):
    world = local_module(directory)
    cases = plan.cells()
    rows = []
    for name, options in SWITCHES.items():
        for index, case in enumerate(cases):
            file = directory/f'{name}-{index:03}.json'
            if file.is_file():
                row = read(file)
                if row['case'] != list(case) or row['switch'] != name:
                    raise ValueError('Rule checkpoint differs')
            else:
                _, n, spread, form, unequal, step, fear = case
                result = world.simulate(n_agents=n, n_rounds=plan.T, spread=spread, unequal=bool(unequal),
                                        n_rep=30, seed=42, k=index, pride_step=step, fear_step=fear,
                                        **plan.FORMS[form], **options)
                values = {}
                for metric, value in world.measures(result).items():
                    finite = value[np.isfinite(value)]
                    values[metric] = np.percentile(finite,[50,10,90]).tolist() if finite.size else None
                row = dict(switch=name, case=list(case), original_seed_index=index, worlds=30, measures=values)
                atomic(file, row)
            rows.append(row)
    atomic(directory/'execute_SUMMARY.json', dict(unit='SOC1-rules', switches=SWITCHES, seed=42,
           rounds=plan.T, cases=rows, treatment_of_shared_contests='No status winner or loser when both share.'))


def check(directory, plan):
    p = directory/'execute_SUMMARY.json'
    data = read(p)
    expected = [(name, list(case)) for name in SWITCHES for case in plan.cells()]
    if [(r['switch'],r['case']) for r in data['cases']] != expected:
        raise ValueError('Incomplete social rule grid')
    return {f.name:filehash(f) for f in (p, directory/'rules.diff', directory/'social_world_rules.py')}
