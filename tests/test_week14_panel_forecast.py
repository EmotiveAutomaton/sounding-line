"""Constructed prior job checkpoints. Never interact with real slots."""
import os
import tempfile
import unittest
from pathlib import Path
from runners.drive.cards import week14 as w
from runners.stage14.common import atomic
from tools.week14_panel_forecast import prefix


class Inventory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        atomic(self.root/'progress-panels.json',dict(total=200,finished=3))
        for i,elapsed in enumerate((12,20,30)):
            p = self.root/f'panel-{i:03}.json'
            values = [1.,0.,2.,1.,12]
            atomic(p,dict(id=i,pin='fixture',values=values,digest=w.digest(values)))
            os.utime(p,(1700000000+elapsed,)*2)

    def test_conservative(self):
        r = prefix(self.root,'fixture',1700000000,5)
        self.assertEqual((r['finished'], r['missing']), (3,197))
        self.assertEqual(r['remaining_wall_estimate'],2598)
        self.assertNotIn('values',r)

    def test_wrong_review_or_shape(self):
        for pin,n in [('stale',5),('fixture',4)]:
            with self.assertRaises(ValueError):
                prefix(self.root,pin,1700000000,n)

    def test_corruption_and_gap(self):
        p = self.root/'panel-001.json'
        atomic(p,dict(id=1,pin='fixture',values=[0]*5,digest='bad'))
        with self.assertRaises(ValueError):
            prefix(self.root,'fixture',1700000000,5)
        p.rename(self.root/'panel-003.json')
        with self.assertRaises(ValueError):
            prefix(self.root,'fixture',1700000000,5)
