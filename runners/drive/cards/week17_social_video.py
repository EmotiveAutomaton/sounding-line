"""SOCIAL-3. Video dyad descriptions privy to the home workstation.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: repeats or overlapping clocks could increase
gain under the null. Lost tokens may suppress a genuine alternative. Hold out
whole connected networks, require four real successors and separate novelty.
Verdict bands per arm, exhaustive: halt on altered sources, withhold missing
or flat comparisons, retain other contrasts privately for later R48 audit.
"""
import os,math
from pathlib import Path
from collections import Counter
import numpy as np
from runners.stage14.common import REPO,read,filehash,freeze,atomic,now
from .week15 import digest,require
from . import week17_video_support as v, week17_forums as forums, week17_coef as coef

w=v.w
MEMORY,FORECAST=6,900
PARENTS=v.PARENTS
UNITS=['W17-SOCIAL-3-video']
DOC=w.DESIGN/'SOCIAL_VIDEO.md'


def sources():
    return v.inputs(v.UNITS[0])+[DOC,REPO/'tests/test_week17_social_video.py',
           REPO/'tools/week17_video_successor.py',Path(v.__file__),Path(forums.__file__),Path(coef.__file__)]


def inputs(u):
    require(u in UNITS,'Unknown comparison')
    return sources()+[w.RAW/v.UNITS[0]/p for p in ('cell-turn-support.json','COMPLETE.json',
                      'CHECKS.json','COST.json','RESULT.json','RESERVATION.json')]


def ready():
    v.ready()
    d=v.auth.engineering(v.UNITS[0])
    cell=read(d/'cell-turn-support.json')
    require(cell['data']['eligible'] and not cell['data']['release']
            and digest(cell['data'])==cell['sha'],'Insufficient support')


class Reference:
    """Exact equality only. Held networks never contribute to an ASR token prior."""
    def __init__(self,counts,held):
        self.counts=counts
        self.held=held
        self.n=sum(k.total() for i,k in enumerate(counts) if i!=held)
        self.vocab=len({x for j,a in enumerate(counts) if j!=held for x in a})
        require(self.n and self.vocab,'Training reference')
        self.mass=self.n+.5*(self.vocab+1)
        self.cache={}

    def __getitem__(self,word):
        if word not in self.cache:
            n=sum(c.get(word,0) for j,c in enumerate(self.counts) if j!=self.held)
            self.cache[word]=(n+.5)/self.mass
        return self.cache[word]


def questions(items,table):
    bykey={(s,t):r for s,t,r in zip(table['side_id'],table['turn_id'],table['row_index'],strict=True)}
    return {(s,bykey[s,t]) for s,t,k,link,m in zip(*(items[a] for a in
            ('side_id','turn_id','kind','link','marker')),strict=True)
            if k==1 and m==5 and link==4 and t is not None and (s,t) in bykey}


def windows(stream,marks,ref):
    history=Counter()
    rate=0.
    for i,(row,who,a,b,lex) in enumerate(stream):
        tokens=[k for k,_ in lex]
        if i:
            gap=a-stream[i-1][2]
            rate=.6*rate+.4*float(0<gap<=3000)
        if history and v.eligible(stream,i):
            gain,novelty=forums.language(ref,history,tokens)
            other=[z for z in stream[i+1:i+5] if z[1]!=who]
            latency=(other[0][2]-a)/1000
            question=any((z[1],z[0]) in marks for z in other)
            own=(who,row) in marks
            fillers=sum(m in (1,2) for _,m in lex)/len(lex)
            yield (gain,novelty,rate,math.log1p(gap/1000),math.log1p(len(tokens)),math.log1p(i),
                   math.log1p((b-a)/1000),fillers,float(own),-math.log1p(latency),float(question))
        history.update(tokens)


