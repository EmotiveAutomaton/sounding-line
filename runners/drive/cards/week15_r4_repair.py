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

from .week15_r4_common import compare,check,gen,interval,sources,FOLDER,ROOT,read
from . import week15_r4_diary as di
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binomtest

FIELDS=['status_criticised','status_ignored','int_angry','int_sad']
CLOCKS={'0039':('loneliness','depressed',10,'e5881d535fc47e02c6d13ac658152e99465892ea84f2ee935f6f5346bfc6ed75'),
        '0072':('connected','parent_happy',6,'767cc1edcdfdf48b799499f07f02a1d3e3978dc10148c20f530e3b126afc284e')}

def calendar_input(u):
    prior,=(ROOT/'.agent-state/drive-20261219/week14/reviews').glob(u[3:]+'-*.json')
    sha=CLOCKS[u[-4:]][3]
    raw,=[Path(f) for f,h in read(prior)['pins'].items() if h==sha]
    return raw,sha

def inputs(u):
    if 'calendar' in u:
        p,h=calendar_input(u)
        pins={p:h}
    else:pins=di.inputs(u)
    return {**sources(u,__file__),**pins,FOLDER/'REPLAY_REPAIR.md':None,ROOT/'tools/week15_follow.py':None}

def runs(key,u):
    a,b,steps,_=CLOCKS[key]
    f=pd.read_csv(calendar_input(u)[0],sep='\t',usecols=['id','day',a,b],dtype={'id':str}).dropna()
    days=f[['id','day']].drop_duplicates()
    days['elapsed']=days.day-days.groupby('id').day.transform('min')
    h=days.loc[days.elapsed<13]
    mask=pd.crosstab(h.id,h.elapsed).reindex(columns=range(13),fill_value=0).to_numpy()>0
    check(mask[:,0].all() and mask.any(0).all(),'Schedule')
    return mask,steps

def weights():
    days=np.arange(-4,9,dtype=float)
    pulse=np.where(days>=0,np.exp(-days/3),0.)
    q,_=np.linalg.qr(np.c_[days,np.ones(len(days))])
    v=pulse-q@(q.T@pulse)
    return days,pulse,v/np.linalg.norm(v)

def calendar(u):
    mask,step=runs(u[-4:],u)
    t,pulse,v=weights()
    def bank(name):
        rng=gen(u[3:],name)
        a,b=rng.normal(size=(2,200,*mask.shape))
        return .5+.16*a,.5+.16*(.5*a+np.sqrt(.75)*b)
    def grid(x):return np.rint(step*x.clip(0,1))/step
    def summary(a,b,m=mask):
        return (((grid(a)-grid(b))*m).sum(1)/m.sum(-2))@v
    limit=np.quantile(summary(*bank('stable-cal')),.95,method='higher')
    counts={'People':len(mask),'Observed calendar cells':mask.sum(),'Fewest contributors':mask.sum(0).min()}
    estimates={}
    def audit(tag,a,b,m=mask):
        hits=int((summary(a,b,m)>limit).sum())
        estimates[tag]=(hits,np.array(binomtest(hits,200).proportion_ci())*200,200)
        return hits
    a,b=bank('response')
    x=a+.05*pulse
    n=audit('Pulse',x,b)
    audit('Reporting twin',x,b)
    audit('Stable',a,b)
    audit('Delayed pulse',a+.05*np.roll(pulse,1)*np.where(t<1,0,1),b)
    audit('Half leakage',x,b+.025*pulse)
    audit('Pulse with selective loss',x,b,mask&((t<0)|(t>2)|(gen(u[3:],'missing').random(x.shape)>.5)))
    peak={}
    for j in [-2,-1,0,1,2,'plateau','trend']:
        def effect(day):
            if j=='trend':return .005*day
            if j=='plateau':return .1*((day>=-1)&(day<=4))
            return .1*(day>=j)
        z=effect(t)
        x,y=bank('common'+str(j))
        for lab,r in zip(['Matched','Lower','Higher','Late'],[z,.8*z,1.2*z,effect(t-1)]):
            peak[lab]=max(peak.get(lab,0),audit(lab+' '+str(j),x+z,y+r))
    for tag,hits in peak.items():
        counts[tag+' maximum']=hits
        counts[tag+' held']=int(hits>=21 or n<160)
    return compare(u,'Generated responses on the first thirteen joint diary days including holes, '+u[-4:]+'.',
        'Rebuild the calendar from item presence. Project exponential decay away from level and linear trend. Compare 200 rounded correlated response panels per condition with a fresh stable calibration. Recompute exact binomial limits.',estimates,counts)

