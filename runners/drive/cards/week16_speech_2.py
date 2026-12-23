"""W16-SPEECH-2. Check calibrated methods and pairing before measuring any archive.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a shared rater crossing folds biases held
gain in the positive direction under the null. A missing response intercept
can bias gain in either direction under the alternative. Check translations,
whole groups and all smooth worlds before admitting a human comparison.
Verdict bands per arm, exhaustive: reject integrity errors. Exclude each
ineligible method and unsupported source. Describe eligible paired views
only. No discrete or confirmatory interpretation is available.
"""
from collections import Counter,defaultdict
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from . import week16 as w, week16_bind_speech as binding, week16_audit as audit
from . import week16_channel_rank as ch, week16_support as sup, week16_speech_views as natural
from . import week16_ravdess as rav, week16_hilton as care
from .week15 import require,digest
from runners.stage14.common import read,freeze,filehash,atomic,now

PLAN=w.DESIGN/'SPEECH_2_RANK.md'
ARCHIVES=[*binding.KEYS[:8],binding.KEYS[12]]
ONLY='canonical views'
DIRECTIONS=('Kids','Dogs','adult_to_infant','infant_to_adult','words_to_voice','voice_to_words')


def inputs(u):
    # Fingerprint the immutable reviews and provider manifests. Recheck the
    # actual large files against those exact digests before consuming them.
    paths=[PLAN,*natural.model_files()]
    paths.extend(Path(m.__file__) for m in (binding,audit,ch,ch.rank,ch.bank,ch.calibration,
                                            sup,natural,rav,care,rav.sound))
    for parent in ('BIND','SPEECH-bind','SPEECH-2-cal'):
        d=w.completed(parent)
        review=w.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review']
        require(review.parent==w.STATE/'reviews' and
                filehash(review)==read(d/'COMPLETE.json')['review'],'Source review changed')
        paths.extend([review,d/'RESERVATION.json',d/'COMPLETE.json',d/'CHECKS.json',d/'RESULT.json'])
    for key in ARCHIVES:
        paths.append(w.completed('BIND')/('cell-'+key.replace('/','-')+'.json'))
    paths.extend(sup.pinned(ARCHIVES[:-1],[]))
    # The registered binding also pins the full RAVDESS and CARE editions.
    f=binding.files()
    paths.extend([f[0],*f[4:10]])
    return paths


def controls():
    d=w.completed('SPEECH-2-cal')
    z=ch.calibration.assemble('SPEECH-2-cal',d,read(d/'COMPLETE.json')['review'],replay=True)['rows']
    require(z==read(d/'RESULT.json')['rows'] and
            {k for k,v in ch.eligible(z).items() if v}=={ONLY},'Review method coverage again')
    return z


def pick(x,y):
    train=np.arange(len(y))<512
    errors=[]
    for k,fit in ch.candidates(x,y,train,~train):
        error=np.mean((fit-y[~train])**2,axis=1).reshape(16,16).mean(axis=1)
        errors.append((k,error))
    require(tuple(k for k,_ in errors)==ch.rank.GRID,'Incomplete corrected rank grid')
    _,best=min(errors,key=lambda r:r[1].mean())
    boundary=best.mean()+best.std(ddof=1)/4
    return min(k for k,v in errors if v.mean()<=boundary)


def additional(update):
    c=ch.calibration
    counts=Counter()
    for i in range(200):
        for k in c.K:
            for world,x,y,_ in c.views(k,i,768):
                rank=pick(x,y)
                counts[f'{world} K{k}']+=int(abs(rank-k)<=2 if world=='planted' else rank>k+2)
        if (i+1)%10==0:
            update('intercept panels',i+1,200)
    require(len(counts)==16 and all(0<=n<=200 for n in counts.values()),'Incomplete additional controls')
    return dict(panels=200,counts=dict(counts),passed=not any(v for k,v in counts.items()
                if not k.startswith('planted ')))


def film_graph(films,links):
    viewers=defaultdict(set)
    for person,film in links:
        if film in films:
            viewers[person].add(film)
    require(viewers and set.union(*viewers.values())==films,'Incomplete film coverage')
    groups=[{f} for f in films]
    for touched in viewers.values():
        keep=[g for g in groups if not g&touched]
        keep.append(set.union(touched,*(g for g in groups if g&touched)))
        groups=keep
    return len(groups)


