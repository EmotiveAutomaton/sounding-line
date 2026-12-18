"""Independent whole-person replays of the three Week 6 diary contrasts.

DESIGN CHECK. LESSONS sections 2–5, CONTROLS section 1. Equal paired
responses must cancel. Changing only the first response must preserve the
signed log-odds contrast. A planted partial slope must have its known sign.
Compare the original point at three decimals in both directions. A changed
roster, singular fit or incomplete bootstrap stops the affected replay.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from runners.stage14.common import read,atomic,now
from . import week12 as w, week12_inventory as inv
from .week11_r44_common import summary

PLAY='S15-W6-LB4-0076-20261120'
FAIL='S15-W6-LD1-0056-20261120'
PRIDE='S15-W6-PRD1-20261121-c'
NAMES=(PLAY,FAIL,*(PRIDE+str(j) for j in range(1,4)))
STATUS=['status_'+x for x in ('admired','respected','criticised','ignored','upstaged','sidelined')]
ACT=['interaction_playful','stressed','interaction_pleasant']
FIELDS=['success','ashamed','sad']


def bind(bound):
    name,leg,fit,ref,pins,public,review=bound
    if leg not in ('replay','halves','early') or name not in NAMES or ref['name']!=fit['call']:
        raise ValueError('Wrong replay component')
    members={PLAY:['0076'],FAIL:['0056'],PRIDE+'1':['0056'],PRIDE+'2':['0057'],PRIDE+'3':['0056','0057']}[name]
    cells=read(public)['aggregate']['cells']
    entries=[]
    for code in members:
        tab,=[p for p in pins if p.name.startswith(code+'_') and p.suffix=='.tsv']
        plan,=[p for p in pins if p.name=='PLAN.json' and '-rows-'+code in p.parent.name]
        cfg=read(plan)['config']['panel_config']
        assert cfg['missing_tokens']==['','NA'] and pins[tab]==cfg['source_pin']['sha256']
        if name.startswith(PRIDE):
            old,=[p for p in pins if p.name=='ENGINE_RESULT.json' and p.parents[2].name.startswith('PRD1-'+code)]
            saved=read(old)
            assert saved['member']==code and saved['card']=='PRD1'
            sd=saved['metrics']['a/contrast']['bootstrap_sd']
            prior,=[c for c in cells if c['name']==code+' a/contrast']
        else:
            sd=1.
            prior=ref
        entries.append((tab,prior,sd))
    return entries


def design(bound):
    from . import week12_hard as hard
    items=bind(bound)
    name,_,fit,_,pins,public,review=bound
    return w.plan(fit['source'],pins,[hard.LIST],600 if name==PLAY else 3600*len(items),2.,
                  [Path(__file__),Path(inv.__file__),public,review])


def panel(tab,name,days=False):
    if name==PLAY:cols=ACT
    elif name==FAIL:cols=['interaction']+[k+'_'+s for k in ('int','occup') for s in FIELDS]
    else:cols=['interaction',*STATUS,'int_proud','int_enthusiastic']
    f=pd.read_csv(tab,sep='\t',usecols=['id',*cols]+(['day'] if days else []),dtype={'id':str},
                  keep_default_na=False,na_values=['','NA']).dropna(subset=['id'])
    if days:
        clock=f.pop('day')
    if name!=PLAY:
        f=f.dropna(subset=['interaction'])
        if not f.interaction.isin([1,2]).all():raise ValueError('Context code')
        if name==FAIL:
            f=f.copy()
            for c in FIELDS:f[c]=f['int_'+c].where(f.interaction.eq(1),f['occup_'+c])
            f=f[['id','interaction',*FIELDS]]
        else:f=f[f.interaction.eq(1)]
    good=f.dropna().copy()
    values=good.drop(columns='id').to_numpy(float)
    if not ((values>=1)&(values<=(5 if name==PLAY else 6))&(values%1==0)).all():
        raise ValueError('Scale')
    if days:
        good['day']=clock.loc[good.index]
        if not good.day.mod(1).eq(0).all():
            raise ValueError('Incomplete source clock')
    return good


def partial(g):
    if min(g.diagonal())<=0:raise ValueError('No variation')
    s=np.sqrt(g.diagonal())
    r=g/np.outer(s,s)
    return (r[0,1]-r[0,2]*r[1,2])/(1-r[1,2]**2)


def mle(x,y,weights,start):
    # Joint information from both sides of the likelihood, with an
    # orthogonal change of basis performed once per original design.
    b=start.copy()
    for _ in range(45):
        p=expit(x@b)
        score=x.T@(weights*(y-p))
        info=x.T@((weights*p*(1-p))[:,None]*x)
        step=np.linalg.solve(info,score)
        b+=step
        if np.max(abs(step))<1e-8:
            if not np.isfinite(b).all() or np.linalg.cond(info)>1e12:break
            return b
    raise ValueError('Unidentified or unconverged logit')


def paired(f,name):
    cols=['failure'] if name==FAIL else STATUS
    if name==FAIL:f=f.assign(failure=7-f.success)
    means=f.groupby('id')[cols].transform('mean').to_numpy(float)
    z=f[cols].to_numpy(float)-means
    # Keep deviations in raw units during fitting. The weighted RMS of the
    # selected deviation converts its coefficient to the registered scale.
    if name==FAIL:
        co=f.interaction.eq(1).to_numpy(float)
        x=np.column_stack([np.ones(len(f)),co,z[:,0],co*z[:,0],means[:,0]])
        y=f[['ashamed','sad']].to_numpy()>1
        target=3
    else:
        x=np.column_stack([np.ones(len(f)),z,means])
        y=f[['int_proud','int_enthusiastic']].to_numpy()>1
        target=1
    if np.linalg.matrix_rank(x)<x.shape[1]:raise ValueError('Design rank')
    orth,r=np.linalg.qr(x,mode='reduced')
    proj=np.linalg.inv(r)[target]
    seeds=[mle(orth,v,np.ones(len(f)),np.zeros(r.shape[0])) for v in y.T]
    def compute(weights=None):
        if weights is None:
            b=seeds
            scale=np.sqrt(np.mean(z[:,0]**2))
        else:
            b=[mle(orth,v,weights,s) for v,s in zip(y.T,seeds,strict=True)]
            scale=np.sqrt(np.average(z[:,0]**2,weights=weights))
        return float((proj@(b[0]-b[1]))*scale)
    return compute


def sample(f,name,rng,d,tag):
    keys,groups=np.unique(f.id.to_numpy(),return_inverse=True)
    n=len(keys)
    if name==PLAY:
        z=(f[ACT]-f.groupby('id')[ACT].transform('mean')).to_numpy(float)
        gram=np.zeros((n,3,3))
        np.add.at(gram,groups,z[:,:,None]*z[:,None,:])
        point=partial(gram.sum(axis=0))
        draws=[partial(gram[rng.integers(n,size=n)].sum(axis=0)) for _ in range(2000)]
    else:
        solve=paired(f,name)
        point=solve()
        draws=[]
        for i in range(2000):
            counts=np.bincount(rng.integers(n,size=n),minlength=n)
            draws.append(solve(counts[groups].astype(float)))
            if (i+1)%50==0:
                atomic(d/'REPLAY_PROGRESS.json',dict(at=now(),panel=tag,done=i+1,draws=2000))
    if not np.isfinite([point,*draws]).all():raise ValueError('Incomplete draw')
    return np.r_[point,draws]


def pool(bank,sd):
    sd=np.asarray(sd,float)
    if (sd<=0).any() or not np.isfinite(sd).all():raise ValueError('Bad pooling weights')
    return np.average(bank,axis=0,weights=sd**-2)


def split_groups(f,leg):
    if leg=='halves':
        from .week12_hard import half
        group=f.id.map(half)
    elif leg=='early':
        dates=f.groupby('id').day
        count=dates.transform('nunique')
        group=dates.rank(method='dense')>(count+1)//2
        f=f.loc[count>1]
        group=group.loc[f.index]
    else:
        raise ValueError('Unknown split')
    return [f.loc[group.eq(side)] for side in (0,1)]


def split_value(f,name):
    if name!=PLAY:
        return paired(f,name)()
    z=(f[ACT]-f.groupby('id')[ACT].transform('mean')).to_numpy(float)
    return partial(z.T@z)


def fixture():
    assert np.isclose(partial(np.array([[1.,-.1,.3],[-.1,1.,.5],[.3,.5,1.]])),-1/3)
    assert np.isclose(pool([0.,1.],[1.,2.]),.2)
    # Full-factorial binary responses, 1/4 at low, 3/4 at high in company.
    rows=[]
    for k in range(1,5):
        for context in (1,2):
            for side in (-1,1):
                for j in range(4):
                    rows.append((str(k),context,7-(k+1+side),1+int(j<(2+side if context==1 else 2)),1+int(j<2)))
    f=pd.DataFrame(rows,columns=['id','interaction',*FIELDS])
    fit=paired(f,FAIL)
    assert np.isclose(fit(),np.log(3)) and np.isclose(fit(np.ones(len(f))),np.log(3))
    assert abs(paired(f.assign(ashamed=f.sad),FAIL)())<1e-10
    rng=np.random.default_rng(93)
    f=pd.DataFrame(rng.integers(1,7,(800,6)),columns=STATUS)
    f['id']=np.repeat(np.arange(40),20)
    f['int_proud']=rng.integers(1,3,len(f))
    f['int_enthusiastic']=f.int_proud
    assert abs(paired(f,PRIDE+'1')())<1e-10
    time=pd.DataFrame(dict(id=['a']*4+['b'],day=[10,1,4,4,8]))
    left,right=split_groups(time,'early')
    assert sorted(left.day)==[1,4,4] and list(right.day)==[10]
    left,right=split_groups(time,'halves')
    assert len(left)+len(right)==len(time) and set(left.id).isdisjoint(right.id)
    return dict(partial=True,paired_null=True,log_three=True,fixed_weights=True,day_ties=True)


def run(bound,u,d,classify):
    name,leg,fit,ref,_,_,_=bound
    estimates=[];errors=[]
    sizes=np.zeros((2,2),int)
    for tab,prior,sd in bind(bound):
        f=panel(tab,name,leg=='early')
        if (f.id.nunique(),len(f))!=(prior['people'],prior['observations']):
            raise ValueError('Mismatched original sample')
        member=int(tab.name[:4])
        if leg=='replay':
            estimates.append(sample(f,name,np.random.default_rng([4518,member]),d,member))
        else:
            parts=split_groups(f,leg)
            estimates.append([split_value(p,name) for p in parts])
            sizes+=np.array([(p.id.nunique(),len(p)) for p in parts])
        errors.append(sd)
    values=pool(estimates,errors)
    design=dict(n=ref['people'],unit=ref.get('unit','people'),obs=ref.get('observations') or '')
    rows=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],**design)]
    if leg=='replay':
        rows.append(dict(label='Independent replay',val=values[0],iv=np.quantile(values[1:],[.025,.975]),**design))
    if name==PLAY:
        method='Within each person, center playfulness, stress and pleasantness. Derive the standardized partial slope of playfulness on stress holding pleasantness fixed.'
    elif name==FAIL:
        method='Fit two logistic regressions on the same reports. Compare the company interaction with within-person failure for shame versus sadness, controlling for mean failure. Occurrence means a rating above one.'
    else:
        method='Fit separate logistic regressions for pride and enthusiasm above one on six status ratings, with both within-person deviations and person means. Subtract the two standardized admiration slopes.'
        if len(errors)==2:method+=' Pool using the original fixed inverse-variance weights, resampling people independently in each diary.'
    if leg!='replay':
        if not np.isfinite(values).all():
            raise ValueError('Undefined split estimate')
        method=method.replace(', resampling people independently in each diary','')
        labels=('Person half zero','Person half one') if leg=='halves' else ('Earlier days','Later days')
        sides=[dict(label=label,val=v,n=int(n),obs=int(count),unit='diarists' if len(errors)==1 else 'diarist memberships')
               for label,v,(n,count) in zip(labels,values,sizes,strict=True)]
        basis=('Use the first SHA-256 byte of each original person key.' if leg=='halves' else
               'Keep people with at least two distinct complete-report days. Assign the middle day to the earlier part and keep all same-day reports together.')
        same=all(np.sign(v)==np.sign(ref['estimate']) for v in values)
        summary(d,u,source=fit['source'],sample='Original complete reports for '+ref['name']+'.',
                method=method,decision='sign kept' if same else 'sign changed',
                basis=basis+' Compare the two signs with the filed sign without a size threshold.',
                quantities=[rows[0],*sides],limit='These subsets share the original measures and selection. They cannot establish replication on another source.')
        return
    summary(d,u,source='Ryvkina (2023), OpenESM. '+fit['source'] if name!=PLAY else fit['source'],
            sample='Original complete reports for '+ref['name']+'.',
            method=method,decision='reproduces' if classify(values[0],ref['estimate'],False) else 'differs',
            basis='Only the point rounded to three decimal places decides agreement. The 95% interval uses 2,000 whole-person resamples.',
            quantities=rows,limit='These ratings share a prompt. Recomputing the same contrast on the same people gives no independent evidence of causality.')
