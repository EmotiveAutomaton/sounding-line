"""W17 DERIVE-2 M15. Prefix-only lexical view, stored locally by assignment.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: whole-call words would leak a future
answer. Do not use the provider's untimed text, scores, or a late utterance.
Verdict bands per arm, exhaustive: fail on source drift, flag missing
clocks, preserve silence, keep all intermediate records on the workstation.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,filehash,now,freeze,atomic
from .week15 import require,digest
from . import week17_modal_control as ctrl,week17_dyad_clock as audio
from . import week17_dyad_forecast as voice

w=ctrl.w
auth=audio.auth
raw=ctrl.c.voice.raw
PARENTS=ctrl.PARENTS
MEMORY,FORECAST=5,1200
TEST=REPO/'tests/test_week17_modal_words.py'
CHAIN=REPO/'tools/week17_modal_next.py'
UNITS=[f'W17-DERIVE-2-M15-words-{i}' for i in range(5)]


def sources():
    return ctrl.inputs(ctrl.UNITS[0])+audio.sources()+[Path(ctrl.__file__),Path(audio.__file__),
            Path(voice.__file__),TEST,CHAIN,raw.view.MODEL]


def inputs(u):
    require(u in UNITS,'Unknown batch')
    return sources()+audio.outputs(ctrl.UNITS+audio.UNITS+voice.UNITS)+raw.view.model_files()


def eligible(data):
    require(set(data)==set(ctrl.UNITS),'Incomplete control grid')
    checks={}
    paired={}
    for u,(h,world,dose) in ctrl.GRID.items():
        v=data[u]
        key=world.split('-')[1]
        require(v['h']==h and v['world']==world and v['layout']==filehash(ctrl.c.SHAPE)
                and paired.setdefault(key,v['history'])==v['history']
                and type(v['calls']) is int and 0<=v['calls']<=200,'Matched control')
        if not dose:
            checks[h,key]=v['calls']
    require(len(checks)==4,'Missing null')
    return [h for h in (1,5) if max(checks[h,'smooth'],checks[h,'axes'])<=10]


def screens():
    ctrl.ready()
    rows={}
    for u in ctrl.UNITS:
        d=auth.engineering(u)
        result=read(d/'RESULT.json')
        require(ctrl.assemble(u,d,read(d/'COMPLETE.json')['review'],True)==result,'Control replay')
        rows[u],=result['rows']
    return eligible(rows)


def ready():
    keep=screens()
    require(keep,'No eligible horizon')
    for u in voice.UNITS:
        auth.engineering(u)
    for u in audio.UNITS:
        d=auth.engineering(u)
        row,=read(d/'RESULT.json')['rows']
        require(not row['unsupported'] and row['clock']==filehash(d/'paired.npy'),'Clock support')
    return keep


def prefix(rows):
    """No tokens from an utterance straddling second 16, even if its start is early."""
    def timed(r):
        return isinstance(r,dict) and all(type(r.get(k)) in (int,float)
              and np.isfinite(r[k]) for k in ('start','end')) and r['start']<=r['end']
    valid=False
    tokens=[]
    for utter in rows:
        if not timed(utter) or not isinstance(utter.get('words'),list):
            continue
        for item in utter['words']:
            if not timed(item) or type(item.get('word')) is not str:
                continue
            valid=True
            if (0<=utter['start']<=utter['end']<=16 and
                    0<=item['start']<item['end']<=16 and item['word'].strip()):
                tokens.append((item['start'],item['word'].strip()))
    tokens.sort(key=lambda x:x[0])
    return ' '.join(x for _,x in tokens) if valid else None


def basis(encode):
    fixed=raw.axes(encode)
    require(fixed.shape==(16,384) and np.isfinite(fixed).all(),'Anchor shape')
    _,values,axes=np.linalg.svd(fixed,full_matrices=False)
    require(values[13]>1e-9 and values[13]-values[14]>1e-9,'Fixed anchor rank')
    rows=axes[:14].copy()
    rows*=np.sign(rows[np.arange(14),np.abs(rows).argmax(1)])[:,None]
    return rows


def project(text,encode,axes):
    require(text is not None,'Missing prefix')
    if not text:
        return np.zeros(14)
    v=encode(text)
    require(v.shape==(384,) and np.isfinite(v).all() and np.linalg.norm(v)>0,'Encoder')
    return axes@(v/np.linalg.norm(v))


def fixture(u):
    require(u in UNITS,'Scope')
    a=dict(word='earlier',start=1,end=2)
    example=[dict(words=[a],start=1,end=2),dict(words=[a],start=15,end=16.01)]
    require(prefix(example)=='earlier' and prefix(example[1:])=='' and prefix([]) is None,
            'Boundary or missing clock')
    return dict(index=UNITS.index(u),support=16,language=14)


def extract(i,d):
    keep=ready()
    c=ctrl.c
    _,mt,_=raw.sources()
    pinned=read(c.SHAPE)
    tables,pairs,parts=c.link()
    require(parts==pinned['parts'] and digest(pairs)==pinned['keys']
            and [filehash(f) for f in raw.sources()]==pinned['inputs'][:3],'Timeline changed')
    encoder=raw.view.encoder()
    axes=basis(encoder)
    batch=audio.offsets(i)
    y=np.zeros((len(batch),2,14))
    unavailable=empty=0
    for k,j in enumerate(batch):
        atomic(d/'WORK.json',dict(at=now(),calls=k,total=len(batch)))
        for side,ident in enumerate(pairs[j]):
            entry=tables['transcript'].get(ident)
            text=None
            if entry and entry['bytes']:
                text=prefix(raw.view.lines(raw.view.payload(mt.parent.resolve(),entry)))
            if text is None:
                unavailable+=1
                continue
            empty+=int(not text)
            y[k,side]=project(text,encoder,axes)
    atomic(d/'WORK.json',dict(at=now(),calls=len(batch),total=len(batch)))
    return dict(batch=batch,unsupported=unavailable,silent=empty,axes=ctrl.digest_bytes(axes),
                keep=keep,values=y.tolist())


def assemble(u,d,token,replay=False):
    dest=d/'cell-lexical.json'
    i=UNITS.index(u)
    if not replay:
        data=extract(i,d)
        freeze(dest,dict(unit=u,review=token,record=data,sha=digest(data)))
    r=read(dest)
    record=r['record']
    a=np.asarray(record['values'])
    batch=audio.offsets(i)
    require(r['unit']==u and r['review']==token and r['sha']==digest(record)
            and record['batch']==batch and a.shape==(len(batch),2,14)
            and np.isfinite(a).all() and (np.linalg.norm(a,axis=2)<=1+1e-8).all()
            and read(d/'WORK.json')['calls']==len(batch)
            and 0<=record['silent']+record['unsupported']<=int(np.sum(~a.any(2))),'Invalid projection')
    return dict(unit=u,sample=len(batch),rows=[dict(reviewed=True,unsupported=record['unsupported'])],
                limit='Internal lexical clock support. No individual text or vectors in the return.')
