"""Control-only filings must fail closed on pair disagreement or leaked estimates."""
import unittest
from unittest.mock import patch
from tools import week17_hold_reports as review


class Holds(unittest.TestCase):
    def setUp(self):
        self.lead = 'PERSON-1'
        self.control = dict(passed=False,reasons=['transfer medium recovery'],receipt='fixture')
        self.a = dict(status='held',people=0,groups=0,requirements=False,kind='iterative',
                      lead=self.lead,solver='primary',membership=review.digest(self.control),fold_hash='fixture')
        self.rows = [dict(test=self.lead,reason=self.control['reasons'][0])]
        self.data = [dict(primary=self.a,rows=self.rows),
                     dict(primary=dict(self.a,solver='independent'),rows=self.rows.copy())]

    def test_valid_control(self):
        self.assertEqual(review.confirm(self.lead,self.control,self.data),self.rows)
        for k in (self.lead,'CHECK17-'+self.lead):
            _,s,b,r=review.projection(self.lead,k,self.rows,self.control,{})
            self.assertEqual((s['class'],r['holm_positions']),('P',6))
            self.assertNotIn(b'fixture',b)
            self.assertNotIn('estimate',r)

    def test_no_estimate(self):
        self.a['estimate']=0
        with self.assertRaises((ValueError,AssertionError,RuntimeError)):
            review.confirm(self.lead,self.control,self.data)

    def test_disagree(self):
        self.data[1]['rows']=[]
        with self.assertRaises((ValueError,AssertionError,RuntimeError)):
            review.confirm(self.lead,self.control,self.data)

    def test_missing_terminal(self):
        with patch.object(review.gates,'barrier',side_effect=FileNotFoundError),patch.object(review,'save') as save:
            with self.assertRaises(FileNotFoundError):
                review.prepare(self.lead)
            save.assert_not_called()
