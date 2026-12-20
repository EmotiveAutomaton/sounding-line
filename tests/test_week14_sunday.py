"""Targeted synthetic checks. No original records or active dispatch."""
from itertools import product
from runners.drive.cards import week14_deals as deals, week14_menu as menu
from runners.drive.cards import week14_edits as edits, week14_spans as spans


def test_role_reversal_and_efficiency():
    a = dict(Food='3',Water='1',Firewood='0')
    b = dict(Food='0',Water='2',Firewood='3')
    z = dict(id='b',task_data=dict(issue2youget=a,issue2theyget=b))
    assert deals.offer(z,['a','b'])==(0,2,3)
    w = ((5,4,3),(3,4,5))
    values = [deals.points(p,w) for p in product(range(4),repeat=3)]
    f = deals.frontier(values)
    assert (36,0) in f and max(map(sum,f))>36
    assert all(any(x>=a and y>=b for x,y in f) for a,b in values)


def test_menu_strict_and_spaced():
    seq = [dict(t=i,r=i+1,handling='dismiss',resolved_at=i+1) for i in range(6)]
    assert [v['t'] for v in spans.spaced(seq,'t','r')]==[0,2,4]
    assert menu.history(seq,1)==[0]*8
    assert menu.history(seq,2)==[0,0,1,0,0,0,1,0]
    assert menu.fixture('OVERLAY-writing-return')['strict_cutoff']


def test_edit_exclusions_and_windows():
    assert edits.fixture('MEANING-edit-clock')['fixed_day']
    assert edits.window('2021-10-03')==-90 and edits.window('2023-01-01')==365
    assert edits.surface('**Plan** 42')==edits.surface('PLAN 42')
    assert edits.operation('abc','adc')=='replace'
    assert edits.operation('test','teXst')=='insert'
    assert edits.operation('test','tt')=='delete'


def test_lexical_windows():
    assert spans.fixture('SPOTLIGHT-manual')['strict_time']
    assert spans.metric(list('abcdeabcde'))[0]==1
    assert spans.metric(list('abcdefghij'))[0]==0


def test_paid_and_unpaid_suffix():
    from runners.drive.cards import week14_decision as model
    assert model.fixture('CHECK14-look-path')['rejection']
    a = list(model.events([3]*25,[1,1,1],[1]*5,[7]*25,True,{}))
    assert len(a)==4 and a[-1][2]==[0,2,0,0,0]
    assert a[-2][2]==[0]*5 and a[-2][1][1]==1


def test_centering_ignores_individual_offsets():
    import numpy as np
    from runners.drive.cards.week14_paired import estimate
    gen = np.random.default_rng(1729)
    ids = np.arange(30).repeat(5)
    x = gen.normal(size=(len(ids),3))
    y = x@np.array([[1.,0.],[2.,3.],[4.,5.]])+ids[:,None]
    _,within,ci = estimate(x,y,ids,'test')
    assert np.allclose(within,[[2,3],[4,5]])
    assert np.allclose(ci[0],ci[1])
