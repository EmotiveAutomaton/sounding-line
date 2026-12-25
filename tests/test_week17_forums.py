"""Synthetic tests of the SOCIAL-3 public comment adapter."""
from collections import Counter
import math
import numpy as np
import unittest
from runners.drive.cards import week17_forums as m


class Prefix(unittest.TestCase):
    def setUp(self):
        self.p=np.full(6,1/6)
        self.t=[m.Turn(i*1000,u,(i%6,),0,0,i%2)
                for i,u in enumerate([1,1,1,3,2,2,4,3])]

    def test_direct_entropy(self):
        h=Counter([0,0,1,1,0,5])
        t=(0,1,2,2)
        q=(50*self.p+np.bincount(t,minlength=6))/54
        ref=sum(c*math.log(q[k]/self.p[k]) for k,c in h.items())/6/math.log(5)
        self.assertAlmostEqual(ref,m.language(self.p,h,t)[0])
        m.fixture(m.UNITS[0])

    def test_no_future_and_no_double_count(self):
        a=m.discussion(self.t,self.p)
        self.assertEqual(len(a),3)
        self.assertEqual(a[0][-1],2)
        self.assertEqual(a[0][-2],2)
        t=self.t[:2]+[m.Turn(2000,5,(1,1,2),1,1,1)]+self.t[3:]
        b=m.discussion(t,self.p)
        self.assertEqual(a[0][:10],b[0][:10])
        self.assertEqual(b[0][-1],3)
        self.assertEqual(m.discussion(t[:5],self.p),[])
        with self.assertRaises(ValueError):
            m.discussion(t[::-1],self.p)

    def test_unknown_and_tie(self):
        self.assertFalse(m.discussion([*self.t[:4],m.Turn(4000,-1,(1,),0,0,0),*self.t[5:]],self.p))
        self.assertFalse(m.discussion([*self.t[:4],m.Turn(3000,7,(1,),0,0,0),*self.t[5:]],self.p))

    def test_identifiable(self):
        r=np.random.default_rng(882)
        ids=np.repeat(np.arange(25),12)
        x=r.normal(size=(len(ids),14))
        x[:,10]=2*x[:,0]+r.normal(size=len(ids))*.2
        result=m.score(x,ids)
        self.assertGreater(result['terms'][0]['low'],.8)
        self.assertEqual(result['threads'],25)
