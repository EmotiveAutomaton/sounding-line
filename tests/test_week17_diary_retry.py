"""Test that a missing response removes only the contrast that needs it."""
import unittest
from runners.drive.cards import week17_check_nonfung_retry as op


class Reader(unittest.TestCase):
    def test_outcome_missing(self):
        t=op.missing_fixture()
        self.assertTrue(t['kept_other'])

    def test_blank_is_not_zero(self):
        seq=[dict(id='1',couple='4',trial=1,angr=None,speak=0)]
        op.normalize(seq)
        self.assertTrue(op.np.isnan(seq[0]['angr']))
        self.assertEqual(seq[0]['speak'],0)

    def test_bad_key(self):
        with self.assertRaises(ValueError):
            op.normalize([dict(id='None',couple='4',trial=1)])

    def test_foreign_string(self):
        with self.assertRaises(ValueError):
            op.normalize([dict(id='1',couple='4',trial=1,speak='not a number')])
