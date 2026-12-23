"""Do individual aspects improve transfer beyond their domains?
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week16 as w, week16_reserve as ctl
from .week15 import require,digest
from runners.stage14.common import filehash,read,REPO,freeze,atomic,now

UNIT="R1-PERSON-aspects"

from . import week16_person_1 as primary,week16_audit as audit,week16_person_1_cal as cal
from . import week16_bind_person as bind
ASPECTS=('intel','open','enthus','assert','compass','polite','indust','order','withdraw','volatil')
NAMES=('intel','open','enthus','assert','comp','polite','industry','order','withdraw','volatile')
MAP=('O:I','O:O','E:E','E:A','A:C','A:P','C:I','C:O','N:W','N:V')
SAPA=('sapa-sd7sve','sapa-gu70ev')
BF=('Separate minus paired moderators','Separate minus additive','Paired minus additive',
    'Separate gain minus original domain gain','Separate minus paired to Sample1','Separate minus paired to Sample2')
LABELS=BF+tuple('Deletion gain · '+k for k in ASPECTS)+tuple(k+' · '+a+' · within minus sister r' for k in SAPA for a in ASPECTS)
LIMIT='Transfer intervals condition on the fitted models. Correlations in sparse SAPA responses check measurement, not moderation or the direction of effects.'


def bfiles():
    return [audit.source(bind.KEYS[0],'*'+n+'.csv') for n in ('Sample1','Sample2','CombinedPOMP')]


def inventory(k):
    p=ctl.archive(k)
    records=read(p/'SOURCE.json')
    require(records['license']=='CC0 1.0','SAPA terms')
    docs=[p/'SOURCE.json',p/'REPORTING_R48.md']
    parts=[r for r in records['local_files'] if Path(r['path']).name.startswith(('sapaTemp','ItemInfo','superKey696'))]
    items=[ctl.checked(p,r) for r in parts]
    require(len(items)==(3 if k==SAPA[0] else 2),'SAPA roster')
    return docs+items


def inputs(u):
    return (ctl.inputs(UNIT,u)+audit.registered('PERSON-bind',bfiles())+
            [Path(m.__file__) for m in (primary,cal,bind)]+inventory(SAPA[0])+inventory(SAPA[1]))


def factor_scores(z,aspects,group):
    out=np.zeros((len(z),13))
    for held in (1,2):
        test=group==held
        train=~test
        f=primary.standardize(aspects,train)
        a=primary.standardize(z,train)
        growth,agency,positive,mastery,social,stress=a[:,5:11].T
        cues=(growth,agency,(social-agency)/np.sqrt(2),
              mastery*(1-.5*positive+.5*stress),-(mastery+social)/np.sqrt(2))
        for j,axes in [(8,(0,)),(9,(1,)),(10,(4,)),(11,(2,3))]:
            base=np.column_stack([np.ones(len(z)),f,a[:,5:j]])
            indices=[2*i+t for i in axes for t in (0,1)]
            extra=np.column_stack([f[:,i]*cues[i//2] for i in indices])
            pooled=(extra[:,::2]+extra[:,1::2])/2
            y=z[:,j:j+1] if j<11 else z[:,11:]
            def pred(x):
                return -cal.loss(train,test,np.column_stack([base,x]),y)
            full=pred(extra)
            out[test,0]+=full
            out[test,1]+=pred(pooled)
            out[test,2]+=-cal.loss(train,test,base,y)
            for t,k in enumerate(indices):
                out[test,3+k]=full-pred(np.delete(extra,t,axis=1))
    return out


def fixture(u):
    g=ctl.rng(UNIT)
    x=g.normal(size=(460,10))
    z=g.normal(size=(460,13))
    z[:,8]=z[:,5]*(x[:,0]-x[:,1])+.2*z[:,8]
    groups=np.repeat([1,2],230)
    y=factor_scores(z,x,groups)
    require(np.all(y[:,3:5].mean(0)>.3) and (y[:,0]-y[:,1]).mean()>.3,'Aspect recovery')
    require(np.isclose(specificity(np.array([[1,1,3],[2,2,2],[3,3,1.]]),None),2),'Correlation order')
    return dict(signed=True,opposition=True)


def bfas():
    tables=[pd.read_csv(p,encoding_errors='replace',usecols=bind.BFAS) for p in bfiles()]
    group=bind.membership(*tables)
    t=tables[-1]
    require(len(t)==706 and (group==1).sum()==205 and not t.isna().any().any(),'BFAS sample')
    z=primary.assemble_matrix(t,False)
    fit=factor_scores(z,t[list(ASPECTS)].to_numpy(float),group)
    full,pooled,base=fit[:,:3].T
    older=primary.evaluate(z,group)[0]
    v=np.column_stack([full-pooled,full-base,pooled-base,full-base-older,fit[:,3:]])
    g=ctl.rng('BFAS-aspects')
    draws=[]
    shifts=[]
    for k in (1,2):
        a=v[group==k]
        n=len(a)
        sim=g.multinomial(n,np.full(n,1/n),2000)@a
        draws.append(sim)
        shifts.append(ctl.entry(BF[3+k],a[:,0].mean(),sim[:,0]/n,n,n))
    rows=[ctl.entry(label,y,d,len(t),len(t)) for label,y,d in zip(
          BF[:4]+LABELS[6:16],v.mean(0),(sum(draws)/len(t)).T,strict=True)]
    return rows[:4]+shifts+rows[4:]


def specificity(v,g):
    a,b,c=v.T
    m=np.column_stack([v,v*v,a*b,a*c,b*c])
    def delta(x):
        sd=np.sqrt(np.maximum(x[...,3:6]-x[...,:3]**2,1e-14))
        def r(i,j,k):
            return (x[...,k]-x[...,i]*x[...,j])/(sd[...,i]*sd[...,j])
        return r(0,1,6)-.5*(r(0,2,7)+r(1,2,8))
    pt=delta(m.mean(0))
    ref=np.corrcoef(v.T)
    require(np.isclose(pt,ref[0,1]-.5*(ref[0,2]+ref[1,2])),'Correlation parity')
    if g is None:
        return pt
    n=len(m)
    samples=[]
    for _ in range(40):
        indices=g.integers(n,size=(50,n))
        counts=np.array([np.bincount(k,minlength=n) for k in indices])
        samples.extend(delta(counts@m/n))
    return pt,np.array(samples)


def structure(k):
    home=ctl.archive(k)/'raw'
    ref=ctl.archive(SAPA[0])/'raw'
    require(filehash(home/'ItemInfo696.csv')==filehash(ref/'ItemInfo696.csv'),'Catalogue difference')
    key=pd.read_csv(ref/'superKey696.csv',encoding='latin1',index_col=0)
    key=key[['BFAS'+name for name in NAMES]]
    info=pd.read_csv(home/'ItemInfo696.csv',encoding='latin1',index_col=0,usecols=[0,3])
    data,=home.glob('sapaTemp*.csv')
    qs={v for v in pd.read_csv(data,encoding='latin1',nrows=0).columns if v.startswith('q_')}
    require(len(qs)==696 and qs==set(key.index)==set(info.index) and len(key)==len(info)==696
            and key.isin([-1,0,1]).all().all() and key.abs().sum().eq(10).all()
            and key.abs().sum(axis=1).le(1).all(),'SAPA item alignment')
    key=key[key.abs().sum(axis=1)==1].sort_index()
    t=pd.read_csv(data,encoding='latin1',usecols=['RID',*key.index])
    require(t.RID.nunique()==len(t)==(23679 if k==SAPA[0] else 54855),'Participant keys')
    scores=[]
    for j,aspect in enumerate(ASPECTS):
        signs=key.iloc[:,j]
        signs=signs[signs!=0]
        require(info.loc[signs.index,'BFAS'].eq('BFAS:'+MAP[j]).all(),'Facet mismatch')
        z=(t[signs.index]-3.5)*signs
        require((z.isna()|z.abs().isin([.5,1.5,2.5])).all().all(),'SAPA scale')
        scores.append([z.iloc[:,::2].mean(axis=1),z.iloc[:,1::2].mean(axis=1),z.mean(axis=1)])
    out=[]
    for j,aspect in enumerate(ASPECTS):
        v=pd.concat([*scores[j][:2],scores[j^1][2]],axis=1).dropna().to_numpy()
        require(len(v)>=11,'Sparse SAPA overlap')
        pt,draws=specificity(v,ctl.rng([k,aspect]))
        out.append(ctl.entry(k+' · '+aspect+' · within minus sister r',pt,draws,len(v),len(v)))
    return out


def assemble(u,d,token,replay=False):
    return ctl.assemble(UNIT,d,token,replay,dict(bfas=bfas,sd7sve=lambda:structure(SAPA[0]),
                        gu70ev=lambda:structure(SAPA[1])),LIMIT)
