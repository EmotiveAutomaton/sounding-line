import unittest

from tools import week17_batch_reports as batch


class ReportTests(unittest.TestCase):
    def test_sealed_form(self):
        row = dict(n=868, estimate=.03, lower=-.01, upper=.04)
        form = {'four': [row.copy() for i in range(4)]}
        self.assertEqual(len(batch.participant_table(form)), 4)
        for change in (dict(n=867), dict(n=10), dict(identifier=1),
                       dict(lower=.04), dict(upper=float('nan'))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                batch.participant_table({'four':[row]*3+[dict(row, **change)]})
        with self.assertRaises(ValueError):
            batch.participant_table({'four':[row]*5})

    def test_group_floor(self):
        row = dict(estimate=0., low=-.1, high=.1)
        self.assertEqual(batch.interval('test', row, 11)['size'], 11)
        with self.assertRaises(ValueError):
            batch.interval('test', row, 10)

    def test_threshold_and_position_count(self):
        self.assertFalse(batch.controls.verify([1]*10+[0]*190))
        self.assertTrue(batch.controls.verify([1]*11+[0]*189))
        self.assertEqual(batch.family.original.stepdown([2000,2000,443,2000,2000,2000]), [1]*6)
        with self.assertRaises(ValueError):
            batch.family.original.stepdown([2000]*5)
