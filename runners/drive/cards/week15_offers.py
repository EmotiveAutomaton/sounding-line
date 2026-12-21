"""Public dialogue actions and hypothetical proposals.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a coin flip leaves beliefs unchanged.
Under the alternative perfect information raises or preserves expected value.
The failure direction of a reversed offer is a spurious transfer.
Verdict bands per arm, exhaustive: stop on broken pins, withhold cells
below eleven contributors, otherwise descriptions only.
"""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from .week15 import require, report, rng, result, completed, DESIGN
from . import week15_bind as b

from . import week15_mediate as m
from scipy.special import expit
from scipy.optimize import minimize
p=m.pa

def inputs(u):
    return {**m.inputs(u),Path(m.__file__):None,DESIGN/'OFFERS.md':None}

def questions(z,d,correct,rate):
    # All three pairwise comparisons per seat, yes or no. Integrate both replies.
    delta=[]
    answers=[]
    for seat in range(2):
        for a,c in ((0,1),(0,2),(1,2)):
            yes=m.ORDERS[:,a]>m.ORDERS[:,c]
            val=0.
            options=[]
            for bit in (0,1):
                like=np.where(yes==bit,rate,1-rate)
                new=z.copy()
                post=z[:,seat]*like
                prob=post.sum(1)
                new[:,seat]=post/prob[:,None]
                k=m.propose(new,d)
                ids=np.arange(len(k))
                val=val+prob*((new[:,0]@m.LEFT)[ids,k]-d)*((new[:,1]@m.RIGHT)[ids,k]-d)
                options.append(k)
            delta.append(val)
            truth=yes[correct[:,seat]]
            answers.append((np.where(truth,rate,1-rate),*options))
    return np.array(delta).T,answers

def advocate(z,truth,s):
    other=z[:,1-s]@(m.LEFT if s else m.RIGHT)
    own=(m.RIGHT if s else m.LEFT)[truth[:,s]]
    return np.where(other>=18-1e-10,own,-np.inf).argmax(1)

def fixture(u):
    m.fixture(u)
    z=np.array([[np.eye(6)[5],np.eye(6)[0]]])
    truth=np.array([[5,0]])
    v,ans=questions(z,5,truth,.5)
    require(np.allclose(v,v[0,0]) and all(a[1][0]==a[2][0] for a in ans),'Uninformative answer')
    for s in (0,1):
        j=advocate(z,truth,s)[0]
        require((m.LEFT[5] if s else m.RIGHT[0])[j]>=18,'Floor')
    return dict(coin=True,role_symmetry=True)

