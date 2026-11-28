"""Regression checks for conditional continuations and disclosure-safe recovery."""
import sys
import unittest
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace
from unittest.mock import Mock

from runners.drive.sealed import week8_package as package
from tools import week8_dq_invocations as accounting

sys.path[:0]=[str(package.RELEASE.parent),str(package.SUPPORT.parent)]
from runners.drive.sealed import week8_dq_continuation as follow
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure


class ContinuationTest(unittest.TestCase):
    def test_prior_summary_uses_its_actual_contributors(self):
        people=tuple(str(i) for i in range(11))
        actual=SimpleNamespace(trained={('conversation_affect.csv',('worry','affect')):(people,)})
        def groups(n):
            return follow.memberships({'summary_corr.csv':f'n,estimate\n{n},.4\n'.encode()},
                                      'conversation',{},actual,[])
        self.assertEqual(groups(11),{frozenset(people)})
        with self.assertRaises(SealedFailure) as refusal:groups(12)
        self.assertEqual(refusal.exception.code,14)

    def test_withheld_last_prefix_supersedes_earlier_output(self):
        clock=Mock();clock.finish.return_value=True
        with self.assertRaises(SealedFailure) as refusal:
            follow.prefix_loop([1,2],clock,Mock(side_effect=[{'out':b'ok'},None]))
        self.assertEqual(refusal.exception.code,12)

    def test_interruption_discards_only_the_incomplete_prefix(self):
        clock=Mock();clock.finish.return_value=True
        out={'out':b'ok'}
        compute=Mock(side_effect=[out,follow.TimeLimit()])
        self.assertEqual(follow.prefix_loop([1,2],clock,compute),out)
        self.assertEqual([call.args[0] for call in compute.call_args_list],[[1],[1,2]])
        with self.assertRaises(SealedFailure) as no_time:
            follow.prefix_loop([1],clock,Mock(side_effect=follow.TimeLimit()))
        self.assertEqual(no_time.exception.code,84)

    def test_cost_margin_stops_before_next_prefix(self):
        clock=Mock();clock.finish.return_value=False
        compute=Mock(return_value={'complete':True})
        self.assertTrue(follow.prefix_loop([2,3],clock,compute)['complete'])
        compute.assert_called_once_with([2])

    def test_failed_or_expensive_pilot_admits_no_parts(self):
        now=datetime.now(timezone.utc);drain=now+timedelta(hours=5)
        pilot=dict(named=[0],completed=[0],elapsed_seconds=7000,native_exit=0)
        self.assertEqual(accounting.proposed([pilot],drain,now),[])
        pilot.update(elapsed_seconds=1800,native_exit=137)
        self.assertEqual(accounting.proposed([pilot],drain,now),[])
        pilot.update(native_exit=0)
        self.assertEqual(accounting.proposed([pilot],drain,now),[1,2,3])
        self.assertEqual(accounting.proposed([pilot],now,now),[])
