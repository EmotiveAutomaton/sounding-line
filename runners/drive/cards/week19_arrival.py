"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Qualification for the Tier 4 source queue. No ratings, speech or outcomes.
This binds a promotion to the exact editions. It is not a human evaluation."""
from pathlib import Path
from .week19_run import now,freeze,need,atomic,read,sha,R
from .week19_bind import path,pinned,manifests,selected
import csv
FILES=['week19_run.py','week19_bind.py']
HUMAN=False
PEAK=1
READY='_handoffs/repo-requests/DC-20261228-R49/READY.json'
TOP='058b48b09cc5028453ff424953a188e56f884faae7f0e4ff2c9a80b6179dc571'
PINS={'dices':'cc70f256a99f120a4f0204f0ff0be99c757c6746e599b518e33fc532530e623c',
      'multi':'955f34e2af1076ead4883c37cc1e8f3b49487de8e649486777bbbc09524c85ed',
      'daunay':'b1b841304e49b8c450067ed54f6d2f73f5e2f2de462185309cc2ba91ab7edb1e'}
NEEDS={'dices':{'ratings.csv':'rater_token item_token stem_token quality_excluded Q1_whole_conversation_evaluation'},
       'multi':{'ratings.csv':'annotator_token pair_token conversation_token language label'},
       'daunay':{'listener_trials.csv':'session_token clip_token perceive_context_01 retained_by_provider',
                 'context_ratings.csv':'session_token Context_rated Pos_context retained_by_provider'}}
def entry(src):
    r=path(READY)
    need(sha(r)==TOP,'R49 supplement changed')
    info=read(r)
    slug=R['sources'][src].split('/')[-1]
    x,=[i for i in info['entries']if i['slug']==slug]
    need(slug in info['ready']and x['ready']and x['manifest']['sha256']==PINS[src]and
         x['sha256_manifest']==PINS[src] and x['spark_staged']==(src=='dices'),'Edition and routing')
    return x
def review(args):
    src,=args
    x=entry(src)
    return dict(ready=TOP,source=src,manifest=PINS[src],
                documents={k:x[k]['sha256'] for k in ['schema','receipt']},
                manifest_source=sha(path(manifests(src)[0])),scope='qualify only')
def has(s,t):
    return set(t.split())<=set(s) and len(s)==len(set(s))
def fixture():
    return has(['r','i','s'],'r i') and not has(['r','r'],'r') and not has(['r'],'r s')
def execute(d,rec):
    src,=rec['args']
    info=entry(src)
    for k in ('receipt','schema'):pinned(info[k])
    idx=read(pinned(info['manifest']))
    f={v['path']:(v['sha256'],v['bytes'])for v in selected(src)}
    need(len(f)==len(idx['files'])==idx['file_count'] and
         f=={v['path']:(v['sha256'],v['bytes'])for v in idx['files']},'Manifest consistency')
    fields=[]
    for j,item in enumerate(idx['files']):
        q=pinned(item)
        if q.name in NEEDS[src]:
            with q.open('r',encoding='utf-8-sig',newline='') as stream:columns=next(csv.reader(stream))
            need(has(columns,NEEDS[src][q.name]),'Schema fields')
            fields.append(q.name)
        atomic(d/'STEP.json',dict(source=src,at=now(),completed=j+1))
    need(set(fields)==set(NEEDS[src]),'Required projection')
    freeze(d/'STRUCTURE.json',dict(headers=sorted(fields),manifest=PINS[src],checked=len(f),scope='metadata only',
        history_verified=False,eligible=False,archive_history_missing=info.get('r48_prior_releases') is None))
    return dict(source=src,structure=sha(d/'STRUCTURE.json'),release=False,human_fold=False)
