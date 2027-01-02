"""Read-only audit of the R1 continuation and serial02. No candidate values printed."""
import argparse
import json
import sys
from pathlib import Path
if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.week22_depth_recovery import (ROOT, W, D, BASE, HASH, OLD, NEW, OUT, SEAL,
    expected, verify as original, check_chunk, inventory, read, sha, check, attempt)
from tools.week22_receipts import REG, CHAIN as PREVIOUS
CHAIN=D/'serial02'
TRIGGER='dd5b609a93b3895a661cc66a59beb90032e8cd090f88699b9b8488e1e883793a'

def span(sources,closed):
    keep=original(sources)
    prefix=set(keep['chunks'])
    review=W/NEW/'REVIEW.json'
    check(sha(review)==TRIGGER and sha(SEAL)==read(review)['parameters']['preserved'],'Prefix pin')
    keys=expected(sources)
    check(prefix==set(keys[:len(prefix)]),'Noncontiguous preserved prefix')
    tail=keys[len(prefix):]
    # Snapshot checkpoint files first. A live worker may move on before
    # the claim directory is read. Only the captured files are credited.
    files=inventory(OUT,'json')
    claims=inventory(OUT,'claim')
    check(files==set(tail[:len(files)]) and files<=claims and
          claims==set(tail[:len(claims)]) and not (claims & prefix),'Gap or duplicate')
    for key in claims:
        check((OUT/(key+'.claim')).read_bytes()==NEW.encode('ascii'),'New claim drift')
    actual={}
    for key in sorted(files):
        tag,idx=key.split('/')
        actual[key]=check_chunk(OUT/(key+'.json'),tag,int(idx),NEW,len(sources[tag]['names']))
    if closed:
        end=read(W/NEW/'RESULT.json')
        check(files==claims==set(tail) and end['chunks']==actual and end['preserved']==sha(SEAL)
              and end['indices']==10*len(files)==13000 and end['lane']==NEW,'Tail digest')
    return 10*(len(files)+len(prefix)),keep['failed_cpu']

def verify(active):
    check(sha(REG)==HASH and read(REG)['stage0_digest']==sha(BASE/'STAGE0_VERIFIED.json'),'Registration')
    registry=read(BASE/'STAGE0_VERIFIED.json')['attempts']
    candidates=read(BASE/'RESERVE_VERIFIED.json')['attempts']
    plan=read(CHAIN/'PLAN.json')
    check(sha(CHAIN/'PLAN.json')=='1392e177737cc431a0fa33db9be2b37e5116b8289d2fed5931942807c8d3376e','Handoff pin')
    check(plan['registry']==HASH and plan['parallel']==1 and not (CHAIN/'FAILED.json').exists(),'Successor')
    check(all(sha(ROOT/k)==v for k,v in plan['pins'].items()),'Schedule code changed')
    check(read(CHAIN/'OWNER.json')['plan']==sha(CHAIN/'PLAN.json')==read(CHAIN/'WAITING.json')['plan']
          and plan['parent']==read(W/'r1-resume1/OWNER.json')['native'],'Activation')
    check(len(registry)==38 and len(candidates)==11 and not (registry.keys() & candidates.keys()),'Attempts')
    cpu=0
    for tag,prior in {**registry,**candidates}.items():
        digest,elapsed=attempt(tag,tag in ('ou-floor','bias-c1'))
        check(digest==prior['terminal'] and elapsed==prior.get('cpu',prior.get('cpu_seconds')),tag+' provenance')
        cpu+=elapsed
    cohorts={k:v for k,v in registry.items()if v['status']=='pass' and k!='os-bri'}
    check(len(cohorts)==22,'Deep prefixes')
    closed=(W/'r1-resume1/BLOCK_DONE.json').is_file()
    check(not (W/'r1-resume1/FAILED.json').exists(),'Depth failure')
    panels,old_cpu=span(cohorts,closed)
    cpu+=old_cpu
    if closed:
        parent,total=attempt(NEW)
        cpu+=total
    check(plan['parent']==read(CHAIN/'WAITING.json')['waiting_on'] and plan['starts_with']==NEW
          and plan['spend']==0 and plan['gpu'] is False and plan['threads']==1 and plan['host']=='W',
          'Native scope')
    check([(t,k) for t,_,k in plan['flow']]==[(t,k)for t,_,k in read(PREVIOUS/'PLAN.json')['flow']],
          'Changed successors')
    done=CHAIN/'BLOCK_DONE.json'
    if not active or done.exists():
        check(done.is_file() and closed,'Incomplete serial block')
        finish=read(done)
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
                preserved_panels=26600,partial_attempt_cpu_seconds=old_cpu,recovery_panels=panels-26600,
                new_panels_seen=panels,new_panels_expected=39600,publication=False)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--in-progress',action='store_true')
    print(json.dumps(verify(parser.parse_args().in_progress)))
