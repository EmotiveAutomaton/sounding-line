"""Read-only receipt check. No raw inputs, numeric estimates, dispatch or publication."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'results/phase_2_4_stage_15/WEEK22'
D=BASE/'private'
W=D/'workstation'
CHAIN=D/'serial01'
REG=ROOT/'docs/design/stage-15/week22/REGISTRATION.json'
HASH='df79b2f190021c779fe2ae44504580578562639ae2aacb7a6b2c42f36e851ed8'

def read(p):
    return json.loads(p.read_bytes())

def check(test,message):
    if not test:raise ValueError(message)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def attempt(tag,failed=False):
    root=W/tag
    review=read(root/'REVIEW.json')
    h=sha(root/'REVIEW.json')
    native,start,owner=(read(root/(v+'.json')) for v in ('NATIVE','START','OWNER'))
    check(review['tag']==tag and review['fixture'] and review['host']=='W' and
          not (review['gpu'] or review['release']) and review['threads']==1,tag+' admission')
    check(start['review']==h==owner['review']==native['review'] and native['threads']==1
          and not native['gpu'] and native['owner']==owner['native']==start['native'],tag+' identity')
    for name,pin in review['pins'].items():
        paths=(ROOT/name,root/'ORIGINAL.py',root/'STAGE0_ORIGINAL.py',D/'stage0-initial'/Path(name).name)
        check(any(p.is_file() and sha(p)==pin for p in paths),tag+' code drift '+name)
    end=root/('FAILED.json' if failed else 'BLOCK_DONE.json')
    other=root/('BLOCK_DONE.json' if failed else 'FAILED.json')
    check(end.is_file() and not other.exists(),tag+' terminal')
    doc=read(end)
    usage=root/'EXECUTE_JOB_USAGE.json'
    cost=read(usage)
    check(doc['tag']==tag and doc['review']==h and cost['cpu_seconds']>=0 and
          cost['includes_all_descendants_and_exited_processes'] and (cost['exit_code']!=0)==failed,tag+' CPU')
    if not failed:
        check(doc['usage']==sha(usage) and doc['result']==sha(root/'RESULT.json')
              and not doc['release'] and doc['human_fold']==review['human_fold'],tag+' seal')
    return sha(end),cost['cpu_seconds']

def depth(sources,closed):
    folder=D/'r1'
    claims=list(folder.glob('*/*.claim'))
    seen=set()
    final=read(W/'r1-lane-0/RESULT.json')['chunks'] if closed else {}
    for claim in claims:
        tag=claim.parent.name
        start=int(claim.stem)
        check(tag in sources and 200<=start<2000 and start%10==0 and claim.read_text()=='r1-lane-0','Claim')
        p=claim.with_suffix('.json')
        if not closed and not p.is_file():continue
        group=read(p)
        key=f'{tag}/{start:04d}'
        check(key not in seen and group['owner']=='r1-lane-0' and group['source']==tag,'Assignment')
        check([i for i,*_ in group['rows']]==list(range(start,start+10)),'Panel range')
        check(all(len(v)==1+len(sources[tag]['names']) and all(type(e)is bool for e in v[1:])
                  for v in group['rows']),'Controls')
        if closed:check(sha(p)==final.pop(key),'Chunk hash')
        seen.add(key)
    if closed:
        check(not final and len(seen)==len(list(folder.glob('*/*.json')))==len(sources)*180,'Incomplete depth')
    return 10*len(seen)

def verify(active):
    check(sha(REG)==HASH and read(REG)['stage0_digest']==sha(BASE/'STAGE0_VERIFIED.json'),'Registration')
    registry=read(BASE/'STAGE0_VERIFIED.json')['attempts']
    candidates=read(BASE/'RESERVE_VERIFIED.json')['attempts']
    plan=read(CHAIN/'PLAN.json')
    check(plan['registry']==HASH and plan['parallel']==1 and not (CHAIN/'FAILED.json').exists(),'Successor')
    check(all(sha(ROOT/k)==v for k,v in plan['pins'].items()),'Schedule code changed')
    check(read(CHAIN/'OWNER.json')['plan']==sha(CHAIN/'PLAN.json')==read(CHAIN/'WAITING.json')['plan']
          and plan['parent']==read(W/'r1-lane-0/OWNER.json')['native'],'Activation')
    check(len(registry)==38 and len(candidates)==11 and not (registry.keys() & candidates.keys()),'Attempts')
    cpu=0
    for tag,prior in {**registry,**candidates}.items():
        digest,elapsed=attempt(tag,tag in ('ou-floor','bias-c1'))
        check(digest==prior['terminal'] and elapsed==prior.get('cpu',prior.get('cpu_seconds')),tag+' provenance')
        cpu+=elapsed
    cohorts={k:v for k,v in registry.items()if v['status']=='pass' and k!='os-bri'}
    check(len(cohorts)==22,'Deep prefixes')
    closed=(W/'r1-lane-0/BLOCK_DONE.json').is_file()
    check(not (W/'r1-lane-0/FAILED.json').exists(),'Depth failure')
    panels=depth(cohorts,closed)
    done=CHAIN/'BLOCK_DONE.json'
    if not active or done.exists():
        check(done.is_file() and closed,'Incomplete serial block')
        finish=read(done)
        parent,time=attempt('r1-lane-0')
        cpu+=time
        check(finish['parent']==parent==read(CHAIN/'EXIT.json')['parent'] and
              finish['plan']==sha(CHAIN/'PLAN.json') and not finish['release'],'Barrier')
        check(len(plan['flow'])==len(finish['receipts'])==11,'Serial count')
        for tag,module,key in plan['flow']:
            receipt,t=attempt(tag)
            cpu+=t
            review=read(W/tag/'REVIEW.json')
            check(receipt==finish['receipts'][tag]==read(CHAIN/(tag+'.json'))['terminal'] and
                  review['args']==[key] and review['module']==module,tag+' dispatch')
        check(sha(W/'r2-atlas/R1.json')==read(W/'check22/RESULT.json')['depth'],'Final depth binding')
        check(read(W/'check22/RESULT.json')['maximum_error']<1.e-12,'Replay disagreement')
    return dict(complete=done.exists(),closed_attempt_cpu_seconds=cpu,pre_reserve_attempts=49,
                new_panels_seen=panels,new_panels_expected=39600,publication=False)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--in-progress',action='store_true')
    print(json.dumps(verify(parser.parse_args().in_progress)))
