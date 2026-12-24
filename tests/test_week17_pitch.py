"""Synthetic F0 joins and two independent speaker-adjusted contrasts."""
from dataclasses import replace
from unittest import TestCase
import numpy as np
from runners.drive.cards import week17_pitch as a, week17_pitch_audit as b
from runners.drive.cards import week17_pause as model


class Pitch(TestCase):
    def setUp(self):
        self.spans=[a.Span('x',k,'ab'[k%2],0,20*k,20*k+20) for k in range(4)]
        self.labels={('x',k):k%2 for k in range(4)}
        self.data=[a.Frame('x',t.person,t.start+i,t.start+i+1,100*2**((i%2)+t.sequence))
                   for t in self.spans for i in range(20)]

    def both(self):
        left=a.join(self.spans,self.data,self.labels)
        right=b.reconstruct(self.spans,self.data,self.labels)
        self.assertEqual(len(left),len(right))
        for x,y in zip(left,right):
            self.assertEqual(x[:6],y[:6])
            for l,r in zip(x[6:],y[6:]):
                if l is None:
                    self.assertIsNone(r)
                else:
                    self.assertAlmostEqual(l,r,places=11)
        return left

    def reject(self):
        for fn in (a.join,b.reconstruct):
            with self.assertRaises(ValueError):
                fn(self.spans,self.data,self.labels)

    def test_boundaries_and_partner(self):
        rows=self.both()
        self.assertEqual([x[5] for x in rows],[20]*4)
        self.assertAlmostEqual(rows[1][7],6*np.sqrt(20/19))
        self.assertAlmostEqual(rows[1][6]-rows[1][8],12)
        self.assertIsNone(rows[0][8])

    def test_missing_not_bridged(self):
        self.data=[x for x in self.data if x.start<20 or x.start>=31]
        self.labels['x',1]=None
        rows=self.both()
        self.assertEqual(rows[1][5],9)
        self.assertIsNone(rows[1][6])
        self.assertIsNone(rows[2][8])

    def test_overlap_and_bad_frames(self):
        self.spans[0]=replace(self.spans[0],stop=23)
        self.data[1]=replace(self.data[1],hz=float('nan'))
        self.data[2]=replace(self.data[2],hz=0.)
        self.data[19]=replace(self.data[19],stop=22)
        out=self.both()
        self.assertEqual([x[5] for x in out],[17,17,20,20])
        self.assertIsNone(out[1][8])

    def test_bad_alignment(self):
        self.data.reverse()
        self.reject()
        self.data.reverse()
        self.labels.pop(('x',1))
        self.reject()

    def test_repeated_person(self):
        self.spans.append(a.Span('y',0,'b',1,10,12))
        self.labels['y',0]=0
        self.reject()

    def test_contrasts(self):
        rng=np.random.default_rng(416)
        people=np.repeat(np.arange(30),24)
        rooms=people//2
        context=np.tile([0.,1.],360)
        partner=rng.normal(size=len(people))
        cov=rng.normal(size=(len(people),3))
        spread=4-.3*context+.5*partner+people+rng.normal(0,.02,len(people))
        center=80+.6*partner+people+rng.normal(0,.02,len(people))
        data=(context,spread,partner,center,cov,people,rooms)
        for (num,den),audit,beta in zip(model.pitch(*data),b.slopes(*data),(.3,.6)):
            np.testing.assert_allclose([num,den],audit,atol=1e-9)
            self.assertAlmostEqual(num.sum()/den.sum(),beta,places=2)

    def test_no_within_person_support(self):
        p=np.repeat(np.arange(18),5)
        x=p.astype(float)
        noisy=np.random.default_rng(43).normal(size=len(p))
        for fn in (model.pitch,b.slopes):
            with self.assertRaises(ValueError):
                fn(x%2,noisy,noisy**2,noisy,np.c_[noisy**3],p,p)
