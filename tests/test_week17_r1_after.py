from unittest import TestCase
from unittest.mock import patch
from tools import week17_r1_after as run


class TestAfter(TestCase):
    def test_dispatch_requires_terminal(self):
        self.assertEqual(run.transition(False,False,True),'wait')
        self.assertEqual(run.transition(False,False,False),'hold')
        for alive in (True,False):
            self.assertEqual(run.transition(False,True,alive),'verify')
            for complete in (True,False):
                self.assertEqual(run.transition(True,complete,alive),'hold')

    def test_integrity(self):
        with self.assertRaisesRegex(ValueError,'predecessor'):
            run.predecessor('../unknown')
        with patch.object(run,'predecessor') as previous:
            with self.assertRaisesRegex(ValueError,'Changed sensitivity'):
                run.guarded(dict(sources={'wrong':'source'}))
            with self.assertRaisesRegex(ValueError,'Changed sensitivity'):
                run.guarded(dict(sources=run.protocol(),jobs=run.op.UNITS[1:]))
            with self.assertRaisesRegex(ValueError,'Changed sensitivity'):
                run.guarded(dict(sources=run.protocol(),jobs=run.op.UNITS,fixtures='wrong'))
            previous.assert_not_called()
