"""Transfer five frozen response maps across diaries and held situations.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a selected component map
has no incremental value over the direct forecast. Under the alternative,
a stable map can gain on unseen reports, including unavailable situations.
The direction of this error is a false positive if target ratings select a
source map. Forcing the wrong marginal can make a true gain look too low.
Verdict bands per arm, exhaustive: hold invalid mappings, missing sides or
failed exclusions. Retain counts only below 20. Valid contrasts remain
exploratory even if the interval excludes zero and the margin is passed.
"""
from pathlib import Path
import time
import numpy as np
from . import week14_geometry as g
from .week14_geometry import w, t, means, interval, freeze, read, atomic

N = 100
LABELS = ('Marginal','Direct','Quadratic 1','Quadratic 2','Selected')


def inputs(u):
    return {**g.inputs(u),Path(g.__file__):None,w.DESIGN/'DIARY_TRANSFER.md':None,
            **{w.REPO/('tools/week14_'+m+'.py'):None for m in
               ('worlds','selection','sunday','revisions','spans','decisions','paired','history',
                'placebo','displacement','retention','bridge')}}


def encode(x):
    return (x>=3).astype(int)@(1<<np.arange(5))


def source_map(c,z,y,p,use,key,family):
    data = g.split_data(c,z,y,p,use,key)
    ((cells,_,_,avg),dc,dy,dp) = data
    refs = g.references(data)
    refs['Marginal'] = np.tile(avg,(32,1))
    choices = []
    for size in g.GRID:
        fit = g.component(family,size,data,key)
        if fit is None:
            continue
        score = means(t.loss(g.cdf_to_mass(fit[0])[dc],dy),dp).mean()
        w.require(np.isfinite(score),'Unresolved development loss')
        choices.append((float(score),size,fit[0]))
    _,size,refs['Selected'] = min(choices,key=lambda r:r[:2])
    pred = np.stack([g.cdf_to_mass(refs[n]) for n in LABELS])
    w.require(np.allclose(pred.sum(-1),1) and (pred>0).all(),'Invalid probability')
    return pred,int(size),int(len(cells))


def build_bank(c,z,y,p,use,key,family):
    # Six independent source exclusions. Assemble the five held slices only.
    cubes = []
    chosen = []
    support = []
    for j in range(-1,5):
        mask = use & (g.SITUATION[c]!=j)
        w.require(not np.any(g.SITUATION[c[mask]]==j),'Leaked situation')
        pred,size,n = source_map(c,z,y,p,mask,(key,j),family)
        if j==-1:
            cubes = [pred,np.full_like(pred,np.nan)]
        else:
            test = g.SITUATION==j
            cubes[1][:,test] = pred[:,test]
        chosen.append(size)
        support.append(n)
    cubes = np.stack(cubes)
    w.require(np.isfinite(cubes).all(),'Unscored situation')
    return cubes,chosen,support


def fixture(u):
    family = u.split('-')[-1]
    c = np.tile(np.arange(32),40)
    p = np.repeat(np.arange(40),32)
    y = np.column_stack([g.BITS[c,j]*5 for j in range(5)]).astype(int)
    z = (y[:,:,None]<=np.arange(5)).reshape(len(c),-1).astype(float)
    use = g.SITUATION[c]!=0
    a = source_map(c,z,y,p,use,'fixture',family)[0]
    y[~use] = 5-y[~use]
    z[~use] = 1-z[~use]
    b = source_map(c,z,y,p,use,'fixture',family)[0]
    w.require(np.array_equal(a,b) and np.array_equal(encode(g.BITS*5),np.arange(32)),'Excluded label')
    return dict(family=family,held=True,cells=32,halves=N)


def checkpoint(d,k,pin,maker):
    path = d/f'pair-{k:03d}.json'
    old = d.parent/path.parent.name.removesuffix('-repair1')/path.name
    if old.exists():
        r = read(old)
    else:
        items = maker()
        r = dict(pin=pin,batch=k,body=items,digest=w.digest(items))
    w.require(r['pin']==pin and r['batch']==k and w.digest(r['body'])==r['digest'],'Changed source fit')
    if not path.exists():
        freeze(path,r)
    return r['body']


def remap(rows):
    out = []
    for cube,sizes,cells in rows:
        a = np.asarray(cube)
        w.require(a.shape==(2,5,32,12,6) and np.allclose(a.sum(-1),1) and (a>0).all()
                  and len(sizes)==len(cells)==6 and set(sizes)<=set(g.GRID),'Source map')
        out.append((a,sizes,cells))
    return out


def loss_table(c,y,p):
    # One sufficient-statistic row per target person. Each person has equal mass.
    n = len(np.unique(p))
    result = np.zeros((n,32,12,6))
    np.add.at(result,(p[:,None],c[:,None],np.arange(12),y),1.)
    result /= result.sum((1,2,3))[:,None,None,None]
    w.require(np.allclose(result.sum((1,2,3)),1),'Person weights')
    return result.reshape(n,-1)


