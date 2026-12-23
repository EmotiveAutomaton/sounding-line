"""Does shared phrasing preserve details while competing words displace them?
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week16 as w, week16_reserve as ctl
from .week15 import require,digest
from runners.stage14.common import filehash,read,REPO,freeze,atomic,now

UNIT="R3-SPEECH-chunk-overwriting"

from collections import Counter,defaultdict
import json
import re
import zipfile
from runners.stage9 import coauthor as ca
from . import week10_brs1 as timing
from .week16_inventory import locate

ARCH='hippocorpus'
META=ca.ROOT/'intake/COAUTHOR_TASK_SOURCE.json'
PIN='cell-repo-coauthor.json'
M=('unique word retention','unique pair retention')
S=('prior phrase','prior unpaired word','phrase minus word','prior phrase minus distant phrase')
LABELS=tuple(name+' · '+m+' · '+s for name in ['Retell','Revision'] for m in M for s in S)
LIMIT=('Punctuation approximates clauses. Lexical survival also reflects topic and editing. '
       'An adjacent phrase and a competing word need not cause compression and interference. '
       'The two tasks have different writers. Shared prompts are not resampled.')
BREAK=re.compile(r'[^.,;:!?\n]+')
WORD=re.compile(r"[a-z]+(?:'[a-z]+)?")


def inputs(u):
    _,verified=timing.bindings()
    return ctl.inputs(UNIT,u)+[Path(timing.__file__),*verified,ctl.archive(ARCH)/'SOURCE.json',Path(ca.__file__),
        Path(ca.__file__).with_name('common.py'),META,w.completed('BIND')/PIN]+[
        ca.ROOT/'private/intake/objects'/read(META)[k]['sha256'] for k in ('metadata','argumentative_metadata')]


def clauses(doc):
    out=[]
    for m in BREAK.finditer(doc):
        tokens=WORD.findall(m.group().lower())
        if len(tokens)>=4:
            out.append((m.start(),m.end(),tokens))
    return out


def overlap(v,other):
    shared=set(zip(v,v[1:]))&set(zip(other,other[1:]))
    paired=set(word for pair in shared for word in pair)
    return len(paired)/len(set(v)),len((set(v)&set(other))-paired)/len(set(v))


def design(before,after):
    parts=[v for _,_,v in clauses(before)]
    wc=Counter(x for v in parts for x in v)
    bc=Counter(x for v in parts for x in zip(v,v[1:]))
    dest=[WORD.findall(m.group().lower()) for m in BREAK.finditer(after)]
    words=set(x for v in dest for x in v)
    pairs=set(x for v in dest for x in zip(v,v[1:]))
    z=[]
    for i,v in enumerate(parts):
        if i<3:
            continue
        unique={x for x in v if wc[x]==1}
        links={x for x in zip(v,v[1:]) if bc[x]==1}
        if not unique or not links:
            continue
        z.append([*overlap(v,parts[i-1]),*overlap(v,parts[i-3]),np.log(len(v)),
                  np.log(len(parts[i-1])),i/len(parts),len(unique)/len(v),
                  len(unique&words)/len(unique),len(links&pairs)/len(links)])
    return np.array(z)


def accumulate(groups,author,before,after):
    z=design(before,after)
    if len(z)<2:
        return
    z-=z.mean(0)
    x=z[:,:8]
    groups[author][0]+=x.T@x
    groups[author][1]+=x.T@z[:,8:]
    groups[author][2]+=len(x)


def summary(groups,name):
    grams,cross,counts=zip(*groups.values())
    n=len(grams)
    require(n>=11 and sum(m[0,0]>0 for m in grams)>=11
            and sum(m[1,1]>0 for m in grams)>=11 and sum(m[2,2]>0 for m in grams)>=11,
            'Insufficient independent variation')
    weights=ctl.rng([UNIT,name]).multinomial(n,np.full(n,1/n),size=2000)
    weights=np.vstack((np.ones(n),weights))
    def pool(t):
        return (weights@np.array(t).reshape(n,-1)).reshape(len(weights),*t[0].shape)
    normal=pool(grams)
    require(np.max(np.linalg.cond(normal))<1.e9,'Unidentified contrast')
    coef=np.linalg.solve(normal,pool(cross))
    effects=np.stack([coef[:,0],coef[:,1],coef[:,0]-coef[:,1],coef[:,0]-coef[:,2]],axis=2)
    return [ctl.entry(label,.1*v[0],.1*v[1:],n,sum(counts)) for label,v in
            zip([k for k in LABELS if k.startswith(name)],effects.reshape(len(weights),-1).T,strict=True)]


def groups():
    return defaultdict(lambda:[np.zeros((8,8)),np.zeros((8,2)),0])


def stories():
    home=ctl.archive(ARCH)
    rec=next(r for r in read(home/'SOURCE.json')['local_files']
             if r['path'].endswith('/hippocorpus-u20220112.zip'))
    with zipfile.ZipFile(ctl.checked(home,rec)) as z,z.open('hcV3-stories.csv') as f:
        t=pd.read_csv(f,usecols=['WorkerId','memType','recAgnPairId','story']).dropna()
    g=groups()
    for _,pair in t.groupby('recAgnPairId'):
        if len(pair)!=2 or pair.WorkerId.nunique()!=1 or set(pair.memType)!= {'recalled','retold'}:
            continue
        a=pair.set_index('memType').story
        accumulate(g,pair.WorkerId.iloc[0],a['recalled'],a['retold'])
    return summary(g,'Retell')


def apply(doc,ops):
    # Quill offsets count UTF-16 units. Keep the exact original byte ranges
    # so an edit after an insertion still targets the right old clause.
    pos=0
    out=[]
    for op in ops:
        if 'insert' in op:
            require(isinstance(op['insert'],str),'Embedded object in timed replay')
            out.append(op['insert'].encode('utf-16-le'))
        else:
            action='retain' if 'retain' in op else 'delete'
            count=op[action]
            require(type(count) is int and 0<=count and pos+2*count<=len(doc),'Delta bounds')
            if action=='retain':
                out.append(doc[pos:pos+2*count])
            pos+=2*count
    new=b''.join(out+[doc[pos:]])
    new.decode('utf-16-le')
    return new


def burst(g,owner,initial,final,edits):
    if not edits or not any('delete' in op and op['delete']>0 for ops in edits for op in ops):
        return
    source=initial.decode('utf-16-le')
    spans=clauses(source)
    if len(spans)<5:
        return
    index=[]
    for i,ch in enumerate(source):
        index.extend([i]*(1+(ord(ch)>65535)))
    places=set()
    replay=initial
    for ops in edits:
        pos=0
        new=[]
        for op in ops:
            if 'insert' in op:
                if pos<len(index) and index[pos] is not None:
                    places.add(index[pos])
                new.extend([None]*len(ca.units(op['insert'])))
            else:
                action='retain' if 'retain' in op else 'delete'
                end=pos+op[action]
                if action=='retain':
                    new.extend(index[pos:end])
                else:
                    places.update(p for p in index[pos:end] if p is not None)
                pos=end
        index=new+index[pos:]
        replay=apply(replay,ops)
    require(len(index)*2==len(final) and replay==final,'Burst alignment')
    if sum(any(a<=p<b for p in places) for a,b,_ in spans)>=2:
        accumulate(g,owner,source,final.decode('utf-16-le'))


def session(g,owner,path,expected):
    doc=None
    edits=[]
    initial=None
    last=None
    count=0
    with path.open(encoding='utf-8') as f:
        for line in f:
            count+=1
            e=json.loads(line)
            if e['eventName']=='system-initialize':
                require(doc is None,'Reinitialization')
                doc=e['currentDoc'].encode('utf-16-le')
                continue
            ops=ca.delta_ops(e.get('textDelta'))
            if not ops:
                continue
            user=e['eventSource']=='user'
            tick=e['eventTimestamp']
            require(type(tick) is int and doc is not None,'Source clock')
            if edits and (not user or not 0<=tick-last<=10000):
                burst(g,owner,initial,doc,edits)
                edits=[]
            if user:
                if not edits:
                    initial=doc
                edits.append(ops)
                last=tick
            doc=apply(doc,ops)
    burst(g,owner,initial,doc,edits)
    require(doc is not None and count==expected,'Session coverage')


def revisions(d):
    paths,metadata,_=ca.raw_inputs()
    src,_=timing.bindings()
    roster={r['session']:r for r in read(src['raw_roster'])}
    eligible={}
    for row in read(src['preparation_index']):
        rec=roster[row['session']]
        path=REPO/rec['path']
        require(rec['reconstructed'] and rec['writer']==row['writer'] and path.stem in metadata
                and filehash(path)==rec['source_sha256'],'Timing receipt')
        eligible[path]=rec['writer']
    require(len(eligible)==1399 and len(set(eligible.values()))==61
            and set(eligible)<=set(paths),'Timed writer support')
    pins=read(w.completed('BIND')/PIN)['pins']
    home=locate('repo/coauthor')
    require(len(paths)==len(pins)==1447 and len(metadata)==1445 and
            set(metadata)<{p.stem for p in paths} and len({v['writer'] for v in metadata.values()})==61,
            'Inventory or task metadata changed')
    g=groups()
    for i,p in enumerate(paths):
        if i%25==0:
            atomic(d/'REPLAY_PROGRESS.json',dict(at=now(),visited=i,total=len(paths)))
        require(filehash(p)==pins[p.relative_to(home).as_posix()],'Log drift')
        if p not in eligible:
            continue
        m=metadata[p.stem]
        session(g,m['writer'],p,m['source_event_count'])
    return summary(g,'Revision')


def fixture(u):
    require(overlap(['first','last','third'],['first','last'])==(2/3,0) and
            overlap(['first','last','third'],['last','first'])==(0,2/3),'Order')
    doc='a\U0001F30Db'
    ops=[{'retain':1},{'delete':2},{'insert':'B'}]
    v=apply(doc.encode('utf-16-le'),ops).decode('utf-16-le')
    truth=ca.apply_delta(ca.units(doc),[None]*4,{'ops':ops})[0]
    require(v==ca.text_of(truth)=='aBb','Surrogate offsets')
    src='one red kite falls. red blue birds wait. fast small boats float. small boats carry peaches.'
    x=design(src,src.replace('peaches','bags'))
    require(len(x)==1 and x[0,0]>.4 and x[0,8]==.5 and x[0,9]==.5,'Held out detail')
    g=groups()
    r=ctl.rng(UNIT)
    b=np.zeros((8,2))
    b[:2]=[[.3,.4],[-.2,-.3]]
    for i in range(30):
        z=r.normal(size=(40,8))
        g[i]=[z.T@z,z.T@z@b,40]
    require(np.isclose(summary(g,'Retell')[2]['estimate'],.05),'Opposite slopes')
    return dict(order=True,utf16=True,detail=True,opposed=True)


def assemble(u,d,token,replay=False):
    return ctl.assemble(UNIT,d,token,replay,dict(stories=stories,revisions=lambda:revisions(d)),LIMIT)
