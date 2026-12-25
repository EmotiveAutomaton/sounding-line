"""The contributor count alone is insufficient."""
from runners.drive.cards import week17_play_history as audit


def test_equal_totals_do_not_prove_identity():
    assert audit.fixture(audit.UNIT)['checked']


def test_union_reuses_full_earlier_set():
    u=set(range(33))
    assert audit.compare(u,[set(range(22)),set(range(11,33)),u,u])==dict(carry='identical',attenuation='identical')
    assert audit.compare(u,[set(range(22))]*4)['carry']=='distinct'