def run(u,directory):
    x,y,folds,actual,ok,d,pay=m.layout()
    truth=y.reshape(-1,2)
    ids=np.arange(len(ok))
    rows=[]; ci={}
    def put(label,v,unit='points'):
        rows.append([label,float(np.mean(v)),unit])
    def done(q,method,limit=p.LIMIT):
        return report(q,p.SAMPLE,method,rows,limit,intervals=ci)
    if u=='CALLOUT-reject-talk':
        return talk()
    if u in ('PARETO-accept','PARETO-reject'):
        return offers(u,x,y,folds,d,pay,rows,ci,put,done)
    for tag,f in zip(m.CUT,x):
        z=m.predict(f,y,folds)
        deal=pay[ids,m.propose(z,d)]
        if u=='PARETO-advocate':
            for s in (0,1):
                k=tag+' principal '+str(s+1)
                other=1-s
                alt=pay[ids,advocate(z,truth,s)]
                for lab,a in [('advocate',alt),('mediator',deal)]:
                    put(k+' '+lab+' own',a[ok,s])
                    put(k+' '+lab+' partner',a[ok,other])
                put(k+' partner below agreement',alt[ok,other]<actual[ok,other],'share')
        elif u=='PARETO-ask':
            best=pay[ok].sum(2).max(1).mean()-36
            def share(label,total):
                put(label,(total[ok]-36)/best,'fraction')
            share('No question',deal.sum(1))
            for r in (.50,.65,.90):
                values,ans=questions(z,d,truth,r)
                obj=np.array([q*pay[ids,j].sum(1)+(1-q)*pay[ids,i].sum(1) for q,i,j in ans]).T
                share(f'Best question {r}',obj[ids,values.round(10).argmax(1)])
                share(f'Uniform question {r}',obj.mean(1))
                if r==.5:require(np.allclose(obj,deal.sum(1)[:,None]),'Coin changes proposal')
            return done('Simulation. How much would one noisy answer change the four-record proposal?',
                'Compare each pair of issues in either role. Choose the question maximizing posterior expected product above disagreement. Integrate both possible replies at the stated truth rates on 1,005 agreements. Divide mean points above 36 by mean attainable excess.',
                'The answer is simulated from assigned priorities. No person was questioned.')
        else:
            require(u=='PARETO-misdirect','Unit')
            counts=f[:,2:5].reshape(-1,2,3)
            flag=((counts==counts.max(2,keepdims=True)).sum(2)==1)&(counts.argmax(2)==m.ORDERS[truth].argmin(2))
            rows.append([tag+' uniquely most mentioned lowest',int(flag.sum()),'roles'])
            for h in (True,False):
                k=tag+(' with' if h else ' without')
                ix=(flag.any(1)==h)&ok
                n=int(ix.sum())
                if n<11:continue
                rows.append([k+' support',n,'agreements'])
                a=deal[ix]; c=actual[ix]; allpay=pay[ix]
                for metric,t,units in [('sum',lambda r:r.sum(-1),'points'),('product',lambda r:(r-d).prod(-1),'squared points'),('lower',lambda r:r.min(-1),'points')]:
                    for label,v in [('proposed',t(a)),('own',t(c)),('even',t(allpay[:,p.EVEN]).mean(1)),('best',np.where((allpay>=d).all(-1),t(allpay),-np.inf).max(1))]:
                        put(k+' '+label+' '+metric,v,units)
                for lab,r,v in [('proposal',a,c),('agreement',c,a)]:
                    put(k+' '+lab+' dominates',((r>=v).all(1)&(r>v).any(1)),'share')
                cmp=m.contrast(a,c,allpay.sum(2).max(1),m.draws(n))
                for name,key in [('gap','interval'),('captured','captured_interval')]:
                    put(k+' '+name,cmp[name],'fraction' if name=='captured' else 'points')
                    ci[k+' '+name]=cmp[key]
                rows.append([k+' undefined draws',cmp['void'],'draws'])
                walk=(flag.any(1)==h)&~ok
                if walk.sum()>=11:
                    for s in range(2):put(k+f' walkaway above floor seat {s+1}',deal[walk,s]-d)
    if u=='PARETO-advocate':
        return done('What does an advocate obtain when the other seat must expect at least 18 points?',
            'Each seat knows its own assignment in turn. Maximize its score under the expected partner floor. Break ties in allocation order. Compare the same cutoffs on 1,005 agreements.')
    return done('Does the mediator behave differently when a role names its lowest priority most?',
        'At each cutoff require a unique most-mentioned issue. Group agreed pairs by either role meeting the condition. Retain the original mediator and 2,000 dialogue draws. Walk-away subgroups require eleven dialogues.',
        'A mention can refer to the partner. Nothing establishes intentional deception. Proposals were never shown.')

