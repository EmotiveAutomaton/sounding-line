"""W16-SPEECH-2 canonical views of natural speech. Workstation CPU only.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: copying a target to a predictor or splitting
speakers biases the gain in the positive direction under the null. Missing
turns bias it in the negative direction under the alternative. Verify
membership before decoding. Under either hypothesis a key mismatch must
stop the read. A small or constant response never licenses a rank gain.
Verdict bands per arm, exhaustive: reject changed inputs, report a structural
hold on missing support, otherwise describe both directions. No causal word.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
from scipy.io import wavfile
from scipy.signal import resample_poly

from runners.stage14.common import read,filehash
from . import week16 as w, week16_bind_speech as sp, week16_channel_rank as channel
from . import week16_audit as audit,week16_support as sup,week16_hilton as h
from .week15 import require

MODEL=w.RAW.parent/'drive-content-features-v2'/'MODEL.json'
MODEL_SHA='3960d5b616a3364d19231cbdc82fd87b20ff5056e64b9226eb08ef0004a0c089'
POS=set('good great like love nice enjoy happy glad fun wonderful pleased excellent'.split())
NEG=set('bad awful dislike hate sad angry worried terrible upset horrible disappointed unpleasant'.split())
FILL=set('um uh erm hmm ah'.split())
HEDGE=set('maybe perhaps probably possibly guess think might'.split())


def model_files():
    require(filehash(MODEL)==MODEL_SHA,'Encoder receipt changed')
    m=read(MODEL)
    root=Path(m['path']).resolve()
    require(m['repo']=='sentence-transformers/all-MiniLM-L6-v2' and root.is_dir(),'Encoder unavailable')
    needed=['model.safetensors','config.json','tokenizer.json','tokenizer_config.json',
            'vocab.txt','special_tokens_map.json']
    for n in needed:
        p=root/n
        require(p.resolve().parent==root and filehash(p)==m['files'][n],'Encoder pin mismatch')
    return [MODEL,*[root/n for n in needed]]


def encoder():
    """Use only the local pinned safetensors and tokenizer. No downloads or remote code."""
    import torch
    from transformers import AutoTokenizer,AutoModel
    root=model_files()[1].parent
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    tokenizer=AutoTokenizer.from_pretrained(root,local_files_only=True,trust_remote_code=False,use_fast=True)
    model=AutoModel.from_pretrained(root,local_files_only=True,trust_remote_code=False,
                                    use_safetensors=True).to('cpu').eval()
    require(model.config.hidden_size==384 and all(p.device.type=='cpu' for p in model.parameters()),
            'Invalid model device or shape')
    def encode(text):
        tokens=tokenizer.encode(text,add_special_tokens=False,truncation=False,verbose=False)
        require(0<len(tokens)<100000,'Invalid utterance length')
        vec=np.zeros(384)
        with torch.inference_mode():
            for offset in range(0,len(tokens),254):
                chunk=tokens[offset:offset+254]
                ids=torch.tensor([[tokenizer.cls_token_id,*chunk,tokenizer.sep_token_id]],device='cpu')
                v=model(input_ids=ids,attention_mask=torch.ones_like(ids)).last_hidden_state.mean(1)[0].numpy()
                require(v.shape==(384,) and np.isfinite(v).all() and np.linalg.norm(v)>0,'Invalid sentence vector')
                vec+=len(chunk)*v/np.linalg.norm(v)
        return vec/len(tokens)
    probe='A speaker takes a turn.'
    require(np.array_equal(encode(probe),encode(probe)),'Unstable sentence encoding')
    return encode


def layout():
    files=sup.raw(sp.KEYS[0],'assets/filelist.csv')
    mt,ma=[sup.manifest(k)[0] for k in sp.KEYS[1:3]]
    audit.registered('SPEECH-bind',[files,mt,ma])
    allkeys=pd.read_csv(files,dtype=str,usecols=['file_id']).file_id
    require(allkeys.is_unique,'Duplicate recording')
    comp=sp.components(allkeys)
    maps={k:{} for k in ('1P-IS','transcript','vad','audio')}
    for f in [mt,ma]:
        for item in read(f)['files']:
            key=Path(item['path'])
            tag=key.parent.name
            if tag not in maps:
                continue
            require(sup.safe(item['path']) and key.stem not in maps[tag]
                    and (tag=='audio')==(f==ma),'Invalid recording index')
            maps[tag][key.stem]=item
    raw=set(maps['1P-IS'])
    require(len(raw)==491 and raw<=set(comp) and all(raw<=set(maps[t]) for t in maps),'Changed join')
    rows=read(w.completed('SPEECH-bind')/'RESULT.json')['rows']
    require(sup.count('1P-IS.joined',list(raw)) in rows and
            sup.count('1P-IS.components',['|'.join(comp[k]) for k in raw]) in rows,'Component drift')
    lookup=defaultdict(list)
    for k in maps['vad']:
        lookup[k.rsplit('_',1)[0]].append(k)
    valid=sorted(k for k in raw if maps['transcript'][k]['bytes'] and maps['vad'][k]['bytes'])
    speakers={k:sp.parse(k)[2] for k in valid}
    freq=Counter(speakers.values())
    use=[k for k in valid if freq[speakers[k]]>=2]
    partner={}
    for k in use:
        both=lookup[k.rsplit('_',1)[0]]
        require(len(both)==2 and k in both and all(comp[a]==comp[k] for a in both),'Partner identity')
        partner[k]=next(v for v in both if v!=k)
    clusters=sorted(set(comp[k] for k in use))
    people=sorted(set(speakers[k] for k in use))
    plan={i:int(sha256(('W16|1P-IS|'+'|'.join(c)).encode()).hexdigest(),16)%5
          for i,c in enumerate(clusters)}
    require((len(valid),len(use),len(people),len(clusters),len(set(plan.values())))==(483,447,96,20,4),
            'Changed matched support')
    group=np.array([clusters.index(comp[k]) for k in use])
    person=np.array([people.index(speakers[k]) for k in use])
    fold=np.array([plan[g] for g in group])
    return maps,use,partner,group,person,fold,plan


def payload(root,item):
    relative=Path(item['path'])
    require(sup.safe(item['path']) and relative.parts[:2]==('open',root.name)
            and 0<=item['bytes']<200*1024**2,'Bad media path or size')
    p=(root/Path(*relative.parts[2:])).resolve()
    require(p.is_relative_to(root) and p.stat().st_size==item['bytes'],'Wrong media extent')
    data=p.read_bytes()
    require(len(data)==item['bytes'] and sha256(data).hexdigest()==item['sha256'],'Recording digest')
    return data


def lines(data):
    return [json.loads(line) for line in data.decode('utf-8').splitlines() if line.strip()]


def intervals(rows,duration):
    out=[]
    for a,b in sorted((v['start'],v['end']) for v in rows):
        require(all(audit.valid(t) for t in (a,b)) and -.1<=a<=b<=duration+.25,'Invalid VAD clock')
        a,b=max(0,a),min(duration,b)
        if b<=a:
            continue
        if out and a<=out[-1][1]:
            out[-1][1]=max(out[-1][1],b)
        else:
            out.append([a,b])
    return np.asarray(out,float).reshape(-1,2)


def turns(own,other,duration):
    require(len(own)>0,'No usable speech interval')
    lengths=own[:,1]-own[:,0]
    total=lengths.sum()
    span=own[-1,1]-own[0,0]
    overlap=0.
    delays=[]
    for a,b in own:
        overlap+=np.maximum(0,np.minimum(b,other[:,1])-np.maximum(a,other[:,0])).sum()
        before=other[other[:,0]<=a]
        if len(before):
            delays.append(a-before[-1,1])
    require(0<total<=duration+.001 and overlap<=total+.001,'Timing support')
    def middle(x):
        return np.median(x) if len(x) else np.nan
    def spread(x):
        return np.ptp(np.quantile(x,[.25,.75])) if len(x) else np.nan
    return total,[1.-total/span,overlap/total,middle(delays),len(own)/duration,
                  middle(lengths),spread(lengths),spread(delays)]


def lexical(transcript,seconds,encode):
    text=' '.join(v['transcript'].strip() for v in transcript)
    tokens=re.findall(r'[a-z]+',text.casefold())
    require(len(tokens)>0 and seconds>0,'Empty transcript')
    def share(lexicon):
        return sum(v in lexicon for v in tokens)/len(tokens)
    return np.r_[encode(text),np.log(len(tokens)),np.log(seconds),share(POS)-share(NEG),share(FILL),share(HEDGE)]


def audio(data):
    fmt=h.metadata(BytesIO(data),len(data))
    require(fmt in ((3,1,48000,32),(1,1,48000,16)),'Unexpected natural recording format')
    rate,x=wavfile.read(BytesIO(data))
    require(x.ndim==1 and rate==48000 and np.isfinite(x).all(),'Invalid natural waveform')
    if x.dtype==np.int16:
        x=x.astype(np.float32)/32768
    require(x.dtype==np.float32 and np.max(np.abs(x))<=4 and np.std(x)>1e-10,'Invalid natural amplitude')
    return resample_poly(x,1,6).astype(float)


def prosody(x):
    duration=len(x)/8000
    pitch,fraction=h.rav.sound._pitch_and_fraction(x,8000)
    require(fraction is not None and 0<=fraction<=1,'No active frames')
    features=[np.nan]*4
    if len(pitch)>=10:
        st=12*np.log2(pitch)
        size=max(2,len(st)//5)
        features=[np.median(st),np.ptp(np.quantile(st,[.25,.75])),
                  np.median(st[-size:])-np.median(st[-2*size:-size]),np.median(abs(np.diff(st)))]
    def level(y):
        return 10*np.log10(max(np.mean(y*y),1e-24))
    half=len(x)//2
    return features+[level(x),level(x[half:])-level(x[:half]),h.rav.sound._bursts(x,8000)/duration,
                    fraction,1.-fraction]


def measure(controls,update):
    maps,keys,other,group,person,fold,plan=layout()
    metadata,recordings=[sup.locate(k) for k in sp.KEYS[1:3]]
    encode=encoder()
    text=[]
    acoustic=[]
    for i,k in enumerate(keys):
        def table(tag,key):
            return lines(payload(metadata,maps[tag][key]))
        x=audio(payload(recordings,maps['audio'][k]))
        t=len(x)/8000
        seconds,turn=turns(intervals(table('vad',k),t),intervals(table('vad',other[k]),t),t)
        text.append(lexical(table('transcript',k),seconds,encode))
        acoustic.append(prosody(x)+turn)
        if i%10==0 or i+1==len(keys):
            update('natural recordings',i+1,len(keys))
    a=np.asarray(acoustic)
    b=np.asarray(text)
    require(a.shape==(447,16) and b.shape==(447,389) and np.isfinite(b).all(),'Invalid paired grid')
    supported=np.isfinite(a).all(axis=0)
    a=a[:,supported]
    require(a.shape[1]>=6,'Insufficient acoustic columns')
    for values in (a,b):
        for speaker in np.unique(person):
            mask=person==speaker
            values[mask]-=values[mask].mean(axis=0)
    out={}
    for label,x,y in [('words_to_voice',b,a),('voice_to_words',a,b)]:
        # A lexical marker can be absent throughout a training bin. Do not score a constant target.
        if any((y[fold!=j].var(axis=0)==0).any() for j in set(fold)):
            out[label]=dict(held='Constant training target')
            continue
        fit=channel.compare(controls,x,y,group,fold,person,cluster_plan=plan)
        require(fit['groups']==20 and fit['people']==96 and not fit['retain'],'Changed split support')
        out[label]=dict(rank2=fit['comparisons']['rank2'],selected=sorted(set(fit['selected'])),
                        supported=sorted(set.intersection(*map(set,fit['supported']))))
    return dict(clips=len(keys),people=len(set(person)),groups=len(plan),features=a.shape[1],
                columns=np.flatnonzero(supported).tolist(),directions=out)
