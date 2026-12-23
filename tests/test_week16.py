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


def test_reserve_replay_inputs_and_partitions(tmp_path,monkeypatch):
    monkeypatch.setattr(runner,'RAW',tmp_path)
    from runners.drive.cards import (week16_r4_deep_banks as deep,
        week16_r2_wash_diurnal_atus as clock,week16_r3_speech_chunk_overwriting as writing)
    assert clock.fixture('W16-'+clock.UNIT)['lag']
    assert writing.fixture('W16-'+writing.UNIT)['utf16']
    assert deep.PARTS==runner.PARTS
    assert sorted(i for k in deep.PARTS for i in deep.stripe(k))==list(range(200,1000))
    assert not set(deep.PARTS).intersection(reg.BASE)
    assert runner.UNITS['W16-'+runner.DEEP][1]==reg.parents(runner.DEEP)+list(deep.PARTS)
    for p in deep.PARTS:
        assert runner.UNITS['W16-'+p][1]==reg.parents(runner.DEEP)
        assert runner.operator('W16-'+p) is deep
    assert output.coverage_status(runner.DEEP,'running · 5 workers',set(),[])[1]=='running'
    from tools import week16_deep_recovery as recover
    part='W16-'+deep.PARTS[0]
    initial=tmp_path/part
    initial.mkdir()
    assert recover.inspect(part)=='original'
    (initial/'FAILED.json').write_text('{}')
    assert runner.operator(part) is recover.resume and recover.inspect(part)=='check'
    with pytest.raises((FileNotFoundError,ValueError)):
        recover.resume.provenance('not-an-admitted-part')
    repair=tmp_path/(part+'-repair1')
    repair.mkdir()
    assert recover.inspect(part)=='retry'
    (repair/'FAILED.json').write_text('{}')
    assert recover.inspect(part)=='inspect failure'


def test_reserve_drained_requires_join_and_only_candor_waiting(tmp_path,monkeypatch):
    from runners.stage14.common import atomic,filehash
    unit=runner.DEEP
    active=[unit,'SPEECH-candor']
    assert output.reserve_drained(active,[],True) is None
    assert output.reserve_drained(active,[unit],None) is None
    assert output.reserve_drained(active+['WASH-1'],[unit],True) is None
    monkeypatch.setattr(reg,'STATE',tmp_path)
    home=tmp_path/'raw'
    folder=tmp_path/'blocks'/'42'
    home.mkdir()
    folder.mkdir(parents=True)
    monkeypatch.setattr(reg,'completed',lambda name:home)
    item={'unit':'W16-'+unit,'attempt':'W16-'+unit}
    atomic(home/'RESERVATION.json',dict(unit=item['unit'],block='42',review=item))
    atomic(home/'COMPLETE.json',dict(at='2026-12-23T13:18:53+00:00'))
    atomic(folder/'PLAN.json',dict(items=[item]))
    done=dict(at='2026-12-23T13:18:55+00:00',block='42',plan=filehash(folder/'PLAN.json'),
              states={item['unit']:'complete'})
    atomic(folder/'BLOCK_DONE.json',done)
    assert output.reserve_drained(active,[unit],True).isoformat()==done['at']
    for bad in (dict(plan='changed'),dict(states={item['unit']:'failed'}),
                dict(at='2026-12-23T13:18:52+00:00')):
        atomic(folder/'BLOCK_DONE.json',dict(done,**bad))
        with pytest.raises(ValueError):
            output.reserve_drained(active,[unit],True)


def test_publication_requires_all_three_unchanged_files(tmp_path,monkeypatch):
    from runners.stage14.common import freeze,filehash
    from tools import r48_reports as rr
    monkeypatch.setattr(output,'REPO',tmp_path)
    monkeypatch.setattr(reg,'STATE',tmp_path/'state')
    monkeypatch.setattr(reg,'PUB',tmp_path/'aggregate')
    monkeypatch.setattr(rr,'OUT',tmp_path/'reports')
    paths=[reg.PUB/'X.json',rr.OUT/'W16-X.md',rr.OUT/'W16-X.csv']
    for p in paths:
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(b'expected')
    sha='ab'*20
    freeze(reg.STATE/'published'/(sha+'.json'),dict(commit=sha,verified_at='2026-12-23',
           units=['X'],files={p.relative_to(tmp_path).as_posix():filehash(p) for p in paths}))
    assert output.published_reports(['X'])[0]==['X']
    for p in paths:
        p.write_bytes(b'change')
        assert not output.published_reports(['X'])[0]
        p.write_bytes(b'expected')


def test_paired_filing_waits_for_replay_without_hiding_checker_work():
    for lead in reg.LEADS:
        check='CHECK16-'+lead
        state=output.coverage_status
        assert state(lead,'verified locally',{lead},[])==('verified locally, awaiting '+check,'waiting')
        for status,action in [('build and qualify','build'),('admitted','running'),
                              ('running','running'),('recover','recover')]:
            assert state(check,status,{lead},[])==(status,action)
        for u in (lead,check):
            assert state(u,'verified locally',{lead,check},[])[1]=='file'
            assert state(u,'verified locally',{lead,check},[lead,check])[1]=='waiting'
    assert state('SPEECH-2','verified locally',{'SPEECH-2'},[])[1]=='file'


def test_diary_report_attributes_both_readers_and_withholds_scheduled_lag(monkeypatch):
    from tools import week16_pairs as pairs
    captured={}
    def collect(u,rec,spec,projection,scope,extra):
        captured[u]=spec
    monkeypatch.setattr(pairs,'save_projection',collect)
    stats=dict.fromkeys(pairs.EXTRA['PERSON-2'],0.)
    stats.update(point=.01,lo=.009,hi=.02,rotations_below=200)
    data=audit.record(30,dict(people=30,scheduled_keys=0),'Synthetic diary.',stats,0)
    def read_fixture(u):
        return dict(terminal_sha256='fixture',data={'qualified':True} if u.endswith('-cal') else data)
    units={'PERSON-2','CHECK16-PERSON-2'}
    issued=pairs.file_pairs(units,read_fixture,output.TERMS)
    assert set(captured)==units and 'stays at one' in issued['PERSON-2']
    for spec in captured.values():
        assert 'EMOTIONS Study 2' in spec['source'] and 'HCP' not in spec['source']
        assert spec['class']=='P' and '0.005' in spec['prediction']
        assert spec['verdict']=='could not say' and 'descriptive only' in spec['basis']


def test_bayer_whole_people_common_support_and_coding():
    import pandas as pd
    from runners.drive.cards import week16_person_0076 as b
    assert b.fixture('PERSON-0076')['controls']==200
    rows=[[str(i),1,k,None,k,3,3,3] for i in range(12) for k in b.LABELS]
    rows += [['other'+str(i),4,1,1,None,None,None,None] for i in range(12)]
    rows += [['0',2,j,None,6,5,1,3] for j in range(1,10)]
    rows += [['0',3,1,None,1,1,5,None]]
    x=pd.DataFrame(rows,columns=b.KEYS+[b.FOCUS,b.SIZE]+b.ITEMS)
    report=b.describe(x)
    assert report['occasions']==93 and report['overlap']==0
    released=output.bayer_projection({'data':report})
    assert len(released)==125 and min(r['size'] for r in released)==12
    for change in ({'name':'extra field'},{'people':10},{'point':float('inf')}):
        bad=deepcopy(report)
        bad['rows'][20].update(change)
        with pytest.raises((ValueError,RuntimeError),match='projection'):
            output.bayer_projection({'data':bad})
    table={r['name']:r for r in report['rows']}
    assert all(r['people']==12 and r['low']<=r['high'] for r in table.values())
    assert table['Others 6 to 10 · Meaning minus pleasantness']['point']==pytest.approx(.3)
    assert table['Change from 1 to 6 to 10 · Meaning minus pleasantness']['point']==pytest.approx(.3)
    assert table['Others 1 · Meaning minus playfulness']['point']==0
    assert table['Others 6 to 10 · Net sign against pleasantness']['point']==pytest.approx(.075)
    assert report==b.describe(x.iloc[::-1])
    def refuse(obj,reason):
        with pytest.raises((ValueError,RuntimeError),match=reason):
            b.describe(obj)
    refuse(pd.concat([x,x.iloc[[0]]]),'assessment key')
    refuse(x.replace({b.SIZE:{11:7}}),'response code')
    refuse(x.replace({'id':{'other1':'1'}}),'Focus support')
    refuse(x[~x.id.isin(['1','2'])],'Contributor floor|Small sample')


