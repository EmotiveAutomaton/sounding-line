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
import hashlib
import numpy as np
from runners.stage14.common import REPO, filehash as sha, read, now, atomic, freeze

STAGE = REPO/'results/phase_2_4_stage_15'
DESIGN = REPO/'docs/design/stage-15/week22'
BASE = ['week20_source.py']
HUMAN = False

def need(condition, message):
    if not condition:
        raise ValueError(message)

def prior(week, job, file):
    """Only frozen, unscored mask products. No prior analysis result as data."""
    directory = STAGE/f'WEEK{week}/private/workstation'/job
    done = read(directory/'BLOCK_DONE.json')
    need(not done['human_fold'] and not done['release'] and done['tag']==job
         and done['result']==sha(directory/'RESULT.json')
         and done['review']==sha(directory/'REVIEW.json')
         and done['usage']==sha(directory/'EXECUTE_JOB_USAGE.json'), 'Invalid parent')
    result = read(directory/'RESULT.json')
    p = directory/'work'/file
    expected = (result['checks']['mask'] if job=='model-h1' else result['products'][file])
    need(p.parent==directory/'work' and sha(p)==expected, 'Mask changed')
    return p

def rng(*key):
    digest = hashlib.sha256(('|'.join(['W22:OS-OX:v1',*map(str,key)])).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:16],'big'))

def passes(counts, mid):
    return bool(max(counts[:2])<=10 and sum(counts[:2])<=18 and counts[mid]>=185)

def bank(directory, label, names, compute, mid, metadata, size=200):
    """Paired artificial panels. Keep independent restart points and raw indicators."""
    need(size==200 and len(set(names))==len(names) and 2<=mid<len(names),'Bank')
    records, chunks = [], {}
    for start in range(0,size,5):
        data = []
        for index in range(start,start+5):
            calls = compute(index)
            need(len(calls)==len(names) and all(isinstance(x,(bool,np.bool_)) for x in calls),'Panel')
            data.append(dict(index=index,calls=list(map(bool,calls))))
        dest = directory/'work'/f'{label}-{start:04d}.json'
        freeze(dest, data)
        chunks[dest.name]=sha(dest)
        records.extend(read(dest))
        atomic(directory/'PROGRESS.json',dict(at=now(),source=label,completed=len(records),panels=size))
    need([r['index'] for r in records]==list(range(size)),'Coverage')
    counts=list(map(sum,zip(*(r['calls'] for r in records))))
    return dict(label=label,names=names,counts=counts,mid=mid,panels=size,origin=0,
                qualified=passes(counts,mid),metadata=metadata,chunks=chunks,release=False,
                human_fold=False)

def fixture():
    return (passes([10,8,185],2) and not passes([10,9,200],2)
            and not passes([0,11,200],2) and not passes([0,0,184],2))
