import unittest
import numpy as np
import pandas as pd
from runners.drive.cards import week17_support_pairs as op


class Pairs(unittest.TestCase):
    def test_missing_day(self):
        x=pd.DataFrame(dict(id=[1,2]*3,couple=[1]*6,day=[1,1,3,3,4,4],sexact=[0,0,0,0,1,1]))
        a=op.joins(x)
        self.assertTrue(a.loc[a.day==1,'lead'].isna().all())
        self.assertTrue((a.loc[a.day==3,'lead']==1).all())
        self.assertTrue((a.id!=a.id_other).all())
        self.assertEqual(len(a),6)
        with self.assertRaises(Exception):
            op.joins(pd.concat((x,x)))

    def test_odds(self):
        for u in op.UNITS:
            op.fixture(u)
        x=np.array([1,1,1,-1.],float)[:,None]
        self.assertAlmostEqual(op.fit(x,np.ones(4),np.zeros(1))[0],np.log(3))
        self.assertAlmostEqual(op.fit(x,np.array([1,1,1,3.]),np.zeros(1))[0],0.)

    def test_actor_splits(self):
        x=pd.DataFrame(dict(id=[1,1,2,2],couple=[1,1,1,1],y=[0,1,1,0],v=[7,9,97,100]))
        d,g=op.case_pairs(x,'y',['v'])
        np.testing.assert_equal(d[:,0],[2,-3])
        np.testing.assert_equal(g,[0,0])

    def test_unsupported(self):
        self.assertIsNone(op.fit(np.zeros((30,2)),np.ones(30),np.zeros(2)))
