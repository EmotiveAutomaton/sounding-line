"""Exercise the waiting second-diary call on the supplied long-diary construction.

DESIGN CHECK (2026-12-14)
Lessons read: LESSONS sections 3–5, known answers, shuffled references and
exhaustive decisions. The two constructed files exercise an existing operator.
Under the null of unrelated needs and stress, explained variation in intact
records should resemble the link-shuffled reference. Under the alternative
of stress following persistent needs, intact records should show greater
explained variation and adjustment can remove carry.
Gates, null/alternative/direction: the day shuffle breaks carry and the link
shuffle breaks the needs-to-stress link. Under either broken relation, more
than 20 positives in 200 makes a positive reading unreliable. The veto guards
false positives. A residual world can pass both gates. An autonomous carry
can persist after adjustment, including in a world where needs explain stress.
Verdict bands per arm, exhaustive: absent intervals, absent shuffle bands or
inadequate carry give void. Explained lower bound above its shuffle band and
carry-ratio upper bound below the specified bar give met, subject to both
shuffle vetoes. A ratio lower bound above the bar gives missed. Remaining
cases, including intervals touching the bar, give undecided. At 0.5 and 0.25
the same file and operator are used. Neither case estimates a detection rate.
"""
import numpy as np

from . import week11_bundle as bundle
from runners.stage14.common import filehash, freeze, read

UNIT = 'STR2-second-diary-rehearsal-ledger2'
KIND = 'stress_is_residual'
BARS = (0.5, 0.25)


def design(unit):
    if unit != UNIT:
        raise ValueError('Unregistered STR2 rehearsal')
    pins = bundle.materialize()
    paths = [bundle.BASE / 'pf_stress_short.py', bundle.BASE / 'ops' / 'op_pid.py']
    from . import week11_income_gear as gear
    expected = {p: pins[p] for p in paths}
    expected.update({gear.TOPUP: gear.TOPUP_SHA256, gear.TOPUP_BUNDLE: gear.TOPUP_BUNDLE_SHA256,
                     gear.INCOME_SHEET: gear.INCOME_SHA256})
    return dict(inputs=[*expected, gear.__file__], expected=expected, source='constructed',
                peak=1, cap=1800, operations=['execute'])


def fixture():
    op = bundle.operator('pid')
    sample = dict(carry_s={'lo': .6}, explained={'lo': .4}, ratio={'lo': .30, 'hi': .40},
                  bands={'carry_s': .1, 'explained': .1})
    at_bars = [op.stress_verdict(sample, KIND, bar)['verdict'] for bar in BARS]
    if at_bars != ['met', 'missed']:
        raise ValueError('The two registered bars did not separate a known ratio')
    sample['shuffles'] = {KIND: {'n': 200, 'met': 21}}
    if op.stress_verdict(sample, KIND, .5)['verdict'] != 'void':
        raise ValueError('Day-shuffle veto failed')
    return dict(bars=at_bars, shuffle_veto='void')


def run(unit, directory, mode):
    if unit != UNIT or mode != 'execute':
        raise ValueError('Unregistered operation')
    op = bundle.operator('pid')
    import pf_stress_short as generator
    people, days, missing = generator.SHAPES[1]
    cases = {}
    # One published seed per case checks the file-to-verdict path, not a recovery rate.
    for index in (1, 5):
        world, reliability, own_share = generator.CELLS[index]
        rng = np.random.default_rng([42, 7, 1, index, 0])
        arrays = op.simulate_stress(rng, people, days, world, rel=reliability,
                                    own=own_share, K=6, miss=missing)
        path = directory / (world + '.npz')
        np.savez(path, person=arrays[0], order=arrays[1], needs=arrays[2], stress=arrays[3])
        with np.load(path, allow_pickle=False) as data:
            result = op.stress_residual(data['person'], data['order'], data['needs'], data['stress'],
                                        B=2000, n_shuffle=200, seed=0)
        cases[world] = dict(own_share=own_share, file_sha256=filehash(path), result=result,
                            verdicts={str(b): op.stress_verdict(result, KIND, b) for b in BARS})
        freeze(directory / (world + '.json'), cases[world])
    freeze(directory / 'execute_SUMMARY.json', dict(unit=unit, constructed=True, cases=cases))


def check(unit, directory):
    summary = read(directory / 'execute_SUMMARY.json')
    if summary['unit'] != unit or not summary['constructed'] or set(summary['cases']) != {'RESIDUAL', 'OWN'}:
        raise ValueError('Incomplete rehearsal')
    op = bundle.operator('pid')
    files = ['execute_SUMMARY.json']
    for world, case in summary['cases'].items():
        result = case['result']
        counts = result['counts']
        if counts['B'] != 2000 or counts['n_people'] != 500 or counts['n_pairs'] <= 0:
            raise ValueError('Unexpected long-diary support')
        if any(result[k][KIND]['n'] != 200 for k in ('shuffles', 'shuffles_link')):
            raise ValueError('Incomplete shuffle series')
        if case['verdicts'] != {str(b): op.stress_verdict(result, KIND, b) for b in BARS}:
            raise ValueError('Verdict does not match the registered operator')
        if read(directory / (world + '.json')) != case or filehash(directory / (world + '.npz')) != case['file_sha256']:
            raise ValueError('Made file or checkpoint changed')
        files.extend([world + '.json', world + '.npz'])
    return {name: filehash(directory / name) for name in files}
