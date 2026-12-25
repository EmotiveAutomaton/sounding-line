"""Qualify source context and held-speaker vocabulary for W17-SOCIAL-1.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, inclusion of held speakers
can increase apparent accuracy. Under the alternative a broken pointer can
lower recoverable support. Verify links, fold isolation and vocabulary costs.
Verdict bands per arm, exhaustive: hold a broken reference, flag unresolved
context, carry forward only the verified engineering receipts.
"""
from collections import Counter
import json
import math
from pathlib import Path
import re
from zipfile import ZipFile

from runners.stage14.common import REPO, read, filehash, freeze, atomic, now
from .week15 import require, digest
from . import week17 as w, week17_pause as primary, week17_pause_replay as verify
from . import week17_pointers as ptr
from tools import week17_social_sources as sources, week17_readers as readers

PARENTS=['SOCIAL-bind','SOCIAL-1-cal']
SOURCES=['AMI','ICSI-core','iq2','switchboard','tennis']
UNITS=['W17-SOCIAL-1-context-'+name for name in SOURCES]
CUSTODY=w.STATE/'reader-checks/custody.json'


def fixture(u):
    require(u in UNITS,'Unknown source')
    keys=['w.4,555','disfmarker.0001','w.4,556']
    track='x.A.words.xml'
    links=[track+'#id(w.4,555)..id(w.4,556)']
    idx={k:i for i,k in enumerate(keys)}
    for key,expect in [(track,(0,1,2)), ('x.B.words.xml',None)]:
        require(ptr.group(links,key,idx)==ptr.check_links(links,key,sorted(idx.items()))==expect,'Wrong span')
    edges={('a','p'),('b','p'),('b','q'),('c','r')}
    folds,_=assignment(edges)
    require(folds['a']==folds['b']!=folds['c'],'Speaker leak')
    turns=[primary.Turn(r,p,folds[r],None,(('one',None,None),('um',None,None),(r,None,None)))
           for r,p in sorted(edges)]
    result=crossfit(turns,folds,lambda n:None)
    require(result==dict(checked=4,tokens=8,markers=4,folds=2),'Held-out fixture')
    return dict(link=True,lexical=result,release=False)


def assignment(edges):
    # Assign connected components intact, in a deterministic largest-first order.
    mapping, summary = sources.voice_graph(edges)
    sizes=Counter(mapping.values())
    require(len(sizes)>=2,'Single group needs external reference')
    plan,loads=sources.bind.alloc(sizes)
    roster={r:plan[i] for r,i in mapping.items()}
    participants={}
    for r,p in edges:
        require(participants.setdefault(p,roster[r])==roster[r],'Partner crossed folds')
    require(loads==summary['room_folds'] and len(set(roster.values()))>=2 and len(sizes)==summary['connected'],'Empty fold')
    return roster, summary


def crossfit(turns,assignment,tick):
    # Text-only. No utterance times, votes, next-speaker labels or acoustic estimates.
    from functools import lru_cache
    nchecked=ntokens=nmarkers=0
    for fold in sorted(set(assignment.values())):
        train,held=[],[]
        for x in turns:
            (held if assignment[x.session]==fold else train).append(x)
        f=primary.language(train,held)
        g=verify.costs(train,held)
        @lru_cache(maxsize=100000)
        def check(a,b):
            x,y=f(a,b),g(a,b)
            require(0<x and math.isfinite(x) and math.isclose(x,y,rel_tol=2e-12,abs_tol=2e-12),
                    'Unstable word costs')
        check('<s>','<unknown-new-token>')
        for row in held:
            prev='<s>'
            for key,_,_ in row.words:
                if key in ('uh','um'):
                    nmarkers+=1
                    continue
                check(prev,key)
                ntokens+=1
                prev=key
            nchecked+=1
        tick(nchecked)
        check.cache_clear()
        del f,g,train,held
    require(nchecked==len(turns) and ntokens>0,'Missing reference held rows')
    return dict(checked=nchecked,tokens=ntokens,markers=nmarkers,folds=len(set(assignment.values())))


def reference():
    custody=read(CUSTODY)
    require(readers.machine()==custody['machine'] and custody['owner']==read(w.STATE/'T0.json')['owner'],'Home')
    spec=custody['structure']
    path=w.STATE/'inspections'/spec['file']
    require(path.parent==w.STATE/'inspections' and filehash(path)==spec['hash'],'Prior layout')
    ref=read(path)
    require(ref['bound']==filehash(w.completed('SOCIAL-bind')/'COMPLETE.json') and
            ref['operator']==filehash(sources.__file__) and not ref['contrast'],'Source pin')
    return path,ref


