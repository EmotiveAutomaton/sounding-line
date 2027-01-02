"""Constructed tests for model selection and its terminal reader. No archived records."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from runners.drive.cards import week21_selection as select
from runners.drive.cards import week21_selection_audit as audit


class SelectionTests(unittest.TestCase):
    def test_contract(self):
        self.assertTrue(select.fixture())
        lanes = [select.review([str(i)])['tasks'] for i in range(3)]
        self.assertEqual(list(map(len, lanes)), [20, 20, 19])
        combined = [tuple(item) for lane in lanes for item in lane]
        self.assertEqual(sorted(combined), sorted(select.TASKS))
        self.assertEqual(len(set(combined)), 59)
        for args in ([], ['3'], ['0', '0'], ['-1']):
            with self.assertRaises(ValueError):
                select.review(args)

    def test_full_outer_exclusion(self):
        data = select.layout('c3')
        original, _ = select.tuning(data, 0)
        x, z, a, c, s, folds = data
        held = folds[0][1]
        x[held] = np.nan
        z[held] = np.nan
        other, _ = select.tuning(data, 0)
        for left, right in zip(original, other, strict=True):
            np.testing.assert_array_equal(left, right)
        self.assertFalse(set(original[2]) & set(a[held]))
        self.assertFalse(set(original[1]) & set(c[held]))

    def test_count_preserving_swap(self):
        row = dict(layout='c3b', fold=0, candidates=192, starts=16, method='SPA',
                   stream_match=True, order=5, smooth=3, training=100, validation=21,
                   max_abs_error=1.e-9)
        self.assertEqual(audit.check_fold('c3b-00', row), 1.e-9)
        for change in (dict(fold=1), dict(layout='crema'), dict(order=7),
                       dict(stream_match=False), dict(validation=0), dict(starts=15),
                       dict(max_abs_error=float('nan')), dict(max_abs_error=1.e-8)):
            with self.assertRaises(ValueError):
                audit.check_fold('c3b-00', row | change)

    def test_clip_views_and_mixture(self):
        rng = np.random.default_rng(913)
        c = np.repeat(np.arange(40), rng.integers(1, 9, 40))
        x = rng.normal(size=(len(c), 16))
        a, b, segmented = select.views(x, c)
        for view, original in zip((a, b, segmented), (*select.g.features(x, c),
                                                       select.g.pieces(x, c)), strict=True):
            np.testing.assert_array_equal(view, original)
        for n in (3, 20):
            rays = select.reader.normalize(x[:n])
            actual = select.mixed(x, x[:23], rays)
            ref = select.g.score(select.g.choose_mix(x, rays), x[:23])
            self.assertLess(select.deviation(actual, ref), 1.e-8)

    def test_terminal_audit(self):
        with TemporaryDirectory() as scratch:
            d = Path(scratch)
            (d/'work').mkdir()

            def write(name, content):
                path = d/name
                path.write_text(json.dumps(content), encoding='utf8')
                return audit.sha(path)

            frames = {}
            for name in audit.NAMES[2::3]:
                k, j = name.split('-')
                frames[name] = write(f'work/{name}.json', dict(
                    layout=k, fold=int(j), candidates=192, starts=16, method='SPA',
                    order=6, smooth=4, stream_match=True, training=100,
                    validation=20, max_abs_error=0.))
            count = len(frames)
            usage = write('EXECUTE_JOB_USAGE.json', dict(exit_code=0, cpu_seconds=11.,
                          includes_all_descendants_and_exited_processes=True))
            result = write('RESULT.json', dict(lane=2, release=False, human_fold=False,
                           artificial=True, verified=True, registered_panels=0, folds=frames,
                           candidates=192*count, starts=16*192*count, max_abs_error=0.))
            write('STEP.json', dict(at='3', completed=count, total=count,
                  phase='verified', method=24, fold=audit.NAMES[2::3][-1]))
            write('BLOCK_DONE.json', dict(tag=d.name, at='4', usage=usage, result=result,
                  release=False, human_fold=False, review='fixture'))
            with patch.object(audit, 'check_identity', return_value=({'at': '1'}, {'at': '2'})):
                self.assertEqual(audit.check_lane(d, 'fixture', 2)['folds'], 19)
                write('work/c3b-02.json', {})
                with self.assertRaisesRegex(ValueError, 'Fold digest'):
                    audit.check_lane(d, 'fixture', 2)


if __name__ == '__main__':
    unittest.main()
