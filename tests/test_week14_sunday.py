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


def test_history_clocks_and_constant_gambles():
    import numpy as np
    from runners.drive.cards import week14_placebo as controls
    for name, first in controls.windows.WINDOWS.items():
        out = controls.fixture('OVERLAY-placebo-'+name)
        assert out['time']==first[0] and out['sham']=='w14-sham-v1'
    a = np.zeros((2,30,10))
    a[0,:,6] = 1
    a[1,:,3] = 1
    for sham in [True,False]:
        assert not controls.scaled.signal(a,sham)[0].any()


def test_history_training_and_person_boundaries():
    import numpy as np
    from runners.drive.cards import week14_history as model
    random = np.random.default_rng(514)
    n = 18
    x = random.normal(size=(n,90,10))
    x[:,:,6] = random.integers(0,2,size=(n,90))
    ids = np.arange(n)
    train = ids%3!=0
    def policies(features):
        visible = model.g.offers(features)
        return [z.reshape(n,17) for z in model.surfaces(features,visible,visible[:,:30],ids,train)]
    before = policies(x)
    x[0,:30,6] = 1
    after = policies(x)
    assert not np.allclose(before[1][0],after[1][0])
    for old,new in zip(before,after):
        assert np.array_equal(old[1:],new[1:])
    assert np.array_equal(before[0],after[0])
    assert np.array_equal(before[2],after[2])


def test_displacement_error_and_matched_denominators():
    import numpy as np
    from runners.drive.cards import week14_displacement as model
    toy = model.fixture('OVERLAY-displacement-immediate')
    assert toy['shared']==1/16 and toy['split']==toy['swapped']==0
    people = np.array([0,0,1,2,2,2])
    high = np.array([True,False,True,False,True,True])
    delta,n,m = model.contrast(people,np.arange(6)[:,None],high,~high,3)
    assert (n,m)==(3,2)
    assert delta[:,0].tolist()==[-1,1.5]


def test_return_exclusion_and_bounds():
    import numpy as np
    from runners.drive.cards import week14_retention as model
    assert model.fixture('OVERLAY-retention-lead')['grid']==8
    a = np.array([.1,.2,-.1])
    assert np.allclose(model.bounded(a,3),[a.mean()]*2)
    lo,hi = model.bounded(a,4)
    assert np.isclose(hi-lo,np.log(99)/2)
    assert np.allclose(model.weighted(a*0+1,np.array([1.,3.,10.]),'constant'),[1.,1.])


def test_frozen_diary_matches_direct_scoring_and_held_labels():
    import numpy as np
    from runners.drive.cards import week14_bridge as model
    assert model.fixture('PARAGON-bridge-ordinal')['held']
    c = np.array([1,1,15,31,4])
    p = np.array([0,1,1,1,2])
    gen = np.random.default_rng(517)
    y = gen.integers(0,6,(5,12))
    pred = gen.dirichlet(np.ones(6),(32,12))
    table = model.loss_table(c,y,p)
    direct = model.means(model.t.loss(pred[c],y),p)
    assert np.allclose(-table@np.log(pred.flatten()),direct)


def test_adjacent_reference_ignores_held_outcomes():
    import numpy as np
    from runners.drive.cards import week14_adjacent as model
    assert model.fixture('REPAIR-adjacent-criticism-0057')['penalties']==8
    assert model.bands([89,90,240,720,1440],1).tolist()==[1,2,3,3,3]
    p = np.arange(50)
    x = np.linspace(0,5,len(p))
    keep = p%5!=0
    y = 2*x
    y[~keep] = 500
    assert np.isclose(model.neutral_slope(y,x,p,keep),2)