def offers(u,x,y,folds,d,pay,rows,ci,put,done):
    rec=[]; changes=[]; action=Counter()
    for i,g in enumerate(p.records()):
        logs=g['chat_logs']; roles=sorted(g['participant_info'])
        def points(v):
            return pay[i,np.ravel_multi_index(p.deals.offer(v,roles),(4,4,4))]
        for j,o in enumerate(logs):
            if o['text']!='Submit-Deal':continue
            r=roles.index(o['id'])
            a=points(o)
            nxt=logs[j+1]['text']
            rec.append((i,a[1-r],a[r],int(nxt=='Accept-Deal')))
            if nxt!='Reject-Deal':continue
            after=logs[j+2:]
            who=next((v['text'] for v in after if v['id']==o['id']),None)
            action[{'Submit-Deal':'offer','Walk-Away':'walk','Accept-Deal':'accept','Reject-Deal':'refuse',None:'no further action'}.get(who,'talk')]+=1
            new=next((v for v in after if v['text']=='Submit-Deal'),None)
            if new:
                h=points(new)
                def dist(a):
                    return (pay[i][(pay[i]>=a).all(1)]-a).sum(1).max()
                changes.append([h[r]-a[r],h[1-r]-a[1-r],dist(h)-dist(a)])
    require(len(rec)==1181 and sum(action.values())==167,'Offer support')
    rows.extend([['Formal offers',len(rec),'offers'],['Refused',sum(action.values()),'offers']])
    if u=='PARETO-reject':
        for label,n in sorted(action.items()):put('Next '+label,n/sum(action.values()),'share of refusals')
        rows.append(['Next proposal',len(changes),'pairs of offers'])
        for label,v in zip(('Original proposer','Original receiver','Remaining joint improvement'),np.array(changes).T):
            put(label+' change',v)
        return done('After refusal, what changes in the next offer?',
            'Classify the original proposer’s next action. Compare the next formal offer by either seat with the refused one. Measure distance as the largest additional sum available with neither seat losing.',
            'An intervening conversation or change of proposer can explain the change. These are events in repeated dialogues.')
    group,receiver,proposer,out=np.array(rec).T
    t=np.c_[np.ones(len(out)),receiver-18,proposer-18]
    fit=minimize(lambda v: np.sum(np.logaddexp(0,t@v)-out*(t@v)),np.zeros(3),jac=lambda v:t.T@(expit(t@v)-out),method='BFGS',tol=1e-6)
    require(np.linalg.norm(fit.jac)<.0001,'Fit')
    beta=fit.x
    pr=expit(t@beta)
    bread=np.linalg.inv(t.T@(t*(pr*(1-pr))[:,None]))
    scores=np.zeros((len(pay),3))
    np.add.at(scores,group.astype(int),t*(out-pr)[:,None])
    se=np.linalg.norm(scores@bread,axis=0)
    for label,v,s in zip(['Both at 18','Receiver','Proposer'],beta,se):
        put(label,v,'log odds')
        ci[label]=[float(v-1.96*s),float(v+1.96*s)]
    for tag,a in zip(m.CUT,m.forecasts(x,y,folds,d,pay)):
        for r in range(2):
            put(tag+' receiver '+str(r+1),expit(beta[0]+(a[:,r]-18)*beta[1]+(a[:,1-r]-18)*beta[2]),'predicted probability')
    return done('Which offered payoffs accompany acceptance?',
        'Logistic model of immediate acceptance, both scores centered at 18, sandwich intervals clustered by dialogue. Apply each orientation to the hypothetical proposals.',
        'A descriptive extrapolation cannot establish whether an unseen proposal would be accepted.')

def talk():
    features=[]; target=[]; groups=[]; events=[]
    for i,game in enumerate(p.records()):
        logs=game['chat_logs']
        for role,rec in sorted(game['participant_info'].items()):
            y=p.base.issues.index(rec['value2issue']['High'].lower())
            for j in range(4,len(logs)):
                features.append(m.dec.prefix(logs[:j],role));target.append(y);groups.append(i)
                refused=logs[j-1]['text']=='Reject-Deal'
                if j+1<len(logs) and (not refused or logs[j-2]['id']==role):
                    events.append((len(features)-1,j,int(refused),i))
    X=np.asarray(features)
    y=np.asarray(target)
    g=np.asarray(groups)
    ll=np.zeros(len(y))
    for rep in range(2):
        folds=rng('W15-talk',rep).permutation(1030)[g]%5
        for f in range(5):
            tr=folds!=f;te=~tr
            scaler=m.StandardScaler().fit(X[tr])
            model=m.LogisticRegression(max_iter=1500).fit(scaler.transform(X[tr]),y[tr])
            require(model.n_iter_.max()<1500,'Decision head')
            ll[te]+=model.predict_log_proba(scaler.transform(X[te]))[np.arange(te.sum()),y[te]]/2
    idx,pos,r,group=np.array(events).T
    gain=ll[idx+1]-ll[idx]
    table=Counter(pos[r==1])
    ctrl=Counter(pos[r==0])
    shared=[j for j in table if ctrl[j]]
    rows=[]; ci={}
    for name,arm in [('Refused proposer',1),('Same position without refusal',0)]:
        use=(r==arm)&np.isin(pos,shared)
        ids,ii=np.unique(group[use],return_inverse=True)
        require(len(ids)>=11,'Support')
        wt=np.ones(use.sum()) if arm else np.array([table[j]/ctrl[j] for j in pos[use]])
        num=np.bincount(ii,weights=gain[use]*wt)
        den=np.bincount(ii,weights=wt)
        boot=m.draws(len(ids))
        rows.extend([[name+' dialogues',len(ids),'dialogues'],[name+' records',int(use.sum()),'records'],[name,float(num.sum()/den.sum()),'nats']])
        ci[name]=np.quantile((boot@num)/(boot@den),[.025,.975]).tolist()
    return report('How much does the next record reveal about a refused proposer’s top issue?',p.SAMPLE,
        'Use the full Week 14 prefix forecaster with two sets of five held-out dialogue folds. Take the change in log probability before and after one extra nonterminal record. Weight controls to the same position distribution. Resample dialogue totals 2,000 times.',
        rows,'Only a small fraction of offers are refused. Terminal responses are excluded and the record may come from either seat. The estimates have limited precision.',intervals=ci)
