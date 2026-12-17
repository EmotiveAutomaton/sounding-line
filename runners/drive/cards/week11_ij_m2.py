"""AQ10. Calibrate the simple day fits before the company reading.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: The null includes persistent settings that push
both the rating and the next report, the alternative moves the next report via
each feeling's own residual. The direction of failure is as follows. omitted slot controls can
inflate crossings, and two ratings in a fit can reverse the weaker one.
Verdict bands per arm, exhaustive: reject a favourable interpretation at two alarms
in any absent cell. Report the first plant reaching sixteen. Count both ways
before the shuffle screen. No shuffle on made diaries.
"""
from collections import Counter
import numpy as np
from scipy.special import expit,logit
from runners.stage14.common import atomic
from . import week11_ij as ij,week11_ih_diary as di,week11_ij_count as ct
from .week11_r44_common import check,op

NULLS='nothing present typed_days shame_alone schedule earlier sticks less more lasts usual reverse skips skips_less'.split()
PLANTS='r10 r20 r30 r20_days r20_schedule r20_usual r20_less'.split()
WORDS=['regulates','persists','one signed','neither','both ways in time','could not say']
FEEL=[ct.L,ct.S]

class VoidFit(ValueError):
    """The registered operator declined this cell. Preserve the original seed."""

def design(unit):
    if ij.key(unit)!='AQ10-cal-company' or not ij.cells('AQ10-count')['opens']:raise ValueError(unit)
    return ij.design_for(unit,'Made same-day triples using the answered counts and margins',
                         di.pins(False),['AQ10-count'],[ct,di],cap=36000,peak=3.0)

def indicators(values,minimum=0):
    key,nums=np.unique(values,return_counts=True)
    use=key[(nums>=minimum*len(values))&(key!=key[nums.argmax()])]
    return (np.asarray(values)[:,None]==use).astype(float)

def held(slot,kind,partner):
    return np.column_stack((indicators(slot),indicators(kind),indicators(partner,.02)))

def fit(operator,feeling,prev,nxt,x,days,persons,shuffle=0):
    out={}
    for direction,y,cov,k in [('forward',nxt,prev,'before'),('backward',prev,nxt,'next')]:
        names=['feeling',k]+['hold'+str(i) for i in range(x.shape[1])]
        z=operator.run(y,np.column_stack((feeling,cov,x)),days,cluster=persons,
            x_names=names,linear=False,n_shuffle=shuffle if direction=='forward' else 0,seed=0)
        if z['void']:raise VoidFit(direction+' '+z['reason'])
        out[direction]={**z['coef']['feeling'],'counts':z['counts']}
        if direction=='forward' and shuffle:out['shuffles']=z['shuffle']['feeling']
    f,b=out['forward'],out['backward']
    est=f['est']-b['est']
    se=np.hypot(f['se'],b['se'])
    out['difference']=dict(est=est,lo=est-1.96*se,hi=est+1.96*se,se=se)
    return out

def sign(v):
    return 1 if v['lo']>0 else -1 if v['hi']<0 else 0

def word(v):
    f=[sign(k['forward']) for k in v]
    b=[sign(k['backward']) for k in v]
    if 0 in f:return 'neither'
    if f[0]==f[1]:return 'one signed'
    if any(k.get('shuffles',0)>10 for k in v):return 'could not say'
    if f==b:return 'both ways in time'
    return 'regulates' if f[0]>0 else 'persists'

def level(values,floor):
    return 1+np.searchsorted(np.quantile(values,np.linspace(floor,1,6)[:-1]),values)

