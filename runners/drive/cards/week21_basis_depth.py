"""W21-R1. Disjoint corrected two-step controls, independent of original deep streams.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, duplicating a slice can inflate apparent evidence.
Under the alternative merging a flawed prefix can destroy recovery.
The failure direction is false support from double counting related banks.
Verdict bands per arm, exhaustive:
Require both full intervals, known parent pins, contiguous draws and exact counts.
A failed condition holds that continuation. No human study or automatic release.
"""
from pathlib import Path
from . import week21_stable_behavior as recorded,week21_stable_run as latent
from . import week21_bank as bank,week21_shards as shards
from .week21_run import DESIGN, LOCAL, need, read, sha, freeze, atomic, now
HUMAN=False
PEAK=3
SOURCES={'run':('basis-run',latent),'behavior':('basis-behavior',recorded)}
FILES=sorted(set(recorded.FILES+latent.FILES+['week21_stable_run.py','week21_stable_behavior.py',
     'week21_shards.py','../../../docs/design/stage-15/week21/R1_CORRECTED.json']))
STARTS=range(200,2000,60)
def ticket(i):
    need(i in STARTS,'Invalid boundary')
    return f'depth-stable-{i:04d}'
def segment(i):
    ticket(i)
    return [(name,lo,lo+20) for lo in range(i,i+60,20) for name in SOURCES]
def fixture():
    need([s for k in STARTS for s in segment(k)]==shards.slices(list(SOURCES)),'Disjoint slices')
    need(len({ticket(k) for k in STARTS})==30 and shards.fixture(),'Fixture')
    return True
def parent(key):
    tag,engine=SOURCES[key]
    d=LOCAL/tag
    decision=read(DESIGN/'R1_CORRECTED.json')['parents'][key]
    need(sha(d/'BLOCK_DONE.json')==decision['terminal'] and sha(d/'REVIEW.json')==decision['review']
         and sha(Path(engine.__file__))==decision['engine'],'Drift')
    o=bank.accept(tag)
    need(o['power']==185 and o['source']=='twostep' and o['counts']==decision['counts'],'Parent')
    return o
def review(args):
    name=ticket(int(args[0]))
    need(len(args)==1 and args[0]==str(int(args[0])),'Arguments')
    for k in SOURCES: parent(k)
    return dict(ticket=name,register=sha(DESIGN/'R1_CORRECTED.json'))
def validate(p,k,o,i):
    original=parent(k)
    need(o['source']=='twostep' and o['start']==i and o['stop']==i+20 and o['panels']==20 and
         o['power']==185 and o['grid']==original['grid'] and len(o['chunks'])==4
         and not any(o[x] for x in ('eligible','gates','release','human_fold')),'Slice')
    total=[0]*5
    for j,stamp in enumerate(o['chunks']):
        path=p/'work'/f'{i+5*j:04}.json'
        need(sha(path)==stamp,'Chunk')
        batch=read(path)
        need(len(batch)==5,'Count')
        for row in batch:
            need(len(row)==5 and all(type(b)==bool for b in row),'Cell')
            total=[x+y for x,y in zip(total,row)]
    need(total==o['counts'],'Count drift')
def execute(d,rec):
    first=int(rec['args'][0])
    need(d.name==rec['parameters']['ticket']==ticket(first),'Shard scope')
    slices=[]
    runs=latent.layout()
    makers={'behavior':recorded.synthetic(runs),'run':latent.simulator(runs)}
    for k,i,b in segment(first):
        p=d/'work'/f'{k}-{i:04d}'
        (p/'work').mkdir(parents=True)
        meta=dict(args=['twostep'],parameters=dict(start=i,stop=b))
        o=bank.run(p,meta,makers[k],185,latent.wash.DOSES)
        validate(p,k,o,i)
        freeze(p/'SLICE.json',o)
        slices.append([k,i,sha(p/'SLICE.json')])
        atomic(d/'STEP.json',dict(at=now(),completed=len(slices),expected=6))
    return dict(slices=slices,products={},human_fold=False,release=False)
def verify_pack(first):
    name=ticket(first)
    rows=bank.receipt(name)['slices']
    need(len(rows)==6,'Count')
    for item,(k,i,b) in zip(rows,segment(first)):
        p=LOCAL/name/'work'/f'{k}-{i:04d}'
        need(item==[k,i,sha(p/'SLICE.json')],'Seal')
        o=read(p/'SLICE.json')
        validate(p,k,o,i)
        yield dict(o,source=k)
def pooled():
    rows=[r for start in STARTS for r in verify_pack(start)]
    shards.complete(rows,list(SOURCES))
    return {k:shards.merge21(dict(parent(k),source=k),[r for r in rows if r['source']==k],185) for k in SOURCES}
