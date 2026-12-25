import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from runners.drive.cards import week17_reserve_bank as bank


class TestContinuation(unittest.TestCase):
    def test_starts(self):
        for op in bank.OPS.values():
            self.assertTrue(op.WORLDS)
        self.assertEqual(len(bank.GRID),sum(len(op.WORLDS) for op in bank.OPS.values()))
        self.assertEqual(bank.fixture(bank.UNITS[0])['first'],200)

    def test_original_seed(self):
        with TemporaryDirectory() as name:
            d=Path(name)
            u=bank.UNITS[0]
            k,label,_=bank.GRID[u]
            def mock(tag,dose,j,r):
                self.assertEqual(label,tag)
                return dict(call=True,draw=r.bytes(16).hex())
            a=bank.segment(d,'a',u,200,mock,False)
            self.assertEqual(a[0]['draw'],bank.bank.rng(bank.origin(k),label,200).bytes(16).hex())
            self.assertEqual(a,bank.segment(d,'a',u,200,None,True))
            with self.assertRaisesRegex(Exception,'changed'):
                bank.segment(d,'b',u,200,None,True)

    def test_boundary(self):
        for i in (0,190,209,1000):
            with self.assertRaisesRegex(Exception,'boundary'):
                bank.segment(None,'token',bank.UNITS[-1],i,None,True)