def forms(k,cols):
    f=di.answered(k,cols)
    return f[f.interaction.eq(1)].reset_index(drop=True)

def consecutive(f,cols):
    keep=(f.day.diff()==0)&f.id.eq(f.id.shift())
    before=f.shift()[cols].add_prefix('first_')
    z=pd.concat([f[['id','created','answered',*cols]],before],axis=1)
    z['minutes']=(f.created-f.answered.shift())/60
    return z.loc[keep]

def roles(u):
    fields=['int_angry','int_sad','status_criticised','status_respected','comfort']
    f=forms('0057',fields+di.PARTNERS)
    f['role']=f[di.PARTNERS].bfill(axis=1).iloc[:,0]
    p=consecutive(f,fields+['role'])
    c=p.loc[p.minutes>0].dropna()
    flag=c.role.eq(c.first_role)
    z=c.loc[flag.groupby(c.id).transform('nunique')==2]
    s=flag.loc[z.index].to_numpy(float)
    person,idn=np.unique(z.id,return_inverse=True)
    total=len(person)
    counts={'Original pairs':len(p),'Strict clock':(p.minutes>0).sum(),'Complete pairs':len(c),
          'Both role types':len(z),'Both role types contributors':total,'Same role retained':s.sum()}
    estimates={}
    for tag,src,dst in [('Forward','first_',''),('Reverse','','first_')]:
        a=z[[src+j for j in fields[:3]]].to_numpy(float)
        b=z[[dst+j for j in fields]].to_numpy(float)
        mat=np.column_stack((a,b[:,2:],np.log1p(z.minutes.to_numpy()),s,b[:,3:]*s[:,None],b[:,:2]))
        centered=mat-pd.DataFrame(mat).groupby(idn).transform('mean').to_numpy()
        xtx=np.zeros((total,10,12))
        np.add.at(xtx,idn,centered[:,:10,None]*centered[:,None,:])
        def solve(t):return np.linalg.solve(t[...,:10],t[...,10:])[...,-2:,:]
        point=solve(xtx.sum(0))
        w=gen(u[3:]+tag).multinomial(total,np.full(total,1/total),size=2000)
        ci=np.quantile(solve((w@xtx.reshape(total,-1)).reshape(-1,10,12)),[.025,.975],axis=0)
        for i,j in np.ndindex(2,2):
            name=' '.join([tag,['respect','comfort'][i],['anger','sadness'][j]])
            estimates[name]=(point[i,j],ci[:,i,j],total)
    return compare(u,'Complete consecutive reports in 0057 with both same and different role codes.',
       'Remove the person mean from outcomes and predictors, including interactions. Accumulate respondent cross-products and resample 2,000 times in both time directions.',estimates,counts,'A category can refer to more than one partner.')

def average(y,p):
    ix=np.unique(p,return_inverse=True)[1]
    return np.bincount(ix,weights=y)/np.bincount(ix)

def losses(models,y,p,fold):
    def candidate(a,train,test):
        scale=a[train].std(0)
        z=np.column_stack((np.ones(len(p)),(a-a[train].mean(0))/np.where(scale>1e-7,scale,1)))
        w=1/np.bincount(p[train])[p[train]]
        gram=z[train].T*w
        rhs=gram@(y[train,None]<=np.arange(5))
        cov=gram@z[train]
        diag=np.eye(len(cov));diag[0,0]=0
        output=[]
        for alpha in np.logspace(-4,3,8):
            cdf=z[test]@np.linalg.solve(cov+alpha*diag,rhs)
            mass=np.diff(np.maximum.accumulate(cdf.clip(0,1),axis=1),axis=1,prepend=0.,append=1.)
            output.append(-np.log(.999*mass[np.arange(len(mass)),y[test]]+.001/6))
        return output
    result=np.full(len(p),np.nan)
    for j in range(5):
        out=fold==j
        val=fold==(j+1)%5
        options=[(average(loss,p[val]).mean(),i,k) for i,a in enumerate(models)
                 for k,loss in enumerate(candidate(a,~(out|val),val))]
        _,best,lam=min(options)
        result[out]=candidate(models[best],~out,out)[lam]
    check(np.isfinite(result).all(),'Fold coverage')
    return result

