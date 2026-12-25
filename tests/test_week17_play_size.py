"""Do not infer clearance merely because one group is large."""
from runners.drive.cards import week17_play_size as audit


def test_boundary():
    assert audit.fixture(audit.UNIT)['checked']


def test_only_new_small_pieces_are_witnesses():
    assert not audit.witness([set(range(8))],{2,3})
    assert audit.witness([set(range(11)),set(range(30))],set(range(1,21)))
