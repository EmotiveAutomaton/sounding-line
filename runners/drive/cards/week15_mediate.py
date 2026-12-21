"""Made and observed negotiation panels with strictly pre-cutoff features.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null permuted issue counts
should seldom beat the even split by two percent. Under the alternative
reliable mentions should improve the captured share. The failure direction
of post-offer leakage is a false positive. The fixture tests both cutoffs.
Verdict bands per arm, exhaustive: hold unreliable calibration, insufficient
control or unclear direction. A separate check and Holm step govern the lead.
"""
from pathlib import Path
from itertools import permutations
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from . import week15_pareto as pa, week14_decision as dec
from .week15 import require,report,read,result,rng,freeze,completed,DESIGN,filehash,digest
from runners.stage14.common import atomic,now

ORDERS=np.array(list(permutations((3,4,5))))
LEFT=ORDERS@pa.ALLOC.T
RIGHT=36-LEFT
CUT=('4','6','8','10','pre-offer')
ARMS=('permuted','45','60','80')

def inputs(u):
    pins={**pa.inputs(u),Path(pa.__file__):None,Path(dec.__file__):None,DESIGN/'MEDIATOR.md':None}
    if pa.GROUP.exists():
        pins[pa.GROUP]=None
    for v in ('PARETO-bind','PARETO-ceiling'):
        pins[completed(v)/'RESULT.json']=None
    return pins

def features(data):
    out=[]
    for row in data:
        logs=row['chat_logs']
        end=next((i for i,z in enumerate(logs) if z['text']=='Submit-Deal'),len(logs))
        out.append([[dec.prefix(logs[:j],k) for k in sorted(row['participant_info'])] for j in (4,6,8,10,end)])
    return np.array(out).transpose(1,0,2,3).reshape(5,2*len(data),16)

def layout():
    data=pa.records()
    w,p,ok,d=pa.game(data)
    allpay=pa.options(w)
    y=(w.reshape(-1,1,3)==ORDERS[None]).all(2).argmax(1)
    require(np.array_equal(ORDERS[y],w.reshape(-1,3)),'Order key')
    g=np.array(read(pa.GROUP),int) if pa.GROUP.exists() else np.repeat(np.arange(len(data))[:,None],2,axis=1)
    require(g.shape==(len(data),2),'Bad grouping shape')
    folds=rng('W15-MED-FOLD').permutation(g.max()+1)[g]%5
    return features(data),y,folds,p,ok,d,allpay

def predict(x,y,folds):
    preds=np.zeros((len(x),6))
    for i in range(5):
        tr=np.repeat((folds!=i).all(1),2)
        te=folds.ravel()==i
        require(not np.any(tr&te),'Key overlap')
        scale=StandardScaler().fit(x[tr])
        m=LogisticRegression(max_iter=1500).fit(scale.transform(x[tr]),y[tr])
        require(m.n_iter_.max()<1500 and len(m.classes_)==6,'Head')
        preds[te]=m.predict_proba(scale.transform(x[te]))
    require(np.allclose(preds.sum(1),1),'Forecast')
    return preds.reshape(-1,2,6)

def propose(z,d,objective='product'):
    a=z[:,0]@LEFT
    b=z[:,1]@RIGHT
    value=(a-d)*(b-d)
    if objective=='sum':
        value=a+b
    elif objective=='proportional':
        ok=(a>=d)&(b>=d)
        value=np.minimum((a-d)/(np.where(ok,a,0).max(1)[:,None]-d),(b-d)/(np.where(ok,b,0).max(1)[:,None]-d))
    value=np.where((a>=d-1e-10)&(b>=d-1e-10),value,-np.inf)
    require(np.isfinite(value.max(1)).all(),'No feasible deal')
    return np.where(value>=value.max(1)[:,None]-1e-10,np.round(abs(a-b),10),np.inf).argmin(1)

def fixture(u):
    dec.fixture(u)
    pa.fixture(u)
    log=[{'id':'a','text':'water'}]*4+[{'id':'b','text':'Submit-Deal','task_data':{'issue2youget':{'Food':1,'Water':2,'Firewood':3}}}]
    def f(log):return features([dict(participant_info={'a':{},'b':{}},chat_logs=log)])
    require(np.array_equal(f(log)[-1],f(log[:-1])[-1]),'Lookahead')
    z=np.full((1,2,6),1/6)
    j=propose(z,5)[0]
    require(pa.ALLOC[j].sum() in (4,5),'Uninformative choice')
    z=np.array([[np.eye(6)[5],np.eye(6)[0]]])
    j=propose(z,5)[0]
    require((LEFT[5,j]-5)*(RIGHT[0,j]-5)==((LEFT[5]-5)*(RIGHT[0]-5)).max(),'Oracle')
    return dict(cuts=5,controls=4,allocation=True)

def forecasts(x,y,folds,d,pay):
    return np.array([pay[np.arange(len(pay)),propose(predict(a,y,folds),d)] for a in x])

def contrast(m,actual,best,draw):
    sums=m.sum(1)
    ref=actual.sum(1)
    delta=sums-ref
    num=sums-36.
    den=best-36.
    require(den.mean()>0,'No room')
    b=(draw @ np.stack([delta,num,den,ref],1))/len(sums)
    valid=b[:,2]>0
    control=num.mean()>=.72
    return dict(control=bool(control),lead=bool(control and delta.mean()>=.02*ref.mean() and np.quantile(b[:,0],.025)>0),
        captured=float(num.mean()/den.mean()),gap=float(delta.mean()),reference=float(ref.mean()),
        interval=np.quantile(b[:,0],[.025,.975]).tolist(),tail_count=int((b[:,0]<=.02*b[:,3]).sum()),
        captured_interval=np.quantile(b[valid,1]/b[valid,2],[.025,.975]).tolist(),void=int((~valid).sum()))

