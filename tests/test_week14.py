"""Operational checks for the additive registry and first release."""
import inspect
import unittest
from unittest.mock import patch
from tools import week14_block as base, week14_next as depth, week14_return as filing

class Week14(unittest.TestCase):
    def test_return_checks_the_clock_beyond_occupied_slots(self):
        late = 'PARAGON-overlap-mixture-0057'
        shorter = 'PARAGON-overlap-mixture-0056'
        running = 'PARAGON-separated-simplex-0057'
        settled = 'PARAGON-rank2-mixture-0057'
        held = 'PARAGON-separated-mixture-0057'
        states = {late:'ready', shorter:'ready', running:'running',
                  settled:'ready', held:'held clock'}
        cutoff = base.DRAIN - 2 * base.units[late][3] - 120
        with patch.object(base,'stopped',return_value=True):
            self.assertEqual(filing.report_states(states, {settled}, cutoff-1), states)
            observed = filing.report_states(states, {settled}, cutoff)
            self.assertEqual(observed, {**states, late:'held clock'})
            self.assertEqual(states[late], 'ready')
            self.assertEqual(filing.report_states(states, {settled}, base.FREEZE),
                             {**observed, shorter:'held clock'})

    def test_bank_reconstruction(self):
        import tempfile
        from pathlib import Path
        w = depth.w
        pins = {'source':'invented'}
        parent = {'sizes':{'Own gain':12},'rows':[['Own gain',0,'nats']]}
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            w.freeze(d/'progress-panels.json',dict(finished=200,total=200))
            for u in ('OVERLAY-lapse','OVERLAY-exchange'):
                paired = u in depth.CALIBRATIONS
                def panel(j):
                    v = [.006 if j<21 else .005,.001,.009,.01]
                    if not paired:
                        v.append(11)
                    return dict(id=j,pin=w.digest(pins),values=v,digest=w.digest(v))
                for j in range(200):
                    depth.atomic(d/f'panel-{j:03}.json',panel(j))
                stats = {'Complete refits':200,'Positive screens':21}
                if paired:
                    stats.update({'Generated players per panel':12,'Also beats donor':21})
                else:
                    stats.update({'Players':12,'At least observed gain':200,'Exchanged players':11,
                                  'Mean gain':.005105,'Mean donor advantage of own term':.01})
                def check():
                    filing.verify_panels(u,d,pins,{'rows':[[k,x,'fixture'] for k,x in stats.items()]},parent)
                check()
                stats['Positive screens'] = 20
                with self.assertRaises(ValueError):
                    check()
                stats['Positive screens'] = 21
                for broken in [panel(1),dict(panel(0),digest='bad'),dict(panel(0),pin='stale')]:
                    depth.atomic(d/'panel-000.json',broken)
                    with self.assertRaises(ValueError):
                        check()
                (d/'panel-000.json').unlink()
                with self.assertRaises(ValueError):
                    check()

    def test_scaled_controls(self):
        from tools import week14_scaled as scaled
        self.assertEqual(inspect.getsource(scaled.dispatch),
                         inspect.getsource(base.dispatch).replace("tools.week14_block","tools.week14_scaled"))
        self.assertEqual(inspect.getsource(scaled.serve),inspect.getsource(base.serve))
        self.assertEqual(len(set(scaled.SCALED)),10)
        for u in scaled.SCALED:
            self.assertTrue(depth.w.fixture(u)['fixed_support'])

    def test_contract(self):
        self.assertEqual(inspect.getsource(depth.dispatch),
                         inspect.getsource(base.dispatch).replace("tools.week14_block","tools.week14_next"))
        self.assertEqual(inspect.getsource(depth.serve),inspect.getsource(base.serve))
        self.assertEqual(depth.w.filehash(depth.w.SHEET),depth.w.SHEET_HASH)
        self.assertEqual(depth.eligible('BIND',depth.FREEZE),'clock')
        with self.assertRaises(KeyError):
            depth.eligible('unknown')
        with self.assertRaises(ValueError):
            depth.arm(['BIND','BIND'])
        with self.assertRaises(ValueError):
            with patch.object(base,'filehash',return_value='current'):
                depth.verify(dict(review='prior.json',unit='BIND',attempt='BIND',hash='stale'))

    def test_profile(self):
        with patch.object(base,'CTRL') as ctrl,patch.object(base,'read',return_value=dict(gear=1,jobs=1,affinity_mask=3)):
            ctrl.exists.return_value=True
            self.assertEqual(base.width(),1)
            ctrl.exists.return_value=False
            with patch.object(base,'closed',return_value=True),patch.object(base.old,'shared_slot_limit',return_value=7):
                self.assertEqual(base.width(),5)

    def test_prefix_and_controls(self):
        for u in depth.EXTRA:self.assertTrue(depth.w.fixture(u)['boundaries'])
        import hashlib
        data=filing.payload('G')
        h=hashlib.sha256(data).hexdigest()
        cache={}
        for _ in range(2):filing.check_stream(data,'G',h,cache)
        self.assertEqual(len(cache),1)
        with self.assertRaises(ValueError):filing.check_stream(data,'T',h,{})
        with self.assertRaises(ValueError):filing.check_stream(data+b'x','G',h,{})
        with self.assertRaises(ValueError):filing.check_stream(data,'G','old',{})
        with self.assertRaises(ValueError):filing.check_stream(data,'G',h,dict.fromkeys(cache,b'changed'))

    def test_full_timing_path(self):
        # Keep the complete inner selection loop in this fixture. A prefix-only
        # check cannot catch a training mask shadowing the fit function.
        import tempfile
        from pathlib import Path
        from runners.drive.cards import week14_windows as m, week14_scaled as controls
        import numpy as np
        from threadpoolctl import threadpool_limits
        with tempfile.TemporaryDirectory() as tmp,threadpool_limits(limits=1):
            root=Path(tmp)
            with patch.object(m,'STATE',root),patch.object(m,'RAW',root/'unused'):
                m.freeze(root/'reviews'/'fixture.json',dict(pins={'source':'constructed'}))
                for u in (*depth.EXTRA,*filing.queue.SCALED):
                    d=root/u
                    m.freeze(d/'RESERVATION.json',dict(review={'review':'fixture.json'}))
                    gen=depth.w.rng('constructed',u)
                    players=20
                    x=gen.normal(size=(players*4,30,10))
                    x[:,:,3]=gen.uniform(.1,4,(4*players,30))
                    x[:,:,4]=gen.uniform(-4,-.1,(4*players,30))
                    x[:,:,3:5]=np.sort(x[:,:,3:5],axis=2)[:,:,::-1]
                    x[:,:,6]=gen.integers(2,size=(4*players,30))
                    x[:,:,7]=np.where(x[:,:,6],np.where(gen.random((players*4,30))<.5,x[:,:,3],x[:,:,4]),x[:,:,2])
                    operator = m if u in depth.EXTRA else controls
                    result=operator.panel(x,np.arange(0,players*4,4),np.full(players,4),u,d)
                    self.assertEqual(result['rows'][1][1],340)
                    self.assertEqual(len(list(d.glob('fit-*.json'))),15)
                    self.assertEqual(len(result['intervals']),3)