def adjacent(u):
    key=u[-4:]
    j=int('disregard' in u)
    p=consecutive(forms(key,FIELDS),FIELDS)
    dt=p.minutes.gt(0)&p.minutes.le(1440)
    z=p[dt].dropna()
    ids=np.unique(z.id,return_inverse=True)[1]
    lag=z.minutes.to_numpy()
    a,b=[z[[prefix+c for c in FIELDS]].to_numpy()-1 for prefix in ('first_','')]
    fold=gen('adjacent',key).permutation(ids.max()+1)[ids]%5
    cue,prior,other=a[:,j],a[:,2+j],a[:,3-j]
    y=b[:,2+j].astype(int)
    raw=np.column_stack([a,prior**2,cue*prior,np.log1p(lag),np.log1p(lag)*prior])
    direct=losses([raw],y,ids,fold)
    estimates={}
    def save(tag,arr):
        estimates[tag]=(arr.mean(),interval(arr,u[3:]+tag),len(arr))
    save('Direct loss',average(direct,ids))
    band=np.digitize(lag,[90,240,720])
    aug=[]
    for name,block in [('Smooth',np.exp(-lag[:,None]/np.array([30,90,240,720]))),('Binned',np.eye(4)[band])]:
        aug.append(losses([np.column_stack([raw,block,cue[:,None]*block,prior[:,None]*block])],y,ids,fold))
        save(name+' gain',average(direct-aug[-1],ids))
    save('Smooth over binned',average(aug[1]-aug[0],ids))
    weights=np.zeros(len(ids))
    for h in range(5):
        train=(fold!=h)&(a[:,:2].max(1)<=1)
        x=other[train]
        wt=1/np.bincount(ids[train])[ids[train]]
        xc=x-np.average(x,weights=wt)
        weights[fold==h]=np.average(xc*prior[train],weights=wt)/np.average(xc**2,weights=wt)
    counts={'Adjacent pairs':len(p),'Ordered within one day':dt.sum(),'Complete pairs':len(z),
            'Contributors':ids.max()+1,'Earlier high cue':(cue>=3).sum()}
    for off in [-1,0,1]:
        for i in range(4):
            sub=((band+off).clip(0,3)==i)&(cue>=3)
            if np.unique(ids[sub]).size<20:continue
            for v in (0.,.8,1.,1.2):
                tag=f'Shift {off} band {i+1} loading {v}'
                adjust=y-prior-v*weights*(b[:,3-j]-other)
                save(tag,average(adjust[sub],ids[sub]))
    return compare(u,'Paired same-day interactions in '+key+' with a positive gap under one day.',
        'Forecast the next rating from earlier appraisals. Compare smooth and discrete gap features with person-fold ridge tuning. Repeat the high-cue comparison with shifted bins and four training reference loadings.',estimates,counts)

def history_codes(records):
    # Keep the first-seen order used by the seeded respondent folds.
    ids = np.asarray([row[0] for row in records], dtype=object)
    return pd.factorize(ids, sort=False)[0]

