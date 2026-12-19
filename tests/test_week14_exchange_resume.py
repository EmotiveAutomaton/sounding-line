"""Constructed admission checks only. No slot claims."""
import unittest
from unittest.mock import patch
from tools import week14_exchange_resume as r


class Resume(unittest.TestCase):
    bank = dict(unit=r.UNIT, cap=42000, settled_failure=True, complete=False,
                retry_already_used=False, finished=194, missing=6,
                remaining_wall_estimate=2919)

    def test_only_remaining_duration_changes(self):
        q = r.q
        old = q.units[r.UNIT]
        with r.priced(self.bank):
            self.assertEqual(q.units[r.UNIT], (*old[:3], 2919, old[4]))
            self.assertEqual(q.eligible(r.UNIT, q.FREEZE), 'clock')
            self.assertEqual(q.eligible(r.UNIT, q.DRAIN - 2*2919 - 120), 'clock')
            with patch('tools.week14_block.stopped', return_value=True):
                self.assertEqual(q.eligible(r.UNIT, q.FREEZE - 10000), 'stop')
        self.assertEqual(q.units[r.UNIT], old)

    def test_reject(self):
        for field, value in [('unit', 'other'), ('cap', 43000), ('complete', True),
                             ('settled_failure', False), ('retry_already_used', True),
                             ('missing', 0), ('finished', 193),
                             ('remaining_wall_estimate', 50000)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                r.remaining_spec(r.q.units[r.UNIT], self.bank | {field:value})

    def test_restore_registry_on_error(self):
        old = r.q.units[r.UNIT]
        with self.assertRaises(RuntimeError), r.priced(self.bank):
            raise RuntimeError('fixture')
        self.assertEqual(r.q.units[r.UNIT], old)