def replaced(x,y,arm,gen):
    r=x.copy()
    for j in range(len(y)):
        if arm=='permuted':
            r[:,j,2:5]=x[:,j,2:5][:,gen.permutation(3)]
        else:
            probs=np.full(3,(1-int(arm)/100)/2)
            probs[ORDERS[y[j]].argmax()]=int(arm)/100
            n=x[:,j,2:5].sum(1)
            draws=gen.choice(3,n.max(),p=probs)
            r[:,j,2:5]=np.vstack([np.zeros(3,int),np.eye(3,dtype=int)[draws].cumsum(0)])[n]
    require(np.array_equal(r[:,:,2:5].sum(2),x[:,:,2:5].sum(2)),'Volume changed')
    return r

def draws(n):
    return rng('W15-mediator-bootstrap').multinomial(n,np.full(n,1/n),2000).astype(float)

def run(u,directory):
    x,y,folds,p,ok,d,pay=layout()
    best=pay[ok].sum(2).max(1)
    mat=draws(len(best))
    if u.endswith('-cal'):
        stats=[]
        binding=digest(read(directory/'RESERVATION.json')['review'])
        for i in range(200):
            for arm in ARMS:
                path=directory/f'panel-{i:03}-{arm}.json'
                if not path.exists():
                    new=replaced(x,y,arm,rng(u,i,arm))
                    z=forecasts(new,y,folds,d,pay)
                    out=contrast(z[-1,ok],p[ok],best,mat)
                    freeze(path,dict(review=binding,i=i,arm=arm,**out))
                item=read(path)
                require((item['review'],item['i'],item['arm'])==(binding,i,arm),'Stale panel')
                stats.append(item)
                atomic(directory/'PANELS.json',dict(done=len(stats),total=800,at=now()))
        rows=[]
        shares=[]
        ctrl=[]
        for arm in ARMS:
            ss=[q for q in stats if q['arm']==arm]
            require(len(ss)==200,'Missing panels')
            ctrl.append(sum(int(q['control']) for q in ss))
            shares.append(float(np.mean([q['captured'] for q in ss])))
            rows.extend([[arm+' control',ctrl[-1],'of 200 panels'],[arm+' lead',sum(int(q['lead']) for q in ss),'of 200 panels'],
                         [arm+' captured share',shares[-1],'mean fraction']])
        rising=shares[1]<shares[2]<shares[3]
        passed=rising and ctrl[0]<=10 and ctrl[-1]>=160
        return report('Can a reader detect informative mentions on this layout?',pa.SAMPLE,
            'Permute issues per role or regenerate the original number of mentions at top probabilities .45, .60 and .80. Preserve prefixes and refit five training folds at every cutoff in all 800 panels. Screen the pre-offer control and lead with the original payoffs. Recovery '+('rose' if rising else 'did not rise')+' with reliability.',
            rows,'The agreements leave little headroom. The even-split control tests whether anything was read. These are simulated counts.',
            gate='open' if passed else 'closed',rising=rising)
    require(u=='PARETO-mediator' and result('PARETO-mediator-cal')['gate']=='open','Lead held')
    z=forecasts(x,y,folds,d,pay)
    rows=[]
    intervals={}
    sizes={}
    def add(key,v,unit='points'):
        rows.append([key,float(v.mean()),unit])
        intervals[key]=np.quantile(mat@v/len(v),[.025,.975]).tolist()
        sizes[key]=len(v)
    for name,m in zip(CUT,z):
        a=m[ok]
        cmp=p[ok]
        for target,t,unit in [('sum',lambda v:v.sum(-1),'points'),('product',lambda v:(v-d).prod(-1),'squared points'),
                             ('worse off',lambda v:v.min(-1),'points')]:
            for label,v in [('proposed',t(a)),('own',t(cmp)),('even',t(pay[ok][:,pa.EVEN]).mean(1)),
                            ('best',np.where((pay[ok]>=d).all(-1),t(pay[ok]),-np.inf).max(1))]:
                add(f'{name} {label} {target}',v,unit)
        add(name+' proposal dominates',((a>=cmp).all(1)&(a>cmp).any(1)).astype(float),'share')
        add(name+' agreement dominates',((cmp>=a).all(1)&(cmp>a).any(1)).astype(float),'share')
        info=contrast(a,cmp,best,mat)
        for label,val,bounds in [('captured',info['captured'],info['captured_interval']),('difference',info['gap'],info['interval'])]:
            k=name+' '+label
            rows.append([k,val,'fraction' if label=='captured' else 'points'])
            intervals[k]=bounds
            sizes[k]=len(a)
        rows.append([name+' undefined ratios',info['void'],'draws'])
        for j in range(2):
            rows.append([name+' walk-away seat '+str(j+1)+' above disagreement',float((m[~ok,j]-d).mean()),'points'])
    return report('How much of the attainable surplus does a pre-offer reader capture?',pa.SAMPLE,
        'Forecast six orders per role with standardized public features using target-separated folds. Maximize expected product above disagreement with independent marginal beliefs. Compare actual payoffs in 1,005 agreements and report 25 walk-aways separately. Use 2,000 paired dialogue draws.',rows,pa.LIMIT,
        intervals=intervals,sizes=sizes,lead=info,headline='pre-offer difference')