def histories(u):
    k=u[-4:]
    react='reactivation' in u
    f=forms(k,FIELDS+(di.PARTNERS if k=='0057' else []))
    f['role']=f[di.PARTNERS].bfill(axis=1).iloc[:,0].fillna(-1) if k=='0057' else -1.
    records=[]
    for (person,_),day in f.groupby(['id','day'],sort=False):
        if len(day)<4:continue
        a=day[FIELDS+['created','answered','role']].to_numpy(float)
        for i in range(3,len(a)):
            block=a[:i+1]
            if not np.isfinite(block).all() or (block[1:,4]<=block[:-1,5]).any():break
            elapsed=(a[i,4]-a[:i,5])/60
            if elapsed[0]>1440:continue
            r=a[i-1:i+1,6]
            records.append((person,block[:,:4]-1,elapsed,int((r>=0).all() and r[0]==r[1]),int(r.min()<0)))
    p=history_codes(records)
    fold=gen('history',k).permutation(p.max()+1)[p]%5
    band=np.digitize([r[2][-1] for r in records],[90,240,720])
    counts={'Interaction reports':len(f),'Eligible histories':len(p),'Distinct contributors':p.max()+1}
    estimates={}
    for j,name in enumerate(['Criticism','Disregard']):
        out=2+j if react else 3
        y=np.array([r[1][-1,out] for r in records]).astype(int)
        def construct(rec,rev):
            _,z,gap,same,missing=rec
            past=z[:-1][::-1] if rev else z[:-1]
            a,b=past[:,j],past[:,1-j]
            c=z[-1,j];h=past[-1,out]
            core=[c,z[-1,1-j],h,h*h,c*c,c**3,c*h,np.log1p(gap[-1]),same,missing,c*same,len(a),
                a.mean(),b.mean(),a[-1],a[-1]-a[0],c*a.mean(),past[:,out].mean(),(a>2.5).sum(),int(a[-1]>2.5)]
            surprise=c-a.mean()
            precision=np.sqrt((len(a)+2)/(((a-a.mean())**2).sum()+3))
            decay=np.exp(-gap[None,:]/np.array([30,90,240,720])[:,None])
            return np.r_[core,surprise**2,precision,precision*surprise,(decay@a)/decay.sum(1),(decay@b)/decay.sum(1)]
        variants=['shift','gain','unrelated'] if react else ['surprise','precision']
        values={}
        for rev in (False,True):
            table=np.array([construct(row,rev) for row in records])
            base=table[:,:20]
            for key in (['base',variants[1]] if rev else ['base',*variants]):
                if key=='base':models=[base]
                elif key in ('surprise','precision'):models=[table[:,:21 if key=='surprise' else 23]]
                else:
                    start=27 if key=='unrelated' else 23
                    models=[np.c_[base,col] if key=='shift' else np.c_[base,col,col*base[:,0]] for col in table[:,start:start+4].T]
                label=key if not rev else ('reverse base' if key=='base' else 'reverse')
                values[label]=losses(models,y,p,fold)
        for lo,hi in [('base',v) for v in variants]+[(variants[0],variants[1]),('reverse base','reverse')]:
            diff=values[lo]-values[hi]
            for idx,tail in enumerate(['','0 to under 90','90 to under 240','240 to under 720','720 to 1440']):
                if idx and (lo!='base' or hi!=variants[1]):continue
                mask=p>=0 if not idx else band==idx-1
                if np.unique(p[mask]).size<20:continue
                tag=f'{name} {hi} over {lo} {tail}'.rstrip()
                a=average(diff[mask],p[mask])
                estimates[tag]=(a.mean(),interval(a,(u[3:],tag)),len(a))
    return compare(u,'Earlier nonoverlapping reports on the same day, '+k+'.',
        'Construct complete histories in submission order, with current cues but no current feelings in the design. Tune decay and ordinal penalty on development respondents only. Refit on all training respondents. Reverse earlier observations for the diagnostic.',estimates,counts)

def fixture(u):
    days,_,w=weights()
    check(abs(w@days)<1e-10 and abs(w.sum())<1e-10,'Trend')
    frame=pd.DataFrame(dict(id=['a']*4+['b'],day=[1,1,3,3,3],created=[1,8,20,23,31],answered=[3,9,25,27,32]))
    check(consecutive(frame,[]).minutes.tolist()==[5/60,-2/60],'Gap and id')
    p=np.arange(30)
    z=losses([np.zeros((30,2))],p%6,p,p%5)
    check(np.allclose(z,np.log(6)),'Uniform')
    if 'certainty' in u or 'reactivation' in u:
        codes=history_codes([('z',),('02',),('z',),('2',),('02',)])
        check(codes.tolist()==[0,1,0,2,1],'First-seen history IDs')
        return dict(gap=True,trend=True,held_people=True,history_codes=True)
    return dict(gap=True,trend=True,held_people=True)

def run(u,d):
    if 'calendar' in u:return calendar(u)
    if 'role-' in u:return roles(u)
    if 'adjacent' in u:return adjacent(u)
    check('certainty' in u or 'reactivation' in u,'Unregistered')
    return histories(u)
