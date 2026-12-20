"""Known screens and clock guards for the optional second disclosure."""
import unittest

from tools import week14_two_block as block
from runners.drive.cards import week14_two as card
import numpy as np


class SecondReveal(unittest.TestCase):
    def test_menu(self):
        self.assertEqual(len(set(block.LOOK_TWO)), 9)
        for u in block.LOOK_TWO:
            self.assertEqual(block.eligible(u, block.FREEZE), 'clock')
            self.assertEqual(block.units[u][-1], (u.replace('LOOK-two-', 'LOOK-flex-'),))
        with self.assertRaisesRegex(ValueError, 'Unlisted'):
            block.path_for('LOOK-two-unknown')
        self.assertTrue(card.fixture(block.LOOK_TWO[0])['optional_second'])

    def test_discrete_enumeration(self):
        rng = np.random.default_rng(423)
        s = rng.normal(size=(98, 5))*4
        s[0] = 0
        w = rng.integers(0, 6, (len(s), 25))
        c = rng.integers(0, 4, (len(s), 25))
        a = card.premium(s, w, c)
        for i in (0, 1, 2, 91, 95, 96, 97):
            for j in np.flatnonzero(c[i]):
                self.assertAlmostEqual(a[i, j], card.brute(s[i], w[i], c[i], j), places=11)
        self.assertFalse(a[:, 25].any())
        self.assertFalse(a[:, :25][c == 0].any())
        self.assertTrue((card.premium(s, w, c+10) == 0).all())

    def test_unrevealed_prizes_do_not_enter(self):
        t = dict(price=np.array([3]+[1]*24), weights=np.repeat([4,3,2,1,1],5),
                 paid=[0,0,0], prizes=np.full(25,9), ms=1100)
        def feature(x):
            return np.stack([card.premium(s[None], x['weights'][None], c[None])[0]
                             for _, _, c, s, _, _ in card.L.states(x)])
        original = feature(t)
        hidden = t['prizes'].copy()
        hidden[1:] = 0
        np.testing.assert_array_equal(original, feature(dict(t, prizes=hidden)))
        hidden[0] = 5
        changed = feature(dict(t, prizes=hidden))
        np.testing.assert_array_equal(original[:3], changed[:3])
        self.assertFalse(np.array_equal(original[-1], changed[-1]))


if __name__ == '__main__':
    unittest.main()
