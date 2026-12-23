"""How do clock time, waking and film timing relate to experience?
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

UNIT="R2-WASH-diurnal-atus"

import hashlib
import io
import zipfile
from scipy import signal

YEARS=(2010,2012,2013,2021)
WB,ACT,FILMS,NOTES='atus-wellbeing','atus-activity-who','emo-film-fmri-nonimages','emo-film-annotations'
KEY=['TUCASEID','TUACTIVITY_N']
RATINGS=['WUTIRED','WUSTRESS','WUHAPPY','WUMEANING']
CLOCK=tuple('ATUS '+name+' · '+term for name in RATINGS for term in
            ('24 h sine','24 h cosine','wake pressure per 0.1'))
PULSE=('EDA rise after surprise','EDA rise before surprise','EDA after minus before',
       'pulse log RMSSD on current anxiety','pulse log RMSSD on preceding anxiety',
       'pulse variability 30 s loss of persistence')
ALT=('recorded seconds','sampling index')
LABELS=CLOCK+tuple(a+' · '+v for a in ALT for v in PULSE)
LIMIT=('A 04:00 diary boundary and reported sleep approximate time awake. Time of day and wake pressure '
       'are correlated. Film annotations describe the stimulus. Skin conductance and pulse timing '
       'are motion-sensitive proxies. Loss of pulse persistence is neither an ECG measure nor an '
       'identified rate of stress decay. The two sample clocks are sensitivity analyses.')


def inputs(u):
    return ctl.inputs(UNIT,u)+[ctl.archive(k)/('MANIFEST.json' if k==ACT else 'SOURCE.json')
                               for k in (WB,ACT,FILMS,NOTES)]


def source(k):
    return {r['path']:r for r in read(ctl.archive(k)/'SOURCE.json')['local_files']}


def getzip(home,rec,member,cols):
    with zipfile.ZipFile(ctl.checked(home,rec)) as z, z.open(member) as f:
        return pd.read_csv(f,usecols=KEY+cols,dtype={'TUCASEID':'string'})


def minute(stamps):
    t=pd.to_timedelta(stamps,errors='coerce').dt.total_seconds()/60
    require(t.between(0,1440).all(),'Clock units')
    return (t-240)%1440


def diary(y):
    rec=next(v for k,v in source(WB).items()
             if k.endswith('wbact'+('-' if y==2021 else '_')+str(y)+'.zip'))
    weight='WUFNACTWT' if y==2021 else 'WUFNACTWTC'
    a=getzip(ctl.archive(WB),rec,'wbact_'+str(y)+'.dat',RATINGS+[weight])
    a=a.loc[a[['WUHAPPY','WUMEANING']].isin(range(7)).all(axis=1)&a[weight].gt(0)].copy()
    n=len(a)
    require(n==[37724,33298,30345,20277][YEARS.index(y)],'Episode frame')
    records=read(ctl.archive(ACT)/'MANIFEST.json')['files']
    def basic(kind,cols):
        row=next(r for r in records if r['year']==y and r['kind']==kind)
        return getzip(ctl.archive(ACT),row,row['member'],cols)
    b=basic('act',['TUSTARTTIM','TRCODE','TUACTDUR24'])
    b['start']=minute(b.TUSTARTTIM)
    b['end']=b.start+b.TUACTDUR24
    sleep=b[(b.TRCODE==10101)&(b.start<60)&(b.TUACTDUR24>=60)]
    wake=sleep.groupby('TUCASEID').end.max().rename('wake')
    c=basic('who',['TUWHO_CODE'])
    c=c[c.TUWHO_CODE.between(18,62)].drop_duplicates(KEY+['TUWHO_CODE'])
    groups=c.sort_values('TUWHO_CODE').groupby(KEY).TUWHO_CODE.agg(tuple).rename('company')
    t=a.merge(b,on=KEY,validate='1:1').join(wake,on='TUCASEID').join(groups,on=KEY)
    require(len(t)==n,'Unmatched episode')
    t=t.dropna(subset=['company','wake'])
    t=t[(t.start>=t.wake)&(t.TUACTDUR24>0)&(t.TRCODE>0)&t[RATINGS].isin(range(7)).all(axis=1)
        &t.company.map(lambda c:len(c)==1 or min(c)>19)].copy()
    t['stratum']=t.groupby(['TRCODE','company'],sort=False).ngroup()
    t=t[t.groupby('stratum').TUCASEID.transform('nunique')>=11].copy()
    t['year']=y
    t['wt']=t[weight]/t[weight].sum()
    return t


def within(z,wt,g):
    den=np.bincount(g,weights=wt)
    means=np.array([np.bincount(g,weights=wt*v)/den for v in z.T]).T
    a=z-means[g]
    x,y=a[:,:3],a[:,3:]
    gram=(x.T*wt)@x
    require(np.linalg.cond(gram)<1e7,'Clock rank')
    beta=np.linalg.solve(gram,(x.T*wt)@y)
    influence=(y-x@beta)[:,:,None]*np.linalg.solve(gram,x.T*wt).T[:,None,:]
    return beta.T.ravel(),influence.reshape(len(x),-1)


def atus():
    t=pd.concat([diary(y) for y in YEARS],ignore_index=True)
    g=t.groupby(['year','stratum'],sort=False).ngroup().to_numpy()
    people=t.groupby(['year','TUCASEID'],sort=False).ngroup().to_numpy()
    hour=(t.start+t.TUACTDUR24/2)/60
    phase=(hour+4)*np.pi/12
    s=10*(1-np.exp(-(hour-t.wake/60)/18))
    z=np.column_stack([np.sin(phase),np.cos(phase),s,t[RATINGS]])
    pt,score=within(z,t.wt.to_numpy(),g)
    require(np.max(np.abs(score.sum(0)))<1e-7,'Score centering')
    n=int(people.max()+1)
    diffs=np.zeros((n,len(pt)))
    np.add.at(diffs,people,score)
    rand=ctl.rng([UNIT,'whole diaries'])
    sims=np.array([pt+np.bincount(rand.integers(n,size=n),minlength=n)@diffs for _ in range(2000)])
    return [ctl.entry(k,p,b,n,len(t)) for k,p,b in zip(CLOCK,pt,sims.T,strict=True)]


def payload(root,home,r):
    path=root/r['path']
    require(path.is_relative_to(home) and path.resolve(strict=True)==path,'Path mismatch')
    content=path.read_bytes()
    require(len(content)==r['bytes'] and hashlib.sha256(content).hexdigest()==r['sha256'],'File changed')
    return io.BytesIO(content)


def zscore(v):
    return (v-v.mean())/v.std()


def slope(x,y):
    a=np.column_stack([np.ones(len(y)),np.linspace(-1,1,len(y)),*x])
    use=np.isfinite(a).all(axis=1)&np.isfinite(y)
    a,b=a[use],y[use]
    if len(a)<max(9,.7*len(y)) or b.std()<1.e-8 or np.min(a[:,2:].std(axis=0))<1.e-8:
        return None
    a[:,2:]=zscore_columns(a[:,2:])
    if np.linalg.cond(a)>100:
        return None
    return np.linalg.lstsq(a,zscore(b),rcond=None)[0][2:]


def zscore_columns(a):
    return (a-a.mean(0))/a.std(0)


def signals(ppg,eda,ann):
    # 100 Hz after 10 ms boxcar averaging. Do not bridge invalid samples.
    n=len(ann)
    if not np.isfinite(ppg).all() or not np.isfinite(eda).all() or n<330:
        return None
    s,a=ann.T
    v=eda.reshape(n,100)
    width=np.ptp(v,axis=1)
    med=np.median(width)
    if med<=0 or np.std(ppg)<1e-9:
        return None
    rise=np.diff(np.median(v,axis=1),prepend=np.nan)
    bad=(width>20*med)|(width==0)
    rise[bad|np.r_[False,bad[:-1]]]=np.nan
    rise=np.arcsinh(np.maximum(rise,0)/med)
    early=np.mean([rise[i:n-8+i] for i in range(4)],axis=0)
    late=np.mean([rise[i:n-8+i] for i in range(5,9)],axis=0)
    x=[s[4:-4],a[4:-4]]
    before,after=slope(x,early),slope(x,late)
    if before is None or after is None:
        return None
    filtered=signal.sosfiltfilt(signal.butter(3,[.6,3.6],fs=100,btype='bandpass',output='sos'),ppg)
    peaks=signal.find_peaks(filtered,distance=33,prominence=.35*filtered.std())[0]
    blocks=n//30
    pulse=np.full(blocks,np.nan)
    for j in range(blocks):
        ticks=peaks[(peaks>=3000*j)&(peaks<3000*(j+1))]
        intervals=np.diff(ticks)*10.
        if len(ticks)<18 or ticks[-1]-ticks[0]<2650:
            continue
        good=(intervals>=330)&(intervals<=1500)
        good&=np.abs(intervals-np.median(intervals))<.35*np.median(intervals)
        if good.mean()<.85:
            continue
        change=np.diff(intervals)[good[:-1]&good[1:]]
        if len(change)>=14 and np.any(change):
            pulse[j]=np.log(np.mean(change**2))*.5
    anxiety=a[:30*blocks].reshape(-1,30).mean(1)
    # Use common pulse scale for both sides of the lag equation.
    valid=np.isfinite(pulse[1:])&np.isfinite(pulse[:-1])
    if valid.sum()<9 or valid.mean()<.65:
        return None
    prev=pulse[:-1][valid]
    cur=pulse[1:][valid]
    if min(prev.std(),cur.std())<1.e-8:
        return None
    abc=slope([anxiety[1:],anxiety[:-1],pulse[:-1]],pulse[1:])
    if abc is None:
        return None
    return np.array([after[0],before[0],after[0]-before[0],abc[0],abc[1],1-abc[2]*cur.std()/prev.std()])


def extract(frame,onset,duration,ann,fs,offset):
    t=frame[:,0]
    if not np.isfinite(t).all() or len(t)<2 or fs!=1000 or np.max(np.abs(np.diff(t)-1/fs))>.0001:
        return None
    fs=int(fs)  # The sidecar encodes 1000.0, a frequency rather than a slice index.
    n=min(int(duration),len(ann))
    out=[]
    for start in (t[0],offset):
        pos=round((onset-start)*fs)
        if pos<0 or pos+n*fs>len(t):
            return None
        data=frame[pos:pos+n*fs,1:].reshape(n*100,10,2).mean(axis=1)
        v=signals(*data.T,ann[:n])
        if v is None:
            return None
        out.extend(v)
    return out


def films(d):
    root=ctl.root()
    f=source(FILMS)
    a=source(NOTES)
    anns={}
    for p,v in a.items():
        if '/Annot_' not in p or not p.endswith('_stim.tsv.gz'):
            continue
        info=read(ctl.checked(ctl.archive(NOTES),a[p.replace('.tsv.gz','.json')]))
        require(info['SamplingFrequency']==1 and info['StartTime']==0,'Annotation clock')
        tbl=pd.read_csv(ctl.checked(ctl.archive(NOTES),v),compression='gzip',sep='\t',
                        header=None,names=info['Columns'])
        name=Path(p).name.split('_')[1].lower()
        anns[name]=tbl[['Surprise','Anxiety']].to_numpy(float)
    require(len(anns)==14,'Film mapping')
    within_person={}
    home=ctl.archive(FILMS)
    streams=[p for p in f if p.endswith('_physio.tsv.gz') and '_task-Rest_' not in p and '_task-Error_' not in p]
    require(len(streams)==419,'Unexpected film release')
    valid=0
    for i,p in enumerate(sorted(streams)):
        if i%10==0:
            atomic(d/'FILM_PROGRESS.json',dict(at=now(),visited=i,streams=len(streams),matched=valid))
        evt=p.replace('_task-','_task-scan_acq-').replace('_physio.tsv.gz','_events.tsv')
        meta=p.replace('.tsv.gz','.json')
        name=p.split('_task-')[-1].split('_')[0].lower()
        if evt not in f or meta not in f or name not in anns:
            continue
        events=pd.read_csv(payload(root,home,f[evt]),sep='\t')
        film=events[events.trial_type=='film']
        js=read(ctl.checked(home,f[meta]))
        if len(film)!=1 or js['Columns'][:3]!=['time','PPG - PPG100C','EDA - EDA100C-MRI']:
            continue
        onset,duration=film[['onset','duration']].iloc[0]
        if not (np.isfinite(onset) and np.isfinite(duration) and onset>0 and duration>0
                and abs(duration-len(anns[name]))<=15):
            continue
        tab=pd.read_csv(payload(root,home,f[p]),sep='\t',header=None,usecols=[0,1,2],
                        na_values=['n/a'],compression='gzip',dtype=float)
        v=extract(tab.to_numpy(),onset,duration,anns[name],js['SamplingFrequency'],js['StartTime'])
        if v is not None:
            within_person.setdefault(Path(p).name.split('_')[0],[]).append(v)
            valid+=1
    atomic(d/'FILM_PROGRESS.json',dict(at=now(),visited=len(streams),streams=len(streams),matched=valid))
    return ctl.averages([UNIT,'films'],[np.mean(v,axis=0) for v in within_person.values()],
                        LABELS[len(CLOCK):],valid)


def fixture(u):
    require(list(minute(pd.Series(['04:00:00','00:00:00'])))==[0,1200],'Midnight')
    g=ctl.rng(UNIT)
    h=g.normal(size=(100,3))
    groups=np.arange(100)%4
    truth=g.normal(size=(3,4))
    pt,err=within(np.column_stack([h,h@truth+groups[:,None]]),np.ones(100),groups)
    require(np.allclose(pt,truth.T.ravel()) and np.max(np.abs(err))<1e-8,'Clock recovery')
    n=600
    ann=g.normal(size=(n,2))
    t=np.arange(n*100)/100
    ppg=np.sin(2*np.pi*(1.18*t+.15*np.sin(.87*t)))+.04*g.normal(size=len(t))
    # Plant an increment, because the target is a rise rather than a level.
    eda=np.repeat(np.cumsum(np.roll(ann[:,0],2)),100)+.1*g.normal(size=len(t))
    out=signals(ppg,eda,ann)
    require(out is not None and out[2]>0 and signals(ppg*0,eda,ann) is None,'Pulse and lag')
    require(extract(np.zeros((30,3)),1,12,ann,1000,0) is None,'Gapped clock')
    frame=np.column_stack([np.arange(n*1000)/1000,np.repeat(ppg,10),np.repeat(eda,10)])
    require(np.allclose(extract(frame,0,n,ann,1000.0,0),np.tile(out,2)),'Two-clock slice')
    return dict(clock=True,support=True,lag=True)


def assemble(u,d,token,replay=False):
    return ctl.assemble(UNIT,d,token,replay,dict(atus=atus,films=lambda:films(d)),LIMIT)
