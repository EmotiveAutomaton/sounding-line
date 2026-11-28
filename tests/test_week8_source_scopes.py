"""Regression checks for diary-specific admission and pooled controls."""
import unittest

from runners.drive.cards import week8_bwr2a as bwr, week8_catalogue as sources, week8_diary_pool as pool
from tools import week8_extra_run as entry


class SourceScopeTests(unittest.TestCase):
    def test_each_older_unit_has_only_one_replacement(self):
        self.assertEqual(len(sources.UNITS),22)
        for unit,(card,module,member) in sources.UNITS.items():
            self.assertEqual(module.PREFIX+member,unit.removesuffix(sources.SUFFIX))
            self.assertEqual(entry.UNITS[unit],card)
            self.assertIs(entry.module(unit),sources)

    def test_bootstrap_dependence_and_matched_shuffles(self):
        self.assertTrue(pool.fixture()['paired_duplicates_preserve_precision'])

    def test_no_guess_for_unbound_diary_codes(self):
        with self.assertRaises(ValueError):
            bwr.validate_codes(dict(evidence='',direction='higher is more'))

    def test_invalid_or_ambiguous_occasion(self):
        proof=bwr.fixture()
        self.assertTrue(proof['duplicate_id_occasion_excluded'])
        self.assertTrue(proof['missing_occasion_preserved'])
        self.assertTrue(proof['unknown_code_refuses'])
