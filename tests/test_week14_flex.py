"""Constructed acceptance checks for LOOK visible-state comparisons."""
import tempfile
import unittest
from pathlib import Path

from tools import week14_look_block as block
from runners.drive.cards import week14_flex as flex
import numpy as np


class VisibleClues(unittest.TestCase):
    def test_opening_and_intersections(self):
        self.assertTrue(flex.fixture(block.LOOK_FLEX[0])['opening'])
        people, tasks = np.indices((10, 10))
        p, t = people.ravel(), tasks.ravel()
        covered = np.zeros(len(p), int)
        for train, test in flex.splits(p, t, 'joint'):
            self.assertFalse(set(p[train]) & set(p[test]))
            self.assertFalse(set(t[train]) & set(t[test]))
            covered += test
        np.testing.assert_array_equal(covered, 1)
        with self.assertRaisesRegex(ValueError, 'Missing'):
            list(flex.splits(np.arange(5), np.arange(5), 'joint'))

    def test_stop_and_illegal_cell(self):
        logits = np.zeros((3, 26))
        logits[:, 0] = 500
        legal = np.ones_like(logits, bool)
        legal[:, 0] = False
        last = np.zeros(3, int)
        values = flex.evaluate(logits, np.array([1, 5, 25]), legal, last)
        np.testing.assert_allclose(values[:, 0], np.log(25))
        np.testing.assert_allclose(values[:, 1], [-np.log(20/24), -np.log(4/24), 0])
        with self.assertRaisesRegex(ValueError, 'Illegal target'):
            flex.evaluate(logits, np.array([0, 1, 25]), legal, last)

    def test_preserved_fold(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/'fit-00.json'
            data = dict(losses=np.ones((2, 2, 2)).tolist(), n=10, total=1., ss=1.)
            rec = dict(key='same', data=data, digest=flex.digest(data))
            flex.freeze(p, rec)
            saved = p.read_bytes()
            loaded = flex.read(p)
            flex.verify_fold(loaded, 'same', 2)
            flex.freeze(p, loaded)
            self.assertEqual(p.read_bytes(), saved)
            with self.assertRaisesRegex(ValueError, 'Changed fold'):
                flex.verify_fold(loaded, 'changed', 2)
            loaded['data']['losses'][0][0][0] += 1
            with self.assertRaisesRegex(ValueError, 'Changed fold'):
                flex.verify_fold(loaded, 'same', 2)

    def test_limits(self):
        self.assertEqual(len(set(block.LOOK_FLEX)), 9)
        for name in block.LOOK_FLEX:
            self.assertEqual(block.eligible(name, block.FREEZE), 'clock')
            self.assertEqual(block.units[name][-1], ('LOOK-switch', 'LOOK-postlead'))
        with self.assertRaisesRegex(ValueError, 'Unlisted'):
            block.path_for('LOOK-flex-unknown')


if __name__ == '__main__':
    unittest.main()
