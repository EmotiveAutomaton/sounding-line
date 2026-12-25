import pytest
from tools import week17_companion_reports as r


def test_bounds():
    cell = dict(estimate=.2, low=-.1, high=.4)
    assert r.bounds('example', cell, 11, 15)['lower'] == -.1
    for source, n in [(cell,10), (dict(cell,withheld=True),11),
                      (dict(cell,estimate=float('nan')),11), (dict(cell,high=-.1),11)]:
        with pytest.raises((ValueError,AssertionError,RuntimeError)):
            r.bounds('demo', source,n,15)


def test_local_ties_and_rivals():
    row = dict(low=[-.1,-.2], high=[.3,.4], mean=[.1,.2])
    panel = dict(draws=2000,table=dict(methods={'1':row,'4':row,'6':dict(hold='flat')},
                                       order=['drift','axes']))
    rows = r.forecasts('demo',panel,dict(ranks=[[1,4]]),14,99)
    assert len(rows)==4 and all('rank 1 ' in x['quantity'] for x in rows)
    assert rows[0]['estimate']==.1 and rows[1]['estimate']==.2
    with pytest.raises((ValueError,AssertionError,RuntimeError)):
        r.forecasts('demo',panel,dict(ranks=[[1],[4]]),14,99)


def test_rater_populations():
    whole = set(range(44))
    assert r.disclosure(whole, whole) == (44,44)
    assert r.disclosure(set(range(34)), whole) == (None,44)
    assert r.disclosure(set(range(22)), set(range(12,34))) == (22,None)
    assert r.disclosure(set(range(22)), set(range(11,33))) == (22,22)


def test_matching_public_membership():
    from tools.week17_companion_reports import clear
    key = 'W17-SOCIAL-3-CMV'
    data = dict(eligible=True, contributors=11, threads=40, opportunities=100)
    assert clear(data, {key:data}, {key:data}) == 11


def test_hold_changed_population_or_extra_site():
    import pytest
    from tools.week17_companion_reports import clear
    key = 'W17-SOCIAL-3-CMV'
    data = dict(eligible=True, contributors=11, threads=40, opportunities=100)
    for change in (dict(contributors=10), dict(eligible=False), dict(threads=41), dict(opportunities=99)):
        with pytest.raises(ValueError):
            clear(data, {key:data}, {key:dict(data, **change)})
    with pytest.raises(ValueError):
        clear(data, {key:data}, {key:data, 'unqualified':data})
