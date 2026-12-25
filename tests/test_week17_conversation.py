import unittest
import pandas as pd
from runners.drive.cards import week17_conversation as op


class Dialogues(unittest.TestCase):
    def test_role_labels(self):
        op.fixture(op.UNITS[0])
        t=dict(speaker='supporter',content='sad',annotation={'strategy':'Question'})
        self.assertIsNone(op.phases([t]*4,'supporter'))
        self.assertIsNone(op.phases([t]*9,'listener'))
        self.assertEqual(op.marker(t),[1,1,0])
        self.assertEqual(op.marker(dict(t,annotation={'strategy':'Direct Guidance'})),[1,1,1])

    def test_annotations(self):
        rows=pd.DataFrame(dict(transcript_id=[1,1,1],utterance_id=[4,3,3],interlocutor=['client','therapist','therapist'],
                               client_talk_type=['sustain','',''],main_therapist_behaviour=['','other','reflection'],
                               utterance_text=['hello','test','test']))
        f=op.flatten(rows)
        self.assertEqual(f.utterance_id.tolist(),[3,4])
        self.assertEqual(f.reflection.tolist(),[.5,0])
        rows.loc[2,'utterance_text']='changed'
        with self.assertRaises(Exception):
            op.flatten(rows)

    def test_uncertainty(self):
        import numpy as np
        self.assertTrue(op.estimate('constant',np.ones(40))['withheld'])
        self.assertEqual(op.estimate('ok',np.arange(40))['n'],40)
