"""Constructed identities only. No real data, worker, queue or archive access."""
from itertools import combinations
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from runners.stage14.common import filehash, freeze
from tools.week17_r3_inputs import accepted, deleted_group, film_split, site_splits


class StagingTests(unittest.TestCase):
    def test_deletions_match_reference(self):
        for n in range(2, 10):
            for size in range(1, n):
                for rank, expected in enumerate(combinations(range(n), size)):
                    self.assertEqual(expected, deleted_group(n, size, rank))

    def test_strips_disjoint(self):
        films, raters = tuple(range(14)), tuple(range(44))
        for i in films:
            for j, held in ((0, raters[:5]), (comb(44, 5)-1, raters[-5:])):
                (ft, rt), (f, r) = film_split(films, raters, i*comb(44, 5)+j)
                self.assertEqual((i, held), (f, r))
                self.assertNotIn(f, ft)
                self.assertFalse(set(rt).intersection(r))
                self.assertEqual((13, 39), (len(ft), len(rt)))
        for rank in (-1, len(films)*comb(44, 5)):
            with self.assertRaises((ValueError, RuntimeError)):
                film_split(films, raters, rank)

    def test_each_site_held_once(self):
        sites = tuple('abcde')
        out = site_splits(sites)
        self.assertEqual([s for _, s in out], list(sites))
        for train, test in out:
            self.assertEqual(set(train), set(sites)-{test})
        with self.assertRaises((ValueError, RuntimeError)):
            site_splits(tuple('abcda'))

    def test_repaired_parent(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root/'W17-EXAMPLE'
            winner = root/'W17-EXAMPLE-repair1'
            freeze(original/'COST.json', {'cpu_seconds': 1})
            freeze(original/'FAILED.json', {'cost_sha256': filehash(original/'COST.json')})
            freeze(root/'W17-EXAMPLE-extra'/'COMPLETE.json', {})
            freeze(winner/'COMPLETE.json', {})
            self.assertEqual(accepted(root, original.name), winner)
            freeze(root/'W17-EXAMPLE-repair2'/'COMPLETE.json', {})
            with self.assertRaises((ValueError, RuntimeError)):
                accepted(root, original.name)
