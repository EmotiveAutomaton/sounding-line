import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from runners.drive.cards import week17_r1_sensitivity as op
from tools import week17_r1_slots as slots


class TestSensitivity(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(op.w.LEADS)-set(op.LEADS),{'PERSON-1','WASH-1'})
        self.assertEqual(len(op.UNITS),407)
        self.assertEqual(len(set(op.GRID.values())),407)
        for code in op.base.UNITS:
            k=op.base.GRID[code][0]
            found={level for original,level in op.GRID.values() if original==code}
            self.assertEqual(found,set(op.laws.LEVELS)|({None} if k in op.LEADS else set()))
        self.assertTrue(all(op.fixture(u)['panels']==1000 for u in op.UNITS))
        self.assertIs(slots.register('r1_sensitivity'),op)
        with self.assertRaises(ValueError):
            slots.register('observed_fit')

    def test_no_prior(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(op,'EVIDENCE',Path(tmp)/'missing.json'):
                with self.assertRaisesRegex(ValueError,'First verify'):
                    op.prior()
                with self.assertRaisesRegex(ValueError,'First verify'):
                    op.inputs(op.UNITS[0])
        with self.assertRaisesRegex(ValueError,'Invalid plan'):
            slots.check_base('not-a-plan')

    def test_known_grid(self):
        unit='W17-R1-60-PERSON-4-medium'
        saved=op.evaluate(unit,0)
        self.assertEqual(op.evaluate(unit,0),saved)
        self.assertNotEqual(op.evaluate(unit,1),saved)
        self.assertNotEqual(op.evaluate(unit.replace('-60-','-90-'),0),saved)
        with self.assertRaisesRegex(ValueError,'Bad panel'):
            op.evaluate(unit,1000)

    def test_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            unit=op.UNITS[0]
            with patch.object(op,'evaluate',side_effect=lambda u,j,s:dict(call=bool(j%2),value=j)) as model:
                a=op.chunk(unit,d,'abc',990,False)
                self.assertEqual(a,op.chunk(unit,d,'abc',990,True))
                self.assertEqual(model.call_count,10)
            with self.assertRaisesRegex(ValueError,'Invalid grid'):
                op.chunk(unit,d,'def',990,True)
            with self.assertRaisesRegex(ValueError,'Invalid grid'):
                op.chunk(op.UNITS[1],d,'abc',990,True)
            with self.assertRaisesRegex(ValueError,'Chunk boundary'):
                op.chunk(unit,d,'abc',991,False)
            self.assertEqual([r['value'] for r in a],list(range(990,1000)))
