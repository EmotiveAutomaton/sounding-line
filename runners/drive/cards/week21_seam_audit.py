"""W21 primary Seamless roster diagnostic after coverage refusal. Regenerate historical contributors from masks.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
from collections import defaultdict
import csv
import hashlib
import re
from pathlib import Path
from . import week21_bind as bb
from . import week21_bank as bank
from .week21_run import LOCAL,sha,read,need,freeze
FILES=bank.FILES+['week21_bind.py']
HUMAN=False
PEAK=4
TBL='open/seamless-interaction-tables/SOURCE.json'
T35='open/seamless-interaction-audio/SOURCE_20261204_T35.json'
PINS={TBL:'58d5fcd6fb99475289fdfb02adfc11c4f6a3587d21faac0ec084b40fa0c6e2c6',
      T35:'546108a3417877784f990c86530d7fb364cf6f46267f3a7a8e36bfec0fc603c2'}
def review(args):
    need(args==['seamless'],'Route')
    for path,digest in PINS.items():need(sha(bb.prior.path(path))==digest,'Manifest pin')
    need(bank.receipt('bind-voice')['checks']['seamless']['inventory']==[32,264711],'Initial inventory')
    return dict(tables=PINS[TBL],audio=PINS[T35],voice=sha(LOCAL/'bind-voice/BLOCK_DONE.json'))

def parse(key):
    m=re.fullmatch(r'V(\d+)_S(\d+)_I(\d+)_P([0-9A-Za-z]+)',key)
    need(m is not None,'Unexpected file key')
    v,s,i,p=m.groups()
    return (v,s),i,(v,p)

def components(keys):
    index={}
    def root(x):
        index.setdefault(x,x)
        while x!=index[x]:
            index[x]=index[index[x]]
            x=index[x]
        return x
    for key in sorted(keys):
        s,_,p=parse(key)
        a,b=root(('s',)+s),root(('p',)+p)
        index[max(a,b)]=min(a,b)
    return {k:root(('s',)+parse(k)[0]) for k in keys}

def history(active,sets,universe):
    return bb.prior.history(universe,sets,[active])

def fixture():
    a,b,c,d='V1_S1_I2_P7 V1_S1_I2_P8 V1_S2_I1_P8 V1_S3_I2_P9'.split()
    C=components([a,b,c,d])
    return C[a]==C[b]==C[c]!=C[d] and bb.fixture()

def table(t,name):
    obj,=[x for x in t if x['path'].endswith('/assets/'+name+'.csv')]
    with bb.prior.pin(obj).open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)

def order(k):
    return hashlib.sha256(('W21-PRIMARY/'+repr(k)).encode()).digest()

def execute(d,rec):
    files=read(bb.prior.path(TBL))['local_files']
    audio=read(bb.prior.path(T35))
    need(audio['status']=='held' and audio['verified_manifest_sha256']==sha(bb.prior.path(audio['verified_manifest'])),'Tranche')
    sounds={Path(e['path']).stem:e for e in audio['local_files']}
    labels={r['file_id']:r['label'] for r in table(files,'filelist')}
    need(len(labels)==129370 and set(sounds)==set(labels),'Covered roster')
    join=read(bb.prior.pin(dict(path='open/seamless-interaction-transcript-vad-annotations/SOURCE.json',
                          **bb.PINS['seamless']['open/seamless-interaction-transcript-vad-annotations'])))
    streams=defaultdict(set)
    for e in join['local_files']:
        p=Path(e['path']);streams[p.parent.name].add(p.stem)
    one=streams['1P-IS'];three=streams['3P-IS'];annot=one|three
    need(len(one)==491 and len(three)==1663 and annot<=streams['transcript']&streams['vad'],'Annotation map')
    ipc={r['prompt_hash'].zfill(8):r['ipc_b'] for r in table(files,'interactions')}
    cols=[s+'_raw' for s in ['extraversion','agreeableness','conscientiousness','neuroticism','openness']]
    recorded=set();universe=set()
    for row in table(files,'participants'):
        who=(row['vendor_id'],row['participant_id'])
        universe.add(who)
        missing=[row[key]=='Undisclosed' for key in cols]
        need(all(missing) or not any(missing),'Partial disclosure')
        if not any(missing):recorded.add(who)
    need(len(recorded)==2347 and len(universe)==4284,'Speaker frame')
    parts=components(labels)
    groups=defaultdict(list);prior=[set(),set(),set()]
    for key in labels:
        session,prompt,speaker=parse(key)
        if speaker in recorded:
            prior[0].add(speaker)
            if ipc[prompt]:prior[1].add(speaker)
            if key in one:prior[2].add(speaker)
        groups[session,prompt].append(key)
    need(list(map(len,prior))==[2280,424,60],'Week 16 contributor recovery')
    eligible={k:tuple(sorted(v)) for k,v in groups.items() if len(v)==2
        and len({parse(x)[2] for x in v})==2 and all(x in streams['transcript'] and x in streams['vad'] for x in v)}
    pairs={k:v for k,v in eligible.items() if all(x in annot for x in v)}
    paired={x for v in pairs.values() for x in v}
    # Select distinct dyads, stratified round-robin by full graph component.
    choices=defaultdict(list);family=set();extra=[]
    for k in sorted(eligible,key=order):
        x,y=eligible[k]
        if x in annot or y in annot:continue
        who=tuple(sorted((parse(x)[2],parse(y)[2])))
        if who in family:continue
        family.add(who);choices[parts[x]].append((x,y))
    strata=sorted(choices,key=order)
    for pos in range(max(map(len,choices.values()))):
        for g in strata:
            if pos<len(choices[g]):extra.append(choices[g][pos])
            if len(extra)==1200:break
        if len(extra)==1200:break
    selected=annot|paired|{x for v in extra for x in v}
    selected_people={parse(k)[2] for k in selected}
    missing=len(selected_people-universe)
    full=universe|{parse(x)[2] for x in labels}
    eligible_frame=selected_people<=universe and len(extra)==1200
    ok=history(selected_people,prior,full) and eligible_frame
    aggregate=dict(annotation_union=len(annot),overlap=len(one&three),paired_sides=len(paired),unique=len(selected),
                   extra=len(extra),absent_from_table=missing,complete_population=eligible_frame,
                   possible_dyads=len(family),full=len(full),components=len({parts[x] for x in selected}),prior_checked=True,frame_ok=ok)
    if not eligible_frame:
        return dict(aggregate=aggregate,products={},human_fold=False,release=False,status='participant coverage hold')
    p=d/'work/manifest.json'
    freeze(p,[dict(source=sounds[x],component=hashlib.sha256(repr(parts[x]).encode()).hexdigest()) for x in sorted(selected,key=order)])
    return dict(aggregate=aggregate,products={p.name:sha(p)},human_fold=False,release=False,
                status='verify exact paired definition and history before extracting')
