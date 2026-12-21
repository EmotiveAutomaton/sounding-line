"""Trait route accounting with a null-band calibration on the Round 44 maker.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3 and 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a simultaneous band should
call a route in at most 20 of 200 diaries. Under the alternative level, cue
exposure and trait-dependent slopes have separate planted effects. The failure
direction of a floor artifact is a spurious slope in the level-only bank.
Verdict bands per arm, exhaustive: hold if any required recovery is below
160 or false calls exceed 20 or recovery does not rise. Otherwise describe.
"""
from pathlib import Path
import os, importlib.util
import numpy as np
from runners.stage14.common import atomic,now
from .week15 import RAW,DESIGN,read,filehash,report,require,rng,freeze,result
from . import week15_bind as b

REF=RAW.parent/'drive-week11-20261209'
PAPER=REF/'U11-cal-A/execute_SUMMARY.json'
SOURCE=REF/'U10-qualify/bundle/pf_arrow.py'
NAMES=('NOTHING','LEVEL_1','XLEVEL_0.3','GENERAL_0.3','OWN_0.1','OWN_0.2','OWN_0.3')
ROUTES=('exposure','slope','level')

def inputs(u):
    pins={PAPER:None,PAPER.parent/'pf_arrow.txt':read(PAPER)['table_sha256'],SOURCE:None,
          SOURCE.parent/'ops/op_pairs.py':None,DESIGN/'PLACE.md':None,Path(b.__file__):None}
    if u=='ARROW-place':
        pins.update(b.inputs(b.A))
    return pins

def panel(x,y,p):
    # Per-person sufficient statistics of the centered first-stage fit.
    y=np.asarray(y).reshape(len(x),-1)
    rows=np.column_stack([x,y])
    i,n=np.unique(p,return_index=True,return_counts=True)[1:]
    require(np.all(i==np.r_[0,n.cumsum()[:-1]]),'Group order')
    mu=np.add.reduceat(rows,i,axis=0)/n[:,None]
    dev=rows-np.repeat(mu,n,axis=0)
    xy=np.add.reduceat(dev[:,:x.shape[1],None]*dev[:,None,:],i,axis=0)
    return mu,xy.reshape(len(i),-1)

def route(stats,t,w=None):
    mu,flat=stats
    k=flat.shape[1]//mu.shape[1]
    t=np.asarray(t)
    if w is None:w=np.ones(len(t))
    n=w.sum()
    t=t-w@t/n
    t=t/np.sqrt(w@(t*t)/(n-1))
    c=np.stack([w,w*t,w*t*t])@flat
    a,b,d=c.reshape(3,k,mu.shape[1])
    fit=np.linalg.solve(np.block([[a[:,:k],b[:,:k]],[b[:,:k],d[:,:k]]]),np.vstack((a[:,k:],b[:,k:])))
    slopes=(w*t)@mu/(n-1)
    E=slopes[:k]@fit[:k]
    S=((w*t*t)@mu[:,:k])@fit[k:]/(n-1)
    total=slopes[k:]
    return np.array([E,S,total-E-S,total])

def fixture(u):
    gen=np.random.default_rng(15)
    t=np.linspace(-1,1,120)
    ids=np.repeat(np.arange(len(t)),8)
    x=gen.normal(size=(960,3))+1
    y=x[:,0]+x[:,2]*t[ids]+3*t[ids]
    a=route(panel(x,y,ids),t)
    require(np.allclose(a[:3].sum(0),a[3]) and abs(a[2,0]-3*t.std(ddof=1))<1e-9,'Route algebra')
    return dict(restored=True,level=True)

def maker():
    for k in list(os.environ):
        if k.startswith('PF_'):del os.environ[k]
    os.environ.update({'PF_'+k:str(v) for k,v in read(PAPER)['settings'].items()})
    spec=importlib.util.spec_from_file_location('w15_original_arrow',SOURCE)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    require(m.P==2190 and m.SHAPES==['open'],'Original maker')
    return m