def test_dependencies():
    assert (len(reg.BINDS),len(reg.CALS),len(reg.LEADS),len(reg.BASE))==(6,10,6,43)
    assert all(reg.parents(u)==reg.BINDS for u in reg.CALS)
    for k in reg.LEADS:
        assert reg.parents(k)==reg.CALS
        assert reg.parents('CHECK16-'+k)==[k]
    assert reg.parents(reg.HOLM)==reg.PAIRS
    assert all(reg.parents(k)==[reg.HOLM] for k in reg.WAVE3)
    approved=['WASH-urai','REPAIR-cheng','WASH-habit-prune','PERSON-0075','ROOM-habermas','WASH-pharmaco']
    assert list(reg.WHILE_CANDOR)==approved
    for i,k in enumerate(approved):
        assert reg.parents(k)==[s for s in reg.WAVE3 if s!='SPEECH-candor']+approved[:i]
    assert reg.parents('PERSON-ghost-bounds')==reg.WAVE3
    new=['COOL-costello',*reg.RESERVE]
    assert list(reg.BEFORE_ATTENTION)==new
    for i,k in enumerate(new):
        assert reg.parents(k)==[s for s in reg.WAVE3 if s!='SPEECH-candor']+approved+new[:i]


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


def test_channel_rank_uses_only_outer_training_groups():
    from runners.drive.cards import week16_channel_rank as channel
    controls=[dict(arm=k,panels=200,calls=0,limit=rank.NULLS.get(k)) for k in [*rank.NULLS,*rank.DOSES]]
    rng=np.random.default_rng(20261222)
    groups=np.repeat(np.arange(100),5)
    folds=groups%5
    signal=rng.normal(size=(len(groups),6))
    x=np.c_[signal,signal[:,0]]
    y=signal+.05*rng.normal(size=signal.shape)
    plain=signal[:,:2].copy()
    fitted=channel.compare(controls,x,y,groups,folds,groups,plain)
    assert fitted['selected']==[6]*5 and fitted['retain']
    assert fitted['supported']==[(2,3,4,6)]*5
    assert not channel.compare(controls,x,y,groups,folds,groups)['retain']
    different=y.copy()
    different[folds==0]*=-100
    a=channel.outer(x,y,groups,folds,0,plain)
    b=channel.outer(x,different,groups,folds,0,plain)
    assert a[:2]==b[:2] and not np.array_equal(a[2]['rank2'],b[2]['rank2'])
    null=channel.compare(controls,x,rng.normal(size=y.shape),groups,folds,groups,plain)
    assert not null['retain']
    bad=folds.copy()
    bad[1]=3
    with pytest.raises(ValueError,match='Split cluster'):
        channel.compare(controls,x,y,groups,bad,groups,plain)
    people=groups.copy()
    people[0]=10
    with pytest.raises(ValueError,match='Split cluster'):
        channel.compare(controls,x,y,groups,folds,people,plain)
    with pytest.raises(ValueError,match='Too few people'):
        channel.compare(controls,x,y,groups%10,folds,groups%10,plain)
    with pytest.raises(ValueError,match='Missing or repeated'):
        channel.compare(controls[:-1],x,y,groups,folds,groups,plain)
    next(r for r in controls if r['arm'].startswith('canonical views'))['calls']=1
    with pytest.raises(ValueError,match='did not qualify'):
        channel.compare(controls,x,y,groups,folds,groups,plain)


def test_channel_rank_matches_calibrated_two_view_path():
    from runners.drive.cards import week16_channel_rank as channel
    rng=np.random.default_rng(42)
    _,x,y,g=next(rank.views(6,77,768))
    original=rank.rk.rank(x,y,g,rng)['canonical views'][0]
    mask=np.arange(len(x))<512
    losses={}
    for k,guess in channel.candidates(x,y,mask,~mask):
        losses[k]=np.mean((guess-y[~mask])**2,axis=1).reshape(16,16).mean(1)
    assert tuple(losses)==rank.rk.GRID
    best=min(losses.values(),key=np.mean)
    assert min(k for k,v in losses.items() if v.mean()<=best.mean()+best.std(ddof=1)/4)==original