def original():
    from runners.drive.cards import week17_gate as gate
    require(gate.barrier()['SOCIAL-1']['passed'],'Calibration guard')
    reference()
    for label in ('lexical','AMI','ICSI'):
        readers.terminal(readers.op.PREFIX+label)


def inputs(u):
    require(u in UNITS,'Unknown source')
    name=SOURCES[UNITS.index(u)]
    key={'AMI':'AMI','ICSI-core':'ICSI'}.get(name,'lexical')
    parent=readers.terminal(readers.op.PREFIX+key)
    path,meta=reference()
    src=sources.source_files()[name]
    require(filehash(src)==meta['keys'][name],'Bound source changed')
    from runners.drive.cards import week17_gate as gate
    return [src,path,CUSTODY,Path(gate.__file__),*gate.protocol(),w.DESIGN/'SOCIAL_1.md',w.DESIGN/'DIALOGUE_CONTEXT.md',
           Path(sources.__file__),Path(sources.bind.__file__),Path(readers.__file__),Path(readers.op.__file__),
           Path(primary.__file__),Path(verify.__file__),Path(ptr.__file__),REPO/'tools/week17_pairs.py',
           REPO/'tools/week17_dialogue.py',REPO/'tests/test_week17_dialogue.py',
           *(parent/k for k in ('COMPLETE.json','RESERVATION.json','CHECKS.json','COST.json','RESULT.json'))]


def lexical(bundle,name,ref,tick):
    edges=set()
    records=0
    turns=[]
    with bundle.open(sources.canonical(bundle,name)) as handle:
        for line in handle:
            records+=1
            row=json.loads(line)
            edge=readers.op.eligible(row,name)
            if edge:
                edges.add(edge)
                require(not isinstance(row.get('timestamp'),(int,float)),'Recheck numeric clocks')
                text=readers.op.unicodedata.normalize("NFKC",row.get("text") or "").casefold()
                words=re.findall(r"[^\W_]+",text)
                turns.append(primary.Turn(*edge,None,None,tuple((word,None,None) for word in words)))
    fold,counts=assignment(edges)
    require(all(counts[k]==ref[k] for k in ('people','rooms','connected','link_digest'))
            and records==ref['records'],'Corpus graph mismatch')
    checks=crossfit(turns,fold,tick)
    return dict(checks,records=records,rooms=counts['rooms'],people=counts['people'])


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Unknown source')
    p=d/'cell-dialogue.json'
    src=SOURCES[UNITS.index(u)]
    def tick(n):
        atomic(d/'WORK.json',dict(at=now(),reviewed=n))
    if not replay:
        _,ref=reference()
        source=sources.source_files()[src]
        with ZipFile(source) as bundle:
            if src in SOURCES[:2]:
                ami=src=='AMI'
                actors=sources.speakers(bundle,ami)
                counts=ptr.labeled(bundle,ami,actors,tick)
            else:
                counts=lexical(bundle,src,ref['layouts'][src],tick)
        data=dict(source=src,counts=counts)
        freeze(p,dict(unit=u,token=token,data=data,seal=digest(data),public=False))
    blob=read(p)
    data=blob['data']
    counts=data['counts']
    require(blob['unit']==u and blob['token']==token and blob['public'] is False and digest(data)==blob['seal']
            and data['source']==src and set(data)=={'source','counts'}
            and all(type(v) is int and v>=0 for v in counts.values()),'Receipt')
    if src in SOURCES[:2]:
        labels={'unknown','pm_suggestion','other','statement','elicitation'}
        require(set(counts)==labels|{'files','matched','linked','clocked','acts','ambiguous'}
                and 0<counts['matched']<=counts['files']==(556 if src=='AMI' else 465)
                and 0<counts['clocked']==sum(counts[k] for k in labels)
                and counts['clocked']+counts['ambiguous']<=counts['linked']<=counts['acts'],'Word support')
        n=counts['files']
    else:
        require(set(counts)=={'checked','tokens','markers','folds','records','rooms','people'}
                and 0<counts['rooms']<=counts['checked']<=counts['records']
                and counts['folds']>=2 and counts['tokens']>0 and counts['markers']>0,'Held support')
        n=counts['checked']
    require(read(d/'WORK.json')['reviewed']==n,'Partial reader')
    return dict(unit=u,sample=n,rows=[dict(checked=True,release=False)],
                limit='Source qualification only. No context imputation, human contrast or release.')