def bank(d):
    m=maker()
    xc=m.x_cuts()
    yc=m.y_cuts(1,'open',0,'logistic',xc)
    values=[]
    for name in NAMES:
        ci=next(i for i,c in enumerate(m.CELLS) if c[0]==name)
        worlds=[]
        for r in range(200):
            y,X,p,t=m.make_world(1,ci,r,m.CELLS[ci],xc,yc)
            ok=np.isfinite(t)
            first=np.unique(p[ok],return_index=True)[1]
            a=route(panel(X[ok],y[ok],p[ok]),t[ok][first])
            worlds.append(a[:3,0].tolist())
            if (r+1)%10==0:
                freeze(d/f'{name}-{r+1}.json',dict(cell=name,stop=r+1,values=worlds[-10:]))
                atomic(d/'PANELS.json',dict(done=len(values)*200+r+1,total=1400,at=now()))
        values.append(worlds)
    v=np.array(values)
    scale=v[0].std(0,ddof=1)
    band=scale*np.quantile(np.max(abs(v[0])/scale,axis=1),.95)
    hit=abs(v)>band
    counts=hit.sum(1)
    rising=bool(counts[4,1]<counts[5,1]<counts[6,1])
    recover=min(counts[1,2],counts[2,0],counts[3,1],counts[6,1])
    false=max(hit[0].any(1).sum(),hit[1,:,:2].any(1).sum(),counts[2,1],counts[3:,0].max())
    passed=rising and recover>=160 and false<=20
    rows=[['Worlds',1400,'diaries'],['Largest required false count',int(false),'of 200'],
          ['Smallest required recovery',int(recover),'of 200'],['Increasing own slope recovery',int(rising),'indicator']]
    for i,name in enumerate(NAMES):
        for j,key in enumerate(ROUTES):
            rows.append([name+' '+key,int(counts[i,j]),'of 200'])
    for j,key in enumerate(ROUTES):
        rows.append([key+' symmetric band limit',float(band[j]),'rating per SD'])
    return report('Can the accounting distinguish a level, exposure and slope?', 'Original Round 44 pf_arrow.py, W11-U11-cal-A settings and 200 draws in each of seven cells.',
        'Refit both stages in each generated diary. Form a simultaneous symmetric 95 percent band from the largest absolute standardized part in NOTHING. Require rising own recovery, 160 required detections and at most 20 false calls per screen. Recovery '+('rose.' if rising else 'did not strictly rise.'),
        rows,'The threshold is specific to this maker. Calling the slope in a level-only diary would defeat the route interpretation.',
        gate='open' if passed else 'closed',rising=rising)

def run(u,d):
    if u=='ARROW-place-cal':return bank(d)
    require(result('ARROW-place-cal')['gate']=='open','Calibration')
    f=b.diary_data()
    t=b.traits.scores('0057').dropna()
    cols=b.ih.FEATURES
    names=b.ih.aq2.FEELINGS
    z=f[f.id.isin(t.index)&f.interaction.eq(1)]
    z=z[z.groupby('id').id.transform('size')>=10].dropna(subset=cols+names).sort_values('id')
    ids=np.unique(z.id)
    x=z[cols].to_numpy(float)
    y=z[names].to_numpy(float)
    sign=[1 if n in ('int_proud','int_success','int_superior','int_enthusiastic','int_relaxed') else -1 for n in names]
    stats=panel(x,np.c_[y@sign,y],z.id)
    a=t.loc[ids].to_numpy()
    def fit(a,w=None):
        return np.array([route(stats,col,w) for col in a.T])
    real=fit(a)
    gen=rng(u)
    boot=np.array([fit(a,gen.multinomial(len(ids),np.ones(len(ids))/len(ids))) for _ in range(2000)])
    shuffle=np.array([fit(gen.permutation(a)) for _ in range(200)])
    cis=np.quantile(boot,[.025,.975],axis=0)
    bands=np.quantile(shuffle,[.025,.975],axis=0)
    rows=[['Complete interactions',len(z),'reports'],['People',len(ids),'people']]
    intervals={}
    sizes={}
    for i,trait in enumerate(t.columns):
        for k,target in enumerate(['composite']+names):
            shares=np.all(real[i,:3,k]>0) or np.all(real[i,:3,k]<0)
            for j,part in enumerate((*ROUTES,'total')):
                label=f'{trait} {target} {part}'
                rows.append([label,float(real[i,j,k]),'rating per SD'])
                intervals[label]=cis[:,i,j,k].tolist()
                sizes[label]=len(ids)
                for h,side in enumerate(('low','high')):
                    rows.append([label+' shuffle '+side,float(bands[h,i,j,k]),'rating per SD'])
                if shares and j<3:
                    rows.append([label+' share',float(real[i,j,k]/real[i,3,k]),'fraction'])
    return report('Which part of a trait association comes from exposure, slope or level?',b.diary.di.SOURCE+' · 0057.',
        'Use a common complete panel. Refit both linear stages in 2,000 person draws and 200 joint score permutations. Print shares for concordant components only.',rows,
        'The residual includes response style. Trait and diary answers come from the same person.',intervals=intervals,sizes=sizes)