def generate(r,cell,sizes,owners,shape):
    D=len(sizes)
    days=np.repeat(np.arange(D),sizes)
    P=int(max(owners))+1
    n=len(days)
    ids=owners[days]
    j=np.arange(n)-np.repeat(np.cumsum(sizes)-sizes,sizes)
    positions=[np.flatnonzero(j==t) for t in range(max(sizes))]
    normal=r.standard_normal
    def ar(rho):
        v=normal(n)
        for pos in positions[1:]:v[pos]=rho*v[pos-1]+np.sqrt(1-rho*rho)*v[pos]
        return v
    def marginal(k,ordered=False):
        levels=shape['levels'][k]['levels']
        values=r.choice([v['level'] for v in levels],n,p=[v['share'] for v in levels])
        if ordered:
            order=np.lexsort((values,days))
            return values[order]
        return values
    slot=marginal('band',True)
    g=ar(.5) if cell=='lasts' else normal(n)
    daily=.8*normal(D)[days]
    own=normal((n,2))
    y=1.5*normal((P,2))[ids]+g[:,None]*[.8,.6]+.5*normal((n,1))+own
    logodds=.7*normal(P)[ids]+daily
    carry=np.zeros(n)
    if cell in ('typed_days','shame_alone','r20_days'):
        y+=daily[:,None]*[-.5,-.5 if cell=='shame_alone' else .5]
    if cell in ('schedule','r20_schedule'):
        schedule=np.array([-.9,-.6,-.3,.3,.6,.9])
        logodds+=schedule[np.minimum(5,6*j//sizes[days])]
        y+=schedule[np.minimum(5,6*(j+1)//sizes[days]),None]*[.5,-.5]
    if cell in ('usual','reverse','r20_usual'):
        u=ar(.7)
        logodds+=.8*u
        y+=u[:,None]*([.5,-.5] if cell=='reverse' else [-.5,.5])
    if cell in ('less','more','lasts','skips_less','r20_less'):
        carry+=(.3 if cell=='more' else -.3)*g
    if cell.startswith('r') and cell!='reverse':
        carry+=float(cell[1:3])/100*(own[:,0]-own[:,1])
    if cell=='two_states':
        h=normal(n)
        y+=h[:,None]*[.8,-.8]
        carry+=.3*h
    logodds[j>0]+=carry[np.flatnonzero(j>0)-1]
    inertia=1.5 if cell=='sticks' else .8
    # Tune the intercept on the expected Markov occupancy, without seeing a fitted coefficient.
    base=logit(shape['company_share'])
    avg=np.empty(n)
    for _ in range(6):
        down=expit(logodds+base-inertia)
        up=expit(logodds+base+inertia)
        pos=positions[0]
        avg[pos]=expit(logodds[pos]+base)
        for pos in positions[1:]:
            avg[pos]=down[pos]+avg[pos-1]*(up[pos]-down[pos])
        base+=.87*(logit(shape['company_share'])-logit(avg.mean()))
    chance=r.random(n)
    comp=np.zeros(n,dtype=int)
    for t,pos in enumerate(positions):
        comp[pos]=chance[pos]<expit(base+logodds[pos]+(inertia*(2*comp[pos-1]-1) if t else 0))
    if cell!='nothing':
        y[:,0]+=.8*(1-comp)
        y[:,1]+=.5*(1-comp if cell=='shame_alone' else comp)
    if cell=='earlier':
        i=np.flatnonzero(j>0)
        y[i,0]+=.4*(1-comp[i-1])
        y[i,1]+=.3*comp[i-1]
    ok=(comp==1)&(j>0)&(j+1<sizes[days])
    if cell.startswith('skips'):
        answered=r.random(n)<expit(1-.5*g-.5*comp)
        ok&=answered&np.roll(answered,1)&np.roll(answered,-1)
    i=np.flatnonzero(ok)
    feelings=[level(y[i,k],shape['levels'][name]['levels'][0]['share']) for k,name in enumerate(FEEL)]
    controls=held(slot[i],marginal('type_interaction')[i],marginal('partner')[i])
    return feelings,comp[i-1],comp[i+1],controls,days[i],ids[i],comp.mean()

def fixture():
    one=dict(lo=.1,hi=.2)
    neg=dict(lo=-.2,hi=-.1)
    no=dict(lo=-.1,hi=.1)
    z=[dict(forward=one,backward=no,shuffles=10),dict(forward=neg,backward=no)]
    assert word(z)=='regulates'
    z[0]['shuffles']=11
    assert word(z)=='could not say'
    z[0]['shuffles']=0
    z[0]['backward'],z[1]['backward']=one,neg
    assert word(z)=='both ways in time'
    assert len(NULLS)==14 and len(PLANTS)==7
    margins={k:{'levels':[{'level':j,'share':.5} for j in (1,2)]}
             for k in [*FEEL,'type_interaction','partner','band']}
    sizes=np.full(600,6)
    f,b,y,h,days,person,share=generate(np.random.default_rng(3),'r30',sizes,
        np.repeat(np.arange(100),6),dict(company_share=.6,levels=margins))
    assert .54<share<.66 and len(y)==len(f[0])
    assert fit(op('pairs'),f[0],b,y,h,days,person)['forward']['est']>0
    try:fit(op('pairs'),f[0],b,np.zeros_like(y),h,days,person)
    except VoidFit:pass
    else:raise AssertionError('A constant answer cannot provide a fit')
    return dict(shuffle_boundary=True,both_directions=True,cells=22,planted=True,void_retained=True)

def stats(v):return dict(mean=np.mean(v),spread=np.std(v,ddof=1),low=min(v),high=max(v))

def run(unit,d,mode):
    f=ct.source('0057',FEEL)
    shape=ij.cells('AQ10-count')
    grouped=f.groupby(['id','day'],sort=False).size().reset_index(name='n')
    owners=grouped.id.factorize()[0]
    sizes=grouped.n.to_numpy(int)
    assert len(grouped)==shape['source_days'] and sum(sizes)==shape['prompts']
    operator=op('pairs')
    out={}
    for i,cell in enumerate(NULLS+PLANTS+['two_states']):
        bank=[]
        voids={}
        for j in range(20):
            seed=1000+20*i+j
            ratings,before,nxt,x,ds,people,share=generate(np.random.default_rng(seed),cell,sizes,owners,shape)
            try:z=[fit(operator,v,before,nxt,x,ds,people) for v in ratings]
            except VoidFit as error:
                voids[str(seed)]=str(error)
                continue
            bank.append(dict(word=word(z),rows=len(nxt),company_share=share,
                       entering_days=z[0]['forward']['counts']['strata_in_pairs'],
                       **{k+' '+side:r[side]['est'] for k,r in zip(FEEL,z) for side in ('forward','backward','difference')}))
            if j%4==3:atomic(d/'METER.json',dict(cell=i+1,draw=j+1,seed=seed))
        counts=Counter(m['word'] for m in bank)
        assert len(bank)+len(voids)==20
        out[cell]=dict(valid=len(bank),void_count=len(voids),void_seeds=voids,words={w:counts[w] for w in WORDS},
                       **{k:stats([m[k] for m in bank]) for k in (bank[0] if len(bank)>=2 else {}) if k!='word'})
    # No replacement diaries. A void cannot improve either gate.
    fail=[m for m in NULLS if out[m]['words']['regulates']+out[m]['void_count']>=2]
    size=next((s for s in (.1,.2,.3) if out['r'+str(int(100*s))]['words']['regulates']>=16),None)
    ij.finish(d,unit,dict(people=shape['source_people'],days=len(sizes),diaries=440,summaries=out,
        failed_cells=fail,size=size,null_alarms=sum(out[m]['words']['regulates'] for m in NULLS)),'calibration')
