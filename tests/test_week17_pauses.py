"""No raw source data. Test eligibility, temporal ordering and paired reductions."""
from unittest import TestCase
import numpy as np
from runners.drive.cards import week17_pause as a,week17_pause_replay as b
from tools import week17_social_sources as inventory


class PauseAudit(TestCase):
    def test_aliases(self):
        inventory.fixture()

    def test_leave_one_corpus_out(self):
        words=(('novel',0.,.2),('um',.3,.5),('topic',.6,.7),('novel',.8,1.),
               ('topic',1.2,1.5),('um',1.5,1.7),('uh',1.7,1.8),('topic',1.8,2.))
        # Seventy-five meetings in a single connected component. Hold all of them out.
        held=[a.Turn('m'+str(i),'p',0,1,words) for i in range(75)]
        training=[a.Turn('other','q',1,1,(('training',0.,.5),('word',.6,.8)))]
        for fn in (a.language,b.costs):
            with self.assertRaises(ValueError):
                fn(training+[held[0]],held[1:])
            with self.assertRaises(ValueError):
                fn(training+[a.Turn('m0','r',1,0,words)],held)
        first=a.language(training,held)
        check=b.costs(training,held)
        # Unknown words cannot change the training vocabulary.
        self.assertAlmostEqual(first('novel','topic'),np.log(5))
        row=held[0]
        events=a.events(row,first,set())
        audit=b.scan(row,check,set())
        self.assertEqual([(e.index,e.marker) for e in events],[(2,'um'),(3,'rushed'),(4,'silence')])
        self.assertEqual([(e.index,e.marker) for e in events],[e[:2] for e in audit])
        np.testing.assert_allclose([[e.seconds,e.surprise] for e in events],[e[2:] for e in audit])
        self.assertEqual(a.match(events,1),[(0,2)])
        self.assertEqual(b.matches(events,1),[(0,2)])
        self.assertEqual(a.match(events+events[:1],1),[(0,2)])
        invalid=a.Turn('other','q',1,1,(('token',1.,.5),))
        for fn in (a.events,b.scan):
            with self.assertRaises(ValueError):
                fn(invalid,first,set())

    def test_contrast(self):
        r=np.random.default_rng(631)
        who=np.repeat(np.arange(72),54)
        room=who//3
        keys=np.arange(24)
        marker=np.tile(['um','uh','silence'],len(who)//3)
        u=(marker!='silence').astype(float)
        x=r.normal(size=(len(who),4))
        err,base,partner=r.normal(size=(3,len(who)))
        context=r.integers(2,size=len(who)).astype(float)
        y0=x[:,0]+u+err
        y1=x[:,0]-u+base
        spread=-.5*context+.3*partner+base
        center=.7*partner+err
        blocks=[]
        replay=[]
        for y in (y0,y1):
            blocks+=a.signals(marker,y,x,who,room,keys)
            replay+=b.verify(marker,y,x,who,room,keys)
        blocks.extend(a.pitch(context,spread,partner,center,x,who,room))
        replay.append(b.residual(-context,spread,np.c_[x,partner],who,room,keys))
        replay.append(b.residual(partner,center,np.c_[x,context],who,room,keys))
        p=a.summarize(blocks,1234)
        check=b.summarize(replay,1234)
        for (point,draws),(ref,series) in zip(p,check):
            self.assertEqual(len(series),2000)
            self.assertAlmostEqual(point,ref,places=6)
            self.assertGreater(np.quantile(draws,.025),0)
            np.testing.assert_allclose(draws,series,atol=1.e-6,rtol=0)
        for fn in (a.signals,b.verify):
            with self.assertRaises(ValueError):
                fn(marker,y0,x,who,room%10,np.arange(10))
        with self.assertRaises(ValueError):
            a.pitch(np.ones(len(who)),spread,partner,center,x,who,room)
