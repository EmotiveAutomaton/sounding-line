"""DERIVE-1 speech trial. Retain observer, occupied fold and voice-only descriptions.DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import numpy as np
from runners.stage14.common import read,freeze
from .week15 import require,digest
from . import week17 as w,week17_gate as gate,week17_voice_readout as raw
from . import week17_ridge as m,week16_bind_speech as graph,week17_bank as bank


def inputs(u):
    return gate.protocol()+raw.inputs()+[Path(x.__file__) for x in (gate,raw,graph,bank,m)]


def roster(tag):
    f,mt,ma=raw.sources()
    with f.open(encoding='utf-8-sig',newline='') as stream:
        sides=[r['file_id'] for r in csv.DictReader(stream)]
    links=graph.components(sides)
    table={name:{} for name in (tag,'audio','vad','transcript')}
    pairs=defaultdict(list)
    for p in (mt,ma):
        for item in read(p)['files']:
            path=Path(item['path'])
            if path.name.startswith('._') or path.parent.name not in table:
                continue
            target=table[path.parent.name]
            require(path.stem not in target,'Ambiguous side')
            target[path.stem]=item
            if path.parent.name=='vad':
                pairs[path.stem.rsplit('_',1)[0]].append(path.stem)
    keys=sorted(table[tag])
    require(len(keys)==(491 if tag=='1P-IS' else 1663) and all(k in links for k in keys),'Bound roster')
    groups=Counter(links[k] for k in keys)
    folds=raw.bind.alloc(groups)[0]
    layout=[]
    for key in keys:
        who=graph.parse(key)[2]
        partner=[side for side in pairs[key.rsplit('_',1)[0]] if side!=key]
        if not all(key in target and target[key]['bytes'] for target in table.values()):
            continue
        require(len(partner)==1 and links[key]==links[partner[0]],'Invalid partner join')
        if not table['vad'][partner[0]]['bytes']:
            continue
        layout.append((key,who,links[key],folds[links[key]],partner[0]))
    require(layout and len(table['audio'])==129370,'No joined audio or incomplete cumulative manifest')
    return table,layout


def sample(tag,encode,space):
    table,layout=roster(tag)
    _,mt,ma=raw.sources()
    records=[]
    for key,speaker,group,fold,other in layout:
        def get(k,which):
            return raw.view.lines(raw.view.payload(mt.parent.resolve(),table[which][k]))
        x=raw.measure(get(key,tag),get(key,'transcript'),get(key,'vad'),get(other,'vad'),
                      raw.view.audio(raw.view.payload(ma.parent.resolve(),table['audio'][key])),encode,space)
        if x is not None:
            records.append((key,speaker,group,fold,*x))
    rep=Counter(v[1] for v in records)
    return [v for v in records if rep[v[1]]>=2]


def solo(x,y,sp,fold):
    # Select the best one-dimensional model inside each outer training portion.
    z=m.center(x,sp)
    gains=np.zeros(len(x))
    for i in sorted(set(fold)):
        tr=fold!=i
        loss=np.zeros((9,6,y.shape[1]))
        def blocks(train,h):
            a=m.scale(z,train)
            for u in [a]+[a[:,[j]] for j in range(8)]:
                yield m.ridgepath(u,y-y[train].mean(0),train,h)+y[train].mean(0)
        for j in sorted(set(fold[tr])):
            val=fold==j
            loss+=np.square(np.array(list(blocks(tr&~val,val)))-y[val]).sum(2)
        s=loss.sum(-1)
        a,p=divmod(int(s[1:].argmin()),6)
        var=loss[a+1,p]/tr.sum()
        require(min(var)>0,'Degenerate single-cue loss')
        pred=list(blocks(tr,~tr))
        gains[~tr]=((np.square(y[~tr]-pred[a+1][p])-np.square(y[~tr]-pred[0][s[0].argmin()]))/(2*var)).mean(1)
    return gains


def describe(v,g):
    samples=bank.resample(np.random.default_rng(2026122301),v,g)
    return dict(estimate=float(v.mean()),lower=float(np.quantile(samples,.025)),upper=float(np.quantile(samples,.975)))


def trial(rows,tag):
    ids=[v[0] for v in rows]
    speakers=sorted({v[1] for v in rows})
    clusters=sorted({v[2] for v in rows})
    sp=np.array([speakers.index(v[1]) for v in rows])
    cl=np.array([clusters.index(v[2]) for v in rows])
    fold=np.array([v[3] for v in rows])
    active=len(set(fold))
    signature=dict(lead='DERIVE-1',solver='primary',kind='closed',groups=len(clusters),people=len(speakers),
        membership=digest(ids),fold_hash=digest(fold.tolist()),sides=len(ids),requirements=False,status='unsupported')
    if len(rows)<250 or len(clusters)<11 or len(speakers)<11 or active!=5:
        return signature,[]
    x,v,y,pol=(np.array(t) for t in list(zip(*rows))[4:])
    gain,_,_,_,_=m.speech(x,v,y,sp,cl,fold)
    samples=bank.resample(np.random.default_rng(2026122301),gain,cl)
    signature.update(status='estimated',requirements=True,tail=int(np.sum(samples<=0)),
                     draws=samples.tolist(),**describe(gain,cl))
    extras=[]
    def put(label,delta,mask):
        if len(set(sp[mask]))>=11 and len(set(cl[mask]))>1:
            extras.append(dict(quantity=tag+' '+label,people=len(set(sp[mask])),sides=int(mask.sum()),
                               **describe(delta[mask],cl[mask])))
    allrows=np.ones(len(rows),bool)
    put('dual over text',gain,allrows)
    put('voice over best single cue',solo(v,y,sp,fold),allrows)
    old=np.array([int(sha256(('W16|1P-IS|'+'|'.join(t[2])).encode()).hexdigest(),16)%5 for t in rows])
    if len(set(old))>=3:
        put('original split',m.speech(x,v,y,sp,cl,old)[0],allrows)
    def plain(y,t,h):
        return m.grid(x[:,[-5,-4,-3]],np.c_[x[:,-2:],m.scale(x[:,:-5],t)@np.linalg.eigh(
            np.cov(m.scale(x[:,:-5],t)[t].T))[1][:,-16:]],y,t,h)
    put('text over plain meter',m.nested(y,fold,plain)[0],allrows)
    high=np.zeros(len(rows),bool)
    for j in range(5):
        high[fold==j]=pol[fold==j]>=np.quantile(pol[fold!=j],2/3)
    # Own condition and its exclusive complement each need independent support.
    contributors=set(sp[high])
    if len(set(sp)-contributors)>=11 and len(contributors)>=11:
        put('upper politeness tertile',gain,high)
    return signature,extras


def fixture(u):
    probe=raw.fixture()
    r=np.random.default_rng(17)
    t=r.normal(size=(330,21))
    v=r.normal(size=(330,8))
    p=np.arange(330)//3
    y=m.center(v,p)[:,:4]+r.normal(size=(330,4))*.4
    rows=[(str(i),('1',str(p[i])),('session','1',str(p[i]//2)),int(p[i]//2%5),t[i],v[i],y[i],float(t[i,1]))
          for i in range(330)]
    require(trial(rows[:249],'made')[0]['status']=='unsupported','Floor')
    result,_=trial(rows,'made')
    require(result['lower']>.005 and len(result['draws'])==2000,'Missing held signal')
    return dict(probe,synthetic=digest([result['membership'],result['fold_hash']]),detected=True)


def assemble(u,d,token,replay=False):
    require(gate.barrier()['DERIVE-1']['passed'],'Human speech gate')
    out=d/'cell-speech.json'
    if not replay:
        enc=raw.view.encoder()
        space=raw.axes(enc)
        a,rows=trial(sample('1P-IS',enc,space),'1P-IS')
        _,descriptive=trial(sample('3P-IS',enc,space),'3P-IS')
        result=dict(unit=u,sample=a['sides'],primary=a,rows=rows+descriptive or [dict(status='unsupported')],
           limit='Retrospective annotated studio conversation. Estimated coordinates measure self-description.')
        freeze(out,dict(token=token,record=result,sha256=digest(result)))
    checkpoint=read(out)
    require(checkpoint['token']==token and digest(checkpoint['record'])==checkpoint['sha256'],'Voice receipt')
    return checkpoint['record']
