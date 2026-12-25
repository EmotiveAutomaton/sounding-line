import unittest
import numpy as np
from runners.drive.cards import week17_private_review as op


class Writer(unittest.TestCase):
    def test_leave_whole_writer_out(self):
        op.fixture(op.UNITS[0])
        r=np.arange(20)%4
        x=np.ones((20,5))
        q=op.context(x,r)
        x[:4]=0.
        self.assertTrue(np.allclose(op.context(x,r)[:4],q[:4],atol=1e-8))
        self.assertTrue(np.allclose(op.context(x,np.arange(20)),.5))

    def test_complete(self):
        n=868
        rng=np.random.default_rng(123)
        who=np.repeat(np.arange(n),4)
        rooms=np.tile(np.arange(4),n)
        x=rng.random((len(who),12))
        x[:,0]=1
        x[rooms==1,2:7]*=.05
        views=op.writer_views(who,rooms,x,n)
        result,draws=op.reductions(*views,rng.normal(size=(n,5)))
        group=frozenset(range(n))
        found=op.publishable(result,draws,group,group,[group])
        self.assertEqual(len(found['four']),4)
        self.assertTrue(all(r['n']==n for r in found['four']))
        with self.assertRaises(Exception):
            op.publishable(result,draws,frozenset(range(n-1)),group,[group])

    def test_unknown_author(self):
        with self.assertRaises(Exception):
            op.writer_views(np.array([0]),np.array([0]),np.ones((1,12)),2)
