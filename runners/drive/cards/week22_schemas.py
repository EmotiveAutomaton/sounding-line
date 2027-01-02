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
import os
import re
from pathlib import Path
from collections import Counter
import numpy as np
from . import week20_source as src
from . import week22_bank as b
from . import week22_model as model
from .week22_bank import need, read, sha, DESIGN, atomic, now, freeze

HUMAN=False
PEAK=2
FILES=src.BASE+['week22_model.py','../../../docs/design/stage-15/week20/REGISTRATION.json',
                '../../../docs/design/stage-15/week21/REGISTRATION.json']
FIELDS={'bored':r'bored|boredom|boring','seek':r'interested|interest|curious|curiosity|enthusiastic|enthusiasm|inspired',
        'rest':r'calm|relaxed|relaxation|content|contentment|at ease','rage':r'angry|anger|irritabl\w*|irritated',
        'fear':r'anxious|afraid|fear|scared|nervous|anxiety','sad':r'sad|sadness|down|downhearted|depressed',
        'disgust':r'disgust\w*|repuls\w*','stress':r'stress\w*','play':r'happy|joy\w*|playful|cheerful'}
DIARIES=[f'{i:04d}' for i in range(1,76) if i!=57]

def sources():
    a=read(DESIGN.parent/'week20/REGISTRATION.json')['sources']
    c=read(DESIGN.parent/'week21/REGISTRATION.json')['sources']
    return {**{k:a[k] for k in ('sun','c2b','rt','c1','urai','crema','ravdess','c3b','c3','daunay')},
            **{k:c[k][0] for k in ('twostep','mess')},
            'isear':'open/isear','envent':'open/repository-crowd-envent',
            'life':'open/sapa-tzjgat-criteria','bri':'open/escs-goldberg-94','tzjgat':'open/sapa-tzjgat',
            **{i:'open/openesm-'+i for i in DIARIES}}

def review(args):
    need(args==['frames'],'Route')
    return dict(stage=0,source_names=sources(),masks={k:sha(model.path(k)) for k in model.SIZES},
                lock=sha(b.prior(21,'bind-streams','0046.npy')))

def frame(n, history, ask):
    u=set(range(n))
    requested=set(map(int,ask))
    old=[set(v) for v in history]
    groups=[*old,requested]
    cells=Counter(tuple(i in g for g in groups) for i in u)
    valid=bool(requested and all(g<=u for g in groups) and src.history(u,old,[requested]))
    return dict(universe=n,contributors=len(requested),minimum=min(cells.values()),atoms=len(cells),
                structural_pass=valid,history_certified=False,admit=False)

def masks(k):
    mask,sg,ix,obs,_=model.layout(k)
    known=[range(205),range(205,706)] if k=='sun' else []
    # Every candidate can influence a rank. Also check the real-split support separately.
    any_pair=np.zeros((len(mask),100),bool)
    for cells in model.contrast_plan(mask,ix,sg,k):
        for idx,lhs in cells:
            weights=mask[:,idx]
            n=weights.astype(float)@lhs
            any_pair|=(n>0)&(weights.sum(1,keepdims=True)>n)
    overall=any_pair.any(1)&obs.any(1)
    actual=any_pair[:,0]&obs.any(1)
    return dict(rank=frame(len(mask),known,np.flatnonzero(overall)),
                true=frame(len(mask),known,np.flatnonzero(actual)),
                sentinel='mask only, require final literal sentinel verification')

def channels(features,names):
    out={k:[] for k in FIELDS}
    for f in features:
        name=f['name']
        if name not in names:continue
        s=' '.join(str(f.get(k) or '') for k in ('name','description','coding','details','construct'))
        s=s.lower().replace('_',' ')
        for k,pattern in FIELDS.items():
            if re.search(r'\b(?:'+pattern+r')\b',s):out[k].append(name)
    return out

def fixture():
    mock=channels([dict(name='happy'),dict(name='x',description='Bored?'),dict(name='sad')],{'x','happy'})
    return (mock['bored']==['x'] and mock['play']==['happy'] and not mock['sad']
            and frame(60,[range(30)],range(15))['structural_pass']
            and not frame(60,[range(30)],range(28))['structural_pass']
            and '0057' not in sources() and src.controls())

def inspect(name,folder):
    need(folder in sources().values() and folder.startswith('open/'),'Source')
    try:
        base=src.path(folder)
    except FileNotFoundError:
        return dict(hold='package not found')
    pins={}
    for file in ('SOURCE.json','SCHEMA.json','DOCUMENTED_METADATA.json','MANIFEST.json',
                 'BFAS_94_KEY.json','BFAS_100_KEY.json','CRITERIA.json','COLUMN_DICTIONARY.json',
                 'REPORTING_R48.md','CLOCK_CHECKS.json'):
        if (base/file).is_file():
            p=src.path(folder+'/'+file)
            pins[file]=sha(p)
    if 'SOURCE.json' not in pins:return dict(hold='no manifest',pins=pins)
    info=read(base/'SOURCE.json')
    need(info.get('slug')==base.name,'Unexpected source')
    result=dict(pins=pins,status=info.get('status'),admit=False)
    if name not in DIARIES:return result
    if not {'DOCUMENTED_METADATA.json','SCHEMA.json'}<=pins.keys():
        return dict(**result,hold='missing dictionary')
    rows=read(base/'SCHEMA.json')['files']
    tables=[v for v in rows if v['file'].endswith('_ts.tsv')]
    if len(tables)!=1:return dict(**result,hold='TS cardinality')
    table=tables[0]
    need(table['malformed_row_count']==0,'TS schema')
    names=[v['name'] for v in table['columns']]
    info=read(base/'DOCUMENTED_METADATA.json')
    flags=channels(info['features'],names)
    need(all(sha(base/f)==v for f,v in pins.items()),'Changed dictionary')
    return dict(**result,rows=table['row_count'],columns=names,candidates=flags,clock=info.get('raw_time_stamp'),
                missing=[k for k,v in flags.items() if not v],requires_manual_review=bool(flags['bored']))

def execute(directory,rec):
    frames={k:masks(k) for k in model.SIZES}
    manifests={}
    for i,(k,folder) in enumerate(sources().items()):
        try:
            manifests[k]=inspect(k,folder)
        except (OSError,ValueError,KeyError,TypeError,AssertionError) as exc:
            manifests[k]=dict(hold=type(exc).__name__,admit=False)
        atomic(directory/'PROGRESS.json',dict(completed=i+1,at=now(),label=k))
    out=directory/'work/metadata.json'
    freeze(out,manifests)
    return dict(frames=frames,products={out.name:sha(out)},diaries=len(DIARIES),
                manual=[k for k,v in manifests.items() if v.get('requires_manual_review')],
                gaps=[k for k,v in manifests.items() if v.get('hold')],human_fold=False,release=False)
