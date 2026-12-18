"""Checkpointed power grid. All generated responses remain in memory.

DESIGN CHECK. LESSONS sections 2 through 5 and CONTROLS section 1.
Null: at most ten percent of detections under each required control.
Alternative: at least eighty percent at the requested rate with monotone
recovery. A reversal or flat recovery removes that length. No empirical claim.
"""
import itertools
from pathlib import Path
import numpy as np
from runners.stage14.common import atomic,read,filehash
from . import week12 as w, week12_stretch as st
from .week11_r44_common import check,summary,op,result

RATES = (1.,.5)


def design(u):
    time = result(w.PREFIX+'X23-time')
    if result(w.PREFIX+'X23-anchor')['decision']!='matched':
        raise ValueError('Anchor requires review')
    length = int(w.name(u).split('-')[-1])
    if length not in st.LENGTHS or time['projected_seconds'][str(length)]>40000:
        raise ValueError('Length needs a population split')
    pins = st.design(w.PREFIX+'X23-time')['expected']
    previous = []
    if '-retry' in u:
        previous = [w.c.ROOT/u.split('-retry')[0]/'GRID_PROGRESS.json']
    return w.plan('OpenESM 0057 layout, generated diaries only',pins,
                  [w.PREFIX+'X23-time',w.PREFIX+'X23-anchor'],40000,6 if length==365 else 4,
                  [Path(st.__file__),*previous])


def monotone(counts):
    return counts[0]<=counts[1]<=counts[2] and counts[0]<counts[2]


def fixture():
    assert monotone([0,2,2]) and not monotone([2,2,2]) and not monotone([1,3,2])
    gen = np.random.default_rng([0,0,1,1])
    gen.random(3)
    saved = gen.bit_generator.state
    other = np.random.default_rng(1)
    other.bit_generator.state = saved
    assert np.array_equal(gen.integers(10,size=12),other.integers(10,size=12))
    return dict(original=st.fixture(),resume=True,monotonicity=True)


def run(u,d,mode):
    length = int(w.name(u).split('-')[-1])
    t = result(w.PREFIX+'X23-time')
    count = t['draws']
    operator = op('weights')
    source = st.prepare(st.old.frame())
    sizes = [150,300,1000,source['n']]
    path = d/'GRID_PROGRESS.json'
    plan = dict(length=length,draws=count,sizes=sizes,operator=filehash(Path(operator.__file__)),
                code=filehash(Path(__file__)),layout=filehash(Path(st.__file__)))
    resume = {}
    if '-retry' in u:
        resume = read(w.c.ROOT/u.split('-retry')[0]/path.name)
        if resume['plan']!=plan:
            raise ValueError('Incompatible continuation')
    cells = resume.get('cells',[])
    for i,j,k in itertools.product(range(4),range(2),range(7)):
        seed = [st.LENGTHS.index(length),i,j,k]
        m = (i*2+j)*7+k
        if m<len(cells):
            assert cells[m]['seed']==seed and cells[m]['draws']==count
            continue
        rng = np.random.default_rng(seed)
        tally = np.zeros(3,dtype=int)
        done = 0
        if resume.get('current')==seed:
            done = resume['done']
            tally = np.array(resume['tally'],dtype=int)
            rng.bit_generator.state = resume['state']
        for b in range(done,count):
            a = st.stretch(source,length,sizes[i],RATES[j],rng)
            tally += st.one(a,st.old.CELLS[k],rng,operator)
            if (b+1)%5==0:
                atomic(path,dict(plan=plan,cells=cells,current=seed,done=b+1,tally=tally.tolist(),
                                 state=rng.bit_generator.state))
        cells.append(dict(seed=seed,people=sizes[i],rate=RATES[j],world=str(st.old.CELLS[k]),
                          draws=count,passes=dict(zip(st.FORMS,tally.tolist()))))
        atomic(path,dict(plan=plan,cells=cells))
    assert len(cells)==56
    summary(d,u,decision='made diaries',cells=cells,length=length,draws=count,
            limit='Generated responses on repeated days of the same source. No seasonal change or population inference.')
