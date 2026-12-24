"""Constructed meeting transcripts only."""
from unittest import TestCase
from runners.drive.cards.week17_pitch import Span
from runners.drive.cards.week17_meeting_clock import extract


def sample(*items):
    def node(item):
        if isinstance(item,str):
            return item
        key,a,b=item
        return f'<w starttime="{a}" endtime="{b}">{key}</w>'
    return ('<root>'+''.join(map(node,items))+'</root>').encode()


class MeetingClock(TestCase):
    span=Span('m',1,'p',3,59000,62000)
    before=('the',59.8,60.)
    word=('sensor',60.15,60.4)

    def both(self, xml, quiet=(), other=(), context=0):
        a,b=[extract(xml,self.span,context,1000,quiet,other,lambda _a,_b:1.2,set(),second=v)
             for v in (False,True)]
        self.assertEqual(a,b)
        return a

    def test_acoustic_support(self):
        xml=sample(self.before,self.word)
        self.assertEqual(self.both(xml),[])
        self.assertEqual(self.both(xml,[(60000,60149)]),[])
        self.assertEqual(self.both(xml,[(60000,60150)]),[(0,1,'silence',.15,1.2)])
        self.assertEqual(self.both(xml,[(60000,60150)],[(60005,60006)]),[])
        self.assertEqual(self.both(xml,[(60000,60150)],[(60400,60500)]),[(0,1,'silence',.15,1.2)])
        self.assertEqual(self.both(xml,[(60000,60150)],other=None),[])
        self.assertEqual(self.both(xml,[(60000,60150)],context=None),[])

    def test_no_bridging(self):
        for interruption in ('<noise/>','<w>missing</w>','<w punc="true">.</w>',
                             ('old',58,58.9),('reversed',60.11,60.01)):
            self.assertEqual(self.both(sample(self.before,interruption,self.word),[(60000,60150)]),[])
        self.assertEqual(self.both(sample(('the',59.8,60.2),self.word)),[])

    def test_marker_and_rushed(self):
        xml=sample(self.before,('uh',60,60.1),self.word,('works',60.401,60.5))
        self.assertEqual(self.both(xml),[(0,2,'uh',.1,1.2),(0,3,'rushed',.001,1.2)])
        self.assertEqual(self.both(xml,other=[(60000,60030)]),[(0,3,'rushed',.001,1.2)])
        self.assertEqual(self.both(sample(self.before,('uh',60,60.1),('um',60.1,60.12),self.word)),[])

    def test_invalid_clocks(self):
        xml=sample(self.before,self.word)
        for quiet in ([(60001,60000)],[(60010,60100),(60090,60130)],[(58000,60000)]):
            with self.assertRaises(ValueError):
                self.both(xml,quiet)
