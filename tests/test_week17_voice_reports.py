import unittest
from tools import week17_voice_reports as v


class VoiceReports(unittest.TestCase):
    def test_approval(self):
        x=dict(keys=v.PAIR,gear=2,ceiling=None,reviews=[dict(unit=k) for k in v.PAIR])
        p=dict(approval=v.digest(x),items=[dict(unit='W17-'+k) for k in v.PAIR])
        v.prospective(p,x)
        with self.assertRaisesRegex(ValueError,'approval'):
            v.prospective(dict(p,approval=v.digest(p['items'])),x)
        with self.assertRaisesRegex(ValueError,'approval'):
            v.prospective(p,dict(x,gear=1))
        with self.assertRaisesRegex(ValueError,'approval'):
            v.prospective(dict(p,items=p['items'][1:]),x)

    def test_public_inputs(self):
        rows=v.released()
        self.assertEqual([x['reading'] for x in rows],['control','support','support'])
        self.assertTrue(all(not row['lower'] and not row['upper'] for row in rows))
        for k in v.PAIR:
            _,spec,table=v.projection(k,rows)
            self.assertEqual(spec['verdict'],'Unsupported')
            self.assertEqual(spec['class'],'P')
            self.assertTrue(spec['status'].startswith('Human estimates withheld'))
            self.assertEqual(table,rows)
