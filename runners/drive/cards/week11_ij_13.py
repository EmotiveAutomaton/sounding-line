"""AQ13. Replication and stability checks after the exact replay.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: A fading scalar null can also give a negative
anger difference. The alternative goes below the absent floor. The direction of failure is as follows.
omitting sudden onsets inflates apparent typed friction.
Verdict bands per arm, exhaustive: test the paired legs, then far side and separation
where specified. Missed requires a recovered size. Boundaries remain unresolved
unless a later rule applies. No reading on 0057 or stability subsets.
"""
from runners.stage14.common import atomic
from . import week11_ij as ij,week11_r44_aq13 as a,week11_ih_diary as di,week11_lat2_controls as ctl
from .week11_r44_common import check,op

def design(unit):
    tag=ij.key(unit)
    if tag.endswith('0057') and tag!='AQ13-table-0057':raise ValueError('Gap below 3000')
    needs=['AQ13-replay-0057']
    if tag.endswith('0056'):
        needs+=['AQ13-cal-0056','AQ13-bind-0056']
        if tag.split('-')[1] not in ('anger','cross'):needs+=['AQ13-anger-0056','AQ13-cross-0056']
    return ij.design_for(unit,'Wave 1 answered interactions and paired contrasts',di.pins(tag.endswith('0056')),needs,[a,a.old,di,ctl],peak=3.1)

def read_word(z,bounds,joint):
    if joint:
        e=z['joint'][a.Q2]
        b=bounds['Q2d']
        if (z['results'][a.A][a.Q2]['difference']['hi']<0 and z['results'][a.S][a.Q2]['difference']['lo']>0
                and e['est']<b['floor']):return 'opposite legs'
    else:
        e=z['results'][a.A][a.Q1]['difference']
        b=bounds['Q1']
        if e['hi']<0 and e['est']<b['floor']:return 'met'
    if e['lo']>0 and e['est']>b['ceiling']:return 'far side'
    if joint and e['hi']<0 and e['est']<b['floor']:return 'apart'
    return 'missed' if b['m'] is not None and e['lo']>b['m'] else 'could not say'

def fixture():
    b={'Q1':dict(floor=-.2,ceiling=.2,m=None)}
    e=dict(est=-.2,lo=-.3,hi=-.1)
    z={'results':{a.A:{a.Q1:{'difference':e}}}}
    assert read_word(z,b,False)=='could not say'
    e['est']=-.21
    assert read_word(z,b,False)=='met'
    b['Q2d']=b['Q1']
    z['results'][a.A][a.Q2]={'difference':e}
    z['results'][a.S]={a.Q2:{'difference':{'lo':.1}}}
    z['joint']={a.Q2:e}
    assert read_word(z,b,True)=='opposite legs'
    return dict(strict_floor=True,legs_before_apart=True,whole_people=ctl.fixture())

def run(unit,d,mode):
    tag=ij.key(unit)
    part=tag.split('-')[1]
    f,x,F,feelings=a.load(tag[-4:])
    operator=op('pairs')
    def compare(t,keys,cut,legs,n):
        return a.compare(operator,a.split(t,keys,cut,F),legs,n,
           lambda j:atomic(d/'METER.json',dict(feeling=keys[0],joint=len(keys)>1,draw=j)))
    if part=='table':
        di.check_prior(x)
        legs={**{'src_'+k:{'src_'+k:1} for k in a.old.SHORT},**a.C}
        out={'floor_shares':{k:f[k].dropna().eq(1).mean() for k in F+feelings}}
        for k in feelings:
            n=200 if k in [a.A,a.S,'int_excluded','int_lonely','int_resentful','int_sad'] else 0
            out[k]=compare(x,[k],'all',legs,n)
            if not n:
                for v in out[k]['results'][k].values():
                    for p in ['forward','mirror']:v[p]={'est':v[p]['est']}
        ij.finish(d,unit,out,'exploratory')
        return
    bounds=ij.cells('AQ13-cal-0056')['bounds']
    out={}
    halves=ctl.halves(x.id.astype(str))
    for label,frame in ([('half0',x[halves==0]),('half1',x[halves==1])] if part=='halves' else [(part,x)]):
        cut=part if part in ('clean','other') else 'all'
        v=out[label]={}
        if part!='cross':v['anger']=compare(frame,[a.A],cut,{a.Q1:a.C[a.Q1]},200)
        if part!='anger':v['cross']=compare(frame,[a.A,a.S],cut,{a.Q2:a.C[a.Q2]},200)
    word=read_word(out[part][part],bounds,part=='cross') if part in ('anger','cross') else 'description'
    ij.finish(d,unit,out,word,bounds=bounds)
