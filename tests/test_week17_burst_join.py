import unittest
from runners.drive.cards import week17_burst_join as join


class Assembly(unittest.TestCase):
    def test_missing(self):
        self.assertFalse(join.audit(dict(term='none',withheld=True)))
        with self.assertRaises(Exception):
            join.audit(dict(term='none',withheld=True,estimate=0))

    def test_coverage(self):
        self.assertEqual(sum(v[3] for v in join.PARTS),36)
        with self.assertRaises(Exception):
            join.audit(dict(term='few',n=10,estimate=.5,low=0.,high=1.))
        with self.assertRaises(Exception):
            join.audit(dict(term='zero width',n=40,estimate=0.,low=0.,high=0.))
