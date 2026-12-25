"""Synthetic disclosure tests. No archive access."""
import pytest
from runners.drive.cards import week17_diary_disclosure as audit


def pair(a, b=None):
    return a, a if b is None else b


def test_both_floors_and_complement():
    base = pair(range(32))
    for ok in (11, 21, 32):
        assert audit.screen(base, {'x': pair(range(ok))}) == {'x'}
    for bad in (0, 10, 22, 31):
        assert not audit.screen(base, {'x': pair(range(bad))})
    assert not audit.screen(base, {'x': pair([0, 1] * 44)})
    assert not audit.screen(base, {'x': pair(range(22), range(10))})


def test_identical_rows_share_one_mask_and_do_not_set_the_order():
    a = pair(range(20))
    b = pair(range(21))
    assert audit.screen(pair(range(60)), {'A': a, 'B': b}) == {'A'}
    assert audit.screen(pair(range(60)), {'A': a, 'B': b, 'C': b}) == {'B', 'C'}
    assert audit.screen(pair(range(60)), {'B': b}, prior=[a]) == set()


def test_three_way_leak():
    # Each marginal and each two-way atom is safe. All triples are too small.
    source = range(80)
    masks = {i: pair({x for x in source if x & (1 << i)}) for i in range(3)}
    for i in masks:
        assert audit.screen(pair(source), {j: m for j, m in masks.items() if i != j}) == set(masks) - {i}
    assert audit.screen(pair(source), masks) == {0, 1}


def test_invalid_ids_and_proofs():
    with pytest.raises(ValueError, match='Unknown member'):
        audit.screen(pair(range(30)), {'x': pair(range(10, 31))})
    with pytest.raises(ValueError, match='historic'):
        audit.screen(pair(range(30)), {}, [pair(range(5))])
    with pytest.raises(ValueError, match='Support drift'):
        audit.certify(pair(range(30)), {1: (pair(range(12)), [12, 12, 24, 'a'], 'b')},
                      {1: dict(status='descriptive', support=[12, 12, 24, 'c'], fold='b')})
    with pytest.raises(ValueError, match='keys'):
        audit.certify(pair(range(30)), {}, {'lost': {}})


def test_native_constructed_fixture():
    assert audit.fixture(audit.UNIT)['matched'] == 24


def test_history_keeps_source_order_and_detects_swapped_keys():
    import pandas as pd
    f = pd.DataFrame(dict(id=range(24), couple=[i // 2 for i in range(24)]))
    codes = [11 - i // 2 for i in range(24)]
    people, groups = audit.prior_mask(f, codes, 'couple', 12, list(range(11)))
    assert people == set(range(2, 24)) and groups == set(range(1, 12))
    codes[1] = 10
    with pytest.raises(ValueError, match='Different historic'):
        audit.prior_mask(f, codes, 'couple', 12, list(range(11)))
