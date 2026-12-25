import unittest
from runners.drive.cards import week17_r1_precision as stats
from runners.drive.cards.week15 import digest


class TestPrecision(unittest.TestCase):
    def test_interval(self):
        self.assertAlmostEqual(stats.interval(0,800)['high'],1-.025**(1/800))
        self.assertEqual(stats.interval(800,800)['high'],1)
        self.assertAlmostEqual(stats.interval(688,800)['low'],1-stats.interval(112,800)['high'])
        for k,n in ((True,1),(0,0),(-1,200),(1001,1000)):
            with self.assertRaises(ValueError):
                stats.interval(k,n)

    def test_conditional_selection(self):
        source=stats.source
        u=source.UNITS[0]
        k,label,dose=source.GRID[u]
        first=[dict(call=False)]*200
        more=[dict(call=True)]*800
        r=dict(unit=u,sample=1000,rows=[dict(world=label,dose=dose,retained=digest(first),
                                              added=800,calls=800)])
        rec=stats.summarize(u,first,more,r)
        self.assertEqual(rec['independent']['rate'],1)
        self.assertEqual(rec['combined']['rate'],.8)
        self.assertEqual(rec['selected']['rate'],0)
        with self.assertRaises(ValueError):
            stats.summarize(u,first,more[1:],r)
        with self.assertRaises(ValueError):
            stats.summarize(u,first,more[:-1]+[dict(call=1)],r)
        r['rows'][0]['calls']=799
        with self.assertRaises(ValueError):
            stats.summarize(u,first,more,r)

    def test_threshold(self):
        self.assertEqual(stats.bracket([(.20,.8),(.1,.7)]),
                         dict(status='bracketed',lower=.1,upper=.20))
        self.assertEqual(stats.bracket([(.1,.9)])['lower'],None)
        self.assertEqual(stats.bracket([(.1,.7)])['upper'],None)
        self.assertEqual(stats.bracket([(.1,.85),(.2,.7)])['status'],'nonmonotone')
        with self.assertRaises(ValueError):
            stats.bracket([(.1,.7),(.1,.8)])

    def test_roster(self):
        from unittest.mock import patch
        units=stats.source.UNITS
        with self.assertRaisesRegex(ValueError,'Missing'):
            stats.review_grid({k:k for k in units[1:]})
        with self.assertRaisesRegex(ValueError,'duplicated'):
            stats.review_grid(dict.fromkeys(units,'repeat'))
        def result(u,attempt):
            k,world,dose=stats.source.GRID[u]
            v=stats.interval(700,800)
            return dict(bank=k,world=world,dose=dose,independent=v,
                        methods={f'M{j:02d}_call':dict(independent=v) for j in range(1,16)})
        with patch.object(stats,'review_world',side_effect=result):
            grid=stats.review_grid({u:u for u in units})
            self.assertEqual(len(grid['worlds']),97)
            self.assertTrue(grid['curves'])
            self.assertTrue(all(i['lower'] is None for i in grid['curves'].values()))

    def test_foreign_attempt(self):
        with self.assertRaisesRegex(ValueError,'attempt'):
            stats.review_world(stats.source.UNITS[0],stats.source.UNITS[1])
