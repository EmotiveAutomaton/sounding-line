"""Round 40 INV6. Every pair of the documented positive-affect items in diary 0064.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§3–5.
Gates, null/alternative/direction: Under the null of equal slopes the
whole-person interval for their difference centers on zero. Under the
alternative either item can fall further per unit of sadness. An interval
past either side of the equivalence margin counts symmetrically. Five complete
occasions per person and pair prevent an apparent difference from unequal
item rosters. Sparse support can widen the interval in either direction.
Verdict bands per arm, exhaustive: wholly inside ±0.03 gives alike; wholly
at or past either boundary gives differ. Every other interval, missing estimate
or unsupported pair gives could not say, using the original operator.
"""
from itertools import combinations
from pathlib import Path

import pandas as pd

from runners.stage14.common import read
from . import week9_r40 as common
from . import week9_r40_diaries as diaries
from .week9_r40 import check

UNIT = 'INV6-pleasant-pairs-0064'
POSITIVE = ('active', 'alert', 'attentive', 'determined', 'enthusiastic',
            'excited', 'inspired', 'interested', 'proud', 'strong')
CLASSES = {'met': 'alike', 'missed': 'differ', 'undecided': 'could not say',
           'void': 'could not say'}


def design(unit):
    if unit != UNIT:
        raise ValueError('No reviewed positive-item dictionary for this unit')
    _, _, inputs, pins = diaries.items.binding('0064', ['sad', *POSITIVE])
    dictionary, = [path for path in inputs if path.name == 'DOCUMENTED_METADATA.json']
    features = read(dictionary)['features']
    included = {f['name'] for f in features
                if f['source'] == 'PANAS-X' and 'positive affect' in f['construct'].split(', ')}
    if included != set(POSITIVE):
        raise ValueError('Positive-affect item roster changed')
    fields = [f for f in features if f['name'] in included | {'sad'}]
    if any(f['answer_categories'] != '5' or f['source'] != 'PANAS-X' or
           f['labels'] != '1 = very slightly or not at all\n5 = extremely' for f in fields):
        raise ValueError('The sadness or positive-affect scale changed')
    return common.design('openESM 0064, same-prompt PANAS-X ratings',
                         [*inputs, Path(diaries.__file__)], pins, 5500, 2.3, ['two_items'])


def compare(frame, positive, draws):
    operator = common.bundle.operator('two_items')
    pairs = {}
    for first, second in combinations(positive, 2):
        work = diaries.eligible(frame.dropna(subset=['sad', first, second]), 5, False)
        label = first + ' / ' + second
        if work.empty:
            pairs[label] = dict(people=0, occasions=0, state='could not say', table=None)
            continue
        table = operator.run(work.id, work.sad, work[first], work[second],
                             (1, 5), (1, 5), B=draws, seed=40)
        state = CLASSES[operator.verdict(table, 'alike', .03)['verdict']]
        pairs[label] = dict(people=int(work.id.nunique()), occasions=len(work),
                            state=state, table=table)
    return pairs


def fixture():
    # The third person is below the floor. Item c has no supported pairing.
    frame = pd.DataFrame({'id': ['x'] * 6 + ['y'] * 6 + ['z'] * 4,
                          'sad': [1, 2, 3, 4, 3, 2] * 2 + [1, 2, 3, 4]})
    frame['ordinal'] = frame.groupby('id').cumcount() + 1
    frame['a'] = frame['b'] = 6 - frame.sad
    frame['c'] = float('nan')
    result = compare(frame, ('a', 'b', 'c'), 60)
    assert len(result) == 3 and result['a / b']['state'] == 'alike'
    assert result['a / b']['people'] == 2 and result['a / b']['occasions'] == 12
    assert result['a / c']['state'] == 'could not say' and result['b / c']['table'] is None
    op = common.bundle.operator('two_items')
    for lo, hi, expected in [(.031, .06, 'differ'), (-.06, -.031, 'differ'),
                             (.01, .04, 'could not say'), (-.02, .02, 'alike')]:
        assert CLASSES[op.verdict({'d': (lo+hi)/2, 'd_lo': lo, 'd_hi': hi},
                                'alike', .03)['verdict']] == expected
    return dict(unique_pairs=True, pair_specific_support=True, registered_equivalence=True)


def run(unit, directory, mode):
    if unit != UNIT or mode != 'execute':
        raise ValueError('Unregistered INV6 execution')
    frame = diaries.frame_for('0064', ['sad', *POSITIVE])
    pairs = compare(frame, POSITIVE, 2000)
    counts = dict(member='0064', people=int(frame.id.nunique()), occasions=len(frame),
                  possible_pairs=len(pairs), estimated_pairs=sum(p['table'] is not None and
                  p['table'].get('d_lo') is not None and p['table'].get('d_hi') is not None
                  for p in pairs.values()))
    common.finish(directory, counts, fixture(), dict(pairs=pairs))
