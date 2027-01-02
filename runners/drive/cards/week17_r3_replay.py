"""Private W17 R3 independent numerical backend and replay ledger.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null copying an earlier estimate can conceal false agreement.
Under the alternative losing a block can attenuate a true gain. Compare every label and finite value.
The failure direction is false support through leakage or loss of real support
through omission. Preserve all holds, failures, costs and original assignments.
Verdict bands per arm, exhaustive: reject missing or altered support and hold
disagreement. A complete match qualifies for review only. No release here.
"""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import math
import re
import sys
import numpy as np
from scipy import linalg as la
from runners.stage14.common import filehash, read
from .week15 import require, digest
from . import week17_derive_board as board, week17_private_review as writers
from . import week17_family_pair as calendar, week17_ridge as ridge
from . import week17_joint_records as auth


def grid():
    families=[*board.one.ARMS.values(),*(pair for v in board.two.ARMS.values() for pair in v),
              (board.ballot,'cell-votes.json')]
    records={u:(op,filename) for op,filename in families for u in op.UNITS}
    require(len(records)==sum(len(op.UNITS) for op,_ in families)==134,'Stage 4 coverage')
    return records


def agree(left,right):
    if isinstance(left,dict):
        return isinstance(right,dict) and left.keys()==right.keys() and all(
            agree(left[k],right[k]) for k in left)
    if isinstance(left,(list,tuple)):
        return isinstance(right,(list,tuple)) and len(left)==len(right) and all(
            agree(a,b) for a,b in zip(left,right))
    if isinstance(left,float) and isinstance(right,float):
        return math.isfinite(left) and math.isfinite(right) and math.isclose(
            left,right,rel_tol=1.e-6,abs_tol=1.e-8)
    return type(left)==type(right) and left==right


def svd_path(x,y,t,h):
    """Solve separately in singular coordinates. No Gram matrix or inversion."""
    left,s,right=la.svd(x[t],full_matrices=False,lapack_driver='gesvd')
    proj=left.T@y[t]
    rows=x[h]@right.T
    out=np.zeros((len(ridge.PENALTIES),len(rows),y.shape[1]))
    for k,a in enumerate(ridge.PENALTIES):
        if np.isfinite(a):
            out[k]=rows@((s/(s*s+a))[:,None]*proj)
    return out


class Alternate:
    """Independent least squares, pseudoinverse and dense linear solve."""
    def __init__(self):
        self.n=0

    def __getattr__(self,name):
        return getattr(np.linalg,name)

    def solve(self,a,b):
        self.n+=1
        a,b=np.asarray(a),np.asarray(b)
        if a.ndim==2 and b.ndim<=2:
            return la.solve(a,b,assume_a='gen')
        y=b[...,None] if b.ndim==1 else b
        shape=np.broadcast_shapes(a.shape[:-2],y.shape[:-2])
        x=np.broadcast_to(a,shape+a.shape[-2:])
        y=np.broadcast_to(y,shape+y.shape[-2:])
        v=np.stack([la.solve(x[i],y[i],assume_a='gen') for i in np.ndindex(shape)])
        v=v.reshape(shape+y.shape[-2:])
        return v[...,0] if b.ndim==1 else v

    def pinv(self,a,rcond=1.e-15,**kw):
        self.n+=1
        return la.pinv(a,rtol=rcond)

    def lstsq(self,a,b,rcond=None):
        self.n+=1
        return la.lstsq(a,b,cond=rcond,lapack_driver='gelss')


class ArrayOps:
    def __init__(self):
        self.linalg=Alternate()

    def __getattr__(self,name):
        return getattr(np,name)


def probabilities(p,error,counts):
    # Direct multiplication relative to the largest log weight.
    log_ratio=np.log((1-error)+error*p)-np.log(error*p)
    v=counts*log_ratio+np.log(p)
    prob=np.exp(v-v.max(axis=1)[:,None])
    prob/=prob.sum(axis=1)[:,None]
    pooled=p+counts
    return prob*(1-error)+p*error,pooled/pooled.sum(axis=1)[:,None]


@contextmanager
def backend():
    """Only in this fresh, isolated child. Keep registered loaders and feature definitions."""
    fac=ArrayOps()
    hits=dict(paths=0,ballots=0)
    modules=[v for k,v in list(sys.modules.items()) if k.startswith('runners.drive.cards.week17_')
             and getattr(v,'np',None) is np and v.__name__!=__name__]
    saved=ridge.ridgepath,board.ballot.short.predictions
    def path(*args):
        hits['paths']+=1
        return svd_path(*args)
    def prediction(*args):
        hits['ballots']+=1
        return probabilities(*args)
    try:
        for mod in modules:
            mod.np=fac
        ridge.ridgepath,board.ballot.short.predictions=path,prediction
        yield hits
    finally:
        for mod in modules:
            mod.np=np
        ridge.ridgepath,board.ballot.short.predictions=saved
        hits['linear']=fac.linalg.n