def fit(x,room,network):
    require(x.ndim==2 and x.shape[1]==11 and np.isfinite(x).all(),'Nonfinite design')
    _,idx,n=np.unique(room,return_inverse=True,return_counts=True)
    take=n[idx]>=2
    rooms,clusters=idx[take],network[take]
    if len(np.unique(clusters))<11:
        return dict(hold='Unsupported networks')
    x=coef.z(x[take])
    rng=np.random.default_rng(2026122503)
    out=[]
    for end in (9,10):
        for j in (0,1):
            num,den=coef.partial(x[:,j],x[:,end],[x[:,k] for k in range(9) if k!=j],clusters,(rooms,))
            if (den>1.e-12).sum()<11 or den.sum()<1.e-9:
                out.append(dict(hold='No support'))
                continue
            draws=[]
            for i in range(20):
                jj=rng.integers(len(den),size=(100,len(den)))
                b=den[jj].sum(1)
                if (b<=1.e-12).any():
                    break
                draws.extend(num[jj].sum(1)/b)
            if len(draws)<2000 or np.ptp(draws)<1.e-12:
                out.append(dict(hold='Unidentified interval'))
            else:
                low,high=np.quantile(draws,[.025,.975])
                out.append(dict(value=float(num.sum()/den.sum()),lo=float(low),hi=float(high)))
    return dict(paired=out)


def fixture(u):
    require(u in UNITS,'Unknown video unit')
    counts=[Counter({1:1}),Counter({1:8,2:2})]
    a=Reference(counts,0)
    b=Reference([Counter({3:20}),counts[1]],0)
    require(a[1]==b[1] and a[3]==b[3] and a[1]>a[3],'Held leakage')
    stream=[(j,j%2,1000*j,1000*j+400,[(1,0)]) for j in range(7)]
    rows=list(windows(stream,{(1,3)},a))
    require(len(rows)==2 and rows[0][-1]==0 and rows[1][-1]==1,'Other speaker only')
    return dict(held=True,release=False)


def compute(d):
    v.c.home()
    ledger=v.wc.sealed.ReadBudget(Path(os.environ['SOUNDING_LINE_DATA_ROOT']),
                                  maximum=v.wc.sealed.MAX_READ_BYTES//2)
    def tick(phase,j):
        atomic(d/'WORK.json',dict(at=now(),phase=phase,group=j,total=69))
    with v.source(ledger) as files:
        rows=[]
        for i in range(69):
            rows.extend(v.speakers(files['sides'].read_row_group(i,use_threads=False).to_pydict()))
        groups,fold,_=v.graph.link(rows)
        keys={k:i for i,k in enumerate(sorted(set(groups.values())))}
        counts=[Counter() for _ in range(5)]
        for i in range(69):
            tick('reference',i)
            sides,t,s=v.read_group(files,i)
            for call,stream in v.turns(sides,t,s):
                counts[fold[call]].update(k for *_,lex in stream for k,_ in lex)
        refs=[Reference(counts,k) for k in range(5)]
        data=[]
        j=0
        for i in range(69):
            tick('windows',i)
            sides,t,s=v.read_group(files,i)
            marks=questions(s,t)
            for call,stream in v.turns(sides,t,s):
                z=list(windows(stream,marks,refs[fold[call]]))
                if z:
                    r=np.asarray(z,float)
                    data.append(np.c_[r,np.full(len(r),j),np.full(len(r),keys[groups[call]])])
                j+=1
        a=np.vstack(data)
        require(j==1656 and len(a)==read(w.RAW/v.UNITS[0]/'cell-turn-support.json')['data']['counts']['windows'],
                'Support changed')
    tick('fit',69)
    return dict(release=False,charged=ledger.charged,data=fit(a[:,:11],a[:,11],a[:,12]))


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Scope')
    path=d/'cell-video.json'
    if not replay:
        try:
            x=compute(d)
            require(compute(d)==x,'Changed two-pass estimate')
        except Exception:
            raise ValueError('Private video measure held. Check the home reader and design.') from None
        freeze(path,dict(checkpoint=x,review=token,sha=digest(x)))
    row=read(path)
    x=row['checkpoint']
    require(row['review']==token and row['sha']==digest(x) and not x['release'] and
            0<2*x['charged']<=v.wc.sealed.MAX_READ_BYTES,'Video record')
    return dict(unit=u,sample=1,rows=[dict(charged=2*x['charged'],passes=2,release=False)],
        limit='Only token compression, reply timing and affiliated questions on W. No inferred text or facial measure.')
