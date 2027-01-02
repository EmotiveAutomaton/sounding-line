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
from pathlib import Path
from collections import Counter
import re,json
import numpy as np
from . import week20_source as src, week22_model as m, week22_cross as cross, week22_oriented as orient
from . import week22_acoustic as audio, week22_schemas as schema
from .week22_bank import sha,read,need,DESIGN,STAGE,REPO
HUMAN=False
PEAK=2
FILES=list(set(orient.FILES+audio.FILES+['week22_oriented.py','week22_acoustic.py','week22_cross.py']))
LOCAL=STAGE/'WEEK22/private/workstation'
ARCHIVE='_handoffs/repo-requests/DC-20270101-W22-STAGE0'
LABELS=['sun','bri','c1','urai','ravdess','crema','c3b']
BASE={'sun':'os-sun','bri':'os-bri-common','c1':'decision-c1','urai':'decision-urai',
      'crema':'layout-crema-spoken','c3b':'layout-c3b-spoken','ravdess':'layout-ravdess-positive'}

def final(tag):
    d=LOCAL/tag
    u=read(d/'BLOCK_DONE.json')
    need(not (d/'FAILED.json').exists() and not u['release'] and not u['human_fold'] and
         u['tag']==tag and u['result']==sha(d/'RESULT.json') and u['review']==sha(d/'REVIEW.json')
         and u['usage']==sha(d/'EXECUTE_JOB_USAGE.json'),'Sealed parent')
    return read(d/'RESULT.json')

def review(args):
    need(args==['joint'],'History only')
    p=src.path(ARCHIVE+'/READY.json')
    need(sha(p)=='c62458e7380f138d0817f4aa547aaa31abcada3fcf829aa8616a32cacdb04b66','Archive receipt')
    for k in ['evidence','notes']:
        e=read(p)[k]
        need(e['path'].startswith(ARCHIVE+'/') and sha(src.pin(e))==e['sha256'],'Archive evidence')
    refs=['results/EVIDENCE_LEDGER.jsonl','docs/exchange/r48/studies.json','docs/exchange/HELD_RESULTS_DIGEST.md']
    return dict(scope='Joint pre-outcome history',references={k:sha(REPO/k) for k in refs},
                archive=sha(p),eligible={k:sha(LOCAL/t/'BLOCK_DONE.json')for k,t in BASE.items()})

def provenance():
    ledger=[json.loads(line) for line in (REPO/'results/EVIDENCE_LEDGER.jsonl').read_text(encoding='utf8').splitlines() if line]
    index=read(REPO/'docs/exchange/r48/studies.json')
    digest=(REPO/'docs/exchange/HELD_RESULTS_DIGEST.md').read_text(encoding='utf8').splitlines()
    aliases=r'\bescs\b|uf52wy|lxkjiv|springfield|goldberg.94|bri94'
    def has(record):return re.search(aliases,json.dumps(record),re.I) is not None
    hits=[l['id']for l in ledger if has(l)]
    known={'S15-W20-OPT-escs','S15-W21-OPT-escs-bri94','S15-W21-MODEL-FINAL-bri-cal'}
    indexed=[k for k,v in index.items() if has([k,v])]
    extra=[n for n,line in enumerate(digest)if has(line) and not any(key[4:] in line for key in known)]
    return dict(ledger=len(ledger),index=len(index),digest_lines=len(digest),hits=hits,other=indexed,
                extra=extra,clear=not(indexed or extra) and set(hits)<=known and len(hits)>=2)

def paths(k):
    doc=final('bind-frames')
    p=LOCAL/'bind-frames/work/metadata.json'
    need(sha(p)==doc['products'][p.name],'Metadata changed')
    pins=read(p)[k]['pins']
    folder=schema.sources()[k]
    for name,val in pins.items():
        need(sha(src.path(folder+'/'+name))==val,'Source recheck')
    if k=='bri':
        info=read(src.path(folder+'/COLUMN_DICTIONARY.json'))['fields']
        need(len(info)==494 and all(not (v['provider_user_missing'] or v['watch_codes_present'])
             and v['system_missing']=='empty' for v in info.values()),'ESCS sentinels')
        need(all(set(info['bri'+str(j)]['provider_value_labels'])=={str(float(v)) for v in range(1,6)}
                  for j in range(1,401)),'BRI scale')
        return read(src.path(folder+'/SOURCE.json'))['local_files']
    return src.entries(k)

def persons(k):
    ref=cross.layout(k)
    mask,sg,ix,o,folds=ref
    real=np.zeros(len(mask),bool)
    for cell in m.contrast_plan(mask,ix,sg,k):
        v,ok=m.contrast(mask.astype(float),mask,cell)
        need((ok==ok[:,:1]).all(),'Common shuffle support')
        real|=ok[:,0]
    pairs=cross.halves(mask*0.,ref)[1].any(1)&o.any(1)
    angle=orient.support(k,ref)
    groups={'model':real&o.any(1),'transfer':pairs,'angle':angle}
    if k=='bri':
        # Complete criterion profile, same bipolar support, at least half of
        # the administered keys of every aspect available for its scale.
        valid=np.column_stack([mask[:,ix==j].mean(1)>=.5 for j in range(10)])
        groups['atlas']=valid.all(1)&o.all(1)&pairs
    return {arm:set(np.flatnonzero(a).tolist()) for arm,a in groups.items()}

def groups(k):
    if k in ('sun','bri'):
        n=m.SIZES[k]
        u=set(range(n))
        if k=='sun':
            prev=src.completed('model-h1')['checks']['model'][k]
            need(prev['history'] and prev['joint_criteria'] and prev['signed'] and
                 prev['second_stored_keyed'] and prev['n']==706,'Two samples')
            old=[u,set(range(205)),set(range(205,706))]
        else:old=[]
        return u,old,persons(k)
    if k in ('c1','urai'):
        prev=src.completed('actual-c1-repair1' if k=='c1' else 'actual-urai')
        expected=19 if k=='c1' else 27
        need(prev['passes_form'] and prev['people']==expected,'Choice frame')
        u=set(range(expected))
        return u,[u],dict(bias=u)
    u=set(range(audio.SIZES[k]))
    proposals={}
    for arm in audio.ARMS[k]:
        r=final('layout-'+k+'-'+arm)
        if r['qualified']:
            meta=r['metadata']['support']
            need(meta['history'] and meta['speakers']==len(u),'Voice frame')
            proposals[arm]=u
    return u,[u],proposals

def audit(k):
    u,old,proposed=groups(k)
    proof={}
    for name,member in proposed.items():
        accepted=src.history(u,old,[member])
        counts=Counter(tuple(i in g for g in [*old,member]) for i in u)
        proof[name]=dict(people=len(member),minimum=min(counts.values()),cells=len(counts),passes=accepted)
        if accepted:old.append(member)
    return dict(people=len(u),history=proof,files=[e['sha256'] for e in paths(k)])

def fixture():
    return src.controls() and not src.history(set(range(25)),[set(range(12))],[set(range(11))])

def execute(d,rec):
    labels=provenance()
    results={}
    for k in LABELS:
        src.tick(d,k,len(results))
        need(final(BASE[k])['qualified'],'No primary controls')
        results[k]=audit(k)
    return dict(results=results,prior=labels,release=False,human_fold=False)
