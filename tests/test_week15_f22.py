"""F22 diagnostics using invented panels and small in-memory controls only.

DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, a shared change must
cancel. Under the alternative the target sign must reverse with the plant.
Mislabelled or missing controls can bias recovery in either direction.
Verdict bands per arm, exhaustive: stop on a missing cell or broken digest,
fail the test on a wrong threshold or direction, otherwise pass the fixture.
"""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from runners.drive.cards import week15_f22_banks as bank
from runners.drive.cards import week15_f22_noise as noise
from runners.drive.cards import week15_f22_precision as game
import numpy as np


class F22Checks(unittest.TestCase):
    def test_identical_exposure_with_different_grouping(self):
        long = bank.made_layout('F22-ARROW-long4')
        wide = bank.made_layout('F22-ARROW-wide4')
        for j in (0,1,2,4,5):
            np.testing.assert_array_equal(long[j], wide[j])
        self.assertEqual(len(wide[-1]), 2*len(long[-1]))
        self.assertEqual(len(long[-1]), 110)
        for layout in (long,wide):
            a,b = layout[4:6]
            self.assertTrue(np.all(b==a+1))
            # A new copy gets fresh innovations even when the person is shared.
            self.assertTrue(set(b[:len(b)//2]).isdisjoint(a[len(a)//2:]))

    def test_direction_and_common_steepening(self):
        beta = np.array([.3,-.2,.1,.2])
        refs = np.tile(beta[:,None], (1,3))
        interaction = refs*.3
        np.testing.assert_allclose(bank.changes(beta,refs,interaction),0,atol=1e-14)
        for sign in (-1,1):
            delta = interaction.copy()
            delta[1,1] += sign*beta[1]
            np.testing.assert_allclose(bank.changes(beta,refs,delta),[0,sign,0]*2,atol=1e-14)
        with self.assertRaises(ValueError):
            bank.changes(beta*0,refs,interaction)

    def test_gate_uses_joint_recovery(self):
        # 200 independent reference panels. Equality to the threshold is a miss.
        x = np.zeros((9,200,1,2))
        x[:,:,:,1] = 1
        for arm,n in enumerate([20,0,0,0,0,10,70,160],start=1):
            x[arm,:n,0,0] = 1
        def labels():
            return bank.assess(x, ['test'], bank.ARMS, False)[-1]
        self.assertEqual(labels(),['test'])
        x[-1,0,0,1] = 0
        self.assertFalse(labels())
        x[-1,0,0,1] = 1
        x[1,20,0,0] = 1
        self.assertFalse(labels())
        self.assertFalse(bank.qualify([0,0,90,90,160]))
        self.assertTrue(bank.wilson(0,200)[1]<.02)
        self.assertTrue(bank.wilson(200,200)[0]>.98)

    def test_reentry_is_exact_and_rejects_changed_records(self):
        for u in ['F22-ARROW-long4','F22-ARROW-wide4','F22-PREEMPT-marker']:
            with self.subTest(u=u), TemporaryDirectory() as tmp:
                self.assertTrue(all(bank.fixture(u).values()))
                d = Path(tmp)
                layout = bank.made_layout(u)
                def replay(token):
                    return bank.bank(u,d,token,layout,worlds=3,replay=True)
                with self.assertRaisesRegex(ValueError,'missing'):
                    replay('pinned')
                saved = bank.bank(u,d,'pinned',layout,worlds=3)
                self.assertEqual(replay('pinned'),saved)
                with self.assertRaisesRegex(ValueError,'Invalid checkpoint'):
                    replay('other')
                file = d/'cell-1-0.json'
                body = json.loads(file.read_bytes())
                body['body'][0][0][0] += 1
                file.write_text(json.dumps(body), encoding='utf8')
                with self.assertRaisesRegex(ValueError,'Invalid checkpoint'):
                    replay('pinned')

    def test_game_estimators_on_invented_choices(self):
        self.assertTrue(all(game.fixture('F22-OVERLAY-precision').values()))

    def test_noise_is_paired_and_preserves_marginal_variance(self):
        z = np.eye(3)
        for _,a,b in noise.ARMS:
            v = noise.mix(z,a,b)
            self.assertAlmostEqual(v@v,1.)
            np.testing.assert_array_equal(v[1:],[a,b])
        with self.assertRaises(ValueError):
            noise.mix(z,1.,1.)
        lay = bank.made_layout(noise.PARENT)
        model = noise.pre.fit(lay)
        values = noise.panel(lay, model, bank.rng('test-pair'))
        for i,arm in enumerate(('NONE','ANGER40')):
            original = bank.marker(lay, model, arm, bank.rng('test-pair'))
            np.testing.assert_array_equal(np.asarray(original)[:,0], values[i])

    def test_noise_rule_treats_each_rival_as_a_gate(self):
        self.assertEqual(noise.disposition([20,160]+[20]*6),'survived')
        for i in range(2,8):
            calls = [20,160]+[20]*6
            calls[i] += 1
            self.assertEqual(noise.disposition(calls),'sensitive')
        for baseline,plant in [(21,200),(5,159)]:
            self.assertEqual(noise.disposition([baseline,plant]+[99]*6),'control failure')

    def test_supplement_reporting_uses_the_marker_parent(self):
        from unittest.mock import patch
        from tools import week15_f22_return as filing
        marker = {'aggregate':{'rows':[['Source people',150,'people'],['Source pairs',990,'pairs']]}}
        rec = {'scope':'synthetic', 'parent':noise.PARENT,
               'aggregate':{'basis':'Hold.', 'sample':'Fixture.', 'qualified':[],
                            'rows':[['Direct Anger -0.25 rate',.4,'panels']]}}
        with patch.object(filing,'read',return_value=marker):
            spec = filing.specification(noise.UNIT,rec)
        self.assertIn(noise.PARENT, spec['source'])
        self.assertIn(noise.NOTE.name, spec['source'])
        self.assertIn('STALLED',spec['basis'])
        self.assertEqual(spec['headline'],rec['aggregate']['rows'][0][0])


if __name__ == '__main__':
    unittest.main()
