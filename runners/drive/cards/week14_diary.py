"""First anonymous rating reference, next form forecast and paired-clock audit."""
import numpy as np
from pathlib import Path
from .week14 import report,rng,require
from .week14_common import interval,means
from . import week11_topup_diary as di,week11_topup_t22 as t,week11_ih_diary as ih
from sklearn.linear_model import LogisticRegression

def inputs(u):
    pins={**di.pins('T91-bind'),**ih.pins(False),Path(di.__file__):None,Path(t.__file__):None}
    for unit in (t.BIND,t.FEATURE_BIND,'U10-clock','U28-AQ2-bind'):
        p=t.ROOT/unit/'execute_SUMMARY.json'
        if p.exists():pins[p]=None
    return pins

def ridge(x,y,test,r):
    m=x.mean(0)
    a=x-m
    b=np.linalg.solve(a.T@a+np.eye(a.shape[1])*10,a.T@(y-y.mean(0)))
    v=np.linalg.svd(a@b,full_matrices=False)[2][:r]
    return y.mean(0)+(test-m)@b@v.T@v

def fixture(u):
    x=np.arange(32.).reshape(16,2)
    y=x[:,:1]
    require(np.mean((ridge(x,y,x,1)-y)**2)<1,'Direction')
    ih.clock.fixture()
    return dict(rank=True,day_boundary=True)

def run(u,d):
    if u.startswith('REPAIR') or u.endswith('-acts'):
        f=ih.sequence('0057',ih.KINDS+['type_interaction','beh_help'])
        f['created']=f.created_esm.map(ih.clock.clock.seconds)
        x=f[f.interaction.eq(1)]
        require(len(x)==38458,'Interaction roster')
        if u.startswith('REPAIR'):
            p=ih.paired(f,['created','answered'])
            require(len(p)==20905 and p.id.nunique()==1678,'Adjacent roster')
            gap=(p.b_created-p.a_answered)/60
            rows=[['Adjacent same-day interactions',len(p),'pairs'],['Contributors',int(p.id.nunique()),'people'],
                  ['Earlier submission after next creation',int((gap<0).sum()),'pairs'],
                  ['Missing gap',int(gap.isna().sum()),'pairs']]
            for l,r in [(0,90),(90,240),(240,720),(720,1440)]:
                rows.append([f'From {l} up to {r} minutes',int(((gap>=l)&(gap<r)).sum()),'pairs'])
            return report('Which interaction pairs have an observable gap?',di.SOURCE+' · 0057 only.',
                'Order answered reports before restricting to interactions. Within person and day subtract earlier submission from the next creation. Retain overlap separately.',
                rows,'Prompt spacing does not time a real event. The comparison item and residual signal are unqualified.')
        nxt=f.interaction.shift(-1)
        ok=f.interaction.eq(1)&ih.clock.pairs(f).shift(-1,fill_value=False)&nxt.isin([1,2])&(f.created.shift(-1)>f.answered)
        f['rate']=(f.interaction.eq(1).groupby(f.id).cumsum()+1)/(f.groupby('id').cumcount()+3)
        f['partner']=f[ih.KINDS].bfill(axis=1).iloc[:,0]
        p=np.unique(f.loc[ok,'id'],return_inverse=True)[1]
        w=f[ok]
        y=nxt[ok].eq(1).to_numpy(int)
        X=np.column_stack([w.rate,w.beep.fillna(0),w.beep.isna().astype(float),w.day]+[w[c].eq(j).fillna(False).to_numpy(float) for c,up in [('partner',11),('type_interaction',3),('beh_help',6)] for j in range(1,up+1)])
        require(np.isfinite(X).all(),'Prompt clock')
        fold=rng(u).permutation(p.max()+1)[p]%5
        losses=[]
        for design in (X[:,:4],X):
            pred=np.empty(len(y))
            for k in range(5):
                tr=fold!=k
                m=LogisticRegression(max_iter=500).fit(design[tr],y[tr])
                pred[~tr]=m.decision_function(design[~tr])
            losses.append(means(np.logaddexp(0,pred)-y*pred,p))
        label='Context gain'
        dif=losses[0]-losses[1]
        return report('Does reported activity, partner and help improve the next form forecast?',di.SOURCE+' · 0057. Only classified same-day successors created after submission.',
            'Five held-person folds. Compare a logistic model of day, beep with a missing indicator and personal interaction frequency through this prompt with the same model adding current partner category, activity and reported help. Code missing categories as all-zero indicators. Bootstrap fitted person averages 2,000 times.',
            [[label,float(dif.mean()),'nats per prompt'],['Frequency loss',float(losses[0].mean()),'nats per prompt'],['Context loss',float(losses[1].mean()),'nats per prompt'],['Missing beep number',int(w.beep.isna().sum()),'prompts'],['Eligible',len(p),'prompts'],['Excluded',len(x)-len(p),'prompts'],['Respondents',len(dif),'people'],['Next interaction',int(y.sum()),'reports']],
            'This predicts the next answered form, not verified helping or a choice among known alternatives. No population transfer or mechanism claim.',intervals={label:interval(dif,u)},sizes={label:len(dif)})
    source='0056' if u.endswith('transfer') else '0057'
    features,ratings=t.columns(source)
    f=di.interactions(source,[*features,*ratings]).dropna(subset=[*features,*ratings])
    f=f[f.groupby('id').id.transform('size')>=6]
    p=np.unique(f.id,return_inverse=True)[1]
    if source=='0057':require((len(f),p.max()+1)==(37997,1429),'Rank panel')
    x=f[features].to_numpy(float)
    y=f[ratings].to_numpy(float)
    fold=rng(u).permutation(p.max()+1)[p]%5
    scores={}
    for r in (0,1,2,3,len(features)):
        pred=np.empty_like(y)
        for k in range(5):
            tr=fold!=k
            pred[~tr]=ridge(x[tr],y[tr],x[~tr],r)
        scores[r]=means(np.square(y-pred).mean(1),p)
    diff=scores[2]-scores[3]
    label='Third direction gain'
    rows=[[label,float(diff.mean()),'squared rating units'],['Respondents',len(diff),'people'],['Complete interactions',len(x),'reports'],['Anonymous targets',y.shape[1],'items']]
    rows.extend([[f'Rank {r} loss',float(v.mean()),'squared rating units'] for r,v in scores.items()])
    return report('Does a third direction improve the anonymous rating reference in '+source+'?',di.SOURCE+' · '+source+', six or more complete interactions.',
        'Five held-person folds. Predict simultaneous ordinal item means using a centered ridge fit with penalty 10 and training-only singular directions. Include rank zero and full fit. Average over items, reports within person, then people. Bootstrap fitted person averages 2,000 times.',
        rows,'Ordinal means are a screening reference. This is a within-source refit. It cannot establish transport, independent emotions or action prediction.',intervals={label:interval(diff,u)},sizes={label:len(diff)})
