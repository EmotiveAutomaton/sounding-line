"""Site-specific personal profile gains after matched owner edits.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a shared offset can
give different gains on differently concentrated site rates. Under the
alternative a doubled offset must win in at least 160 of 200 panels.
The failure direction of same-post leakage is an inflated personal gain.
Verdict bands per arm, exhaustive: hold if either recovery does not rise
or misses 160. The lead also needs its null, check and Holm adjustment.
"""
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from scipy.special import softmax
from runners.stage14.common import atomic,now
from .week15 import read,require,report,rng,result,freeze,completed,filehash,DESIGN
from . import week15_bind as b

def inputs(u):
    return {**b.inputs(b.S),Path(b.__file__):None,DESIGN/'STACK.md':None,completed(b.S)/'RESULT.json':None}

def profiles(k,m):
    all_rows=[]
    for site,path in b.edit.sources():
        streams=defaultdict(list)
        changes=[]
        for group in b.histories(path,Counter()):
            for i,r in enumerate(group):
                if not r['owner_known'] or not r['self_edit']:continue
                delta=len(r['after'])-len(r['before'])
                changes.append(abs(delta))
                g=b.regime(group,i)
                if g is None:continue
                mark=int(b.edit.surface(r['before'])==b.edit.surface(r['after']))+2*(delta>0)+8*(r['reason']!='other')
                streams[r['editor']].append((r['time'],r['post'],g,b.band(r),mark,abs(delta)))
        median=np.median(changes)
        for owner,entries in sorted(streams.items()):
            r=b.matches(sorted(entries),k,m)
            if r is None:continue
            def codes(z):return [x[4]+4*int(x[5]>median) for x in z]
            ix,late=r
            all_rows.append((owner,site['site'],codes(ix),[np.bincount(codes([x for x in late if x[2]==mode]),minlength=16) for mode in (0,1)]))
    return all_rows

def counts(index):
    return np.stack([np.eye(16)[index[:,j::2]].sum(1) for j in (0,1)],1)

def aggregate(data):
    owner,site,idx,future=zip(*data)
    sites=np.unique(site,return_inverse=True)[1]
    folds=rng('stack-folds').permutation(len(idx))%5
    return sites,folds,np.array(idx),np.array(future,dtype=float)

def rates(sites,a,b,train):
    # Jeffreys smoothing plus pooled training fallback for an unseen site.
    A=np.zeros((len(sites),2,16))
    for g in set(sites):
        mask=(sites==g)&train
        if not mask.any():mask=train
        z=(a[mask]+b[mask]).sum(0)+.5
        A[sites==g]=z/z.sum(1)[:,None]
    return A

def forecast(a,b,sites,folds):
    n=len(sites)
    smooth=np.array([.5,1,2,4,8,16,32,64,128,512])
    gains=np.zeros((n,2,2))
    priors=np.zeros((n,2))
    logs=np.zeros((n,2,2,16))
    for j in range(5):
        tr=folds!=j
        te=~tr
        rate=rates(sites,a,b,tr)
        priors[te]=-(np.log(rate[te])*b[te]).sum(2)
        for start in range(2):
            # Proportional to (count + lambda * prior) / prior.
            ratio=a[None,:,start,:]/rate[None,:,start,:]+smooth[:,None,None]
            for end in range(2):
                pred=ratio*rate[None,:,end,:]
                pred/=pred.sum(2,keepdims=True)
                log=np.log(pred)
                scores=(log*b[None,:,end,:]).sum(2)
                choice=scores[:,tr].sum(1).argmax()
                gains[te,start,end]=scores[choice,te]+priors[te,end]
                logs[te,start,end]=log[choice,te]-np.log(rate[te,end])
    return gains,priors,logs

def score(a,b,s,f):
    gain,_,_=forecast(a,b,s,f)
    means=gain.sum(0)/b.sum((0,2))
    return float(means[1,1]-means[0,0])

def spread(a,b,s):
    p=rates(s,a,b,np.ones(len(s),bool))
    # Fit mean within-editor index to future agreement by simulation.
    observed=(a*b).sum()/np.sum(a.sum(2)*b.sum(2))
    gen=rng('W15-stack-spread')
    offsets=gen.normal(size=(100,len(s),1,16))
    weight=a.sum(2)*b.sum(2)
    grid=np.arange(0,3.01,.05)
    def fit(scale):
        q=softmax(np.log(p)+scale*offsets,axis=3)
        return abs(((q*q).sum(3).mean(0)*weight).sum()/weight.sum()-observed)
    return p,float(min(grid,key=fit))

def fixture(u):
    b.fixture(b.S)
    g=rng('test')
    a=counts(g.integers(0,16,(20,8)))
    a[:,1]=a[:,0]
    s=np.zeros(20,int)
    f=np.arange(20)%5
    require(abs(score(a,a,s,f))<1e-10,'Symmetric diagonal')
    a[:,1]=np.eye(16)[np.arange(20)%16]*4
    require(score(a,a,s,f)>0,'Wrong diagonal direction')
    return dict(symmetric=True,positive=True)