def test_speech2_projection_screen_and_disclosure():
    import copy
    from tools import week16_return as f
    from runners.drive.cards import week16_speech_2 as s
    c={f'{name} K{k}':0 for name in ('planted',*rank.WORLDS) for k in rank.K}
    coverage={'film':dict(films=14,people=44,components=1),'CoAuthor':dict(files=1447),
              'GoEmotions':dict(items=58011,people=82,records=211225),
              'enISEAR':dict(items=1001,people=34,records=5005),
              'deISEAR':dict(items=1001,people=17,records=5005),'natural_columns':list(range(16))}
    raw=dict(methods={k:k==s.ONLY for k in s.ch.rank.METHODS},retain=False,sample=200,
             coverage=coverage,rows=[],additional=dict(panels=200,counts=c,passed=True))
    for i,key in enumerate(s.DIRECTIONS):
        n,num,g,width=[(24,720,24,8),(404,808,404,6),(96,447,20,16)][i//2]
        raw['rows'].append(dict(direction=key,people=n,observations=num,groups=g,acoustic_columns=width,
             selected=[2,4],supported=[2,3,4],rank2=dict(point=.03,lo=-.01,hi=.06),payload='never release'))
    rows=f.speech_rank_projection(raw)
    assert len(rows)==63 and 'never release' not in str(rows)
    for k,val in [('people',10),('selected',[9]),('groups',1),('supported',[3]),('selected',[])]:
        bad=copy.deepcopy(raw)
        bad['rows'][0][k]=val
        with pytest.raises(ValueError):
            f.speech_rank_projection(bad)
    c['Gaussian K3']=1
    with pytest.raises(ValueError,match='screen'):
        f.speech_rank_projection(raw)
    raw['additional']['passed']=False
    with pytest.raises(ValueError,match='empirical'):
        f.speech_rank_projection(raw)
    raw['rows']=[dict(held='Failed the added intercept calibration')]
    assert len(f.speech_rank_projection(raw))==21


def test_speech2_acted_duplicate_mono_preserves_every_sample():
    from runners.drive.cards import week16_ravdess as r
    from io import BytesIO
    def payload(x,rate=48000):
        f=BytesIO()
        r.wavfile.write(f,rate,x)
        return f.getvalue()
    x=(8500*np.sin(2*np.pi*220*np.arange(48000)/48000)).astype(np.int16)
    mono,one=r.acted_recording(payload(x))
    copy,two=r.acted_recording(payload(np.c_[x,x]))
    assert not one and two and mono==copy==r.acoustics(payload(x))
    different=x.copy()
    different[-1]+=1
    for bad in [np.c_[x,different],np.c_[x,x,x],np.c_[x,-x]]:
        with pytest.raises(ValueError,match='Different acted channels'):
            r.acted_recording(payload(bad))
    with pytest.raises(ValueError,match='Changed acted format'):
        r.acted_recording(payload(x,16000))


def test_speech2_intercept_and_film_components(monkeypatch):
    from runners.drive.cards import week16_speech_2 as s
    monkeypatch.setattr(s,'controls',lambda:list(range(92)))
    assert s.fixture('W16-SPEECH-2')['translation']
    g=np.random.default_rng(730)
    x=g.normal(size=(230,7))
    y=4*x[:,:6]+g.normal(size=(230,6))
    a=np.arange(len(y))
    first=s.ch.outer(x,y,a,a%5,1,x[:,:2])
    translated=s.ch.outer(x+12,y-122,a,a%5,1,x[:,:2]+3)
    assert first[:2]==translated[:2]
    for k in first[2]:
        np.testing.assert_allclose(first[2][k],translated[2][k],atol=1e-10)
    with pytest.raises(ValueError,match='film coverage'):
        s.film_graph({'film1','film2'},[('r','film1')])


def test_speech2_turns_and_words():
    from runners.drive.cards import week16_speech_views as n
    own=n.intervals([dict(start=2.,end=3.),dict(start=.5,end=1.),dict(start=.3,end=.6)],4.)
    other=n.intervals([dict(start=0.,end=.5),dict(start=1.,end=1.6)],4.)
    total,vals=n.turns(own,other,4.)
    assert total==pytest.approx(1.7)
    assert vals==pytest.approx([1-1.7/2.7,.2/1.7,.1,.5,.85,.15,.3])
    with pytest.raises(ValueError,match='VAD clock'):
        n.intervals([dict(start=0,end=1200)],3.)
    with pytest.raises(ValueError,match='speech interval'):
        n.turns(n.intervals([],4.),other,4.)
    text=n.lexical([dict(transcript='Maybe good, um, yes.')],2.,lambda t:np.zeros(384))
    assert text.shape==(389,)
    assert text[-5:]==pytest.approx([np.log(4),np.log(2),.25,.25,.25])
    with pytest.raises(ValueError,match='transcript'):
        n.lexical([],2.,lambda t:np.zeros(384))


def test_speech2_known_wave_and_media_corruption(tmp_path):
    from runners.drive.cards import week16_speech_views as n
    from io import BytesIO
    import hashlib
    t=np.arange(48000)/48000
    buf=BytesIO()
    n.wavfile.write(buf,48000,(.3*np.sin(2*np.pi*240*t)).astype(np.float32))
    raw=buf.getvalue()
    root=tmp_path/'natural'
    root.mkdir()
    (root/'constructed.wav').write_bytes(raw)
    rec=dict(path='open/natural/constructed.wav',bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    samples=n.audio(n.payload(root,rec))
    assert len(samples)==8000
    p=n.prosody(samples)
    assert len(p)==9 and p[0]==pytest.approx(12*np.log2(240),abs=.05)
    assert p[-2]+p[-1]==pytest.approx(1)
    with pytest.raises(ValueError,match='digest'):
        n.payload(root,dict(rec,sha256='0'*64))
    with pytest.raises(ValueError,match='path'):
        n.payload(root,dict(rec,path='open/natural/../constructed.wav'))


def test_speech2_screen_prevents_any_human_fit(tmp_path,monkeypatch):
    from runners.drive.cards import week16_speech_2 as s
    monkeypatch.setattr(s.w,'completed',lambda u:tmp_path)
    monkeypatch.setattr(s,'controls',lambda:[dict(arm=k,panels=200,calls=0,limit=rank.NULLS.get(k))
                                        for k in [*rank.NULLS,*rank.DOSES]])
    monkeypatch.setattr(s,'additional',lambda update:dict(panels=200,passed=False))
    monkeypatch.setattr(s,'coverage',lambda:{'support':'inventory'})
    for obj,key in ((s.rav,'describe'),(s.care,'describe'),(s.natural,'measure')):
        monkeypatch.setattr(obj,key,lambda *a:pytest.fail('Opened the failed comparison'))
    a=s.assemble('W16-SPEECH-2',tmp_path,'fixture')
    assert not a['retain'] and 'held' in a['rows'][0]
    assert a==s.assemble('W16-SPEECH-2',tmp_path,'fixture',True)
    with pytest.raises(ValueError,match='checkpoint'):
        s.assemble('W16-SPEECH-2',tmp_path,'changed',True)


def test_ravdess_key_only_join_and_gate(monkeypatch):
    from runners.drive.cards import week16_ravdess as r
    meta=[(k,*v) for k,v in r.expected()]
    assert meta[0]==('03-01-01-01-01-01-01.wav','AO','Speech','Neutral','Normal','Kids','R1','A1')
    assert meta[-1]==('03-01-08-02-02-02-24.wav','AO','Speech','Surprise','Strong','Dogs','R2','A24')
    assert len(meta)==1440
    bound=r.support.count('RAVDESS.actors',[f'{a:02d}' for a in range(1,25) for _ in range(60)])
    paths=['audio/'+row[0] for row in meta]
    class Workbook:
        def iter_rows(self,*,min_row,max_col,values_only,max_row=None):
            assert values_only
            if min_row==2:
                assert max_row==2 and max_col==16
                return iter([r.FIELDS+r.RATINGS])
            assert min_row==3 and max_col==8
            return reversed(meta)
    class Directory:
        def namelist(self):
            return paths+['._ignore.wav','__MACOSX/metadata.wav']
    assert len(r.key_audit(Directory(),Workbook(),bound))==1440
    plan=r.actor_plan()
    with pytest.raises(ValueError,match='assignment'):
        r.verify_plan(plan|{1:(plan[1]+1)%5},bound)
    for names,rows,proof in [(paths[:-1],meta,bound),(paths+[paths[0]],meta,bound),
        (paths,meta[:-1],bound),(paths,meta+[meta[0]],bound),(paths,meta,bound|{'partition':'other'}),
        (paths,[(*meta[0][:5],'Dogs',*meta[0][6:]),*meta[1:]],bound),
        (paths,[(*meta[0][:7],'A2'),*meta[1:]],bound)]:
        with pytest.raises(ValueError):
            r.join(names,rows,proof)
    def unavailable(unit):
        assert unit==r.w.HOLM
        raise ValueError('No Holm receipt')
    monkeypatch.setattr(r.w,'completed',unavailable)
    monkeypatch.setattr(r,'sources',lambda:pytest.fail('Premature lookup'))
    with pytest.raises(ValueError,match='Holm'):
        r.describe()


def test_ravdess_audio_and_common_support():
    from runners.drive.cards import week16_ravdess as r
    from io import BytesIO
    def wave(samples):
        file=BytesIO()
        r.wavfile.write(file,16000,np.array(samples,dtype=np.float32))
        return r.acoustics(file.getvalue())
    t=np.arange(16000)/16000
    low=wave(.25*np.sin(400*np.pi*t))
    high=wave(.5*np.sin(800*np.pi*t))
    assert len(low)==len(high)==8 and low[0]==1 and low[3]==1
    assert high[6]-low[6]==pytest.approx(12,abs=.1)
    assert high[1]-low[1]==pytest.approx(6.02,abs=.02)
    assert abs(low[2])<.01 and low[4]>.95 and low[5]>.95
    for bad in (t*0,np.c_[t,t],t*np.nan):
        with pytest.raises(ValueError):
            wave(bad)
    x=r.centered([low,high,low[:6],high],np.array([1,1,2,2]))
    assert x.shape==(4,6)
    np.testing.assert_allclose(x[::2],-x[1::2],atol=1.e-10)
    row=('example','AO',*range(6),.7,0,777,2.,.1,888,4.,.4)
    assert r.validation([row])=={'example':(.7,2.,.1,4.,.4)}
    with pytest.raises(ValueError):
        r.validation([(*row[:-1],None)])


def test_seamless_projection_rejects_support_drift():
    import copy
    from tools import week16_return as filing
    from runners.drive.cards import week16_person_seamless as s
    a=dict(data=dict(sample=2347,rotations=200,rows=[]))
    for k,(people,sides,groups,_) in zip(s.TARGETS,s.SUPPORT):
        for label,n in [('component',2000),('speaker',2000),('smooth',200),('error',200)]:
            a['data']['rows'].append(dict(target=k,kind=label,people=people,sides=sides,groups=groups,
                  point=.001,low=-.03,high=.02,draws=n))
    out=filing.seamless_projection(a)
    assert len(out)==12 and out[-1]['size']==60 and out[-1]['reading']=='control'
    for key,val in [('people',10),('groups',10),('draws',180),('low',.04),('target','ipc_b'),
                    ('point',float('nan'))]:
        bad=copy.deepcopy(a)
        bad['data']['rows'][-1][key]=val
        with pytest.raises(ValueError):
            filing.seamless_projection(bad)
    a['data']['rows'][1]['point']+=.01
    with pytest.raises(ValueError):
        filing.seamless_projection(a)


def test_seamless_numeric_and_multiline():
    import pandas as pd
    from runners.drive.cards import week16_person_seamless as s
    data=[['01','0001',*['Undisclosed']*5],['01','0002A',1,2,3,4,5]]
    df=pd.DataFrame(data,columns=['vendor_id','participant_id',*s.TRAITS])
    assert list(s.traits(df))==[('01','0002A')]
    for broken in [pd.concat([df,df]),df.copy().assign(extraversion_raw=1),
                   df.copy().replace(5,6)]:
        with pytest.raises(ValueError):
            s.traits(broken)
    line=b'{"annotation":"One one TWO", "start_ts":0, "end_ts":1}'
    counter,n=s.words(line+b'\n'+line)
    assert n==2 and counter=={'one':4,'two':2}
    assert s.distributions([counter,{'three':1}])==pytest.approx({'one':1/3,'two':1/6,'three':.5})
    with pytest.raises(ValueError):
        s.words(line.replace(b'One one TWO',b'...'))


def test_seamless_held_vocabulary_and_weighting():
    from runners.drive.cards import week16_person_seamless as s
    profiles=[{'word':.5,'next':.5},{'word':.4,'next':.6},{'held':1},{'held':.5,'word':.5}]
    y=s.encode(profiles,[0,1],True)
    assert y.shape==(4,3)
    np.testing.assert_allclose(y[:,-1],[0,0,1,.5])
    g=np.random.default_rng(642)
    x=g.normal(size=(100,5))
    z=[{'AMCP':.8,'APCN':.2} for i in range(100)]
    folds=np.arange(100)%5
    np.testing.assert_allclose(s.gains(x,list(s.splits(z,folds,False))),0,atol=1e-12)
    z[0]={'APCN':1}
    parts=list(s.splits(z,folds,False))
    ref=s.gains(x,parts)
    np.testing.assert_allclose(ref,s.gains(x*np.arange(1,6)+3,parts),atol=1e-12)
    v=s.draws(np.array([0.,1.,1.]),np.array([0,1,1]),g)
    assert len(v)==2000 and set(v)=={0.,1.,2/3}
    assert s.fixture('W16-PERSON-seamless')['panels']==200


def test_hilton_archive_order_and_speaker_match():
    from runners.drive.cards import week16_hilton as h
    assert h.offsets([100,160,190,120,145],100)==[0,60,90,120,145]
    for starts in ([100,160,160,130],[100,190,120,110],[100,160],[0,160,130],[100,201,130]):
        with pytest.raises(ValueError):
            h.offsets(starts,100)
    paths=['IDS-corpus-raw/'+k+'.wav' for k in
           ['AAA01D','BBB01B','AAA01B','AAA01C','CCC01D','AAA02B']]
    assert h.pairs(paths)=={'AAA01':(paths[0],paths[2])}
    with pytest.raises(ValueError,match='Repeated'):
        h.pairs(paths+[paths[0].replace('.wav','.WAV')])
    with pytest.raises(ValueError,match='Unrecognized'):
        h.pairs(paths+['../IDS-corpus-raw/AAA02D.wav'])


def test_hilton_header_support_and_extent():
    from io import BytesIO
    from scipy.io import wavfile
    from runners.drive.cards import week16_hilton as h
    for dtype,code,bits in [(np.int16,1,16),(np.float32,3,32)]:
        for channels in (1,2):
            buf=BytesIO()
            wavfile.write(buf,16000,np.zeros((16000,channels),dtype=dtype))
            data=buf.getvalue()
            raw=BytesIO(data)
            assert h.metadata(raw,len(data))==(code,channels,16000,bits)
            assert raw.tell()==data.index(b'data')+8
            with pytest.raises(ValueError,match='extent'):
                h.metadata(BytesIO(data[:-1]),len(data)-1)
            damaged=bytearray(data)
            damaged[20:22]=b'\x06\x00'
            with pytest.raises(ValueError,match='format'):
                h.metadata(BytesIO(damaged),len(data))
            damaged=bytearray(data)
            pos=data.index(b'data')+4
            damaged[pos:pos+4]=(len(data)+10).to_bytes(4,'little')
            with pytest.raises(ValueError,match='Truncated'):
                h.metadata(BytesIO(damaged),len(data))


def test_hilton_stereo_pcm_matches_float_and_checks_both_channels():
    from io import BytesIO
    from scipy.io import wavfile
    from runners.drive.cards import week16_hilton as h
    def audio(v):
        f=BytesIO()
        wavfile.write(f,44100,v)
        return h.acoustic_pair_member(f.getvalue())
    tone=np.round(8100*np.sin(np.arange(44100)*400*np.pi/44100)).astype(np.int16)
    x=np.c_[tone,2*tone]
    floats=x.astype(np.float32)/32768
    fmt,first=audio(x)
    fmt2,other=audio(floats)
    assert fmt==(1,2,44100,16) and fmt2==(3,2,44100,32)
    np.testing.assert_allclose(first,other)
    np.testing.assert_allclose(first,h.rav.waveform(44100,floats.mean(axis=1)))
    with pytest.raises(ValueError,match='Silent'):
        audio(np.c_[tone,-tone])
    floats[0]=[1.05,-.5]
    with pytest.raises(ValueError,match='amplitude'):
        audio(floats)


def test_hilton_float_headroom_requires_bound_edition_and_valid_channels():
    from io import BytesIO
    from scipy.io import wavfile
    from runners.drive.cards import week16_hilton as h
    assert h.check_float()
    tone=np.sin(np.arange(22050)*400*np.pi/44100).astype(np.float32)
    def read(value,edition):
        data=np.c_[tone,tone]
        data[10]=[value,-.5]
        f=BytesIO()
        wavfile.write(f,44100,data)
        return h.acoustic_pair_member(f.getvalue(),edition=edition)
    assert np.isfinite(read(17/16,h.SHA)[1]).all()
    with pytest.raises(ValueError,match='amplitude'):
        read(1.05,'other edition')
    for value in (np.nextafter(np.float32(17/16),np.float32(2)),-1.07,np.nan,np.inf):
        with pytest.raises(ValueError,match='amplitude'):
            read(value,h.SHA)


def test_hilton_paired_support_and_directions():
    from runners.drive.cards import week16_hilton as h
    controls=[dict(arm=k,panels=200,calls=0,limit=rank.NULLS.get(k)) for k in [*rank.NULLS,*rank.DOSES]]
    gen=np.random.default_rng(23)
    features={}
    for j in range(404):
        base=f'IDS-corpus-raw/AA{chr(65+j//99)}{1+j%99:02d}'
        x=gen.normal(size=8)
        features[base+'D.wav']=x
        features[base+'B.wav']=x+.01*gen.normal(size=8)
    links=h.pairs(features)
    f=h.compare_pairs(controls,links,features)
    assert (f['speakers'],f['features'],f['clips'])==(404,8,808) and not f['retain']
    for key in ('adult_to_infant','infant_to_adult'):
        assert f[key]['rank2']['lo']>0
        assert f[key]['selected']==[8]
    key=next(iter(features))
    features[key]=features[key][:6]
    g=h.compare_pairs(controls,links,features)
    assert g['features']==6
    for direction in ('adult_to_infant','infant_to_adult'):
        assert max(g[direction]['supported'])==6
    wrong=dict(links)
    first,second=sorted(links)[:2]
    wrong[first]=(links[first][0],links[second][1])
    with pytest.raises(ValueError,match='paired views'):
        h.compare_pairs(controls,wrong,features)
    features.pop(key)
    with pytest.raises(ValueError,match='paired views'):
        h.compare_pairs(controls,links,features)


def test_hilton_checked_extent_and_decoder():
    import io, struct, zipfile, zlib
    from copy import copy
    from runners.drive.cards import week16_hilton as h
    name='IDS-corpus-raw/ABC01D.wav'
    encoded=name.encode('ascii')
    sample=b'known synthetic bytes'
    packed=zlib.compress(sample)[2:-4]
    crc=zlib.crc32(sample)
    local=struct.pack('<4s5H3I2H',b'PK\x03\x04',20,8,8,0,0,0,0,0,len(encoded),16)
    tail=struct.pack('<4sIII',b'PK\x07\x08',crc,len(packed),len(sample))
    data=local+encoded+bytes(16)+packed+tail
    central=struct.pack('<4s6H3I5H2I',b'PK\x01\x02',20,20,8,8,0,0,crc,len(packed),len(sample),
                        len(encoded),0,0,0,0,0,0)+encoded
    eocd=struct.pack('<4s4H2IH',b'PK\x05\x06',0,0,1,1,len(central),len(data),0)
    with zipfile.ZipFile(io.BytesIO(data+central+eocd)) as z:
        entry=z.getinfo(name)
        h.validate_member(z,entry)
        assert z.read(entry)==sample
        shifted=copy(entry)
        shifted._end_offset-=1
        with pytest.raises(ValueError,match='header'):
            h.validate_member(z,shifted)
        wrong=copy(entry)
        wrong.CRC^=1
        with pytest.raises(ValueError,match='descriptor'):
            h.validate_member(z,wrong)
        with pytest.raises(zipfile.BadZipFile):
            z.read(wrong)
        with pytest.raises(ValueError,match='inventory'):
            h.directory(z)


def test_ravdess_complete_actor_manifest_and_separate_scripts():
    from runners.drive.cards import week16_ravdess as r
    controls=[dict(arm=k,panels=200,calls=0,limit=rank.NULLS.get(k)) for k in [*rank.NULLS,*rank.DOSES]]
    rng=np.random.default_rng(234)
    x={k:rng.normal(size=8) for k,v in r.expected()}
    y={k:v[:5]+.01*rng.normal(size=5) for k,v in x.items()}
    plan=r.actor_plan()
    assert set(plan.values())=={0,1,3,4} and len(plan)==24
    groups=np.repeat(list(plan),30)
    f=np.array([plan[g] for g in groups])
    xx=rng.normal(size=(len(groups),8))
    yy=xx[:,:5]
    with pytest.raises(ValueError,match='Invalid grouping'):
        r.channel.compare(controls,xx,yy,groups,f,groups)
    bad=f.copy()
    bad[groups==1]=(plan[1]+1)%5
    with pytest.raises(ValueError,match='manifest'):
        r.channel.compare(controls,xx,yy,groups,bad,groups,cluster_plan=plan)
    with pytest.raises(ValueError,match='manifest'):
        r.channel.compare(controls,xx[30:],yy[30:],groups[30:],f[30:],groups[30:],cluster_plan=plan)
    out=r.compare_scripts(controls,x,y)
    assert set(out)==set(r.SCRIPTS)
    for script in out.values():
        assert script['clips']==720 and script['actors']==24 and script['features']==8
        assert script['supported']==[2,3,4] and script['rank2']['lo']>0
        assert not script['retain'] and script['valence_arousal']=='unavailable'
    k=next(iter(x))
    x[k]=x[k][:6]
    changed=r.compare_scripts(controls,x,y)
    assert changed['Kids']['features']==6 and changed['Dogs']==out['Dogs']
    del x[k]
    with pytest.raises(ValueError,match='Incomplete'):
        r.compare_scripts(controls,x,y)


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


def test_answered_clock_agrees_without_scheduled_numbers():
    from runners.drive.cards import week16_diary as dr, week16_check16_diary as independent
    f,b=dr.fixture()
    f.id=f.id.astype(str)
    b.id=b.id.astype(str)
    f['wave']='S2W2-only'
    f['created_esm']=[f'2020-01-0{day}T{9+beep:02d}:00:00Z' for day,beep in zip(f.day,f.beep)]
    f['ended_esm']=f.created_esm.str.replace(':00:00Z',':02:00Z',regex=False)
    f.loc[0,'ended_esm']=None
    f.loc[8,'ended_esm']=f.loc[9,'ended_esm']
    f.loc[18,'interaction']=1
    f.loc[26,'done']=np.nan
    f.loc[34,'wave']='Both'
    f.beep=np.nan
    f=f.sample(frac=1,random_state=409)
    left=dr.extract(b,f)
    right=independent.extract(b.to_dict('records'),f.to_dict('records'))
    # 80 possible consecutive task pairs. Remove 8 for bad clocks, 2 for the
    # intervening social prompt, 1 for missing effort and 2 for a wave change.
    assert len(left[3][5][2])==67
    assert len(left[2][0][1])==len(f)
    for x,y in zip(left[3],right[3],strict=True):
        assert x[:2]==y[:2]
        for l,r in zip(x[2:],y[2:],strict=True):
            np.testing.assert_allclose(l,r,atol=1e-12)
    f.loc[0,'beep']=1
    with pytest.raises(ValueError):
        dr.extract(b,f)
    with pytest.raises(ValueError):
        independent.extract(b.to_dict('records'),f.to_dict('records'))


def test_diary_replay_from_invented_times_to_paired_draws():
    import pandas as pd
    from runners.drive.cards import week16_person_2 as primary, week16_check16_person2 as other
    from runners.drive.cards import week16_diary as dr, week16_check16_diary as reader
    rng=np.random.default_rng(2417)
    n=120
    people=np.arange(n)
    ids=people.astype(str)
    traits=pd.DataFrame(rng.integers(1,6,(n,len(dr.BASE))),columns=dr.BASE)
    traits['id']=ids
    ix=np.repeat(people,12)
    frame=pd.DataFrame(dict(id=ids[ix],wave='Both',beep=np.nan,
        day=np.tile(np.repeat([1,2,3],4),n),interaction=np.tile([1,2,2,1],3*n)))
    for name in dr.SOCIAL+dr.TASK:
        subject=rng.normal(size=n)[ix]
        frame[name]=np.clip(np.round(2.3+subject+rng.normal(size=len(ix))),1,6)
    # The challenge field supplies entry categories, including the rare sixth level.
    # Exercise every category within every complete person, on the six task rows.
    frame.loc[frame.interaction==2,'intellectual']=np.tile([2,6,4,1,5,3],n)
    frame['occup_pleasure']=rng.integers(0,101,len(ix))
    for name in dr.ROLE:
        frame[name]=rng.integers(1,5,len(ix))
    frame['created_esm']=[f'2020-02-0{d}T{10+2*(j%4)}:00:00Z' for j,d in enumerate(frame.day)]
    frame['ended_esm']=frame.created_esm.str.replace(':00:00Z',':03:00Z',regex=False)
    frame.loc[0,'ended_esm']=None
    frame.loc[13,'done']=np.nan
    frame.loc[frame.id=='3','int_lonely']=np.nan
    frame=frame.sample(frac=1,random_state=5)
    left=dr.extract(traits,frame)
    right=reader.extract(traits.to_dict('records'),frame.to_dict('records'))
    assert len(left[3])==len(right[3])==8 and len(left[3][5][2])==3*n-4
    for (z,fold,_,_),fn in ((left,primary.entry_gain),(right,other.entry)):
        # Unseen categories in a held fold must still be refused by each implementation.
        with pytest.raises(ValueError,match='support|Unseen'):
            fn(z,fold!=0,[('rare',people,(fold==0).astype(int))])
    fit,work=primary.baseline(*left)
    check,replica=other.contrast(*right)
    np.testing.assert_allclose(fit,check.T,atol=2e-5,rtol=1e-5)
    estimate=bank.paired(fit[:,3],people,bank.stream('PERSON2','whole',0))
    samples=other.random('whole',0).choice(check[3],size=(2000,n)).mean(1)
    a=[estimate[k] for k in ('point','lo','hi')]
    b=[np.mean(check[3]),*np.percentile(samples,[2.5,97.5])]
    assert [format(v,'.3g') for v in a]==[format(v,'.3g') for v in b]
    assert round(estimate['tail']*2001)==1+int((samples<=0).sum())
    for seed in (0,199):
        assert abs(primary.null_gain(work,seed)-other.random_gain(replica,seed,n))<1e-6


def test_descriptive_clock_cannot_enter_holm():
    held=audit.record(20,dict(people=20),'Unsupported')
    strong=audit.record(20,dict(people=20,scheduled_keys=0,answered_pairs=35),'Answers only',
                        dict(point=.08,lo=.07,hi=.09,B_minus_A=.07,rotations_below=200,rotation95=.01),0)
    pairs={k:(held,held) for k in holm.FAMILY}
    pairs['PERSON-2']=(strong,deepcopy(strong))
    rows=holm.family(pairs,dict.fromkeys(pairs,True))['rows']
    row=next(r for r in rows if r['unit']=='PERSON-2')
    assert len(rows)==6 and row['parity'] and not row['eligible']
    assert row['word']=='could not say' and row['p']==row['adjusted']==1
    assert row['reason']=='scheduled adjacency unavailable'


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


def test_diary_moving_nodes_match_fixed_objective_and_differences():
    from runners.drive.cards import week16_person_2 as primary, week16_check16_integral as alt
    from runners.drive.cards import week16_tobit as reference
    owners=np.repeat(np.arange(120),24)
    gen=np.random.default_rng(0)
    term=gen.uniform(-1,1,len(owners))
    x=np.column_stack((np.ones(len(term)),term))
    nodes,weights=alt.roots_hermite(7)
    grid=nodes*np.sqrt(2.)
    lw=np.log(weights/np.sqrt(np.pi))+nodes**2
    for sd in [.65,1.,1.25,1.6,2.,2.6]:
        b=np.array([-1.2,.3,np.log(sd)])
        y=np.clip(x@b[:-1]+sd*gen.normal(size=120)[owners]+gen.normal(size=len(term)),0.,5.)
        for response in (y,np.zeros_like(y)):
            data=primary.distributions((0,'test',owners,response,x[:,1:]),120)
            def fun(beta):
                return reference.integrate(beta,x,data)[0]
            check=np.stack([(fun(b+h)-fun(b-h))/2e-5 for h in 1e-5*np.eye(3)],axis=1)
            a=primary.tobit.integrate(b,x,data)
            other=alt.evaluate(data[0],.125*term,response,x@b[:-1],sd,grid,lw)
            for values,each,spread in [a,other]:
                np.testing.assert_allclose(values,fun(b),atol=1e-8,rtol=1e-10)
                analytic=np.c_[np.add.reduceat(x*each[:,None],data[0][:-1],axis=0),spread]
                np.testing.assert_allclose(analytic,check,atol=2.e-6,rtol=1e-6)


def test_diary_refinement_never_accepts_an_unverified_exit(monkeypatch):
    from runners.drive.cards import week16_person_2 as primary
    from scipy.optimize import OptimizeResult
    real=primary.minimize
    def objective(p):
        return float(p@p),2*p
    def stopped(fn,x,jac,**config):
        if jac=='3-point':
            return real(fn,x,jac=jac,**config)
        val,g=fn(x)
        return OptimizeResult(x=x,fun=val,jac=g,success=True,message='ftol',status=0)
    monkeypatch.setattr(primary,'minimize',stopped)
    initial=np.array([.1,.2])
    np.testing.assert_allclose(primary.stationary(objective,initial),0.,atol=1e-6)
    with pytest.raises(ValueError,match='Unresolved diary'):
        primary.stationary(lambda p:(float(p@p),np.ones_like(p)),initial)
    with pytest.raises(ValueError,match='Nonfinite initial'):
        primary.stationary(lambda p:(np.nan,p),initial)
    count=iter([1.,2.])
    with pytest.raises(ValueError,match='Nonrepeatable'):
        primary.stationary(lambda p:(next(count),2*p),initial)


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


def test_speech2_roster_refresh_preserves_issued_decisions_without_writes(monkeypatch):
    from tools import week16_pairs as pairs
    one='PERSON-1'
    two='PERSON-2'
    mock={k:dict(qualified=True) for k in holm.BANKS}
    for k in (one,two):
        mock[k]=mock['CHECK16-'+k]=audit.record(
            30,dict(scheduled_keys=0,people=30),'fixture',dict(point=0.,lo=-1.,hi=1.),1000)
    mock[reg.HOLM]=dict(rows=[dict(unit=k,parity=True,adjusted=1.,word='against')
                             for k in holm.FAMILY])
    monkeypatch.setattr(holm,'run',lambda:mock[reg.HOLM])
    monkeypatch.setattr(pairs,'save_projection',lambda *args:pytest.fail('Read-only refresh wrote a report'))
    issued=pairs.file_pairs(set(mock),lambda k:dict(data=mock[k]),{},write=False)
    assert issued[one].endswith('Against.')
    assert 'No scheduled lag can be verified.' in issued[two]
    assert issued[two].endswith('The test stays at one.')


def test_speech3_native_checks_and_repeated_people():
    from runners.drive.cards import week16_speech_3 as m
    assert m.fixture('SPEECH-3')['decision'] is False
    labels=['a','b','b','c']
    a=m.mix.split('0057',labels)
    assert a[1]==a[2]
    x=np.arange(36.).reshape(12,3)
    v=m.mix.bootstrap('scene',x)
    assert v.shape==(2000,3)
    np.testing.assert_allclose(m.mix.bootstrap('scene',x+1)-v,1)
    with pytest.raises(ValueError):
        m.mix.Sample(x,np.ones(len(x)),[3,9,1])


def test_speech3_agrees_with_direct_censored_likelihood():
    from scipy.integrate import quad
    from scipy.special import ndtr
    from runners.drive.cards import week16_speech_mixture as m
    x=np.array([[1.,.5],[1.,.8],[1.,.3]])
    y=np.array([0.,2.,3.])
    data=m.Sample(x,y,np.array([3]))
    s=1.4
    b=.42
    beta=np.array([.4,.7])
    p=np.r_[beta/s,-np.log(s),np.log(b/s)]
    def normal(t):
        return np.exp(-.5*t*t)/np.sqrt(2*np.pi)
    def probability(z):
        e=(y-x@beta-b*z)/s
        return normal(z)*ndtr(e[0])*np.prod(normal(e[1:])/s)
    expected=np.log(quad(probability,-10,10)[0])
    assert m.Sample(x,y,[3]).evaluate(p)[0][0]==pytest.approx(expected,abs=1e-7)
    np.testing.assert_allclose(m.slopes(p),beta[1:])
    assert all(np.isfinite(v.x).all() and np.all(v.y>=0) for v in m.worlds(data,'constructed',0))


def test_speech3_held_fold_is_excluded_from_every_fit():
    from runners.drive.cards import week16_speech_mixture as m
    rng=np.random.default_rng(451)
    n=np.full(80,8)
    fold=np.arange(len(n))%5
    x=np.column_stack([np.ones(n.sum()),rng.normal(size=(n.sum(),4))])
    y=np.maximum(0.,x[:,1]+.6*x[:,3]+np.repeat(rng.normal(size=len(n)),n)+rng.normal(size=len(x)))
    data=m.Sample(x,y,n)
    models=m.train_models(data,fold)
    gains=m.score(data,fold,models)
    assert gains.shape==(len(n),3) and gains[:,0].mean()>0
    y[np.repeat(fold==0,n)]+=4
    for cols,coef in models[0]:
        np.testing.assert_array_equal(m.fit(m.Sample(x,y,n).subset(fold!=0,cols)),coef)


def test_speech3_structural_skip_and_paired_comment_rules():
    import pandas as pd
    from runners.drive.cards import week16_speech_3 as m
    t=pd.DataFrame({c:[3,3,3,3] for c in m.diary_columns('0056')})
    t['id']=[1,1,2,2]
    t['interaction']=[1,2,1,2]
    t.loc[t.interaction==1,['intellectual','concentrated','overwhelmed']]=np.nan
    social,keys=m.assign(t,'int_',np.array([1,2]),'0056')
    assert social.x.shape==(2,5) and 'task scanning' not in keys
    with pytest.raises(ValueError,match='Unsupported route'):
        m.assign(t,'int_',np.array([1,2]),'0056',True)
    t.loc[1,'overwhelmed']=np.nan
    with pytest.raises(ValueError,match='missing data'):
        m.assign(t,'occup_',np.array([1,2]),'0056',True)
    votes=pd.DataFrame(dict(id=[1,1],rater_id=[3,3],nervousness=[0,1],fear=[0,1]))
    with pytest.raises(ValueError,match='Duplicate'):
        m.votes(votes,'fear')


def test_speech3_report_rejects_leaks_missing_cells_and_claims():
    from tools import week16_return as ret
    test=[0.,-.3,.3]
    rows=[dict(panel=t,term=k,people=n,obs=o,estimate=test,noise=test,gaussian=test)
          for t,k,n,o in ret.anxiety_grid()]
    rows+=[dict(panel='GoEmotions',term=m+' '+k,people=40,obs=1532,estimate=test)
           for k in ('fear','sadness or grief','anger or annoyance','curiosity or confusion')
           for m in ('Dirichlet','raw')]
    raw=dict(qualified=False,retain=False,sample=2000,rows=rows)
    released=ret.anxiety_projection(raw)
    assert len(released)==203 and sum(r['reading']=='control' for r in released)==130
    for altered in [dict(raw,rows=rows[:-1]),dict(raw,retain=True),
                    dict(raw,rows=[dict(rows[0],private='key'),*rows[1:]]),
                    dict(raw,rows=[*rows[:-1],dict(rows[-1],people=10)])]:
        with pytest.raises(ValueError):
            ret.anxiety_projection(altered)


def test_candor_components_precede_repeat_filter():
    import pandas as pd
    from runners.drive.cards import week16_candor_support as c
    rows=[]
    for call,(a,b) in enumerate([('b','a'),('c','d'),('b','d'),('z','y')]):
        rows.extend([(str(call),a,b),(str(call),b,a)])
    frame=pd.DataFrame(rows,columns=c.COLUMNS)
    group,fold=c.split(frame)
    assert group.tolist()==['a']*6+['y']*2 and fold.iloc[:6].nunique()==1
    assert c.split(frame.iloc[::-1])[1].sort_index().equals(fold)
    assert not any(c.screen(frame).values())
    for bad in (frame.iloc[:-1],frame.assign(partner_id='a'),pd.concat([frame,frame])):
        with pytest.raises(ValueError):
            c.split(bad)


def test_wash2b_centered_profile_resampling():
    from runners.drive.cards import week16_wash_2b as m
    k=np.array([4,2,3,5,2,4,7,3]*2)
    r=np.random.default_rng(8).uniform(-.8,.8,len(k))
    estimate,slope=m.profile(m.combine(k,r[None]),.35)
    np.testing.assert_allclose([estimate[0],slope[0]],m.direct(k,r,.35),rtol=1e-10)
    weights=np.array([[1]*16,[2,0]*8])
    actual=m.slope(k,r,weights)
    for result,draw in zip(actual,weights):
        ref=m.slope(np.repeat(k,draw),np.repeat(r,draw)[None,:])
        np.testing.assert_allclose(result,ref[0],atol=1e-7)
    assert m.fixture('WASH-2b')['oracle']


def test_wash2b_days_are_exposures():
    import pandas as pd
    from runners.drive.cards import week16_wash_2b as m
    t=pd.DataFrame(dict(oc_id=[1]*6,date=[1,1,2,2,3,3],block=[1]*6,
                        pill=[0,0,1,1,np.nan,np.nan],assay=[2,2,3,3,1,1],
                        manip=['a','b']*3,rating=[1,5,1,2,1,2]))
    out=m.days(t,['assay'])
    assert len(out)==1 and out.loc[(1,1),'pooled']==3
    for x in (4.,np.nan):
        with pytest.raises(ValueError,match='Conflicting visit'):
            m.days(t.assign(assay=[2,x,3,3,1,1]),['assay'])


def test_wash2b_person_floor_and_controls():
    import pandas as pd
    from runners.drive.cards import week16_wash_2b as m
    rng=np.random.default_rng(5)
    idx=pd.MultiIndex.from_product([range(24),range(4)])
    x,y=rng.normal(size=(2,len(idx)))
    v=pd.DataFrame(dict(x=x,y=y+.6*x),index=idx)
    assert m.contrast(v.iloc[:40],'x','y','fixture')==dict(held=True)
    result=m.contrast(v,'x','y','fixture')
    assert result['people']==result['three']['people']==24 and result['dates']==96
    assert set(result['controls'])=={'gaussian','noise'}
    assert result['correlation'][0]>0 and result['slope'][0]>0
    assert 'three' not in m.contrast(v.iloc[:-2],'x','y','fixture')


def test_wash2b_projection_rejects_extra_fields_small_complements_and_reversal():
    from runners.drive.cards import week16_wash_2b as m
    pair=dict(correlation=[.1,-.1,.2],slope=[.05,-.2,.3])
    diag=dict(gaussian=pair,noise=pair)
    subset=dict(people=11,dates=33,correlation=[.15,-.05,.25])
    rows=[dict(source=src,target=target,assay=h,people=22,dates=55,three=subset,controls=diag,**pair)
          for src,v in m.LAYOUT.items() for target in ('pooled',*v[-1]) for h in m.ASSAYS]
    raw=dict(rows=rows,qualified=False,retain=False,sample=2000)
    table=output.wash2b_projection(raw)
    assert len(table)==261 and sum(x['reading']=='control' for x in table)==144
    assert len({x['quantity'] for x in table})==len(table)
    assert sum('absolute endpoint' in x['quantity'] and x['estimate']==.2 for x in table)==9
    for edit in (dict(private='never'),dict(people=10),dict(three=dict(subset,people=12,dates=35)),
                 dict(three=dict(subset,people=10)),dict(correlation=[np.nan,0,.2]),dict(controls={})):
        with pytest.raises(ValueError):
            output.wash2b_projection(dict(raw,rows=[dict(rows[0],**edit),*rows[1:]]))
    for altered in (dict(raw,qualified=True),dict(raw,retain=True),dict(raw,rows=rows[:-1])):
        with pytest.raises(ValueError):
            output.wash2b_projection(altered)


def test_candor_source_status_never_reads_acoustics_or_assumes_label_order(tmp_path,monkeypatch):
    from runners.drive.cards import week16_candor_support as c
    catalogue=[]
    def add(rel,content):
        p=tmp_path/rel
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_bytes(content)
        return c.filehash(p)
    pins={}
    for k in ('clock','survey','speech'):
        rel=c.KEY+'/processed/'+k
        h=add(rel,b'demo')
        pins[k]=(k,4,h)
        catalogue.append(dict(path=rel,sha256=h,bytes=4))
    for path in c.FEATURES:
        rel=c.KEY+'/'+path
        add(rel,b'a'*256)
        catalogue.append(dict(path=rel,bytes=256))
    old=add(c.ATTENTION+'/RETURN.md',b'labels only')
    monkeypatch.setattr(c,'OLD_RETURN',old)
    budget=c.gate.ReadBudget
    monkeypatch.setattr(c.gate,'ReadBudget',lambda root:budget(root,maximum=128))
    def check():
        return c.dependencies(tmp_path,dict(local_files=catalogue),{},pins)
    status=check()
    assert status['attention_key_pending'] and status['oversize_all'] and not status['acoustic_reads']
    add(c.ATTENTION+'/NEW.md',b'changed')
    assert not check()['attention_key_pending']
    add(c.KEY+'/processed/clock',b'fake')
    with pytest.raises(ValueError,match='timing or survey'):
        check()


def test_candor_roster_needs_current_proof(tmp_path,monkeypatch):
    import json
    monkeypatch.setattr(output.w,'STATE',tmp_path)
    path=tmp_path/'inspections'/'candor-input-status.json'
    path.parent.mkdir()
    assert output.candor_input_hold() is None
    pin=output.filehash(output.REPO/'runners/drive/cards/week16_candor_support.py')
    item=dict(source_check=pin,verified_trio=True,attention_key_pending=True,oversize_all=True,
              at='2026-12-23T08:21:39+00:00')
    path.write_text(json.dumps(item))
    assert output.candor_input_hold()==item['at']
    for changed in (dict(source_check='different'),dict(verified_trio=False),
                    dict(oversize_all=False),dict(attention_key_pending=False)):
        path.write_text(json.dumps(dict(item,**changed)))
        assert output.candor_input_hold() is None


def test_wash2c_support_and_calendar():
    import pandas as pd
    from runners.drive.cards import week16_wash_2c as m
    assert m.fixture(None)['case_release'] is False
    diary=pd.DataFrame(dict(id=[1]*4,date=['2023-02-01','2023-02-02','2023-02-04','2023-02-05'],
                            coffee=[0,1,0,1],positive_energy=[0,1,2,3],state_anxiety=[0,21,22,0],
                            hr_acrophase=[23,1,5,2],sleep_duration=[0,1,2,3],menstruation=[0]*4))
    ready=m.diary_panel(diary)
    np.testing.assert_allclose(ready['hr_acrophase drift'],[np.nan,2,np.nan,-3],equal_nan=True)
    assert ready.state_anxiety.notna().sum()==2 and ready.sleep_duration.notna().sum()==3
    assert ready.positive_energy.notna().all() and ready.coffee.notna().all()
    with pytest.raises(ValueError):
        m.diary_panel(pd.concat([diary,diary]))
    with pytest.raises(ValueError):
        m.diary_panel(diary.assign(state_anxiety=17))
    n=48
    raw=pd.DataFrame(dict(date=['01/01/01']*n,phase=1,beepno=[1]*n,resp_abort=0))
    with pytest.raises(ValueError):
        m.transitions(raw)


def test_wash2c_no_time_bridges_or_bad_assays():
    import pandas as pd
    from runners.drive.cards import week16_wash_2c as m
    stamps=pd.to_timedelta(np.arange(75),unit='s').astype(str).str.split().str[-1]
    data=pd.DataFrame(dict(time=stamps,day=1,ibi_s=np.tile([.75,.8,.85],25)))
    data.loc[34,'ibi_s']=np.nan
    delta=np.diff(data.ibi_s)
    assert np.isclose(m.log_rmssd(data,0.,90.),np.log(np.sqrt(np.nanmean(delta**2))))
    assert np.isnan(m.log_rmssd(data.iloc[::-1],0.,90.))
    assert np.isnan(m.log_rmssd(data,0.,20.))
    samples=pd.DataFrame({'SAMPLES':['before sleep','wake up'],'Cortisol NORM':[1,0],'Melatonin NORM':[1,1]})
    assert np.isnan(m.ratios(samples)).all()


def test_wash2c_random_changes_and_stationary_draws():
    from scipy.optimize import minimize_scalar
    from runners.drive.cards import week16_wash_2c as m
    g=np.random.default_rng(123)
    x=g.normal(size=48)
    y=1.2+.4*x+.3*g.normal(size=48)+x*g.normal(size=48)
    design=np.column_stack([np.ones(len(x)),x])
    def direct(v,coef=False):
        mat=np.diag(1+v*x**2)
        normal=design.T@np.linalg.solve(mat,design)
        beta=np.linalg.solve(normal,design.T@np.linalg.solve(mat,y))
        if coef:
            return beta[1]
        residual=y-design@beta
        return ((len(x)-2)*np.log(residual@np.linalg.solve(mat,residual)/(len(x)-2))+
                np.linalg.slogdet(mat)[1]+np.linalg.slogdet(normal)[1])
    fit=minimize_scalar(direct,bounds=(0.,1e4),method='bounded')
    assert fit.success
    actual=m.pair_scores(x[None],y[None],'slope')[0]
    assert abs(actual-direct(fit.x,True))<1.e-6
    # A near-zero change with no error anchors the common intercept. The two
    # symmetric pairs have larger errors at the larger changes.
    cx=np.tile([-.01,.01,-1,1,-5,5],8)
    cy=1+.3*cx+np.repeat([-1,1],24)*cx
    cy[np.abs(cx)<.1]=1+.3*cx[np.abs(cx)<.1]
    cy[abs(cx)>3]+=.07*cx[abs(cx)>3]
    a=np.column_stack([np.ones(len(cx)),cx])
    reference=np.linalg.lstsq(a/abs(cx[:,None]),cy/abs(cx),rcond=None)[0][1]
    assert abs(reference-np.linalg.lstsq(a,cy,rcond=None)[0][1])>.02
    assert np.isclose(m.pair_scores(cx[None],cy[None],'slope')[0],reference)
    check=m.paired(x,y,'test','slope')
    assert abs(check['estimate'][0]-actual)<1.e-7
    assert set(check)=={'estimate','gaussian','noise'}
    x[0]=np.nan
    mask=np.isfinite(x)
    p=np.polyfit(x[mask],y[mask],1)
    lam,nu=m.dynamics(x,y)
    np.testing.assert_allclose([lam,nu],[1-p[0],np.sum((y[mask]-np.polyval(p,x[mask]))**2)/(mask.sum()-2)])
    ix=np.column_stack(list(m.stationary(100,g,2000)))
    assert ix.shape==(2000,100)
    assert .94<np.mean((np.diff(ix,axis=1)%100)==1)<.96


def test_wash2c_projection_enforces_custody_and_common_support():
    from runners.drive.cards import week16_wash_2c as m
    rival=dict(correlation=[.1,-.1,.3],slope=[.2,-.2,.4])
    live=dict(people=17,dates=52,controls=dict(gaussian=rival,noise=rival),**rival)
    diary=[dict(source='diary',target=y,exposure=x,**(live if y==m.RATINGS[0] else dict(held=True)))
           for y in m.RATINGS for x in m.EXPOSURES]
    lab=[dict(source='mmash',target=k,people=19,estimate=[.05,-.1,.2],
              gaussian=[.1,-.2,.3],noise=[.2,0,.25]) for k in m.MM]
    raw=dict(sample=2000,rows=diary+lab,limit='allowed',qualified=False,retain=False)
    released,held=output.wash2c_projection(raw)
    assert len(released)==45 and len(held)==5
    assert len({r['quantity'] for r in released})==len(released)
    for edit in (dict(people=10),dict(people=17),dict(estimate=[np.inf,0,.5]),
                 dict(private='never'),dict(source='local')):
        bad=dict(raw,rows=raw['rows'][:-1]+[dict(lab[-1],**edit)])
        with pytest.raises(ValueError):
            output.wash2c_projection(bad)
    for bad in (dict(raw,private={}),dict(raw,retain=True),dict(raw,rows=raw['rows'][:-1])):
        with pytest.raises(ValueError):
            output.wash2c_projection(bad)


def test_r46_release_projection():
    from copy import deepcopy
    from importlib import import_module
    from tools import week16_r46_reports as reports
    from runners.drive.cards import week16 as roster

    assert set(roster.WHILE_CANDOR)==set(reports.TEXT)==set(reports.CELLS)
    for unit in roster.WHILE_CANDOR:
        op=import_module('runners.drive.cards.week16_'+unit.lower().replace('-','_'))
        check=dict(panels=200,grid=[0,.1,.25,.5,1.,2.],recovery=[6,22,85,154,161,199],null=6,s_min=1.)
        panels={k:check.copy() for k in reports.CELLS[unit]}
        rows=[dict(label=k,estimate=.5,lower=.4,upper=.6,clusters=11,observations=22) for k in op.LABELS]
        data=dict(rows=rows,panels=panels,retain=False,sample=2000,limit=op.LIMIT)
        result=reports.project(op,data)
        assert len(result)==len(rows)+2*len(panels)-(2 if unit=='REPAIR-cheng' else 0)
        assert not any('trust_score' in r['quantity'] for r in result)
        assert all(r['size']>=11 for r in result)
        if unit=='ROOM-habermas':
            assert [r['unit'] for r in result[:8]]==['rooms']*4+['people']*4
        for change in (dict(clusters=10),dict(raw='text'),dict(estimate=np.inf),
                       dict(label='unapproved'),dict(lower=1.1)):
            with pytest.raises(ValueError):
                reports.project(op,dict(data,rows=[dict(rows[0],**change),*rows[1:]]))
        broken=deepcopy(data)
        next(iter(broken['panels'].values()))['s_min']=.5
        for bad in (dict(data,raw=[]),dict(data,retain=True),dict(data,rows=rows[:-1]),broken):
            with pytest.raises(ValueError):
                reports.project(op,bad)
