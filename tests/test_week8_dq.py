import math
import unittest

from runners.drive.sealed.week8_dq import PartClock, fisher_pool, next_parts, part_of, validate_parts


class DqTest(unittest.TestCase):
    def test_hash_and_order(self):
        self.assertEqual(part_of('abc'), 9)
        self.assertEqual(set(part_of(str(i)) for i in range(300)), set(range(10)))
        for parts in ([0,1],[1,3],[1,1],[True],[]):
            with self.assertRaises(ValueError): validate_parts(parts)

    def test_native_pilot_and_drain(self):
        self.assertEqual(next_parts([0],2000,12000), [1,2,3])
        self.assertEqual(next_parts([0],2000,4000), [1])
        self.assertEqual(next_parts([0],7100,20000), [])
        with self.assertRaises(ValueError): next_parts([0,2],400,10000)

    def test_whole_part_cost_margin(self):
        c=iter([5100,10500,16500])
        w=iter([10,3010,6010,9010])
        clock=PartClock(14000,cpu=lambda:next(c),wall=lambda:next(w))
        self.assertTrue(clock.finish())
        self.assertTrue(clock.finish())
        self.assertFalse(clock.finish())

    def test_pool_requires_same_release(self):
        first=([0],'coarse','affect',7,23,.2)
        second=([1,2],'coarse','affect',7,43,.6)
        self.assertAlmostEqual(fisher_pool([first,second]), math.tanh((math.atanh(.2)+2*math.atanh(.6))/3))
        for other in (([0],'coarse','affect',7,43,.6),([1],'fine','affect',7,43,.6),([1],'coarse','affect',8,43,.6)):
            with self.assertRaises(ValueError): fisher_pool([first,other])
