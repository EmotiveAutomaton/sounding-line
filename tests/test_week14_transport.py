"""Constructed common-field forecasts and predecessor ordering."""
import inspect
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
from tools import week14_transport as q, week14_block as old
from runners.drive.cards import week14_transport as m


class Transport(unittest.TestCase):
    def test_known_answers(self):
        self.assertTrue(m.fixture(q.COMMON)['frozen'])
        with patch.object(m.t,'columns',return_value=([],[])):
            with self.assertRaises(ValueError):
                m.mapping()

    def test_complete_case(self):
        def sample(key):
            p = np.repeat(np.arange(30),12)
            x = np.tile((np.arange(len(p))%6)[:,None],(1,5))
            y = np.tile(x[:,0,None],(1,12))
            return x,y,p,len(x)+3
        with patch.object(m,'panel',side_effect=sample) as reader:
            out = m.run(q.COMMON,None)
            self.assertEqual([a.args[0] for a in reader.call_args_list],['0057','0056'])
        self.assertGreater(out['intervals']['Frozen context gain'][0],0)
        self.assertEqual(out['sizes']['Frozen context gain'],30)
        self.assertEqual(len(out['rows']),17)
        q.w.digest(out)

    def test_order(self):
        self.assertEqual(inspect.getsource(q.dispatch),inspect.getsource(old.dispatch).replace(
            'tools.week14_block','tools.week14_transport'))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(q,'STATE',root),patch.object(q,'RAW',root/'raw'):
                block = root/'blocks'/'previous'
                unit = q.SCALED[0]
                q.freeze(block/'PLAN.json',dict(items=[dict(unit=unit,attempt=unit)]))
                self.assertTrue(q.preceding_admissions_pending())
                q.freeze(root/'raw'/unit/'RESERVATION.json',dict(unit=unit))
                self.assertFalse(q.preceding_admissions_pending())
