"""Week 16 SPEECH source qualification. Never compare outcomes in this stage.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from . import week16_support as s
from .week16_inventory import SOURCES, safe, locate
from .week15 import require
import numpy as np
import pandas as pd

KEYS=SOURCES['SPEECH'].split()


def assemble(u,d,token,replay=False):
    return s.bundle(d,token,replay,bind)


def fixture(u):
    x=['V01_S001_I001_P001','V01_S001_I001_P002','V01_S002_I001_P002','V01_S003_I001_P003']
    c=components(x)
    require(c[x[0]]==c[x[2]]!=c[x[3]],'Repeated speaker split')
    return s.fixture(u)


from collections import defaultdict
import json,zipfile,re
import pyarrow.parquet as pq


def files():
    return [s.raw(KEYS[0],'assets/'+x+'.csv') for x in ['filelist','interactions','participants','relationships']]+[
        s.raw(KEYS[3],'Audio_Speech*.zip'),s.raw(KEYS[3],'*.xlsx'),s.raw(KEYS[4],'*raw.zip'),
        s.raw(KEYS[5],'participants.tsv'),
        s.REPO/'results/phase_2_4_stage_15/raw/theory-days-20261106/intake/output/go_emotions.parquet',
        s.raw(KEYS[7],'*.zip')]+[s.raw(k,'*_ts.tsv') for k in KEYS[8:11]]


def inputs(u):
    return s.pinned(KEYS,files())


def parse(key):
    m=re.fullmatch(r'V(\d+)_S(\d+)_I(\d+)_P([0-9A-Za-z]+)',key)
    require(m is not None,'Unrecognized side key')
    v,session,prompt,pid=m.groups()
    return (v,session),prompt,(v,pid)


def components(keys):
    # Sessions connect partners, and the same vendor/person connects sessions.
    index={}
    def root(x):
        index.setdefault(x,x)
        while x!=index[x]:
            index[x]=index[index[x]]
            x=index[x]
        return x
    for k in sorted(keys):
        session,_,speaker=parse(k)
        a,b=root(('session',)+session),root(('speaker',)+speaker)
        if a!=b:
            index[max(a,b)]=min(a,b)
    return {k:root(('session',)+parse(k)[0]) for k in keys}


def members(k):
    doc=s.manifest(k)[0]
    files=json.loads(doc.read_bytes())['files']
    streams=defaultdict(set)
    for entry in files:
        p=s.Path(entry['path'])
        require(safe(entry['path']) and len(entry['sha256'])==64 and entry['bytes']>=0,'Bad manifest entry')
        streams[p.parent.name].add(p.stem)
    return streams


def bind():
    side,inter,participants,rel,rav,ratings,care,films,go,ise,*diaries=files()
    df=pd.read_csv(side,dtype=str)
    require(df.file_id.is_unique,'Duplicate file key')
    sides=set(df.file_id)
    m=members(KEYS[1])
    audio=members(KEYS[2])['audio']
    pairs=components(sides)
    ia=pd.read_csv(inter,dtype=str,usecols=['prompt_hash','ipc_a','ipc_b'])
    valid={col:set(ia.loc[ia[col].notna(),'prompt_hash'].str.zfill(8)) for col in ['ipc_a','ipc_b']}
    rows=[]
    for label in ['1P-IS','3P-IS']:
        keys=m[label]
        fully=sides&keys&m['transcript']&m['vad']&audio
        def add(x,v):
            rows.append(s.count(label+'.'+x,sorted(v)))
        add('annotations',keys)
        add('transcript',keys&m['transcript'])
        add('vad',keys&m['vad'])
        add('audio',keys&audio)
        add('joined',fully)
        add('components',['|'.join(pairs[x]) for x in fully])
        add('speakers',['|'.join(parse(x)[2]) for x in fully])
        for col in valid:
            add(col,[x for x in fully if parse(x)[1] in valid[col]])
    with zipfile.ZipFile(rav) as z:
        rows.append(s.count('RAVDESS.actors',[s.Path(x).stem.split('-')[-1] for x in z.namelist()
                                            if safe(x) and x.lower().endswith('.wav')]))
    with zipfile.ZipFile(care) as z:
        rows.append(s.count('CARE.files',[x for x in z.namelist() if safe(x) and x.lower().endswith(('.wav','.mp3'))]))
    film=pd.read_csv(films,sep='\t',usecols=['participant_id'])
    rows.append(s.count('film.participant_id',film.participant_id.dropna()))
    g=pq.read_table(go,columns=['id','rater_id','example_very_unclear'],use_threads=False).to_pandas(use_threads=False)
    require(not g.duplicated(['id','rater_id']).any(),'Rater duplicate')
    for col in ['id','rater_id']:
        rows.append(s.count('GoEmotions.'+col,g[col],~g.example_very_unclear))
    for file in diaries:
        cols=[k for k in pd.read_csv(file,nrows=0,sep='\t') if k=='id' or k in ['worrying','nervous','depressed','stressed']
              or k.startswith(('int_','occup_')) and k.endswith(('angry','anxious','insecure','enthusiastic','sad','resentful'))]
        t=pd.read_csv(file,sep='\t',usecols=cols)
        rows+=s.table(file.name[:4],t,'id',cols[1:])
    return dict(sample=len(sides),rows=rows,missing_waveforms=len(m['1P-IS']-audio),
        limit='Inventory joins establish coverage. Decoding, role alignment and independent component support must be checked before scoring. No author or transcript was decoded.')
