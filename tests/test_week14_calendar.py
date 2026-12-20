"""Source-free Week 14 calendar and predecessor checks."""
import tempfile
import unittest
from pathlib import Path

from tools import week14_calendars as q
from runners.drive.cards import week14_calendar as c
import pandas as pd


class DailySupport(unittest.TestCase):
    def test_original_clocks(self):
        for u in q.CALENDARS:
            self.assertTrue(c.fixture(u)['calendar'])
            self.assertEqual(q.eligible(u,q.FREEZE),'clock')
            self.assertEqual(q.units[u][-1],('REPAIR-paired0057',))

    def test_no_bridging(self):
        f=pd.DataFrame(dict(id=['x']*7+['y']*2,day=list(range(7))+[7,8],
                            loneliness=0,depressed=0))
        self.assertEqual(c.count(f,'0039')['pairs'][-1],0)
        f['id']='x'
        self.assertEqual(c.count(f,'0039')['pairs'][-1],2)
        self.assertEqual(c.count(f.drop(index=4),'0039')['pairs'][-1],0)
        with self.assertRaises(KeyError):
            c.count(f.rename(columns={'loneliness':'different'}),'0039')

    def test_old_registry_must_drain(self):
        with tempfile.TemporaryDirectory() as root:
            base=Path(root)
            prev=base/'previous'
            q.freeze(prev/'PLAN.json',{'items':[{'unit':q.POLICY[-1]}]})
            q.freeze(base/'current'/'PLAN.json',{'items':[{'unit':q.CALENDARS[0]}]})
            self.assertTrue(q.policy_pending(base))
            q.freeze(prev/'BLOCK_DONE.json',{'states':{q.POLICY[-1]:'complete'}})
            self.assertFalse(q.policy_pending(base))


if __name__=='__main__':
    unittest.main()
