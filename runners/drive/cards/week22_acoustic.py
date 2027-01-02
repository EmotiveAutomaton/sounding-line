"""Stage 15 Week 22, OS–OX. Blinded controls only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""
import csv, json, re, zipfile
from pathlib import Path
import numpy as np
from . import week22_bank as b, week20_source as src, week22_stats as st, week22_voice as v
from .week22_bank import sha, need, read, rng, atomic, now
HUMAN=False
PEAK=2
FILES=src.BASE+['week22_voice.py','week22_stats.py']
ARMS={'ravdess':('spoken','positive','rest'),'crema':('spoken',),'c3b':('spoken',),'c3':('positive',)}
SIZES={'ravdess':24,'crema':91,'c3b':20,'c3':11}

def review(args):
    k,arm=args
    need(arm in ARMS[k],'Actual source')
    out=src.completed('islands-'+k)
    ref=src.completed('frame-'+k)
    prior=src.LOCAL.parent.parent/'WAVE_INPUT_AUDIT.json'
    armproof=read(prior)['sources'][k]
    name=armproof['attempt']
    need(name=='wave-proof-'+k+('-repair1' if k=='ravdess' else '') and
         sha(src.LOCAL/name/'BLOCK_DONE.json')==armproof['terminal'],'Wave receipt')
    checked=src.completed(name)
    need(checked['verified'] and checked['frame']==ref['frame'] and checked['cross_fold']==0
        and ref['mask']==out['mask'] and out['all_speakers'] and out['joint_history']
        and not (ref['human_fold'] or ref['labels'] or out['human_fold']), 'Speaker proof')
    return dict(source=k,arm=arm,frame=ref['frame'],mask=out['mask'],
                inventory=[e['sha256'] for e in src.entries(k)],n=SIZES[k],panels=200)

def inventory(k):
    entries=src.entries(k)
    if k=='ravdess':
        e,=entries
        p=src.path(e['path'])
        need(p.stat().st_size==e['bytes'],'Changed archive')
        with zipfile.ZipFile(p) as z:
            for a in z.infolist():
                name=Path(a.filename)
                if not re.fullmatch(r'03-01-(?:[0-9]{2}-){4}[0-9]{2}\.wav',name.name):continue
                _,_,e,i,s,_,g=name.stem.split('-')
                yield (a.CRC,a.file_size),g,s,e,i
    else:
        file,=[src.pin(e)for e in entries if e['path'].lower().endswith(('.jsonl','manifest.csv'))]
        with file.open(encoding='utf-8-sig',newline='')as f:
            for row in (map(json.loads,f) if k=='crema' else csv.DictReader(f)):
                if k=='crema':
                    g,s,e,i=Path(row['member']).stem.split('_')
                else:
                    g,s,e,i=(row[q]for q in ['speaker_token','sentence_code','emotion','intensity'])
                yield row.get('sha256',row.get('wav_sha256')),g,s,e,i

def code(k,arm,e,i):
    if arm=='spoken':
        order={'crema':['NEU','DIS','ANG','FEA','HAP'],'ravdess':['01','07','05','06','03'],
               'c3b':['neutral','disgust','angry','fear','happy']}[k]
        return order.index(e) if e in order else -1
    if arm=='rest':
        return {'01':0,'02':1,'03':2,'05':3,'06':4}.get(e,-1)
    if k=='c3':
        if e=='achievement':return {'low':2,'peak':3}.get(i,-1)
        return {'surprise':0,'pleasure':1}.get(e,-1)
    if e=='03':return {'01':2,'02':3}[i]
    return {'01':0,'02':1}.get(e,-1)

def frame(k,arm,meta):
    # W20 decoded, byte-deduplicated and independently certified this order.
    index={}
    for key,*row in inventory(k):
        need(key and index.setdefault(key,row)==row,'Conflicting duplicate label')
    raw=src.LOCAL/('islands-'+k)/'work/support.npz'
    need(sha(raw)==meta['mask'],'Clip manifest')
    with np.load(raw,allow_pickle=False)as z:
        g,s,n=z['group'],z['script'],z['counts']
    actors,scripts,labels,levels=map(np.array,zip(*index.values()))
    for a,field in ((g,actors),(s,scripts)):
        need(np.array_equal(a,np.unique(field,return_inverse=True)[1]),'Prior group alignment')
    j=np.array([code(k,arm,e,i)for e,i in zip(labels,levels)])
    nclass=4 if arm=='positive' else 5
    keep=(n>0)&(j>=0)
    counts=np.bincount(g[keep]*nclass+j[keep],minlength=SIZES[k]*nclass).reshape(-1,nclass)
    valid=np.flatnonzero((counts>0).all(1))
    take=keep&np.isin(g,valid)
    u=set(range(SIZES[k]))
    safe=bool(len(valid)==len(u) and src.history(u,[u],[set(map(int,valid))]))
    return (take,g[take],j[take],levels[take],dict(history=safe,clips=int(take.sum()),
            speakers=len(valid),whole=len(u),inventory=len(n),classes=nclass))

def measures(arm,g,folds,x,j):
    if arm=='positive':return v.boundary(g,folds,x,j)
    z=v.normalize(g,x)
    avg=st.mean(5*g+j,z[:,0]).reshape(-1,5)
    if arm=='spoken':
        return np.column_stack([avg[:,1]-avg[:,0],v.classify(g,folds,z,j),avg[:,2:]-avg[:,1:2]])
    return np.column_stack([avg[:,1]-avg[:,0],avg[:,2:].mean(1)-avg[:,1]])

def verdict(arm,r):
    if arm=='spoken':return np.all(st.ztest(np.column_stack([-r[:,0],r[:,1]-.5,r[:,2:]])))
    return np.all(st.ztest(r))

def panel(i,k,arm,g,j,stress=False):
    r=rng('matched',k,arm,i)
    folds=st.folds(g,k)
    n=g.max()+1
    x=r.normal(size=(n,6))[g]+.65*r.normal(size=(len(g),6))
    if stress:x+=r.standard_t(4,x.shape)*.16
    calls=[]
    for condition in range(3):
        y=x.copy()
        if condition:y+=r.normal(size=(n,6))[g]*1.6
        if arm=='positive':
            y[j!=0,1]+=.95
            if condition==2:y[j==3,2]+=1.70
        elif arm=='spoken':
            y[j>=2,0]+=1.20
            if condition==1:y[j==1,0]+=.25
            if condition==2:y[j==1]+=np.array([-.25,.1,.1,.1,.1,.2])
        else:
            y[j>=2,0]+=1.20
            if condition==2:y[j==1,0]+=.40
        calls.append(verdict(arm,measures(arm,g,folds,y,j)))
    return calls

def fixture():
    need(code('ravdess','positive','03','01')==2 and code('ravdess','spoken','07','02')==1
         and code('c3','positive','pleasure','low')==1 and code('c3','positive','achievement','strong')==-1
         and code('crema','spoken','DIS','XX')==1,'Label direction')
    return v.fixture() and src.controls()

def execute(d,rec):
    k,arm=rec['args']
    _,g,j,_,support=frame(k,arm,rec['parameters'])
    if not support['history']:
        return dict(qualified=False,hold='Speaker coverage',support=support,human_fold=False,release=False)
    return b.bank(d,k+'-'+arm,['exchangeable','gain','separation'],
                  lambda i:panel(i,k,arm,g,j),2,dict(**rec['parameters'],support=support))
