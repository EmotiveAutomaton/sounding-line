"""R4 independent reconstruction from a pinned source.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, misordered records
can mimic a difference. Under the alternative, fixed masks, support,
sign and three decimals survive an independent implementation.
The failure direction of reusing predictions is false agreement.
Verdict bands per arm, exhaustive: quarantine a discrepancy, stop on
missing inputs, otherwise verify the technical comparison only.
"""

from .week15_r4_common import RAW,check,read,gen,interval,compare,sources
from collections import Counter
import re
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

GAME=RAW/'PARETO-bind/LOCAL_GAME.json'
issues=['Food','Water','Firewood']
sample='CaSiNo. Local binding projection retaining dialogue actions and assigned rankings only.'
def inputs(u):
    return {**sources(u,__file__),GAME:'88f8521f03ef52b1dbe19dde4ae4b0dfff450921d4e50985549c2fa156d5ef05'}

def distance(w,earned):
    units=np.indices((4,4,4)).reshape(3,64)
    values=np.c_[w[0]@units,w[1]@(3-units)]
    # A frontier member cannot be raised strictly on one axis at or above the other.
    best=np.ones(len(values),bool)
    for dim in [0,1]:
        other=1-dim
        for x in np.unique(values[:,dim]):
            ix=values[:,dim]==x
            best[ix]&=values[ix,other]==values[values[:,dim]>=x,other].max()
    return int(np.abs(values[best]-earned).sum(1).min()),int(values.sum(1).max())

def tokens(line):
    words=Counter(re.findall(r'\w+',line.lower()))
    return np.array([words[x.lower()] for x in issues])

def fixture(u):
    w=np.array([[5,4,3],[3,4,5]])
    check(distance(w,[27,15])==(0,42) and distance(w,[21,15])[0]>0,'Frontier')
    check(tokens('Food food is not foodstuff').tolist()==[2,0,0],'Whole words')
    return dict(exact=True,dominated=True,mentions=True)

def frontier(u,data):
    distances=[]
    n=walks=maximum=0
    for g in data:
        info=g['participant_info']
        order=sorted(info)
        weights=[]
        for k in order:
            ranking=[info[k]['value2issue'][v] for v in ('High','Medium','Low')]
            weights.append([5-ranking.index(v) for v in issues])
        w=np.array(weights)
        logs=g['chat_logs']
        n+=sum(t['text']=='Submit-Deal' for t in logs)
        if logs[-1]['text']=='Walk-Away':
            walks+=1
            continue
        deal=logs[-2]
        check(deal['text']=='Submit-Deal' and logs[-1]['text']=='Accept-Deal' and deal['id']!=logs[-1]['id'],'Link')
        blocks=np.array([[deal['task_data'][('issue2youget' if k==deal['id'] else 'issue2theyget')][v] for v in issues] for k in order],int)
        earned=np.sum(blocks*w,axis=1)
        check((blocks.sum(0)==3).all() and all(earned[j]==info[k]['outcomes']['points_scored'] for j,k in enumerate(order)),'Payment')
        dist,high=distance(w,earned)
        distances.append(dist);maximum+=int(sum(earned)==high)
    return compare(u,sample,'Enumerate all 64 integer allocations and find the two payoff envelopes. Reconstruct accepted submissions, Manhattan distance and 2,000 dialogue draws.',
        {'Mean distance to frontier':(np.mean(distances),interval(distances,u[3:]),len(distances))},
        {'Dialogues':len(data),'Formal offers':n,'Walkaways':walks,'Agreements':len(distances),'Nondominated':distances.count(0),'Maximum total':maximum})

def turn_rows(data,first):
    for j,game in enumerate(data):
        logs=game['chat_logs']
        for who,r in sorted(game['participant_info'].items()):
            goal=issues.index(r['value2issue']['High'])
            nprop=nref=active=0
            counts=np.zeros(3,int);latest=np.zeros(3,int);total=np.zeros(3,int);reject=np.zeros(3,int)
            for k,v in enumerate(logs[:-1],1):
                if v['id']==who:
                    active+=1
                    counts+=tokens(v['text'])
                    if v['text']=='Submit-Deal':
                        nprop+=1
                        latest=np.array([v['task_data']['issue2youget'][x] for x in issues],int)
                        total+=latest
                    elif v['text']=='Reject-Deal':
                        nref+=1
                        prev=logs[k-2]
                        check(prev['text']=='Submit-Deal' and prev['id']!=who,'Unlinked refusal')
                        reject=np.array([prev['task_data']['issue2theyget'][x] for x in issues],int)
                if k>=4:
                    yield j,goal,[k,active,*counts,nprop,*latest,*total,*reject,nref]
                    if first:break

def run(u,d):
    data=read(GAME)
    check(len({x['dialogue_id'] for x in data})==len(data)==1030,'Identity')
    if u=='R4-DYAD-frontier':return frontier(u,data)
    first=u=='R4-DYAD-casino'
    check(first or u=='R4-DYAD-live-offers','Scope')
    dialogue,y,x=map(np.asarray,zip(*turn_rows(data,first)))
    fold=(gen(u[3:]) if first else gen(u[3:],0)).permutation(len(data))%5
    losses=np.zeros((len(x),2))
    for i in range(5):
        test=fold[dialogue]==i
        tr=~test
        for col in range(2):
            if first and not col:
                pr=np.bincount(y[tr],minlength=3)+1.
                losses[test,col]=-np.log(pr[y[test]]/pr.sum())
                continue
            z=x[:,2:5] if first else StandardScaler().fit(x[tr,:(16 if col else 5)]).transform(x[:,:(16 if col else 5)])
            model=LogisticRegression(max_iter=1500).fit(z[tr],y[tr])
            check(model.n_iter_.max()<1500,'Convergence')
            losses[test,col]=-np.log(model.predict_proba(z[test])[np.arange(sum(test)),y[test]])
    dif=losses[:,0]-losses[:,1]
    counts={'Dialogues':len(data)}
    if first:
        counts.update({'Role records':len(y),'No early issue mentions':int(sum(x[:,2:5].sum(1)==0))})
        targets=[('Calibrated mention gain',x[:,0]==4,'')]
    else:
        counts.update({'Role prefixes':len(y),'With own proposal':int(sum(x[:,5]>0))})
        targets=[('All offer gain',x[:,0]>=4,'All'),('At four offer gain',x[:,0]==4,'At four')]
    estimates={}
    for key,use,suffix in targets:
        a=np.bincount(dialogue[use],weights=dif[use])/np.bincount(dialogue[use])
        estimates[key]=(np.mean(a),interval(a,u[3:]+suffix),len(a))
    return compare(u,sample,'Accumulate whole-word counts and proposal state turn by turn. Reconstruct the five dialogue folds and held-out multinomial losses. Average within dialogue before 2,000 resamples.',estimates,counts)
