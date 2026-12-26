import numpy as np
import pandas as pd
from runners.drive.cards import week17_esm as primary, week17_esm_check as verifier, week17_esm_cal as c


def test_ratios_and_interpolation():
    primary.fixture(c.UNIT)
    verifier.fixture(c.CHECK)
    r = np.random.default_rng(17)
    x = r.normal(size=(107, 3))
    group = np.arange(107) % 19
    np.testing.assert_allclose(primary.interval(x, group, 71), verifier.interval(x, group, 71), atol=1e-12)


def test_pairing():
    cols = ['interaction', 'id', 'communication', 'int_pleasure', 'int_activity',
            *c.AGENCY, *c.PUSH, *c.WITHDRAW, *c.EVENT, 'beh_help']
    x = pd.DataFrame(1, index=range(6), columns=cols)
    x['status_criticised'] = [2, 1, 1, 2, 2, 1]
    x['status_ignored'] = [1, 2, 2, 1, 1, 2]
    x['status_respected'] = [4, 2, 2, 4, 4, 2]
    x['comfort'] = [2, 4, 4, 2, 2, 4]
    x.loc[4, 'communication'] = 2
    for positive in (True, False):
        for module in (primary, verifier):
            idx, _ = module.pair(x, '0057', positive)
            assert sorted(idx.tolist()) == [[0, 1], [3, 2]]
    x.loc[4, 'status_respected'] = 2
    for module in (primary, verifier):
        idx, _ = module.pair(x, '0056', True)
        assert sorted(idx.tolist()) == [[0, 1], [3, 2]]


def test_disclosure_and_power():
    assert c.safe(set(range(12)), [set(range(20))]) == set()
    assert c.safe(set(range(11)), [set(range(22))]) == set(range(11))
    assert not c.gate([11, 0, 80, 180, 190])
    assert not c.gate([0, 0, 70, 169, 185])
    assert not c.gate([0, 0, 75, 185, 181])