def coverage():
    b=w.completed('SPEECH-bind')
    raw=read(b/'RESULT.json')['rows']
    files=binding.files()
    participants,go,ise=files[7:10]
    film=sup.manifest(binding.KEYS[5])[0]
    audit.registered('SPEECH-bind',[participants,go,ise,film])
    ids=set(pd.read_csv(participants,sep='\t',usecols=['participant_id']).participant_id)
    require(sup.count('film.participant_id',list(ids)) in raw,'Film participants changed')
    films=set()
    links=set()
    for entry in read(film)['files']:
        require(sup.safe(entry['path']),'Unsafe film object')
        name=Path(entry['path']).name
        m=re.fullmatch(r'Annot_(.+)_stim.tsv.gz',name)
        if m and '/derivatives/' in entry['path']:
            films.add(m[1])
        a=re.fullmatch(r'(sub-[^_]+)_task-([^_]+)_recording-(.+)_stim.tsv.gz',name)
        if a:
            links.add((a[1],a[2]))
    require(len(films)==14 and {p for p,f in links if f in films}==ids and len(ids)==44,
            'Film or rater set changed')
    connected=film_graph(films,links)
    require(connected==1,'Reassess film pairing')
    out={'film':dict(films=len(films),people=len(ids),components=connected)}
    g=pq.read_table(go,columns=['id','rater_id','example_very_unclear'],use_threads=False).to_pandas(use_threads=False)
    require(not g.duplicated(['id','rater_id']).any(),'Repeated judgement')
    good=g.loc[~g.example_very_unclear]
    for key in ('id','rater_id'):
        require(sup.count('GoEmotions.'+key,good[key]) in raw,'Comment coverage changed')
    out['GoEmotions']=dict(items=int(good.id.nunique()),people=int(good.rater_id.nunique()),records=len(good))
    with ZipFile(ise) as archive:
        for lang in ('en','de'):
            member='deISEARenISEAR/'+lang+'ISEAR_validation.tsv'
            require(archive.namelist().count(member)==1,'Validation file count')
            with archive.open(member) as src:
                v=pd.read_csv(src,sep='\t',usecols=['Sentence_id','Worker_id'])
            require(not v.isna().any().any(),'Missing validation keys')
            out[lang+'ISEAR']=dict(people=int(v.Worker_id.nunique()),items=int(v.Sentence_id.nunique()),records=len(v))
    key=binding.KEYS[12]
    original=read(w.completed('BIND')/'cell-repo-coauthor.json')
    paths=sup.manifest(key)
    base=sup.locate(key)
    require(len(paths)==original['count']==1447 and all(p.resolve().is_relative_to(base) and
            original['pins'][p.relative_to(base).as_posix()]==filehash(p) for p in paths),'Session drift')
    out['CoAuthor']=dict(files=len(paths))
    return out


def fixture(u):
    require(film_graph({'A','B','C'},[('p','A'),('p','B'),('q','B'),('q','C')])==1
            and film_graph({'A','B'},[('p','A'),('q','B')])==2,'Film split')
    _,x,y,_=next(ch.calibration.views(6,31,768))
    require(pick(x,y)==pick(x+27,y-52),'Origin-dependent selection')
    require(len(controls())==92,'Incomplete method check')
    _,s=natural.turns(natural.intervals([dict(start=.4,end=1.1)],2),
                      natural.intervals([dict(start=0,end=.6)],2),2)
    require(abs(s[2]+.2)<1e-8,'Partner overlap sign')
    return dict(grid=list(ch.rank.GRID),translation=True,film=True,panels=200,
                float_level=care.check_float())


def assemble(u,d,token,replay=False):
    def update(stage,count,total):
        atomic(d/'STAGE.json',dict(at=now(),stage=stage,count=count,total=total))
    def cell(key,fn):
        f=d/('cell-'+key+'.json')
        if not replay:
            update(key,0,1)
            data=fn()
            freeze(f,dict(token=token,key=key,data=data,sha=digest(data)))
        v=read(f)
        require(v['key']==key and v['token']==token and v['sha']==digest(v['data']),'Coverage checkpoint')
        return v['data']
    w.completed(w.HOLM)
    rows=controls()
    order=ch.eligible(rows)
    extra=cell('intercept',lambda:additional(update))
    cov=cell('source-counts',coverage)
    tables=[]
    if extra['passed']:
        acted=cell('acted',rav.describe)
        care_pair=cell('care',lambda:care.describe(update))
        conversation=cell('seamless',lambda:natural.measure(rows,update))
        for label in DIRECTIONS:
            if label in acted:
                r=acted[label]
                n,size,groups,count=r['actors'],r['clips'],r['actors'],r['features']
            elif label in care_pair:
                r=care_pair[label]
                n,size,groups,count=care_pair['speakers'],care_pair['clips'],care_pair['speakers'],care_pair['features']
            else:
                r=conversation['directions'][label]
                n,size,groups,count=(conversation[k] for k in ('people','clips','groups','features'))
            require(n>=11 and groups>=11,'Contributor rule')
            tables.append(dict(direction=label,people=n,observations=size,groups=groups,
                        acoustic_columns=count,**{k:r[k] for k in ('rank2','selected','supported','held') if k in r}))
        cov['natural_columns']=conversation['columns']
    else:
        tables=[dict(held='Failed the added intercept calibration')]
    if not replay:
        update('completed',1,1)
    return dict(sample=200,rows=tables,coverage=cov,methods=order,additional=extra,retain=False,
        limit='No independent pair of valence and arousal measurements supports the second baseline. '
              'Prediction across views does not identify a discrete state, a particular need or a universal rank.')
