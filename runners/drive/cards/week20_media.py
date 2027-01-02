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
    need(args and len(args)==len(set(args)) and set(args)<=set(COUNTS)|{'case','a2'},'Scope')
    return {k:[e['sha256'] for e in entries(k)]for k in args}
def grid(t,y,step):
    need(len(t)==len(y) and len(y)>0 and np.isfinite(t).all() and np.all(np.diff(t)==step),'Clock discontinuity')
def fixture():
    grid(np.arange(0,150,50),np.zeros(3),50)
    try:grid(np.array([0,50,50]),np.zeros(3),50)
    except ValueError:pass
    else:return False
    buf=io.BytesIO()
    wavfile.write(buf,16000,np.arange(4000,dtype=np.int16))
    rate,w=wavfile.read(io.BytesIO(buf.getvalue()))
    return rate==16000 and w.size==4000 and controls()

def case(z,d):
    names=z.namelist()
    old={}
    for key,clock,fields,step in [('annotations','jstime',['valence','arousal'],50),
              ('physiological','daqtime','ecg bvp gsr rsp skt emg_zygo emg_coru emg_trap'.split(),1)]:
        base='CASE_full/data/interpolated/'+key+'/'
        expected={base+'sub_'+str(i)+'.csv' for i in range(1,31)}
        need({s for s in names if s.startswith(base) and s.endswith('.csv')}==expected,'Pairing')
        import pandas as pd
        counts=[]
        changed=[]
        for i,member in enumerate(sorted(expected),1):
            with z.open(member) as f:
                need(f.readline().decode('ascii').strip().split(',')==[clock,*fields,'video'],'Channel or order')
            # Project clocks and stimulus identifiers only. Never project signal values here.
            with z.open(member) as f:
                tab=pd.read_csv(f,usecols=[clock,'video'])
            t=tab[clock].to_numpy()
            v=tab.video.to_numpy()
            grid(t,v,step)
            need(np.isfinite(v).all(),'Stimulus code')
            counts.append(len(v))
            if step==50:old[i]=(t,v)
            else:
                u,y=old[i]
                j=np.searchsorted(t,u)
                at=(j<len(t))&(u>=t[0])
                need(np.array_equal(t[j[at]],u[at]),'Clock overlap')
                changed.append([int((~at).sum()),int((v[j[at]]!=y[at]).sum())])
            tick(d,key,i)
        if step==50:n1=counts
    return dict(people=30,annotations=sum(n1),physiology=sum(counts),grid_ms=[50,1],
                streams=8,alignment_counts=np.sum(changed,axis=0).tolist(),matched=not np.any(changed),
                shortest_annotation_s=min(n1)*.05)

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
    seen={};speaker=set();scripts=set();rates=set();short=0;cross=0
    for ix,row in enumerate(records,1):
        member=row['member']
        data=z.read(member)
        digest=hashlib.sha256(data).hexdigest()
        if k!='ravdess':need(digest==row.get('sha256',row.get('wav_sha256')),'WAV digest')
        rate,x=wavfile.read(io.BytesIO(data))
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
    return dict(people=len(speaker),scripts=len(scripts),decoded=len(records),unique=len(seen),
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
            with zipfile.ZipFile(zpath) as z:
                out[k]=case(z,d) if k=='case' else waves(k,z,paths,d)
    return dict(release=False,human_fold=False,checks=out)
