"""Artificial-only Week 22 contracts. No real outcomes or writes to the queue."""
import unittest
import numpy as np
from runners.drive.cards import (week22_check as ck, week22_confirm as cm,
    week22_recheck as re, week22_trialscore as ts, week22_acoustic as ac,
    week22_score as score, week22_deep as deep, week22_after as after, week22_run as base)


class Week22(unittest.TestCase):
    def test_shuffle(self):
        r=np.random.default_rng(20270101)
        for k in ('sun','bri'):
         ix=np.repeat(np.arange(10),10);sg=np.tile([-1,1],50);mask=r.uniform(size=(101,100))>.17;v=r.integers(-2,3,mask.shape).astype(float);x=np.where(mask,v,np.nan);y=r.normal(size=(len(v),3));o=r.uniform(size=y.shape)>.11;y[~o]=np.nan
         f=r.permutation(len(mask))%5
         if k=='bri':
          for dom in (1,3,4):
           for sign in (-1,1):
            ok=(ix//2==dom)&(sg==sign)
            mask[:,ok]&=(mask[:,ok].sum(1)>5)[:,None]
         ref=mask,sg,ix,o,f;plans=score.m.contrast_plan(mask,ix,sg,k)
         test=score.m.statistic(v,np.nan_to_num(y)[:,None,:],ref,plans,True)[0][:,0]
         for col,lbl in enumerate(ck.split(k,sg,ix).T):
          a,h=ck.differences(k,x,sg,ix,lbl)
          z=ck.vectors(a,y)
          stat=ck.statistic(np.stack([z[f==t].sum(0)for t in range(5)]),1)
          ck.compare(stat*z.shape[-1],test[col])
         self.assertEqual(col,99)

    def test_components(self):
        r=np.random.default_rng(22)
        g=np.repeat(np.arange(15),40)
        f=r.permutation(15)%5
        x=r.normal(size=(len(g),11));y=r.normal(size=len(g))
        ck.compare(ts.stable(g,f[g],x,y[:,None])[0][:,0],re.regression(x,y,g,f))
        x[:,2]=x[:,1]*.1;x[:,5]=x[:,4]*.1
        ck.compare(ts.stable(g,f[g],x,y[:,None])[0][:,0],re.regression(np.delete(x,[2,5],axis=1),y,g,f))
        for arm in ('positive','spoken','rest'):
         j=np.arange(len(g))%(4 if arm=='positive'else 5)
         ck.compare(ac.measures(arm,g,f[g],x,j),re.estimate(arm,x,g,j,f))

    def test_known_targets(self):
        for task in (cm,ck,cm.tier):
            self.assertIs(task.fixture(),True)
        for x in (1.e-12,float('nan'),float('inf')):
            with self.assertRaises(ValueError):ck.compare(0,x)
        with self.assertRaises(ValueError):cm.adjusted([.001]*4)
        self.assertEqual(cm.family(1.,.001),[1.]*5)

    def test_sequence(self):
        tags=[entry[0] for entry in after.FLOW]
        self.assertEqual(tags[:2],['r2-atlas','r3-grid'])
        self.assertEqual(tags[-1],'check22')
        self.assertEqual(len(set(tags)),len(tags))
        self.assertEqual(set(tags[2:-1]),{'check-'+key for key in cm.SUBSETS})
        bank=list(deep.schedule([str(i) for i in range(22)]))
        self.assertEqual(len(bank),3960)
        self.assertEqual(len(set(bank)),len(bank))
        self.assertTrue(all(200<=start<=1990 and start%10==0 for _,start in bank))
        self.assertTrue(base.room(3,['W21']*3,8,5))
        self.assertFalse(base.room(4,['W21']*3+['W22'],8,5))
        self.assertFalse(base.room(3,['W21']*3,8,1))
