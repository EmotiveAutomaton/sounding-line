"""No launches, synthetic transitions and identity contracts."""
import unittest
from tools import week17_advance as op


class TestAdvance(unittest.TestCase):
    def test_hold(self):
        for owner in (True,False):
            for child in (True,False):
                self.assertEqual(op.state(True,True,owner,child),'hold')
                self.assertEqual(op.state(True,False,owner,child),'hold')
        self.assertEqual(op.state(False,False,False,True),'hold')

    def test_exit(self):
        self.assertEqual(op.state(False,False,True,False),'finishing')
        self.assertEqual(op.state(False,False,True,True),'executing')
        self.assertEqual(op.state(False,True,False,False),'ready')

    def test_scope(self):
        self.assertEqual(set(op.AUDIO.PARENTS),set(op.w.COMPANIONS)|{op.w.HOLM})
        self.assertEqual(set(op.AUDIO.UNITS),{'W17-'+s for s in op.UNLOCKS})
        self.assertEqual(len(set(op.BANK.UNITS)),97)
        self.assertIn(op.CALL,op.w.COMPANIONS)
        self.assertEqual(len(set(op.AUDIO.UNITS)&set(op.BANK.UNITS)),0)

    def test_repair_evidence(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as folder,patch.object(op.w,'RAW',Path(folder)):
            root=Path(folder)
            d=root/('W17-'+op.CALL)
            d.mkdir()
            op.freeze(d/'RESERVATION.json',{'earlier':True})
            self.assertEqual(op.call_dir(),d)
            op.freeze(d/'EXECUTE_JOB_USAGE.json',{'cpu_seconds':45})
            op.freeze(d/'COST.json',dict(usage_sha256=op.filehash(d/'EXECUTE_JOB_USAGE.json'),
                reservation_sha256=op.filehash(d/'RESERVATION.json')))
            op.freeze(d/'FAILED.json',dict(cost_sha256=op.filehash(d/'COST.json')))
            with self.assertRaisesRegex(ValueError,'Await native'):
                op.call_dir()
            repair=root/(d.name+'-repair1')
            repair.mkdir()
            op.freeze(repair/'RESERVATION.json',{'earlier':False})
            self.assertEqual(op.call_dir(),repair)
            (d/'COST.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'earlier cost'):
                op.call_dir()
