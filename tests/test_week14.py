"""Operational checks for the additive registry and first release."""
import inspect
import unittest
from unittest.mock import patch
from tools import week14_block as base, week14_next as depth, week14_return as filing

class Week14(unittest.TestCase):
    def test_contract(self):
        self.assertEqual(inspect.getsource(depth.dispatch),
                         inspect.getsource(base.dispatch).replace("tools.week14_block","tools.week14_next"))
        self.assertEqual(inspect.getsource(depth.serve),inspect.getsource(base.serve))
        self.assertEqual(depth.w.filehash(depth.w.SHEET),depth.w.SHEET_HASH)
        self.assertEqual(depth.eligible('BIND',depth.FREEZE),'clock')
        with self.assertRaises(KeyError):
            depth.eligible('unknown')
        with self.assertRaises(ValueError):
            depth.arm(['BIND','BIND'])
        with self.assertRaises(ValueError):
            with patch.object(base,'filehash',return_value='current'):
                depth.verify(dict(review='prior.json',unit='BIND',attempt='BIND',hash='stale'))

    def test_profile(self):
        with patch.object(base,'CTRL') as ctrl,patch.object(base,'read',return_value=dict(gear=1,jobs=1,affinity_mask=3)):
            ctrl.exists.return_value=True
            self.assertEqual(base.width(),1)
            ctrl.exists.return_value=False
            with patch.object(base,'closed',return_value=True),patch.object(base.old,'shared_slot_limit',return_value=7):
                self.assertEqual(base.width(),5)

    def test_prefix_and_controls(self):
        for u in depth.EXTRA:self.assertTrue(depth.w.fixture(u)['boundaries'])
        import hashlib
        data=filing.payload('G')
        h=hashlib.sha256(data).hexdigest()
        cache={}
        for _ in range(2):filing.check_stream(data,'G',h,cache)
        self.assertEqual(len(cache),1)
        with self.assertRaises(ValueError):filing.check_stream(data,'T',h,{})
        with self.assertRaises(ValueError):filing.check_stream(data+b'x','G',h,{})
        with self.assertRaises(ValueError):filing.check_stream(data,'G','old',{})
        with self.assertRaises(ValueError):filing.check_stream(data,'G',h,dict.fromkeys(cache,b'changed'))
