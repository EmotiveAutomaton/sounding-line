"""Round 40 INV6. All pairs in each diary's bound positive-affect roster.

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
DAILY = ('happy', 'balanced', 'cheerful', 'lively', 'relaxed')
STATUS = ('proud', 'success', 'enthusiastic', 'relaxed', 'pleasure')
STATUS_FIELDS = tuple(prefix + key for prefix in ('int_', 'occup_') for key in STATUS)
FIELDS = {
    '0056': STATUS_FIELDS, '0057': STATUS_FIELDS,
    '0060': ('less_active', 'relaxed', 'rarely_excited', 'enthusiastic', 'energetic',
             'attentive', 'content', 'happy', 'proud', 'excited'),
    '0062': tuple(key + '_daily' for key in DAILY),
    '0063': ('cheerful', 'satisfied', 'happy', 'energetic', 'inspired'),
    '0064': POSITIVE,
    '0070': ('enthusiastic', 'relaxed', 'satisfied', 'energetic', 'calm', 'cheerful', 'happy'),
    '0072': tuple('parent_' + key for key in DAILY),
}
UNITS = {'INV6-pleasant-pairs-' + m + '-v2': m for m in FIELDS}
SAD = {m: diaries.items.SAD[m][0] for m in FIELDS}
SLIDERS = ('int_pleasure', 'occup_pleasure')
CLASSES = {'met': 'alike', 'missed': 'differ', 'undecided': 'could not say',
           'void': 'could not say'}


def design(unit):
    member = UNITS[unit]
    selected = FIELDS[member]
    sad = SAD[member]
    _, _, inputs, pins = diaries.items.binding(member, [sad, *selected])
    dictionary, = [path for path in inputs if path.name == 'DOCUMENTED_METADATA.json']
    features = read(dictionary)['features']
    period = 'Daily' if member in diaries.items.DAILY else 'ESM'
    included = {f['name'] for f in features if f['assessment_type'] == period and
                f['variable_type'] == 'rating_scale' and 'positive affect' in f['construct'].split(', ')}
    if member == '0072':
        included = {name for name in included if name.startswith('parent_')}
    if member in ('0056', '0057'):
        included -= {'int_activity', 'occup_activity'}  # Calm-to-activated sliders have no pleasant direction.
    if included != set(selected):
        raise ValueError('Positive-affect item roster changed')
    fields = [f for f in features if f['name'] in included | {sad}]
    if member == '0064' and any(f['answer_categories'] != '5' or f['source'] != 'PANAS-X' or
           f['labels'] != '1 = very slightly or not at all\n5 = extremely' for f in fields):
        raise ValueError('The sadness or positive-affect scale changed')
    if member in ('0056', '0057') and any(f['labels'] for f in fields if f['name'] in SLIDERS):
        raise ValueError('Review newly supplied slider endpoints')
    bound = [f for f in fields if f['name'] not in SLIDERS]
    lo, hi = diaries.items.BOUNDS[member]
    if any(int(f['answer_categories']) != hi-lo+1 for f in bound):
        raise ValueError('The original response categories no longer match the scale')
    return common.design('openESM ' + member + ', named sadness and positive-affect ratings',
                         [*inputs, Path(diaries.__file__), Path(diaries.clocks.__file__)],
                         pins, 5500, 2.3, ['two_items'])


def compare(frame, positive, draws, *, sad='sad', bounds=(1, 5), unbound=()):
    operator = common.bundle.operator('two_items')
    pairs = {}
    for first, second in combinations(positive, 2):
        label = first + ' / ' + second
        if first in unbound or second in unbound:
            pairs[label] = dict(people=None, occasions=None, state='could not say', table=None,
                                reason='Slider endpoints unbound')
            continue
        work = diaries.eligible(frame.dropna(subset=[sad, first, second]), 5, False)
        if work.empty:
            pairs[label] = dict(people=0, occasions=0, state='could not say', table=None)
            continue
        table = operator.run(work.id, work[sad], work[first], work[second],
                             bounds, bounds, B=draws, seed=40)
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
    wider = frame.rename(columns={'sad': 'down'}).copy()
    wider['a'] = 1 + (wider.a - 1) * 1.5
    wider['b'] = 1 + (wider.b - 1) * 1.5
    other = compare(wider, ('a', 'b', 'slider'), 60, sad='down', bounds=(1, 7), unbound={'slider'})
    assert other['a / b']['state'] == 'alike' and other['b / slider']['people'] is None
    return dict(unique_pairs=True, pair_specific_support=True, registered_equivalence=True,
                original_scale=True, unbound_slider_counted=True)


def run(unit, directory, mode):
    if unit not in UNITS or mode != 'execute':
        raise ValueError('Unregistered INV6 execution')
    member = UNITS[unit]
    positive = FIELDS[member]
    unbound = set(positive).intersection(SLIDERS)
    frame = diaries.frame_for(member, [SAD[member], *(key for key in positive if key not in unbound)])
    lo, hi = diaries.items.BOUNDS[member]
    if member == '0060':
        for key in ('less_active', 'rarely_excited'):
            frame[key] = lo + hi - frame[key]
    pairs = compare(frame, positive, 2000, sad=SAD[member], bounds=(lo, hi), unbound=unbound)
    counts = dict(member=member, people=int(frame.id.nunique()), occasions=len(frame),
                  possible_pairs=len(pairs), estimated_pairs=sum(p['table'] is not None and
                  p['table'].get('d_lo') is not None and p['table'].get('d_hi') is not None
                  for p in pairs.values()))
    common.finish(directory, counts, fixture(), dict(pairs=pairs))