def bank(d,a,b0,s,f):
    rates0,scale=spread(a,b0,s)
    arms=[(1.,1.)]+[(1.,v) for v in (1.25,1.5,2.)]+[(v,1.) for v in (1.25,1.5,2.)]
    panels=[]
    for i in range(200):
        gen=rng('W15-stack-bank',i)
        offset=gen.normal(size=(len(s),1,16))*scale
        row=[]
        for factors in arms:
            p=softmax(np.log(rates0)+offset*np.array(factors)[None,:,None],axis=2)
            y=gen.multinomial(a.sum(2).astype(int),p)
            z=gen.multinomial(b0.sum(2).astype(int),p)
            row.append(score(y,z,s,f))
        panels.append(row)
        freeze(d/f'panel-{i:03}.json',dict(index=i,difference=row))
        atomic(d/'PANELS.json',dict(done=7*len(panels),total=1400,at=now()))
    v=np.array(panels)
    rows=[['Equal strength panels',len(v),'panels'],['Matched owners',len(a),'editors']]
    passed=True
    for name,sign,start in [('prompted',1,1),('routine',-1,4)]:
        hits=[]
        for j,amount in enumerate((25,50,100)):
            x=sign*v[:,j+start]
            hits.append(int(((x>.005)&(((sign*v[:,0])[:,None]>=x[None]).sum(0)<=10)).sum()))
            rows.append([f'{name} {amount} percent recovery',hits[-1],'of 200 panels'])
        rise=bool(hits[0]<hits[1]<hits[2])
        rows.append([name+' increasing',int(rise),'indicator'])
        passed=passed and rise and hits[2]>=160
    return report('Can unequal personal information be distinguished from unequal site rates?',b.SITES,
        'Fit a shared normal log-rate offset spread by pooled index-to-later agreement. Preserve every site, index and future count. Refit the forecast and smoothing per panel. Count correct signed differences beyond .005 with at most ten equal-strength panels as extreme. Require strictly rising recovery through 160 in both directions.',
        rows,'The offset model tests this particular rival. Sparse editors and unequal regime rates limit sensitivity.',gate='open' if passed else 'closed')

def run(u,d):
    v=result(b.S)
    k=v['k']
    s,f,idx,y=aggregate(profiles(k,5 if k==4 else 3))
    require(len(s)==dict((j,x) for j,x,_ in v['rows'])[f'Eligible with k={k} and m={5 if k==4 else 3}'],'Changed support')
    a=counts(idx)
    if u=='CALLOUT-stack-cal':return bank(d,a,y,s,f)
    require(result('CALLOUT-stack-cal')['gate']=='open','Hold')
    gain,prior,logs=forecast(a,y,s,f)
    n=y.sum(2)
    draws=rng(u).multinomial(len(s),np.ones(len(s))/len(s),2000)
    if u=='CALLOUT-stack-null':
        stats=[]
        for r in range(200):
            gen=rng(u,r)
            z=np.take_along_axis(idx,gen.random(idx.shape).argsort(1),axis=1)
            g=forecast(counts(z),y,s,f)[0].sum(0)/n.sum(0)
            stats.append([g[0,1],g[1,0]])
        rows=[]
        for j,key in enumerate(['routine to prompted','prompted to routine']):
            rows.append([key+' mean',float(np.mean(np.array(stats)[:,j])),'nats per edit'])
            rows.append([key+' at least observed',int((np.array(stats)[:,j]>=gain[:,j,1-j].sum()/n[:,1-j].sum()).sum()),'of 200'])
        return report('How much off-diagonal gain remains after mixing index labels?',b.SITES,
            'Shuffle matched index labels within each owner 200 times and refit all smoothing.',rows,'The exchangeability of regime labels is an assumption.')
    rows=[]
    intervals={}
    for i,src in enumerate(('routine','prompted')):
        for j,end in enumerate(('routine','prompted')):
            label=src+' to '+end
            rows.extend([[label+' prior',float(prior[:,j].sum()/n[:,j].sum()),'nats per edit'],
                         [label+' gain',float(gain[:,i,j].sum()/n[:,j].sum()),'nats per edit'],
                         [label+' fraction',float(gain[:,i,j].sum()/prior[:,j].sum()),'share']])
            intervals[label+' gain']=np.quantile((draws@gain[:,i,j])/(draws@n[:,j]),[.025,.975]).tolist()
            matches=[]
            for l in range(len(s)):
                others=np.flatnonzero((s==s[l])&(np.arange(len(s))!=l))
                if not len(others):continue
                q=others[abs(n[others,j]-n[l,j]).argmin()]
                test=logs[l,i,j]@(y[l,j]/n[l,j]-y[q,j]/n[q,j])
                matches.append(float(test>0)+.5*float(test==0))
            rows.append([label+' prefers own',float(np.mean(matches)),'share'])
    D=score(a,y,s,f)
    ci=(draws@gain[:,1,1])/(draws@n[:,1])-(draws@gain[:,0,0])/(draws@n[:,0])
    ref=np.array([read(completed('CALLOUT-stack-cal')/f'panel-{r:03}.json')['difference'][0] for r in range(200)])
    tail=int(((ref>=D) if D>=0 else (ref<=D)).sum())
    rows.extend([['Diagonal difference',D,'nats per edit'],['As extreme in signed direction',tail,'of 200']])
    intervals['Diagonal difference']=np.quantile(ci,[.025,.975]).tolist()
    return report('Which edits better predict later behavior by the same owner?',b.SITES,
        'Withhold editors in five folds. Fit the smoothing strength on training editors. Compare later-edit weighted gains with site-regime rates and bootstrap 2,000 editor panels. Compare own sets with other authors on the same site matched by set size.',
        rows,'Prompts are selected by owners and are not randomly assigned.',intervals=intervals,headline='Diagonal difference',tail=tail)
