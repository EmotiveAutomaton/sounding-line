"""Artificial disclosure and integrity tests. No archive or response reads."""
import copy
import pytest
from tools import week17_intake_reports as page

REJECT = (AssertionError, RuntimeError, ValueError)


def test_no_numeric_output_from_home_protocol():
    row = dict(charged=20, release=False, passes=2)
    obj = dict(unit='W17-DERIVE-candor', sample=1, rows=[row], status='descriptive')
    page.check_private(obj)
    for update in [dict(release=True), dict(estimate=0), dict(passes=1)]:
        with pytest.raises(REJECT):
            page.check_private(dict(obj, rows=[dict(row, **update)]))
    with pytest.raises(REJECT):
        page.pack(page.CALL, {}, dict(question='Test'), [dict(quantity='Anything')], 'support')


def test_intersections_and_complements():
    everyone = set(range(44))
    assert page.memberships(everyone, [set(range(22)), set(range(11, 33))])
    assert not page.memberships(everyone, [set(range(22)), set(range(12, 34))])
    assert not page.memberships(everyone, [set(range(34))])
    assert page.memberships(everyone, [everyone])


def test_paired_contrast_cannot_reveal_single_modality():
    axis = dict(n=22, mean=0., lo=-1., hi=1., draws=2000)
    rows = [dict(axis, judges=axis.copy()) for _ in range(4)]
    ref, test = set(range(22)), set(range(22,44))
    layout = [(ref, [ref, ref, ref-{1}, ref]), (test, [test]*4)]
    kept, held = page.paired_rows(rows, 22, 55, layout)
    assert held == ['Voice alone', 'Face alone'] and len(kept) == 4
    assert all('alone' not in r['quantity'] for r in kept)
    for update in [dict(n=21), dict(mean=.1), dict(hi=float('nan')), dict(draws=1)]:
        changed = copy.deepcopy(rows)
        changed[1]['judges'].update(update)
        with pytest.raises(REJECT):
            page.paired_rows(changed, 22, 55, layout)
    layout[0][1][0] = ref-{1}
    with pytest.raises(REJECT):
        page.paired_rows(rows, 22, 55, layout)
