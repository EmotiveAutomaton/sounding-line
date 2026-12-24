"""Check disjoint assignment, seed identity and rejection of changed records."""
import unittest
from unittest.mock import patch
from runners.drive.cards import week17_restore as op


class Restore(unittest.TestCase):
    def test_schedule(self):
        cells = [task for p in op.PARTS for task in op.tasks(p)]
        self.assertCountEqual(cells,op.GRID[op.KEEP:])
        self.assertEqual(len(set(map(op.name,cells))),200)
        self.assertEqual(sum(map(op.expected,op.PARTS)),1910)
        self.assertEqual(len({(label,i) for label,_,a,b in op.GRID for i in range(a,b)}),12000)

    def test_seed(self):
        task = op.tasks(op.PARTS[0])[0]
        with patch.object(op.cal,'panel',side_effect=lambda l,d,i,r:dict(call=False,x=r.random())):
            cell = op.generate(task,op.PARTS[0],'token')
        self.assertEqual([t['x'] for t in cell['tests']],
                         [op.cal.b.rng(op.UNIT,task[0],i).random() for i in range(*task[2:])])

    def test_chunk(self):
        task = op.GRID[0]
        with patch.object(op.cal,'panel',return_value=dict(call=True)):
            cell = op.generate(task,'part','token')
        self.assertEqual(op.validate(cell,'part','token',task),cell)
        for diff in [dict(tests=[]),dict(tests=[dict(call=False)]),dict(cpu=-1),dict(token='other'),
                     dict(unit='other'),dict(start=100),dict(label='other')]:
            with self.assertRaises((ValueError,AssertionError,RuntimeError)):
                op.validate(dict(cell,**diff),'part','token',task)

    def test_duplicate_assignment(self):
        with patch.object(op,'GRID',op.GRID[:-1]+[op.GRID[0]]):
            with self.assertRaises((ValueError,AssertionError,RuntimeError)):
                op.fixture(op.UNIT)
