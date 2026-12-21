"""Within-person time direction, with the original answer chronology.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3 and 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null no lagged term clears
five clustered standard errors by design expectation. Under the alternative
a strong slope clears the screen. The failure direction of counting
overlapping prompts or using the future cue as the past is upward leakage.
Verdict bands per arm, exhaustive: screen each line before fitting a
trait interaction. No screened base means no supported moderation.
"""
from pathlib import Path
import numpy as np
from .week15 import report,read,require,rng,result,DESIGN
from . import week15_bind as b

TARGETS=['Extraversion','Agreeableness','Neuroticism']
NAMES=['respect to success and pride','respect less sidelining to exclusion and loneliness',
       'criticism and ignoring to anxiety','comfort to sadness']

def inputs(u):
    bank={} if u=='ARROW-lag-base' else {Path(__file__).with_name('week15_lagbank.py'):None,DESIGN/'LAG_BANK.md':None}
    return {**bank,**b.inputs(b.A),Path(b.__file__):None,DESIGN/'LAG.md':None}

def data():
    f=b.diary_data()
    f['created']=f.created_esm.map(b.ih.clock.clock.seconds)
    scores=b.traits.scores('0057').dropna()
    f=f[f.interaction.eq(1)&f.id.isin(scores.index)]
    f=f[f.groupby('id').id.transform('size')>=10].copy()
    f['seq']=np.arange(len(f))
    f['x0']=f.status_respected
    f['x1']=f.status_respected-f.status_sidelined
    f['x2']=(f.status_criticised+f.status_ignored)/2
    f['x3']=f.comfort
    f['y0']=(f.int_success+f.int_proud)/2
    f['y1']=(f.int_excluded+f.int_lonely)/2
    f['y2']=f.int_anxious
    f['y3']=f.int_sad
    p=b.ih.paired(f,['created','answered','seq','day']+[f'{k}{j}' for j in range(4) for k in 'xy'])
    require(len(p)==15232,'Changed base')
    p=p[p.b_created>p.a_answered].copy()
    p['gap']=np.log1p((p.b_created-p.a_answered)/60)
    return p.sort_values(['id','a_seq']),scores

def panel(p,j,reverse=False):
    l,r=('b_','a_') if reverse else ('a_','b_')
    cols=[l+'x'+str(j),l+'y'+str(j),r+'x'+str(j),'gap',r+'y'+str(j)]
    z=p.dropna(subset=cols)
    ids,inv=np.unique(z.id,return_inverse=True)
    return z[cols].to_numpy(float),ids,inv,z

def centered(mx,ix):
    starts=np.r_[0,np.flatnonzero(np.diff(ix))+1]
    sizes=np.diff(np.r_[starts,len(ix)])
    mu=np.add.reduceat(mx,starts,axis=0)/sizes[:,None]
    return mx-mu[ix]

def regression(mx,ix):
    z=centered(mx,ix)
    x,y=z[:,:-1],z[:,-1]
    mat=np.linalg.inv(x.T@x)
    beta=mat@(x.T@y)
    scores=(x*(y-x@beta)[:,None])@mat
    sums=np.add.reduceat(scores,np.r_[0,np.flatnonzero(np.diff(ix))+1],axis=0)
    return beta,np.sqrt((sums*sums).sum(0)*len(sums)/(len(sums)-1))

def fixture(u):
    ix=np.repeat(np.arange(100),6)
    x=rng('lag').normal(size=(600,4))
    beta,se=regression(np.c_[x,ix+2*x[:,0]],ix)
    require(np.isclose(beta[0],2) and se[0]<1e-8,'Person means leak')
    if u!='ARROW-lag-base':
        from . import week15_lagbank
        week15_lagbank.fixture()
    return dict(centering=True,overlap=False)

def base():
    p,t=data()
    rows=[]
    ci={}
    fit=[]
    for j,name in enumerate(NAMES):
        for r in (False,True):
            mx,ids,ix,z=panel(p,j,r)
            beta,se=regression(mx,ix)
            take=abs(beta[0])>=5*se[0] and se[0]>0
            label=name+(' reverse' if r else ' forward')
            X=centered(mx,ix)
            sufficient=np.add.reduceat(X[:,:-1,None]*X[:,None,:],np.r_[0,np.flatnonzero(np.diff(ix))+1],axis=0)
            w=rng('lag-base',j).multinomial(len(ids),np.full(len(ids),1/len(ids)),2000)
            terms=(w@sufficient.reshape(len(ids),-1)).reshape(-1,4,5)
            coef=np.linalg.solve(terms[:,:,:4],terms[:,:,4:])[:,0,0]
            rows.extend([[label+' pairs',len(z),'pairs'],[label+' people',len(ids),'people'],
                         [label+' coefficient',float(beta[0]),'rating per step'],[label+' cluster SE',float(se[0]),'rating per step'],
                         [label+' passes screen',int(take),'indicator']])
            ci[label+' coefficient']=np.quantile(coef,[.025,.975]).tolist()
            if not r:
                fit.append(dict(name=name,passes=bool(take),slope=float(beta[0]),pairs=len(z),people=len(ids)))
    return report('Which earlier cues predict a later rating within a day?',b.diary.di.SOURCE+' · 0057 only.',
        'Require ten interactions and complete trait scores. Drop overlapping clocks. Within person regress the later rating on earlier cue, earlier rating, current cue and log of one plus gap minutes. Reverse both endpoints as a diagnostic. Require five person-cluster standard errors. Refit in 2,000 person draws.',
        rows,'Short centered series may bias lagged regression. Shared response patterns and selection can generate time asymmetries.',
        intervals=ci,screen=fit,usable=sum(f['passes'] for f in fit))

def run(u,d):
    if u=='ARROW-lag-base':return base()
    from . import week15_lagbank
    return week15_lagbank.run(u,d)
