"""Regression tests using synthetic inputs only. No source rows or worker starts.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest

from runners.drive.cards import (week16 as reg, week16_audit as audit, week16_bank as bank,
    week16_bind_speech as speech, week16_check16_holm as holm,
    week16_inventory as inventory, week16_person_2_cal as diary, week16_speech_2_cal as rank)
from tools import week16_block as runner, week16_return as output, week16_handoffs as hand


def test_dependencies():
    assert (len(reg.BINDS),len(reg.CALS),len(reg.LEADS),len(reg.BASE))==(6,10,6,43)
    assert all(reg.parents(u)==reg.BINDS for u in reg.CALS)
    for k in reg.LEADS:
        assert reg.parents(k)==reg.CALS
        assert reg.parents('CHECK16-'+k)==[k]
    assert reg.parents(reg.HOLM)==reg.PAIRS
    assert all(reg.parents(k)==[reg.HOLM] for k in reg.WAVE3)
    assert all(reg.parents(k)==reg.WAVE3 for k in reg.CONDITIONAL)
    assert reg.parents(reg.RESERVE[-1])==reg.WAVE3+reg.RESERVE[:-1]


def test_mixed_speaker_components_and_missing():
    assert speech.fixture('SPEECH-bind')['missing_excluded']
    keys=['V1_S1_I2_Pa','V1_S1_I3_Pb','V1_S2_I4_Pb','V2_S1_I3_Pa']
    r=speech.components(keys)
    assert r[keys[0]]==r[keys[2]]!=r[keys[-1]]
    assert r==speech.components(keys[::-1])


@pytest.mark.parametrize('key',['../d','x/../../y','//x/z','x/._copy','__MACOSX/a','/x','x:/y','a//b'])
def test_ignore_unsafe(key):
    assert not inventory.safe(key)


def test_partial_handoff_rejected():
    with pytest.raises((ValueError,RuntimeError,AssertionError),match='Unadmitted'):
        hand.validate(Path(),dict(slug='openesm-0075',path='open/openesm-0075',state='pending',ready=True))


def test_sealed_suppression():
    names=['BFAS.sample1','BFAS.sample2','HCP.complete','0057.social_complete',
           '0057.task_complete','0076.interaction_meaningful']
    z=output.projection('PERSON-bind',{'data':{'rows':[
        dict(field=name,groups=n,observations=150) for name,n in zip(names,[11,12,10,0,2,9])]}})
    assert len(z)==2 and all(int(x['size'])>=11 and x['unit']=='people' for x in z)


def test_integrity(tmp_path):
    a=audit.persist(tmp_path,'one',False,lambda:{'values':[1,2,3]})
    assert a==audit.persist(tmp_path,'one',True,None)
    with pytest.raises((ValueError,RuntimeError,AssertionError),match='checkpoint'):
        audit.persist(tmp_path,'different',True,None)


def test_cluster_and_threshold():
    assert bank.fixture()['tails']==2000
    rows=[{k:bank.observed(0,i<r) for k,r in [('a',20),('b',19),('c',160)]} for i in range(200)]
    assert not bank.summarize(rows,[],['a','b','c'],{},2)['qualified']
    assert bank.summarize(rows,[],['b','a','c'],{},2)['qualified']
    x=bank.paired([0.,2.,-1.],[0,0,1],bank.stream('t','x',0))
    assert x==bank.paired([2.,-1.,0.],[0,1,0],bank.stream('t','x',0))
    assert x['point']==1/3


def test_rank_exclusions_are_method_specific():
    rows=[dict(arm=k,panels=200,calls=0,limit=rank.NULLS.get(k)) for k in [*rank.NULLS,*rank.DOSES]]
    assert all(output.eligible_ranks(rows).values())
    next(x for x in rows if x['arm'].endswith('discrete'))['calls']=11
    k=output.eligible_ranks(rows)
    assert not k['energy minima'] and sum(k.values())==4
    rows[0]['calls']=1
    assert sum(output.eligible_ranks(rows).values())==3


def test_tobit_quadrature_and_derivatives():
    x,p,_=diary.diary(-10,100,'level',0.)
    beta=np.array([-1.,0.,.5,.125,.2,.05,np.log(.65)])
    ll,score,sd=diary.t.integrate(beta,x,p[0])
    def fun(b):
        return diary.t.integrate(b,x,p[0])[0].sum()
    num=np.array([(fun(beta+d)-fun(beta-d))/2e-5 for d in 1e-5*np.eye(len(beta))])
    assert np.max(abs(num-np.r_[x.T@score,sd.sum()]))/len(ll)<.0003
    assert abs(ll-diary.t.integrate(beta,x,p[0],11)[0]).mean()<.001


@pytest.mark.parametrize('name',['WASH-1','ROOM-1'])
def test_independent_support(name):
    for label in [name,'CHECK16-'+name]:
        assert runner.operator('W16-'+label).fixture(label)


def test_six_tests_even_on_missing_data():
    holm.fixture(None)
    held=audit.record(12,dict(people=12),'Test')
    scored=audit.record(12,dict(people=12),'Test',dict(point=.05,lo=.025,hi=.07),0)
    pairs={k:(held,held) for k in holm.FAMILY}
    pairs['SPEECH-1']=(scored,deepcopy(scored))
    pairs['WASH-2a']=(scored,scored)
    pairs['ROOM-1']=(scored,deepcopy(scored))
    pairs['ROOM-1'][1]['statistics']['point']=.0501
    screens=dict.fromkeys(holm.FAMILY,True)
    screens['WASH-2a']=False
    r=holm.family(pairs,screens)['rows']
    assert r[0]['adjusted']==6/2001 and r[0]['word']=='met'
    assert all(x['adjusted']==1 and not x['eligible'] for x in r[1:])
    assert r[-1]['word']=='quarantined' and r[2]['reason']=='calibration'
    assert holm.decision('SPEECH-1',dict(point=0,lo=-.01,hi=.006),False)=='could not say'
    assert holm.decision('SPEECH-1',dict(point=0,lo=-.01,hi=.004),False)=='missed'


def test_film_paired_replay():
    from runners.drive.cards import week16_wash_2a as a, week16_check16_wash2a as b
    assert a.fixture(None) and b.fixture(None)
    f=a.pd.DataFrame(np.random.default_rng(73).normal(size=(90,16)),columns=a.COLS+a.PRE)
    f.N=np.arange(90)
    f.CON=f.N%3+1
    f.PGEN=f.N%2+1
    f.PSESTART=f.N%2
    f.loc[4,'P1']=np.nan
    f.loc[1,'PROG1']=np.nan
    r=a.estimate(f)
    assert 0<r['tail_count']<2000
    assert audit.parity(r,b.estimate(f.to_dict('records')))


def test_trait_replay_with_separate_reader_and_solver():
    from runners.drive.cards import week16_person_1 as a, week16_check16_person1 as b
    assert a.fixture(None) and b.fixture(None)
    g=np.random.default_rng(451)
    n=148
    split=58
    df=a.pd.DataFrame(g.normal(size=(n,len(a.bind.BFAS))),columns=a.bind.BFAS)
    for name in df:
        if name.endswith('_POMP'):
            df[name]=100/(1+np.exp(-df[name]))
    replica=a.pd.DataFrame(g.normal(size=(105,len(a.bind.HCP))),columns=a.bind.HCP)
    replica['Subject']=np.arange(105)
    first=a.summarize(df,np.where(np.arange(n)<split,1,2),replica)
    check=b.summarize({k:df[k].to_numpy() for k in df},
                      {k:replica[k].to_numpy() for k in replica},split)
    assert audit.parity(first,check)
    assert first['counts']['HCP']==105


def test_speech_leakage_and_sensitivity_hold():
    a=runner.operator('W16-SPEECH-1')
    b=runner.operator('W16-CHECK16-SPEECH-1')
    assert a.fixture(None)['sensitivity']==160 and b.fixture(None)['components']==2
    hold=audit.record(500,dict(covered=500),'Unqualified detector',screen_held=True)
    assert hold['support']=='calibration held' and hold['tail_count'] is None
    with pytest.raises((ValueError,AssertionError,RuntimeError)):
        audit.record(500,dict(covered=500),'Unqualified detector',dict(point=.1,lo=.02,hi=.3),0,True)


def test_handoff_matches_exact_dataset_keys():
    assert hand.pharmacology('cabergoline-pst-ds004532')
    assert not hand.pharmacology('unrelated-ds0045322')
    a={'slug':'urai-pupil-uncertainty'}
    b={'slug':'extra-corpus'}
    r={'commission':hand.COMMISSION,'entries':[a,b],'ready':{x['slug']:x for x in [a,b]}}
    assert hand.relevant(r)=={a['slug']:a}
    r['entries'].append(a)
    with pytest.raises(ValueError,match='commission'):
        hand.relevant(r)


def test_diary_uses_source_labels_and_adjacent_beeps():
    from runners.drive.cards import week16_diary as code
    frame,base=code.fixture()
    frame.loc[frame.interaction==2,'interaction']=0
    with pytest.raises(ValueError,match='Unknown route'):
        code.extract(base,frame)


def test_independent_diary_branch_and_integral():
    from runners.drive.cards import week16_diary as dr, week16_check16_diary as check
    from runners.drive.cards import week16_person_2 as main, week16_check16_integral as integral
    raw,base=dr.fixture()
    raw.id=raw.id.astype(str)
    base.id=base.id.astype(str)
    raw.loc[raw.beep==2,'done']=np.nan
    raw.loc[raw.id.isin(['1','2','3','4','5','6','7','8','9','10','11','12']),'done']=2
    primary=dr.extract(base,raw)
    alt=check.extract(base.to_dict('records'),raw.to_dict('records'))
    for i in [0,1]:
        assert np.array_equal(primary[i],alt[i])
    for j in [2,3]:
        for left,right in zip(primary[j],alt[j],strict=True):
            for a,b in zip(left,right,strict=True):
                if isinstance(a,np.ndarray):
                    np.testing.assert_allclose(a,b,atol=1.e-12)
                else:
                    assert a==b
    gen=np.random.default_rng(12)
    i=np.repeat(np.arange(52),5)
    i[i==17]=18
    x=gen.uniform(-1,1,(len(i),1))
    y=np.maximum(0.,.1+.4*x[:,0]+gen.normal(size=52)[i]+gen.normal(size=len(i)))
    train=np.arange(52)%5!=2
    a=np.c_[np.ones(len(i)),x]
    eq=main.distributions((1,'x',i,y,x),52)
    scores,coef=main.local_fit(a,eq,train)
    other,sec=integral.model(a,i,y,x[:,0],train)
    np.testing.assert_allclose(scores,other,atol=1.e-8)
    np.testing.assert_allclose(coef,sec,atol=1.e-8)
    assert main.fixture(None)['rotations']==200


def test_tobit_joint_and_rotations():
    from runners.drive.cards import week16_person_2 as a, week16_check16_person2 as b
    g=np.random.default_rng(1573)
    people=90
    z=g.normal(size=(people,5))
    f=np.arange(people)%5
    person=np.repeat(np.arange(people),6)
    entry=[('branch',person,g.integers(0,2,len(person)))]
    eq=[]
    for j in range(5):
        x=g.normal(size=(len(person),2))
        y=np.clip(g.normal(size=people)[person]+g.normal(size=len(person))+.3*x[:,0]*z[person,j],0,5)
        eq.append((j,str(j),person,y,x))
    with pytest.raises(ValueError,match='Invalid Tobit support'):
        a.distributions((0,'bad',person,y+6,x),people)
    for i in range(200):
        np.testing.assert_allclose(a.rotation(i),b.orthogonal(i),atol=1.e-10)
    fit1,work1=a.baseline(z,f,entry,eq)
    fit2,work2=b.contrast(z,f,entry,eq)
    np.testing.assert_allclose(fit1,fit2.T,atol=2.e-5,rtol=1.e-5)
    assert abs(a.null_gain(work1,3)-b.random_gain(work2,3,len(z)))<1.e-6


def test_held_and_sealed_reports():
    from tools import week16_pairs as pairs
    withheld=audit.record(20,dict(total=20,five_both=6),'Patients')
    released=pairs.rows('WASH-1',withheld)
    assert len(released)==1 and released[0]['size']==20 and 'five_both' not in str(released)
    data={k:0. for k in pairs.EXTRA['PERSON-1']}
    data.update(point=.1,lo=.01,hi=.24,hcp_gain=.05,hcp_lo=-.01,hcp_hi=.25,to_sample1=.2,to_sample2=.0)
    sealed=audit.record(80,dict(first=10,second=70,HCP=20),'Replication',data,10)
    rows=pairs.rows('PERSON-1',sealed)
    assert all(x['size']>=11 and 'sample' not in x['quantity'] for x in rows)
    sealed['counts']['HCP']=10
    sealed['rows'][0]['count']=10
    with pytest.raises(ValueError):
        pairs.rows('PERSON-1',sealed)


def test_wave_two_jobs_exist_and_cannot_skip_a_bank():
    assert set(holm.FAMILY)==set(reg.LEADS)
    assert all(callable(runner.operator('W16-'+k).assemble) for k in reg.PAIRS+[reg.HOLM])
    assert all(set(runner.UNITS['W16-'+k][1])==set(reg.CALS) for k in reg.LEADS)
