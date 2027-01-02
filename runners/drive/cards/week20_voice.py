"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import csv, hashlib, io, json, re, zipfile
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from .week20_source import BASE, entries, meta, pin, need, tick, controls, path, sha

FILES=BASE
HUMAN=False
PEAK=3
COUNTS={'c3':1085,'c3b':7000,'crema':7404,'ravdess':1440,'daunay':382}
PEOPLE={'c3':11,'c3b':20,'crema':91,'ravdess':24,'daunay':49}
def review(args):
    need(args and len(args)==len(set(args)) and set(args)<={'ravdess','crema','daunay','a2'},'Scope')
    return {k:[e['sha256'] for e in entries(k)]for k in args}
def grid(t,y,step):
    need(len(t)==len(y) and len(y)>0 and np.isfinite(t).all() and np.all(np.diff(t)==step),'Clock discontinuity')
def fixture():
    grid(np.arange(0,150,50),np.zeros(3),50)
    try:grid(np.array([0,50,50]),np.zeros(3),50)
    except ValueError:pass
    else:return False
    twin=np.repeat(np.arange(64).reshape(-1,1),2,axis=1)
    need(np.array_equal(twin.mean(axis=1),twin[:,0]) and not (twin*[1,-1]).mean(axis=1).any(),'Stereo')
    buf=io.BytesIO()
    wavfile.write(buf,16000,np.arange(4000,dtype=np.int16))
    rate,w=wavfile.read(io.BytesIO(buf.getvalue()))
    return rate==16000 and w.size==4000 and controls()

def waves(k,z,paths,d):
    files=[x for x in z.namelist() if x.lower().endswith('.wav')]
    if k=='crema':
        records=[json.loads(l) for l in paths['WAV_MANIFEST.jsonl'].read_text().splitlines()]
    elif k=='ravdess':
        records=[dict(member=s) for s in files if re.fullmatch(r'03-01-\d\d-\d\d-\d\d-\d\d-\d\d.wav',Path(s).name)]
    else:
        with paths['wav_manifest.csv'].open(encoding='utf-8-sig',newline='') as f:records=list(csv.DictReader(f))
    if k=='daunay':
        records=[r for r in records if r['is_highpass_75hz'].lower() in ('0','false')]
    need(len(records)==COUNTS[k] and len(set(files))==len(files) and
         len(set(x['member'] for x in records)&set(files))==len(records),'Wave inventory')
    seen={};speaker=set();scripts=set();rates=set();short=0;cross=0;stereo=0;opposed=0
    for ix,row in enumerate(records,1):
        member=row['member']
        data=z.read(member)
        digest=hashlib.sha256(data).hexdigest()
        if k!='ravdess':need(digest==row.get('sha256',row.get('wav_sha256')),'WAV digest')
        rate,x=wavfile.read(io.BytesIO(data))
        if x.ndim==2 and x.shape[1]==2:
            stereo+=1
            need(k=='ravdess' or int(row.get('channels',0))==2,'Undocumented stereo')
            mean=x.astype(float).mean(axis=1)
            opposed+=int(np.linalg.norm(mean)<0.1*np.linalg.norm(x.astype(float)))
            x=mean
        need(len(x)>0 and (x.ndim==1 or x.ndim==2 and x.shape[1]==1)
             and len(x)==int(row.get('frames',len(x))) and rate==int(row.get('rate_hz',row.get('rate',rate))),'WAV frames')
        rates.add(rate)
        short+=int(4*len(x)<rate)
        if k=='ravdess':
            tag=Path(member).stem.split('-')
            who,sentence=tag[-1],tag[4]
        elif k=='crema':who,sentence=Path(member).stem.split('_')[:2]
        else:who,sentence=row['speaker_token'],row.get('sentence_code','')
        speaker.add(who);scripts.add(sentence)
        if digest in seen:cross+=int(seen[digest]!=(who,sentence))
        seen[digest]=who,sentence
        if ix%250==0:tick(d,k,ix)
    need(len(speaker)==PEOPLE[k],'Speaker frame')
    if k in ('c3','c3b'):need(len(seen)==(1085 if k=='c3' else 6998),'Unique audio')
    return dict(stereo=stereo,destructive_downmix=opposed,people=len(speaker),scripts=len(scripts),decoded=len(records),unique=len(seen),
                cross_group_duplicates=cross,shorter_than_250ms=short,sample_rates=sorted(rates))
def execute(d,rec):
    out={}
    for k in rec['args']:
        paths={}
        for e in entries(k):
            name=Path(e['path']).name
            if k in ('crema','daunay') and not name.endswith(('.zip','.jsonl','manifest.csv')):continue
            tick(d,'digest '+k,len(paths))
            paths[name]=pin(e)
        if k=='a2':
            import pandas as pd
            schema=meta(k,'SCHEMA.json')['schema']
            t=pd.read_csv(paths['features_v2_spectral16.csv'],dtype={'speaker_token':str,'category_code':str})
            need(list(t.columns)==schema['fields'] and len(t)==32090,'Projection')
            mask=path('_handoffs/repo-requests/DC-20261226-R48/W18-CURATOR-CORRECTIONS/EMOGATOR_PARITY.bin')
            need(sha(mask)=='1438c6e7a5d28e30293a913e8c8dfed28da4e857933707f87085f211b787a294','Assignment')
            side=np.fromfile(mask,dtype=np.uint8)
            who=t.assign(side=side).groupby('speaker_token').side
            fine=t.iloc[:,3:].notna().all(axis=1)
            counts=np.bincount(who.first()).tolist()
            need(who.nunique().eq(1).all() and counts==[178,179],'Split')
            out[k]=dict(people=357,sides=counts,complete=int(fine.sum()),temporal=False)
        else:
            zpath,=[x for n,x in paths.items() if n.endswith('.zip')]
            with zipfile.ZipFile(io.BytesIO(zpath.read_bytes())) as z:
                out[k]=waves(k,z,paths,d)
    return dict(release=False,human_fold=False,checks=out)
