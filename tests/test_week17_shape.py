"""The supplemental calibration uses synthetic observations and a length distribution only."""
import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
import pandas as pd

from runners.drive.cards import week17_shape as s
from runners.stage14.common import freeze


class ShapeCheck(unittest.TestCase):
    def test_layout(self):
        baseline = pd.DataFrame({'id':list('abc'), 'item':[1,5,None]})
        logs = pd.DataFrame({'id':list('abcabcb'), 'created_esm':range(7),
                             'interaction':[1,2,2,1,2,2,2]})
        v = s.prompt_counts(baseline,logs,['item'])
        self.assertEqual(v['frequencies'],[[2,1],[3,1]])
        self.assertEqual((v['eligible'],v['social'],v['tasks']),(2,2,3))
        for bad in (logs[logs.id!='b'], pd.concat([logs,logs.iloc[:1]]),
                    logs.assign(interaction=3),logs.assign(created_esm=np.nan)):
            with self.assertRaises(ValueError):
                s.prompt_counts(baseline,bad,['item'])
        observed = dict(people=2272,total=64810,eligible=1645,social=30586,tasks=19629,
                        frequencies=[[30,780],[31,865]])
        self.assertEqual(int(sum(s.validate_distribution(observed))),50215)
        with self.assertRaises(ValueError):
            s.validate_distribution(dict(observed,frequencies=[[30,1645]]))

    def test_support_and_rng(self):
        self.assertTrue(s.fixture(s.UNIT)['shape'])
        lengths = [27,2,4,10,1]
        for label,dose in s.cal.WORLDS:
            x,c,y,g = s.synthetic_diary(s.cal.b.rng(s.UNIT,label,12),lengths,label,dose)
            np.testing.assert_array_equal(np.bincount(g),lengths)
            self.assertEqual(len(y),44)
            self.assertEqual(len(np.unique(x,axis=0)),len(lengths))
        tasks = [k for j in range(3) for k in s.schedule(j)]
        self.assertEqual(len({s.cal.b.rng(s.UNIT,a,i).bytes(12) for a,b,i in tasks}),1000)

    def test_join(self):
        cells = []
        for n in range(3):
            for label,dose,i in s.schedule(n):
                hit = i < dict(domains=12,halo=8,small=90,medium=165,large=180)[label]
                values = {k:.005 for k in s.FIELDS}
                values.update({k+'_lower':(.001 if hit else 0.) for k in s.FIELDS})
                cells.append(dict(world=label,dose=dose,index=i,result=values,cpu=2.))
        rows,gates = s.summarize(cells[::-1])
        self.assertTrue(all(g['passed'] for g in gates.values()))
        self.assertEqual([row['calls']['joint'] for row in rows],[12,8,90,165,180])
        for bad in (cells[:-1], cells[1:]+[cells[1]]):
            with self.assertRaises(ValueError):
                s.summarize(bad)
        for name,index,change in [('halo',8,.001),('domains',12,.001),
                                  ('medium',164,0.)]:
            alt = deepcopy(cells)
            next(c for c in alt if c['world']==name and c['index']==index)['result']['joint_lower'] = change
            _,gates = s.summarize(alt)
            self.assertFalse(gates['joint']['passed'])
            self.assertTrue(gates['diary']['passed'])

    def test_wrong_token(self):
        with TemporaryDirectory() as f:
            d = Path(f)
            rec = dict(unit=s.PARTS[0],token='ok',world='domains',dose=0,index=0,
                       result={'a':1},sha=s.digest({'a':1}),cpu=1)
            freeze(d/'cell-domains-000.json',rec)
            args = (d,s.PARTS[0])
            self.assertEqual(s.read_cell(*args,'ok',s.schedule(0)[0]),rec)
            with self.assertRaises(ValueError):
                s.read_cell(*args,'other',s.schedule(0)[0])
