"""Immutable receipt for the completed part of the first Week 22 deep bank."""
from pathlib import Path
from tools.week22_receipts import attempt, ROOT, BASE, W, D, CHAIN, read, sha, check, HASH
OLD='r1-lane-0'
NEW='r1-resume1'
OUT=D/'r1-repair1'
SEAL=OUT/'PRESERVED.json'
TRIGGER='06ad7d558980e291468d0796e5c707bb4cb7934859e567897a062dd327d3a024'
PLAN='0d36fc29fc34b3d83d0ffe93c7700c902ec2cd411efc4492e40bce7e7a7c78de'
STOP='ow-boundary/1400'

def expected(sources):
    return [f'{k}/{i:04d}' for i in range(200,2000,10) for k in sorted(sources)]

def check_chunk(path,tag,start,owner,width):
    raw=read(path)
    rows=raw['rows']
    check(path.with_suffix('.claim').read_bytes()==owner.encode('ascii'),'Unowned file')
    check(raw['owner']==owner and raw['source']==tag and len(rows)==10,'Provenance')
    for i,row in enumerate(rows,start):
        check(len(row)==width+1 and type(row[0]) is int and row[0]==i
              and all(type(x) is bool for x in row[1:]),'Width or index')
    return sha(path)

def inventory(directory,suffix):
    return {p.relative_to(directory).with_suffix('').as_posix() for p in directory.glob('*/*.'+suffix)}

def prefix(sources):
    first=W/OLD
    failure,seconds=attempt(OLD,True)
    parent=read(first/'OWNER.json')['native']
    check(failure=='ff85294876c52bb3b4436dd8a4a75c24a7505f2b1b22081cfe1fa667843b0f37'
          and sha(CHAIN/'FAILED.json')=='64fc36373b6d2da5413c3cd2a9024a882f26a4a916e865f183cbe250e0c67d02',
          'Failure receipts')
    check(sha(first/'REVIEW.json')==TRIGGER and read(first/'REVIEW.json')['human_fold'] is False
          and not (first/'RESULT.json').exists() and not (CHAIN/'BLOCK_DONE.json').exists()
          and not (CHAIN/'EXIT.json').exists() and read(CHAIN/'FAILED.json')['phase']=='parent','Failure scope')
    plan=read(CHAIN/'PLAN.json')
    check(sha(CHAIN/'PLAN.json')==read(CHAIN/'WAITING.json')['plan']==read(CHAIN/'OWNER.json')['plan']==PLAN
          and parent==read(CHAIN/'WAITING.json')['waiting_on']==plan['parent'] and plan['registry']==HASH
          and all(sha(ROOT/k)==v for k,v in plan['pins'].items()),'Serial plan')
    check(not any((W/f'r1-lane-{n}/OWNER.json').exists() for n in (1,2,3)),'Additional lane')
    seq=expected(sources)
    pos=seq.index(STOP)
    check(pos==2660 and len(seq)==3960 and read(first/'PROGRESS.json')['completed']==10*pos,'Boundary')
    folder=D/'r1'
    check(inventory(folder,'claim')==set(seq[:pos+1]) and inventory(folder,'json')==set(seq[:pos])
          and (folder/(STOP+'.claim')).read_bytes()==OLD.encode('ascii'),'Unexpected old range')
    chunks={}
    for key in seq[:pos]:
        tag,start=key.split('/')
        chunks[key]=check_chunk(folder/(key+'.json'),tag,int(start),OLD,len(sources[tag]['names']))
    paths=[first/k for k in ('REVIEW.json','OWNER.json','START.json','NATIVE.json','PROGRESS.json','STATUS.json',
                            'EXECUTE_JOB_USAGE.json','FAILED.json','execute.stderr.log','launcher.log')]
    paths.extend(CHAIN/k for k in ('PLAN.json','OWNER.json','WAITING.json','FAILED.json','launch.log'))
    paths.append(folder/(STOP+'.claim'))
    return dict(owner=OLD,indices=10*pos,chunks=chunks,unwritten=STOP,failed_cpu=seconds,
                files={p.relative_to(ROOT).as_posix():sha(p) for p in paths},release=False)

def verify(sources):
    data=read(SEAL)
    check(data==prefix(sources),'Preserved coverage changed')
    return data
