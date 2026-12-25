"""Constructed support cases for the registered joint comparison."""
import unittest
from itertools import product
from runners.drive.cards import week17_social_1 as a, week17_check_social_1 as b
from tools import week17_social_sources as source


class Joint(unittest.TestCase):
    def test_fourth(self):
        for flags in product([False,True],repeat=5):
            wave=dict(zip(['AMI','iq2','switchboard'],flags))
            timed=dict(zip(['iq2','switchboard'],flags[3:]))
            upper=b.possible({k for k in wave if wave[k]},{k for k in timed if timed[k]})
            self.assertEqual(set(a.exclusions(timed,wave)),
                             {'AMI','iq2','tennis','switchboard'}-upper)
            self.assertEqual(len(upper)>=4,any(flags))

    def test_chains(self):
        links={'01':{'a','b'},'02':{'c','a'},'03':{'c','d'},'04':{'e'},'05':{'f'}}
        stats,n=b.independent(links)
        self.assertEqual(stats,source.voice_graph({(r,p) for r in links for p in links[r]})[1])
        self.assertEqual(n,2)

    def test_both_fixtures(self):
        self.assertEqual(a.fixture('W17-SOCIAL-1')['known_upper'],3)
        self.assertEqual(b.fixture('W17-CHECK17-SOCIAL-1')['known_upper'],3)
