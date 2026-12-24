"""Synthetic-only checks of the W17 prospective PERSON pair. No source table is required."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from runners.drive.cards import week17_person_1 as primary, week17_check_person_1 as verifier
from runners.drive.cards import week17_trait_spec as s, week17_check_holm as holm


class TraitPair(TestCase):
    def test_panel(self):
        for data,diary in zip(s.artificial(),(False,True)):
            for halo in (True,False):
                a=primary.cv(data,halo,diary)
                b=verifier.all_scores(data,halo,diary)
                err=1.e-3 if diary else 1.e-6
                np.testing.assert_allclose(a,b,atol=err,rtol=0)
                np.testing.assert_allclose(primary.bootstrap(a,981),verifier.sample(b,981),atol=err,rtol=0)
        self.assertTrue(primary.fixture(None)['known'] and verifier.fixture(None)['known'])

    def test_sparse_questionnaire(self):
        rng=np.random.default_rng(232)
        x=rng.normal(size=(320,10))
        y=x[:,3]+rng.normal(size=len(x))
        x[rng.random(x.shape)<.35]=np.nan
        f=rng.permutation(len(y))%10
        np.testing.assert_allclose(primary.split_gain(x,y,f),verifier.held_scores(x,y,f),atol=1.e-7)
        self.assertEqual(s.response(0)['lessThan30'],0)
        self.assertEqual(s.response(4)['domesticPrtnr'],1)
        self.assertEqual(s.response(4)['divOrWidow'],0)

    def test_control_refusal(self):
        failed=dict(receipt='control',passed=False,panels=1000,reasons=['synthetic gate'])
        def forbidden():
            self.fail('A failed control reached a source reader')
        pair=[]
        with patch.object(s.gate,'barrier',return_value={s.KEY:failed}):
            for role in ['primary','independent']:
                with TemporaryDirectory() as d:
                    u='W17-'+('CHECK17-' if role=='independent' else '')+s.KEY
                    row=s.assemble(u,Path(d),'test',False,role,forbidden)
                    self.assertEqual(row,s.assemble(u,Path(d),'test',True,role,forbidden))
                    pair.append(row['primary'])
        self.assertEqual(holm.pair(s.KEY,*pair),2000)

    def test_source_reconstruction(self):
        rng=np.random.default_rng(774)
        with TemporaryDirectory() as base:
            paths=[Path(base)/str(i) for i in range(5)]
            frame=pd.DataFrame(rng.integers(1,6,(706,len(s.FIELDS))),columns=s.FIELDS)
            frame[s.POMP]=rng.integers(0,101,(706,len(s.POMP)))
            for p,m in zip(paths,(frame.iloc[:205],frame.iloc[205:],frame)):
                m.to_csv(p,index=False)
            a,f,j=primary.bfas(paths)
            b,g,k=verifier.read_bfas(paths)
            np.testing.assert_array_equal(f,g)
            np.testing.assert_array_equal(j,k)
            for x,y in zip(a,b):
                for v,w in zip(x,y):
                    np.testing.assert_allclose(v,w,atol=1.e-10)
                np.testing.assert_allclose(primary.fold(*x,f,0,True)[1],
                                           verifier.fold_check((*y,g),0,True,False)[1],atol=1.e-6)
            traits=pd.DataFrame(rng.integers(1,6,(2272,30)),columns=s.ITEMCOL,dtype=float)
            traits['id']=['p'+str(i) for i in range(2272)]
            traits.loc[1645:,s.ITEMCOL[0]]=np.nan
            traits.to_csv(paths[3],sep='\t',index=False)
            t=pd.DataFrame(rng.integers(1,7,(64810,14)),columns=s.SOC+s.TASK,dtype=float)
            t['id']=traits.id.iloc[np.r_[np.arange(50215)%1645,1645+np.arange(14595)%627]].to_numpy()
            t['created_esm']=['t%06d'%j for j in range(len(t))]
            t['interaction']=1+(np.arange(len(t))>=30586)
            t.loc[t.interaction==1,s.TASK]=np.nan
            t.loc[t.interaction==2,s.SOC]=np.nan
            t.to_csv(paths[4],sep='\t',index=False)
            for v,w in zip(primary.diary(paths),verifier.read_diary(paths)):
                np.testing.assert_array_equal(v,w)
            t.loc[0,'interaction']=2
            t.to_csv(paths[4],sep='\t',index=False)
            for reader in (primary.diary,verifier.read_diary):
                with self.assertRaises(ValueError):
                    reader(paths)
