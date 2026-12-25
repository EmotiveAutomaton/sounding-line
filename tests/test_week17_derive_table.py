import unittest
import numpy as np
from runners.drive.cards import week17_derive_table as voice


class TestCallVoice(unittest.TestCase):
    def test_constructed(self):
        self.assertEqual(voice.fixture(voice.UNITS[0])['features'],8)

    def test_nonfinite(self):
        a=np.ones((10,6))
        a[:,0]=np.nan
        self.assertIsNone(voice.voice(a))
        a[:,0]=0
        self.assertIsNone(voice.voice(a))
        a[0,0]=np.inf
        with self.assertRaisesRegex(Exception,'encoding'):
            voice.voice(a)

    def test_turn_flag(self):
        a=np.ones((10,6))
        a[3:,-1]=0
        a[4:,1]=200
        self.assertAlmostEqual(voice.voice(a)[3],1.)
        a[0,-1]=.5
        with self.assertRaisesRegex(Exception,'encoding'):
            voice.voice(a)