def run(u,d):
    family = u.split('-')[-1]
    t.mapping()
    x,y,p,total = t.panel('0057')
    c = encode(x)
    z = (y[:,:,None]<=np.arange(5)).reshape(len(c),-1).astype(float)
    rev = read(w.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
    pin = w.digest([u,rev['pins']])
    def learn(i):
        parts = []
        side = w.rng('transfer-sides',i).permutation(p.max()+1)[p]%2
        for b in ([0] if i==0 else [0,1]):
            use = p>=0 if i==0 else side==b
            a,sizes,cells = build_bank(c,z,y,p,use,('w14-transfer',i,b),family)
            parts.append([a.tolist(),sizes,cells])
        return parts
    start = time.perf_counter()
    for i in range(N+1):
        r = checkpoint(d,i,pin,lambda:learn(i))
        w.require(len(r)==(1 if not i else 2),'Missing half')
        atomic(d/'split-progress.json',dict(finished=i+1,total=N+1,wall=time.perf_counter()-start))
    # Target read starts only after every source choice, exclusion and restart is frozen.
    xt,yt,pt,nt = t.panel('0056')
    ct = encode(xt)
    person = loss_table(ct,yt,pt)
    def get(i):
        return remap(checkpoint(d,i,pin,lambda:None))
    full,choice,support = get(0)[0]
    losses = -np.log(full.reshape(2,5,-1))@person.T
    for a in range(2):
        for j in range(5):
            direct = means(t.loss(full[a,j][ct],yt),pt)
            w.require(np.allclose(losses[a,j],direct,atol=1.e-12,rtol=0),'Log score replay')
    # Exposure-adjusted intercepts estimated on separate target people.
    fold = w.rng('target-calibration').permutation(len(person))[pt]%5
    local = np.full((5,len(pt)),np.nan)
    for k in range(5):
        test = fold==k
        marginal = t.fit(xt[~test],yt[~test],pt[~test])[0]
        for j in range(5):
            q = full[0,j]*marginal/full[0,0]
            local[j,test] = t.loss((q/q.sum(2,keepdims=True))[ct[test]],yt[test])
    w.require(np.isfinite(local).all(),'Missing local calibration')
    scores = np.concatenate([losses,np.asarray([[means(a,pt) for a in local]])],axis=0)
    rows = [['Source people',int(p.max()+1),'people'],['Source reports',len(p),'reports'],
            ['Excluded source reports',int(total-len(p)),'reports'],['Target people',len(person),'people'],
            ['Target reports',len(pt),'reports'],['Excluded target reports',int(nt-len(pt)),'reports'],
            ['Source half pairs',N,'partitions'],['Smallest source context count',min(support),'contexts']]
    for i,k in enumerate(choice):
        rows.append([('Whole' if i==0 else 'Exclusion '+str(i))+' selected size',k,'components'])
    sizes,ci = {},{}
    for a,label in enumerate(('Frozen','Unseen situation','Local calibration')):
        for j,title in enumerate(LABELS):
            rows.append([label+' '+title+' loss',float(scores[a,j].mean()),'nats per item'])
            if j==4:continue
            delta = scores[a,j]-scores[a,4]
            key = label+' gain over '+title
            sizes[key] = len(delta)
            rows.append([key,float(delta.mean()),'nats per item'])
            ci[key] = interval(delta,u+key)
    avg = person.mean(0)
    repeats = []
    for i in range(1,N+1):
        pair = []
        for pred,s,cells in get(i):
            gain = np.log(pred[:,4]/pred[:,1]).reshape(2,-1)@avg
            pair.append([*gain,s[0]])
        repeats.append(pair)
    arr = np.asarray(repeats)
    for j,label in enumerate(('Frozen','Unseen situation')):
        q = np.quantile(arr[:,:,j],[.025,.5,.975])
        for k,v in zip(('low','median','high'),q):
            rows.append([label+' half-fit '+k,float(v),'nats per item'])
    rows.append(['Paired halves selecting same full size',int((arr[:,0,2]==arr[:,1,2]).sum()),'partitions'])
    return w.report('Does the '+family+' response map transfer from diary 0057 to diary 0056 beyond a direct forecast?',
        'The five common interaction ratings and twelve simultaneous items. Restrict each diary to complete forms from people with at least six forms.',
        'Choose size and initialization on separate 0057 people. Lock all maps first. Test on 0056 with all source contexts, then exclude matching context groups throughout fitting. Compare a separate adjustment using other target people. Resample target people 2,000 times. Half-fit quantiles vary the source halves while holding target reports fixed.',
        rows,'Previously examined diaries with possible participant overlap. Only the local adjustment uses target outcomes in fitting. Split ranges describe sensitivity and are not independent replications. No inference of a unique number of emotional dimensions.',
        sizes=sizes,intervals=ci)
