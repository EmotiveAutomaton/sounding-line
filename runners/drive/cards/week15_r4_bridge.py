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

from . import week15_r4_diary as di,week15_r4_paragon as g
from .week15_r4_common import interval,compare,check,gen,read
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import json,hashlib

def inputs(u):
    return {**di.inputs(u),Path(__file__):None}

def pmf(curve):
    cdf=np.maximum.accumulate(curve.reshape(32,12,5).clip(0.,1.),axis=-1)
    a=np.diff(cdf,axis=2,prepend=0.,append=1.)*.999+.001/6
    check(np.allclose(a.sum(-1),1.) and a.min()>0,'Probability')
    return a

def build(c,y,p,z,include,stamp,family):
    test=gen('situation-grid').permutation(32)%5
    output=np.full((2,5,32,12,6),np.nan)
    choices=[]; support=[]
    for j in range(-1,5):
        key=(stamp,j)
        use=include&(test[c]!=j)
        src=g.partition(c,y,z,p,use,key)
        (cells,_,_,avg,dc,dy,dp)=src
        ref={name:a for name,a,_,_ in g.fit(src,key,'ordinal',True) if isinstance(name,str)}
        options=[]
        for size,a,_,_ in g.fit(src,key,family):
            err=g.average(g.loss(a,dc,dy),dp)
            options.append((err.mean(),size,a))
        _,r,chosen=min(options,key=lambda val:val[:2])
        mass=np.stack([pmf(np.tile(avg,(32,1))),pmf(ref['Direct']),pmf(ref['Quadratic 1']),pmf(ref['Quadratic 2']),pmf(chosen)])
        if j<0:output[0]=mass
        else:output[1][:,test==j]=mass[:,test==j]
        choices.append(int(r));support.append(len(cells))
    check(np.isfinite(output).all(),'Uncovered')
    return output,choices,support

def fixture(u):
    c=np.tile(np.arange(32),40)
    p=np.repeat(np.arange(40),32)
    y=np.tile((c%6)[:,None],(1,12))
    check(np.allclose(pmf(np.zeros((32,60)))[:,:,-1],.999+.001/6),'Threshold')
    active=gen('situation-grid').permutation(32)[c]!=0
    def train():
        z=(y[:,:,None]<np.arange(1,6)).reshape(len(c),-1)
        return g.partition(c,y,z,p,active,'test')[1]
    old=train()
    y[~active]=0
    check(np.allclose(old,train()),'Exclusion')
    return dict(mask=True,mass=True)

def run(u,d):
    c,y,p,n=g.sample('0057')
    z=(y[:,:,None]<np.arange(1,6)).reshape(len(y),-1)
    family=u.rsplit('-',1)[1]
    shapes=[]
    # Freeze donor choices and selected vs direct log ratios before opening 0056.
    for i in range(101):
        partition=gen('transfer-sides',i).permutation(int(p.max()+1))[p]%2
        batch=[]
        for bit in range(2 if i else 1):
            include=partition==bit if i else np.ones(len(p),bool)
            cube,sizes,support=build(c,y,p,z,include,('w14-transfer',i,bit),family)
            if i==0:
                fixed=cube;choice=sizes;context=support
            else:
                batch.append((np.log(cube[:,4]/cube[:,1]),sizes[0]))
        if i:shapes.append(batch)
        receipt=d/f'pair-{i:03}.json'
        body=[(hashlib.sha256(x.tobytes()).hexdigest(),size) for x,size in batch] if i else [hashlib.sha256(fixed.tobytes()).hexdigest(),choice]
        with receipt.open('x',encoding='utf8') as f:json.dump(body,f)
        tmp=d/'panels.part'
        tmp.write_text(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(),done=i+1,total=101)),encoding='utf8')
        tmp.replace(d/'PANELS.json')
    h,t,gid,m=g.sample('0056')
    counts={'Source people':int(p.max()+1),'Source reports':len(c),'Excluded source reports':n-len(c),
            'Target people':int(gid.max()+1),'Target reports':len(h),'Excluded target reports':m-len(h),
            'Source half pairs':len(shapes),'Smallest source context count':min(context),
            'Paired halves selecting same full size':sum(a[1]==b[1] for a,b in shapes)}
    for i,size in enumerate(choice):counts[('Whole' if i==0 else 'Exclusion '+str(i))+' selected size']=size
    scores=np.zeros((3,5,len(t)))
    labels=['Marginal','Direct','Quadratic 1','Quadratic 2','Selected']
    fold=gen('target-calibration').permutation(gid.max()+1)[gid]%5
    for k in range(5):
        test=fold==k
        weight=1/np.bincount(gid[~test])[gid[~test]]
        marginal=((np.eye(6)[t[~test]]*weight[:,None,None]).sum(0)+1/6)/(np.unique(gid[~test]).size+1)
        for j in range(5):
            adj=fixed[0,j]*marginal/fixed[0,0]
            for v,a in enumerate([fixed[0,j],fixed[1,j],adj/adj.sum(-1,keepdims=True)]):
                scores[v,j,test]=-np.log(a[h[test],np.arange(12)[:,None],t[test].T]).mean(0)
    est={}
    for i,kind in enumerate(['Frozen','Unseen situation','Local calibration']):
        for j in range(4):
            label=kind+' gain over '+labels[j]
            gain=g.average(scores[i,j]-scores[i,4],gid)
            est[label]=(gain.mean(),interval(gain,u[3:]+label),len(gain))
    return compare(u,'OpenESM. Train on 0057 and score on 0056.',
        'Select the source size on separate development respondents. Refit the full source and 100 pairs of halves, each with five additional context exclusions. Apply the fixed scoring maps to the target, then adjust the marginal on training people only. Check all twelve paired intervals.',
        est,counts,'The transfer uses overlapping instruments and exposed records.')
