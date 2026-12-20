"""Constructed policies and immutable generated-panel boundaries."""
import tempfile
import unittest
from pathlib import Path

from tools import week14_policy_block as block
from runners.drive.cards import week14_policy as sim
import numpy as np


class GeneratedSearch(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(len(set(block.POLICY)),4)
        for u in block.POLICY:
            self.assertEqual(block.eligible(u,block.FREEZE),'clock')
            self.assertTrue(sim.fixture(u)['history'])
        with self.assertRaisesRegex(ValueError,'Unlisted'):
            block.path_for('LOOK-policy-other')

    def test_change_and_restart(self):
        cell = dict(actions=24,trials=15,continued=12,people=12,tasks=11)
        for name in ('action person','action task','switch person','switch task'):
            cell[name] = [1.,1.,0.,0.,0.]
        data = dict(revealed=cell, leader=cell)
        rec = dict(data=data,digest=sim.digest(data),key='pass')
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'panel-00.json'
            sim.freeze(path,rec)
            self.assertEqual(sim.validate(sim.read(path),'pass'),data)
            sim.freeze(path,sim.read(path))
            with self.assertRaisesRegex(ValueError,'Changed panel'):
                sim.validate(sim.read(path),'other')
            rec['data']['leader']['tasks']=1
            with self.assertRaisesRegex(ValueError,'Changed panel'):
                sim.validate(rec,'pass')

    def test_paid_menu_and_stop(self):
        trials=[]
        for j in range(25):
            trials.append(dict(pid=j//5,task=j%5,price=np.array([1,3,1,3,1]*5),
                weights=np.repeat([4,3,2,1,1],5),paid=[],click=[],seen=[],
                prizes=np.arange(25)%11,ms=3,order=j%5,history=.5,recent=.5,layout='random'))
        draws = sim.rng('known path').random((25,50))
        beta = np.linspace(-.05,.05,26)
        x = sim.generate(trials,beta,draws)
        y = sim.generate(trials,beta,draws)
        self.assertEqual([a['paid'] for a in x],[a['paid'] for a in y])
        direct,_,actions,legal,*_ = sim.matrix(x)
        self.assertTrue(np.all(legal[np.arange(len(actions)),actions]))
        screens=np.stack([sim.visible(t,r,s,k,last) for t in x
                          for k,_,r,s,_,last in sim.L.states(t)])
        np.testing.assert_allclose(direct,screens,atol=1e-13,rtol=0)
        self.assertEqual(np.sum(actions==25),25)


if __name__=='__main__':
    unittest.main()
