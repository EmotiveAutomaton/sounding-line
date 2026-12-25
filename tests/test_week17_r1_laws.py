import unittest
import numpy as np
from runners.drive.cards import week17_r1_laws as laws, week17_reserve_bank as bank


class TestLaws(unittest.TestCase):
    def test_reliability(self):
        x=np.random.default_rng(61225).normal(size=(50000,2))
        errors=[]
        for level in laws.LEVELS:
            y=laws.measure(x,np.random.default_rng(8604),level)
            errors.append((y-x)/np.sqrt(laws.variance(level)))
            self.assertAlmostEqual(np.corrcoef(y[:,0],x[:,0])[0,1]**2,level/100,delta=.01)
        for x in errors[1:]:
            np.testing.assert_allclose(x,errors[0],atol=1e-12)
        for q in (0,1,100,75,True):
            with self.assertRaises(ValueError):
                laws.variance(q)

    def test_5000_draws(self):
        x=np.arange(40.)
        a,b=laws.joint(np.random.default_rng(13),(x,x*0+1),(x+3,x*0+1))
        self.assertEqual(a[1].shape,(5000,))
        np.testing.assert_allclose(b[1]-a[1],3)
        old=laws.paired.paired(np.random.default_rng(13),(x,x*0+1))
        np.testing.assert_array_equal(old[0][1],a[1][:2000])

    def test_dynamic_inputs(self):
        for name in ('smooth','axes','k4','k14'):
            def args():
                return (48,'film5',name,.85 if name.startswith('k') else 0.,np.random.default_rng(17))
            original=laws.temporal.generate(*args())
            replay=laws.trajectory(*args(),None)
            for k,v in original.items():
                np.testing.assert_array_equal(v,replay[k])
            noisy=laws.trajectory(*args(),60)
            self.assertTrue((noisy['history']>=0).all())
            self.assertFalse(np.array_equal(noisy['history'],original['history']))

    def test_base_agreement(self):
        self.assertEqual(set(laws.LAWS),set(bank.BANKS))
        for key in bank.BANKS:
            if key=='DERIVE-2':
                continue
            op=bank.OPS[key]
            label,dose=op.WORLDS[-1]
            def args():
                return label,dose,-1,np.random.default_rng(7251)
            shape={}
            if key=='DERIVE-1':
                sp=np.repeat(np.arange(25),4)
                shape={'shape':(sp,sp,sp%5,(sp+1)%5)}
            expected=op.panel(*shape.values(),*args())
            if key in bank.w.LEADS:
                shape['count']=2000
            actual=laws.LAWS[key](*args(),np.random.default_rng(23),None,**shape)
            self.assertEqual(actual,expected,key)
            noise=laws.LAWS[key](*args(),np.random.default_rng(23),60,**shape)
            self.assertEqual(noise.keys(),expected.keys())
            self.assertTrue(all(np.isfinite(v) for v in noise.values()),key)
            self.assertNotEqual(noise,expected,key)
