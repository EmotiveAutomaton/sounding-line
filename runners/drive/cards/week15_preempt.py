"""Asymmetric one-coordinate rival, support-preserving diary table and protected contrast.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null different positive and
negative weights can mimic asymmetry. Under the alternative a half-open
anger gate suppresses enthusiasm. The failure direction of forcing symmetry
is an elevated false positive rate. Keep different weights above and below.
Verdict bands per arm, exhaustive: hold non-increasing recovery or fewer than
160 at .4. Compare a supported real contrast against the rival and the six tails.
"""
from pathlib import Path
import numpy as np
from .week15 import require,read,report,rng,completed,result,freeze,DESIGN
from . import week15_bind as b
from runners.stage14.common import atomic,now

def inputs(u):return {**b.inputs(b.E),Path(b.__file__):None,DESIGN/'PREEMPT.md':None}

def center(x,g):
    sizes=np.bincount(g)
    mean=np.column_stack([np.bincount(g,z)/sizes for z in x.T])
    return x-mean[g],mean

def layout(k='0057'):
    cols=['status_criticised','status_ignored','status_sidelined','status_respected']
    if k=='0057':cols.append('comfort')
    f=b.ih.sequence(k,b.START+cols)
    x=f[f.interaction.eq(1)].reset_index(drop=True)
    require(x[b.START+cols].notna().all().all(),'Missing endpoint, review support')
    x['seq']=np.arange(len(x))
    q=b.ih.paired(x,['seq'])
    a=q.a_seq.to_numpy(int)
    z=q.b_seq.to_numpy(int)
    g=np.unique(x.id,return_inverse=True)[1]
    cue=x[cols].to_numpy(float)
    cue=np.c_[cue[:,0],cue[:,1:3].mean(1),cue[:,3:]]
    dx,_=center(cue,g)
    hit=(dx[z]>=1)&(cue[z]>cue[a])
    return g,a,z,hit,x[b.START].to_numpy(float),dx

def totals(y,layout,boot=False):
    g,a,z,hits,_,_=layout
    dy,_=center(y,g)
    unit=dy.std(0,ddof=1)
    starts=dy[a]>=1
    diff=(y[a]-y[z])/unit
    people=g[a]
    no=~hits.any(1)
    def line(i,h):
        active=starts[:,i]&h
        ref=starts[:,i]&no
        require(active.any() and ref.any(),'No comparison')
        return diff[active,i].mean()-diff[ref,i].mean()
    if not boot:
        return line(0,hits[:,0])-line(1,hits[:,2:].any(1))
    n=g.max()+1
    gen=rng('PREEMPT-draws',hits.shape[1])
    w=gen.multinomial(n,np.full(n,1/n),2000).astype(float)
    rows=[]
    cis={}
    subs=[]
    tail=[]
    for i,item in enumerate(b.START):
        compare=list(zip(b.ARR,hits.T))
        if i==1 and hits.shape[1]==4:compare.append(('respected or comfort',hits[:,2:].any(1)))
        for name,h in compare:
            active=starts[:,i]&h
            ref=starts[:,i]&no
            na=len(np.unique(people[active]))
            nr=len(np.unique(people[ref]))
            if min(na,nr)<11:continue
            label=item+' with '+name
            ok=active.sum()>=150 and na>=80
            rows.extend([[label+' pairs',int(active.sum()),'pairs'],[label+' people',na,'people'],
                         [label+' reference pairs',int(ref.sum()),'pairs'],[label+' included',int(ok),'indicator']])
            def draw(m):
                cnt=np.bincount(people[m],minlength=n)
                val=np.bincount(people[m],weights=diff[m,i],minlength=n)
                return (w@val)/(w@cnt)
            vals=draw(active)-draw(ref)
            v=float(line(i,h))
            rows.append([label+' fall',v,'within-person SD'])
            cis[label+' fall']=np.quantile(vals,[.025,.975]).tolist()
            if (i==0 and name==b.ARR[0]) or (i==1 and name=='respected or comfort'):
                subs.append(vals)
                tail.append(v)
    if len(subs)==2:
        values=subs[0]-subs[1]
        cis['A']=np.quantile(values,[.025,.975]).tolist()
        rows.append(['A',tail[0]-tail[1],'within-person SD'])
    return rows,cis

def fit(layout):
    g,a,z,hits,y,dx=layout
    # Four item loadings, oriented toward higher enthusiasm.
    standardized=(y-y.mean(0))/y.std(0)
    vec=np.linalg.eigh(standardized.T@standardized)[1][:,-1]
    vec*=np.sign(vec[0])
    latent=standardized@vec
    latent/=latent.std()
    design=np.c_[np.minimum(dx,0),np.maximum(dx,0)]
    features,mu=center(design,g)
    val,fixed=center(latent[:,None],g)
    beta=np.linalg.lstsq(features,val[:,0],rcond=None)[0]
    base=fixed[g,0]+features@beta
    error=latent-base
    rho=np.clip(error[z]@error[a]/(error[a]@error[a]),-.98,.98)
    load=latent@standardized/len(y)
    sigma=(standardized-latent[:,None]*load).std(0)
    # Preserve the observed within-day sequence and initialize each day separately.
    depth=np.zeros(len(y),int)
    for i,j in zip(a,z):depth[j]=depth[i]+1
    groups=[np.flatnonzero(depth==j) for j in range(1,depth.max()+1)]
    cuts=[np.cumsum(np.bincount(v.astype(int),minlength=7)[1:6])/len(y) for v in y.T]
    return beta,base,error.std(),rho,load,sigma,groups,cuts

