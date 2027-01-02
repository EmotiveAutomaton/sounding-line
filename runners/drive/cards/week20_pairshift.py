"""Paired shifts in item location with two definitions of sensitivity.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, item and group imbalance can inflate false positives.
A null count above ten or planted recovery below 170 at .25 holds the arm.
Under the alternative, saturation can suppress recovery of a planted shift.
Off-center item mixtures can inflate the rate of false positives in
the fixed-reference rival even when the effect about the mean is zero.
A slope about a fixed external reference can mimic a response bias when
items are off center. Test both reference points. No selected arm.
Verdict bands per arm, exhaustive:
Invalidity or any replay mismatch holds the diagnostic. Excess null calls,
insufficient or nonmonotone recovery holds detection. Rival excess denies
specificity. All banks must pass for robustness within this simulation.
"""
import numpy as np
from . import week20_pairs as base
from . import week20_shiftcheck as check
from . import week20_pairverdict as audit
from .week20_source import need, sha, read, DESIGN, LOCAL, completed, freeze, tick

SEAL = '3401ad06da45020dfe540644123f80b192e2b122c108118bad9d14a006563646'
HUMAN = False
PEAK = 1
FILES = audit.FILES + ['week20_pairverdict.py', 'week20_shiftcheck.py',
                       '../../../docs/design/stage-15/week20/DICES_SHIFT.md',
                       '../../../docs/design/stage-15/week20/DICES_SHIFT.json']
SHIFTS = (-1, 0, 1)


def review(args):
    phase, shard = args
    need(phase == 'stress' and shard in list('01234'), 'Shard')
    p = DESIGN / 'DICES_SHIFT.json'
    need(sha(p) == SEAL, 'Diagnostic pin')
    reg = read(p)
    need(reg['parent_terminal'] == sha(LOCAL/'pairs-verified-depth'/'BLOCK_DONE.json')
         and reg['parent_seal'] == base.SEAL and reg['design'] == sha(DESIGN/'DICES_SHIFT.md')
         and reg['parent_audit'] == sha(LOCAL.parent.parent/'DICES_PAIRS_AUDIT.json')
         and reg['panels'] == 200 and reg['shift'] == list(SHIFTS)
         and not reg['release'] and not reg['human'], 'Parent pins')
    prior = completed('pairs-verified-depth')
    need(prior['verified'] and prior['registration'] == base.SEAL and
         all(prior['gates'][str(n)]['direction']['specificity'] for n in (200, 1000, 2000)),
         'Unverified parent')
    return dict(registration=SEAL, source=sha(base.source()), indices=list(range(int(shard), 200, 5)))


def simulate(i, r, item, group, f):
    rng = np.random.default_rng([20261230, 730, i])
    error = rng.normal(size=r.size)
    z = rng.normal(size=int(item.max())+1)[item]
    shared = .80*rng.normal(size=f[1])[group]
    effect = rng.normal(size=f[0])[r]
    signs = np.random.default_rng([20261230, 730, i, 499]).choice([-1., 1.], size=(f[1], 499))

    def test(v, band=.30):
        y = np.where(np.abs(v) < band, 0., np.sign(v))
        return base.score(f, base.cells(f, y, item, 0), signs)

    rows = []
    for shift in SHIFTS:
        x = z + shift
        simple = error + .65*x
        full = simple + shared
        rows.append([test(simple), test(full)]
                    + [test(full + a*effect) for a in base.DOSE]
                    + [test(full, .30*np.exp(.25*effect)),
                       test(full + .25*effect*z), test(full + .25*effect*x)])
    need(rows[1][-1] == rows[1][-2], 'Reference origin')
    return np.asarray(rows)


def tally(data):
    need(data.shape == (200, 3, 8, 4) and np.array_equal(data[:, 1, 6], data[:, 1, 7]),
         'Paired reference')
    result = {}
    for i, shift in enumerate(SHIFTS):
        both = [audit.evaluate(data[:, i, [0,1,2,3,4,5,k]]) for k in (6, 7)]
        a, b = both
        result[str(shift)] = dict(calls=a['calls'] + b['calls'][-1:],
                                  invalid=a['invalid'] + b['invalid'][-1:],
                                  detection=a['detection'], centered=a['specificity'],
                                  fixed=b['specificity'])
    need(check.tally(data) == result, 'Independent decision')
    return result


def fixture():
    r = np.r_[np.repeat(np.arange(13), 12), 13]
    b = np.r_[np.tile(np.arange(12), 13), 0]
    c = np.maximum(0, b-1)
    a = simulate(25000, r, b, c, base.geometry(r, b, c))
    t = check.generate(check.second.Replay(r, b, c), 25000)
    need(np.max(np.abs(a-t)) < 1.e-8 and np.array_equal(a[..., 3], t[..., 3])
         and not np.array_equal(a[0, 6], a[0, 7]), 'Constructed rotation')
    z = np.zeros((200, 3, 8, 4))
    z[..., 1] = 1.
    z[..., 2] = .05
    z[:, :, 2:5, 0] = 2.
    z[:, :, 2:5, 3] = 1.
    z[:11, 2, 7, 0] = 2.
    z[:11, 2, 7, 3] = 1.
    result = tally(z)
    need(result['0']['fixed'] and not result['1']['fixed'] and result['1']['centered'],
         'Rival false positive direction')
    return True


def execute(d, rec):
    who, item, group = base.parent.frame(base.source(), 'dices')
    f = base.geometry(who, item, group)
    replay = check.build()
    need(f[-1] == replay.total and len(f[2]) == 71913 and f[1] == 986, 'Coverage')
    files = {}
    gap = 0.
    ids = rec['parameters']['indices']
    for j, i in enumerate(ids):
        first = simulate(i, who, item, group, f)
        second = check.generate(replay, i)
        diff = float(np.max(np.abs(first-second)))
        need(diff < 1.e-8 and np.array_equal(first[..., 3], second[..., 3]), 'Replay')
        gap = max(diff, gap)
        p = d/'work'/f'p{i:04}.json'
        freeze(p, dict(index=i, values=first.tolist(), gap=diff))
        files[str(i)] = sha(p)
        if j % 4 == 0 or j+1 == len(ids):
            tick(d, 'paired stress and replay', j+1)
    return dict(registration=SEAL, max_gap=gap, files=files, verified=True,
                human_fold=False, release=False)
