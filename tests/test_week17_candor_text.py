import unittest
from runners.drive.cards import week17_candor_text as op


class TestText(unittest.TestCase):
    def test_order(self):
        self.assertTrue(op.fixture(op.UNITS[0])['chronology'])

    def test_mismatch(self):
        chan=dict(channel_label='ch_0',items=[dict(type='pronunciation',alternatives=[dict(content='word')])])
        for who,x in [(1,[(0,0,1,0)]),(0,[(1,0,1,0)]),(0,[(0,1,1,0)])]:
            with self.assertRaises((ValueError,RuntimeError,AssertionError)):
                op.channel_content(chan,who,x)

    def test_gap(self):
        table=dict(side_id=[2],turn_id=[3],start_ms=[100],stop_ms=[300])
        words=dict(side_id=[2,2,2],item_index=[1,0,2],kind=[1,0,0],start_ms=[None,120,301],
                   stop_ms=[None,220,340],turn_id=[3,3,None],link=[4,0,2])
        items,_=op.align(table,words)
        self.assertEqual(items[2],[(0,0,3,0),(1,1,3,4),(2,0,None,2)])
