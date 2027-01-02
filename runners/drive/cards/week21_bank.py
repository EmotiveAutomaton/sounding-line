"""Indexed synthetic controls. Each continuation covers one disjoint range.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Under the null leakage or polarity errors inflate calls. Under a planted
alternative a weak, missigned or over-shrunk instrument loses recovery.
Require both nulls <=10/200 and sum <=18, nondecreasing recovery and the
registered middle minimum. Incomplete, nonfinite or other failures hold
this arm. No human admission from an engineering test.
"""
import hashlib
import numpy as np
from .week21_run import LOCAL, DESIGN, need, read, sha, atomic, freeze, now
from .week20_controls import decision
from .week20_source import BASE

FILES=[*BASE,'week20_controls.py','week20_gate.py','week21_bank.py']
HUMAN=False

def rng(*labels):
    digest=hashlib.sha256(('W21/20261230/'+'/'.join(map(str,labels))).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:16],'big'))

def receipt(tag):
    d=LOCAL/tag
    final=read(d/'BLOCK_DONE.json')
    usage=read(d/'EXECUTE_JOB_USAGE.json')
    need(final['tag']==tag and final['review']==sha(d/'REVIEW.json')==read(d/'NATIVE.json')['review']
         and final['usage']==sha(d/'EXECUTE_JOB_USAGE.json') and usage['exit_code']==0
         and final['result']==sha(d/'RESULT.json') and not (d/'FAILED.json').exists(),'Unverified attempt')
    return read(d/'RESULT.json')

def verify_product(tag,item):
    obj=receipt(tag)
    p=LOCAL/tag/'work'/item
    need(obj['products'][item]==sha(p),'Product mismatch')
    return p

def accept(tag):
    proof=receipt(tag)
    need(proof['panels']==200 and proof['start']==0 and proof['eligible'],'No pass')
    return proof

def review_slice(args):
    if len(args)==1:return dict(start=0,stop=200)
    k,parent,idx=args
    first=int(idx)
    o=accept(parent)
    need(o['source']==k and first in range(200,2000,20),'Invalid shard')
    decision_file=DESIGN/'PRIMARY_PRIORITY_CLEARED.json'
    need(read(decision_file)['release_slots'] is True,'Primaries first')
    return dict(start=first,stop=first+20,prior=sha(LOCAL/parent/'BLOCK_DONE.json'),
                priority=sha(decision_file))

def run(d,rec,panel,power,doses,worlds=1):
    par=rec['parameters']
    start,stop=par['start'],par['stop']
    chunks=[];rows=[]
    for i in range(start,stop):
        v=panel(i)
        need(len(v)==2+3*worlds and all(isinstance(x,(bool,np.bool_)) for x in v),'Panel flags')
        rows.append(list(map(bool,v)))
        if (i+1-start)%5==0:
            p=d/'work'/f'{i-4:04}.json'
            freeze(p,rows[-5:]);chunks.append(sha(p))
        atomic(d/'STEP.json',dict(at=now(),completed=len(rows),last=i))
    counts=np.sum(rows,axis=0).tolist()
    gates=decision(counts,200,power,worlds) if start==0 else {}
    return dict(source=rec['args'][0],start=start,stop=stop,panels=len(rows),grid=list(doses),
                power=power,counts=counts,chunks=chunks,gates=gates,eligible=bool(gates) and all(gates.values()),
                release=False,human_fold=False)
