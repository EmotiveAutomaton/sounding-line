import unittest
from runners.drive.cards import week17_family_review as family, week17_companion_control as control
from runners.drive.cards.week15 import digest


class Eligibility(unittest.TestCase):
    def test_boundaries(self):
        self.assertFalse(control.verify([1]*10+[0]*190))
        self.assertTrue(control.verify([1]*11+[0]*189))
        for bits in [[0]*199, [0]*201, [2]+[0]*199]:
            with self.assertRaises(ValueError):
                control.verify(bits)

    def test_degenerate_interval(self):
        data=dict(lead='DERIVE-1',sides=250,people=45,groups=16,membership='test',fold_hash='x',
                  kind='closed',status='estimated',requirements=True,tail=2000,
                  estimate=0,lower=0,upper=0,draws=[0]*2000)
        pair=tuple(dict(data,solver=x) for x in ('primary','independent'))
        trace=[dict(fold=i,test_sides=50,identical=True,added=0,base=1,dual_base=1) for i in range(5)]
        def check():
            return family.voice_disposition(pair,dict(trace=trace,sha=digest(trace),parents=digest(pair)))
        with self.assertRaises(ValueError):
            family.original.pair('DERIVE-1',*pair)
        self.assertEqual(family.original.pair('DERIVE-1',*check()),2000)
        self.assertEqual(pair[0]['status'],'estimated')
        trace[1]['added']=1
        with self.assertRaises(ValueError):
            check()
        trace[1]['added']=0
        pair[0]['draws'][0]=.1
        with self.assertRaises(ValueError):
            check()
