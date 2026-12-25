import unittest
import numpy as np
from runners.drive.cards import week17_language as lane


class Language(unittest.TestCase):
    def test_deletion(self):
        self.assertEqual(lane.fixture(lane.UNITS[0])['author_deletion'],13)
        with self.assertRaises(Exception):
            lane.stats(np.zeros((11,3)))

    def test_nested_members(self):
        def field(profile):
            return {k:[3]+[3*profile(k)]*3+[profile(k)]*6 for k in range(16)}
        r=lane.contrasts({'a':field(lambda k:0),'b':field(lambda k:k%2)},lambda *args:None)
        self.assertEqual(r['authors'],16)
        self.assertEqual(len(r['terms']),3)
        self.assertTrue(all(a['mean']>0 for a in r['terms']))

    def test_single_room(self):
        r=lane.contrasts({'a':{k:[3]+[0]*9 for k in range(15)}},lambda *args:None)
        self.assertEqual(r['terms'],[])
        self.assertEqual(r['status'],'under floor')
