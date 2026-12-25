import unittest
import numpy as np
from runners.drive.cards import week17_candor_pair as op


class TestHomeComparison(unittest.TestCase):
    def test_alignment(self):
        self.assertFalse(op.fixture(op.UNITS[0])['release'])
        with self.assertRaises(ValueError):
            op.targets(np.ones((6,8)),np.arange(6))

    def test_split(self):
        who=np.repeat(np.arange(150),2)
        with self.assertRaises(ValueError):
            op.select(np.ones(300,bool),who,who//2,np.arange(300)%5)
        out=op.draw(np.arange(300.),who//2,3)
        self.assertEqual(out['draws'],2000)
        self.assertAlmostEqual(out['mean'],149.5)

    def test_fit(self):
        rng=np.random.default_rng(123)
        s=np.repeat(np.arange(150),2)
        g=s//2
        x=rng.normal(size=(300,30))
        z=rng.normal(size=(300,8))
        y=3*(z[:,0]-np.repeat(z[:,0].reshape(-1,2).mean(1),2))+rng.normal(size=len(g))
        a=op.evaluate(x,z,y,s,g,g%5,135)
        self.assertGreater(a['mean'],0)
        self.assertEqual(a['draws'],2000)
        self.assertIn('hold',op.evaluate(x,z,np.ones(300),s,g,g%5,134))

    def test_connected_panel(self):
        rows=[]
        for j in range(75):
            for h in range(2):
                key=f'c{j:03d}-{h}'
                for i in range(2):
                    rows.append((len(rows),key,f's{j:03d}-{i}',i,1-i))
        groups,folds,_=op.v.graph.link(rows)
        panel=[(k,s) for _,k,s,_,_ in rows]
        who,g,f=op.partitions(panel,groups,folds)
        self.assertEqual(g.shape,(300,))
        self.assertEqual(len(set(g)),75)
        self.assertEqual(len(set(f)),5)
        self.assertTrue(op.select(np.ones(len(f),bool),who,g,f).all())
        with self.assertRaisesRegex(ValueError,'Misaligned'):
            op.select(np.ones(len(f),bool),who,g[:,None],f)
        rng=np.random.default_rng(111)
        x=rng.normal(size=(300,389))
        z=rng.normal(size=(300,8))
        y=z[:,0]+rng.normal(size=len(g))
        self.assertEqual(op.evaluate(x,z,y,who,g,f,21)['draws'],2000)
