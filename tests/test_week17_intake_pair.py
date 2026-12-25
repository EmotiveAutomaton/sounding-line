import io
import unittest
import wave
import numpy as np
from runners.drive.cards import week17_intake_pair as op


class CueTests(unittest.TestCase):
    def test_forecast(self):
        for unit in op.UNITS:
            self.assertFalse(op.fixture(unit)['training_votes'])

    def test_pcm(self):
        f=io.BytesIO()
        with wave.open(f,'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes(np.tile(np.array([16384,-16384],dtype='<i2'),8000).tobytes())
        self.assertEqual(op.extract(f.getvalue()),[.5,.5,.5,1.])

    def test_units(self):
        for row in [(0.,.5,.6,0.),(1.,.9,.8,0.),(1.,.6,.9,1.1)]:
            with self.assertRaises(ValueError):
                op.rep(*row)