def simulate(lay,model,gen,levels):
    beta,base,sd,rho,load,sigma,groups,cuts=model
    e=gen.normal(size=len(base))*sd
    for ix in groups:e[ix]=rho*e[ix-1]+np.sqrt(1-rho*rho)*e[ix]
    x=(base+e)[:,None]*load+gen.normal(size=lay[4].shape)*sigma
    thresh=[np.quantile(v,c) for v,c in zip(x.T,cuts)]
    y=np.column_stack([np.searchsorted(c,v)+1 for c,v in zip(thresh,x.T)]).astype(float)
    raised=center(y[:,1:2],lay[0])[0][:,0]>=1
    values=[]
    for amt in levels:
        y[:,0]=1+np.searchsorted(thresh[0],x[:,0]-amt*x[:,0].std()*raised)
        values.append(float(totals(y,lay)))
    return values

def fixture(u):
    t=np.array([[1.,1.],[2.,4.],[1.,2.],[5.,4.]])
    c,m=center(t,np.array([0,0,1,1]))
    require(np.allclose(c[:2].sum(0),0) and np.allclose(c[2:].sum(0),0),'Center')
    g=np.repeat(np.arange(50),20)
    a=np.flatnonzero(g[:-1]==g[1:])
    y=rng('fixture').integers(1,7,(1000,4)).astype(float)
    cues=rng('support').normal(size=(1000,4))
    layout0=(g,a,a+1,cues[a+1]>1,y,cues)
    require(np.isfinite(simulate(layout0,fit(layout0),rng('null'),[0,.4])).all(),'Made diary')
    return dict(centering=True,shared_arrivals=True,planted=True)

def run(u,d):
    lay=layout()
    if u=='PREEMPT-cal':
        model=fit(lay)
        cells=[0,.1,.2,.4]
        worlds=[]
        for i in range(200):
            row=simulate(lay,model,rng(u,i),cells)
            worlds.append(row)
            freeze(d/f'panel-{i:03}.json',dict(index=i,values=row))
            atomic(d/'PANELS.json',dict(done=4*len(worlds),total=800,at=now()))
        vals=np.array(worlds)
        recovery=[int(((v>0)&(((vals[:,0,None]>=v[None,:]).sum(0))<=10)).sum()) for v in vals.T]
        rising=bool(recovery[1]<recovery[2]<recovery[3])
        passed=rising and recovery[3]>=160
        rows=[['Residual carry',float(model[3]),'per interaction'],['Rising recovery',int(rising),'indicator']]
        for name,k in zip(cells,recovery):rows.append([f'Term {name} detected',k,'of 200'])
        for j,key in enumerate(b.ARR):
            if abs(model[0][j+4])>1e-10:rows.append([key+' below over above',float(model[0][j]/model[0][j+4]),'weight ratio'])
        found=[v for v,r in zip(cells[1:],recovery[1:]) if r>=160]
        if found:rows.append(['Smallest recovered',min(found),'SD'])
        return report('Does a one-coordinate rival separate planted interference from asymmetric cue responses?',b.diary.di.SOURCE+' · 0057 layout with regenerated ratings.',
            'Fit one oriented coordinate, separate effects above and below personal cue means, a person intercept, one within-day carry and ordinal thresholds. Reduce enthusiasm at raised anger by 0, .1, .2 and .4 SD. Count positive contrasts reached by at most ten null diaries. Recovery '+('rose.' if rising else 'did not strictly rise.'),
            rows,'A single latent dimension and item-specific noise do not exhaust possible rivals. The detector must recover .4 in 160 of 200 diaries.',gate='open' if passed else 'closed',rising=rising)
    rows,ci=totals(lay[4],lay,True)
    if u=='PREEMPT-table':
        rows=[r for r in rows if r[0]!='A']
        ci.pop('A',None)
        return report('Which ratings fall when an elevated cue arrives?',b.diary.di.SOURCE+' · 0057.',
            'Subtract the mean fall for the same start without any arrival. Standardize by the pooled within-person deviation. Use 2,000 paired draws of people. Mark cells below 150 pairs or 80 people as excluded.',rows,
            'A report hours later cannot date when a feeling ended.',intervals=ci)
    require(u=='PREEMPT-diary' and result('PREEMPT-cal')['gate']=='open','Rival gate')
    value=rows[-1][1]
    rival=np.array([read(completed('PREEMPT-cal')/f'panel-{i:03}.json')['values'][0] for i in range(200)])
    tail=int((rival>=value).sum())
    return report('Is the asymmetry greater than under the fitted one-coordinate rival?',b.diary.di.SOURCE+' · 0057.',
        'Subtract the anger fall after either positive arrival from the enthusiasm fall after criticism. Compare to the fitted rival with a plus-one tail and paired person intervals.',
        [['A',value,'within-person SD'],['Rival at least observed',tail,'of 200'],['Rival fraction',float(rival.mean()/value),'ratio']],
        'Time ordering cannot establish a mechanism.',intervals={'A':ci['A']},tail=tail)
