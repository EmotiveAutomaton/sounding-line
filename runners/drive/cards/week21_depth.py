"""Two qualifying Week 21 synthetic banks, balanced disjoint continuations on W.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null duplicate panels can inflate support. Under the alternative
missed ranges can erase real signal. The failure direction is false support
or false rejection through reusing the best interval. Never select by shard.
Verdict bands per arm, exhaustive:
Only complete, distinct, pinned parents with every expected range allow
a later pooled check. All other outcomes hold. No human admission here.
"""
import hashlib
from . import week21_bank as bank,week21_shards as shards,week21_receipts as checks
from . import week21_twostep_run as nv,week21_care as nw
from .week21_run import sha,read,freeze,need,LOCAL,DESIGN,STAGE,atomic,now
SOURCES={'twostep':('nv-twostep-repair1',nv),'0046':('nw-0046',nw)}
FILES=list(dict.fromkeys(nv.FILES+nw.FILES+['week21_care.py','week21_twostep_run.py',
    'week21_receipts.py','week21_shards.py','../../../docs/design/stage-15/week21/PRIMARY_PRIORITY_CLEARED.json']))
HUMAN=False
PEAK=3
STARTS=range(200,2000,60)
def ticket(i):
    need(i in STARTS,'Pack boundary')
    return f'depth-{i:04d}'
def segment(i):
    ticket(i)
    return [(key,j,j+20) for j in range(i,i+60,20) for key in SOURCES]
def fixture():
    expected=shards.slices(list(SOURCES))
    need([x for j in STARTS for x in segment(j)]==expected,'Missing or repeated slice')
    for x in (0,199,201,220,2000):
        try:ticket(x)
        except ValueError:continue
        return False
    return shards.fixture() and checks.fixture()
def review(args):
    need(len(args)==1,'Expected one start')
    first=int(args[0]); name=ticket(first)
    decision=read(DESIGN/'PRIMARY_PRIORITY_CLEARED.json')
    need(decision['release_slots'] and not decision['human_admission'] and not decision['week20_depth']
         and set(decision['parents'])==set(SOURCES),'Unauthorized scope')
    banks={}
    for k,(tag,lib) in SOURCES.items():
        meta=decision['parents'][k]
        need(meta['tag']==tag and sha(LOCAL/tag/'BLOCK_DONE.json')==meta['terminal']
             and sha(LOCAL/tag/'REVIEW.json')==meta['review'],'Changed parent')
        need(checks.audit_control(tag)['eligible'] and bank.accept(tag)['source']==k,'Ineligible prefix')
        banks[k]=lib.review([k,tag,str(first)])
    return dict(tag=name,parents=banks,priority=sha(DESIGN/'PRIMARY_PRIORITY_CLEARED.json'))
def validate(folder,k,o,lo):
    parent=bank.accept(SOURCES[k][0])
    need(o['source']==k and o['start']==lo and o['stop']==lo+20 and o['panels']==20
         and o['grid']==parent['grid'] and o['power']==parent['power'] and len(o['chunks'])==4
         and not o['human_fold'] and not o['release'] and not o['eligible'] and not o['gates'],'Range or grid')
    totals=[0]*5
    for index,digest in enumerate(o['chunks']):
        path=folder/'work'/f'{lo+5*index:04d}.json'
        need(sha(path)==digest,'Chunk changed')
        rows=read(path)
        need(len(rows)==5,'Short chunk')
        for row in rows:
            need(len(row)==5 and all(type(x) is bool for x in row),'Nonboolean')
            for j,x in enumerate(row):totals[j]+=int(x)
    need(totals==o['counts'],'Slice count')
def execute(d,rec):
    lo=int(rec['args'][0])
    need(rec['parameters']['tag']==d.name==ticket(lo),'Noncanonical shard')
    done=[]
    for k,i,b in segment(lo):
        tag,engine=SOURCES[k]
        p=d/'work'/f'{k}-{i:04d}'
        (p/'work').mkdir(parents=True)
        args=[k,tag,str(i)]
        params=engine.review(args)
        need(params['start']==i and params['stop']==b,'Shard identity')
        result=engine.execute(p,dict(args=args,parameters=params))
        validate(p,k,result,i)
        freeze(p/'SLICE.json',result)
        done.append(dict(source=k,start=i,stop=b,sha256=sha(p/'SLICE.json')))
        atomic(d/'STEP.json',dict(at=now(),completed=len(done),expected=6))
    return dict(slices=done,products={},human_fold=False,release=False)
def verify_pack(first):
    name=ticket(first)
    o=bank.receipt(name)
    need(len(o['slices'])==6 and not o['human_fold'] and not o['release'],'Pack scope')
    for (k,i,b),item in zip(segment(first),o['slices']):
        d=LOCAL/name/'work'/f'{k}-{i:04d}'
        need(item==dict(source=k,start=i,stop=b,sha256=sha(d/'SLICE.json')),'Slice index')
        result=read(d/'SLICE.json')
        validate(d,k,result,i)
        yield result
def pooled():
    rows=[r for start in STARTS for r in verify_pack(start)]
    need(shards.complete(rows,list(SOURCES)),'Coverage')
    out={}
    for k,(tag,_) in SOURCES.items():
        need(checks.audit_control(tag)['eligible'],'Parent')
        original=bank.accept(tag)
        out[k]=shards.merge21(original,[r for r in rows if r['source']==k],original['power'])
    return out
