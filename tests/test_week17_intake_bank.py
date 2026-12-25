import unittest
import numpy as np
from runners.drive.cards import week17_intake_bank as op


class TestControls(unittest.TestCase):
    def test_geometry(self):
        for u in op.UNITS:
            self.assertFalse(op.fixture(u)['human_outcomes'])

    def test_never_fit_held_actor(self):
        x=np.repeat(np.arange(15),2)
        k=np.tile([0,1],15)
        y=np.eye(2)[k]
        expected=op.align(y,x,k)
        y[0]=9
        got=op.align(y,x,k)
        np.testing.assert_allclose(got[1:2],expected[1:2])
        np.testing.assert_allclose(got[x==5],expected[x==5])

    def test_paired_with_disjoint_raters(self):
        a=np.repeat(np.arange(15),6)
        k=np.tile(np.arange(6),15)
        c=np.repeat(np.arange(90),6)
        mode=np.tile(np.repeat(np.arange(3),2),90)
        people=np.repeat(np.arange(90),6)*2+np.tile([0,1],270)
        keys=a,k,c,mode,people
        parts=op.split(keys)
        same=k[c]
        rows=op.compare('C1',keys,np.eye(6)[k],701,parts,same)
        self.assertEqual(len(rows),4)
        self.assertEqual(rows[0]['mean'],0.)
        self.assertEqual(rows[0]['judges']['mean'],0.)
        self.assertTrue(np.all(op.agreement(keys,parts,same)[1]==1))

    def test_no_mixed_axis_shortcuts(self):
        with self.assertRaises(ValueError):
            op.interval(np.arange(10),10)
        with self.assertRaises(ValueError):
            op.align(np.ones((12,4)),np.arange(12),np.zeros(12,dtype=int))