def parent(unit):
    if unit!='W17-DERIVE-2-crossfilm-7':
        return board.source(unit)
    # The queued claim was held before execution. Bind the later verified reconciliation.
    p=board.w.STATE/'inspections'/'reconciled-1798175975698921200-W17-DERIVE-2-crossfilm-7.json'
    d=auth.engineering(unit)
    require(filehash(p)=='dde4822bce55df29c20558779122089613a349e6a00fefb031dc4d5f9a735bfe'
            and filehash(d/'COMPLETE.json')=='68191ead86e708e3b8d318847e98c9de072660dab924885f647ff35fe08ed805'
            and read(p)['before']['prestart_only'] and read(p)['review']==read(d/'COMPLETE.json')['review']
            and read(p)['before']['reservation']==filehash(d/'RESERVATION.json')
            and read(p)['cpu_seconds']==read(d/'COST.json')['cpu_seconds']
            and read(d/'EXECUTE_JOB_USAGE.json')['exit_code']==0,'Reconciled parent mismatch')
    return d


def companion(unit,d,token):
    if unit=='W17-PERSON-3':
        op,cell=writers,'cell-private.json'
        src=writers.gate.authenticated('PERSON-3')[0]
    else:
        op,cell=grid()[unit]
        src=parent(unit)
    with TemporaryDirectory(dir=d) as tmp:
        path=Path(tmp)
        with backend() as hits:
            op.assemble(unit,path,token)
        new=read(path/cell)
        require(new['unit']==unit and new.get('review',new.get('token'))==token,'Replay identity')
        old=read(src/cell)
        key=next(k for k in ('data','record','checkpoint','form','rows') if k in old)
        require(new['sha']==digest(new[key]) and old['sha']==digest(old[key]),'Payload seal')
        drop={'sha','token','review'}
        require(agree({k:v for k,v in old.items() if k not in drop},
                      {k:v for k,v in new.items() if k not in drop}),'Second numerical replay disagrees')
        # A gate refusal is also an outcome of the structural replay.
        return dict(unit=unit,parent=filehash(src/cell),compared=True,
                    operations=hits,release=False)


def timing():
    """Check assessment dates independently from untouched SPSS headers only."""
    import pyreadstat
    src=calendar.src
    src.home.home()
    calendar.ready()
    meter=src.sealed.ReadBudget(src.bind.BASE,maximum=src.sealed.MAX_READ_BYTES//2)
    flags=[]
    for path,sha in src.catalogue():
        require(filehash(meter.reserve(path))==sha,'Survey drift')
        frame,meta=pyreadstat.read_sav(str(meter.reserve(path)),metadataonly=True)
        require(len(frame)==0,'Response access')
        found=False
        for k,v in meta.column_names_to_labels.items():
            label=(v or '').casefold()
            if re.search('weight|interview|recruit|stratif|refielding',label):
                continue
            if (re.search(r'\bsaq\b|questionn?aire|self.administered',label) and
                    re.search(r'\b(?:day|month|year|date|received|returned)\b',label)
                    or re.search('RCVD|SAQ.*(?:MO|YR|DATE|DT)|MAILDATE|DATE.*SAQ|(?:^|_)RECD',k.upper())):
                found=True
        flags.append(found)
    require(flags==[True,False,False] and not any(a and b for a,b in zip(flags,flags[1:])),
            'Timing disposition changed')
    return dict(intervals=2,held=True,charged=meter.charged,human_outcomes=False,release=False)


def fixture():
    r=np.random.default_rng(83)
    x=r.normal(size=(24,5))
    x[:,3]=x[:,0]
    y=r.normal(size=(24,2))
    t=np.arange(24)<18
    ref=ridge.ridgepath(x,y,t,~t)
    require(np.allclose(ref,svd_path(x,y,t,~t),atol=1.e-10),'Independent path')
    p=np.array([.1,.2,.7])
    votes=np.array([[1,2,0],[0,0,0]])
    require(np.allclose(probabilities(p,.25,votes),board.ballot.short.predictions(p,.25,votes)),
            'Ballot solver')
    require(not agree([1,True],[1,1]) and not agree([0.],[1.]) and
            not agree(dict(a=1),dict(b=1)),'Mismatched result')
    return True
