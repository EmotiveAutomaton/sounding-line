"""Constructed examples only. Do not open a study outcome."""
import unittest
from unittest.mock import patch
import numpy as np
from tools import week17_r3 as driver
from runners.drive.cards import week17_r3 as r

class TestReserve(unittest.TestCase):
    def test_gate(self):
        self.assertEqual(driver.stage(2,True),'await R2 workers')
        self.assertEqual(driver.stage(3,False),'joint audit')
        self.assertEqual(driver.stage(3,True),'R3')
        with patch.object(r,'joint_inputs',side_effect=ValueError('Unverified R2 join')):
            with self.assertRaises(ValueError):
                driver.verify_handoff()

    def test_local_replay_required(self):
        from pathlib import Path
        with patch.object(r,'joint_inputs'),patch.object(r,'finished',return_value=Path('joint')), \
             patch.object(driver,'read',return_value={'data':{'complete':True}}), \
             patch.object(r,'r2proof',return_value={'complete':True}) as proof, \
             patch.object(r.base,'inventory',return_value={'verified':30}) as inv, \
             patch.object(r.base,'check_source',return_value=('joint','digest')):
            driver.verify_handoff()
            inv.return_value={'verified':29}
            with self.assertRaises(ValueError):
                driver.verify_handoff()
            inv.return_value={'verified':31}
            proof.return_value={'complete':False}
            with self.assertRaises(ValueError):
                driver.verify_handoff()

    def test_roster(self):
        driver.configure()
        self.assertEqual(len(r.WORK),162)
        self.assertEqual(len(r.FITS),134)
        self.assertEqual(len(r.CAL),11)
        for code in r.nulls.WORLDS:
            self.assertEqual(list(r.nulls.source(code).WORLDS),[(k,0) for k in r.nulls.WORLDS[code]])
        self.assertEqual(set(r.nulls.WORLDS)|{'PERSON-3','PERSON-4','DERIVE-2'},set(r.base.REPLAYS))
        for name in r.ALL+[r.R3]:
            self.assertIn(r.base.R2,r.config(name)[0])

    def test_clock(self):
        self.assertTrue(r.film.fixture())
        self.assertEqual(r.film.DRAWS,1086008)
        x=np.zeros((3,14,9))
        values,valid=r.film.compare(x,x)
        self.assertFalse(valid.any())
        self.assertFalse(values.any())

    def test_deleted_writer(self):
        a=np.random.default_rng(17).uniform(size=(13,3))
        score=r.sites.norm(a)
        self.assertTrue(np.allclose(score,r.sites.first.stats(a)))
        a[0]=0
        self.assertAlmostEqual(score[0],r.sites.norm(a)[0])
        with self.assertRaises(ValueError):
            r.sites.norm(a[:11])
        v=[0.]*10
        for h in [3,0,2]:
            r.sites.update(v,[h,h,h],4)
        self.assertAlmostEqual(v[7]/2,np.var([1.5,0,1.],ddof=1))

    def test_holdout(self):
        def data(i,k):
            return dict(site=k,held=False,release=False,mean=[i]*3,draws=np.full((2000,3),i))
        table={k:data(i,k) for i,k in enumerate(r.sites.SITES)}
        out=r.sites.transfer(table)['crossings']
        self.assertEqual(len(out),5)
        self.assertEqual(out[0]['forecast'],[2.5]*3)
        first=r.sites.SITES[0]
        table[first]=data(80,first)
        self.assertEqual(out[0]['forecast'],r.sites.transfer(table)['crossings'][0]['forecast'])
        table[first]['held']=True
        self.assertIn('hold',r.sites.transfer(table))

    def test_numerical(self):
        self.assertTrue(r.replay.fixture())
        x=np.random.default_rng(21).normal(size=(30,5))
        a=np.stack([x.T@x+s*np.eye(5) for s in (1.,10.)])
        b=np.arange(15.).reshape(1,5,3)
        self.assertTrue(np.allclose(r.replay.Alternate().solve(a,b),np.linalg.solve(a,b)))
        old=r.replay.ridge.ridgepath
        with r.replay.backend() as hits:
            self.assertIsNot(old,r.replay.ridge.ridgepath)
            p=r.replay.ridge.np.linalg.pinv(x,rcond=1.e-9)
        self.assertIs(old,r.replay.ridge.ridgepath)
        self.assertEqual(hits['linear'],1)
        self.assertTrue(np.allclose(p,np.linalg.pinv(x,rcond=1.e-9)))

    def test_refusals(self):
        for code,keys in r.nulls.WORLDS.items():
            for label in keys:
                if label in ('face','disgust','gaps'):
                    continue
                row=r.nulls.source(code).panel(label,0,-1,np.random.default_rng(51))
                rng=np.random.default_rng(51)
                self.assertTrue(r.replay.agree(row,r.nulls.slope(rng,*r.nulls.generate(label,rng))))
        for label in ['face','disgust','gaps']:
            fn='intervals' if label=='gaps' else 'visits'
            n=np.tile([4,7,10],20)
            args=(np.linspace(.02,3.,sum(n)),np.repeat(np.arange(len(n)),n)) if fn=='intervals' else n
            code='PERSON-5' if label=='gaps' else 'WASH-2'
            module=r.nulls.source(code)
            with patch.object(r.nulls,fn,return_value=args),patch.object(
                    module,'times' if label=='gaps' else 'counts',return_value=args):
                row=module.panel(label,0,-1,np.random.default_rng(51))
                rng=np.random.default_rng(51)
                self.assertTrue(r.replay.agree(row,r.nulls.slope(rng,*r.nulls.generate(label,rng))))
