"""Selection into communities with unequal comment lengths on the fixed writer count.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import numpy as np
from . import week17_bank as b,week17_coef as c
from .week15 import require

WORLDS=[('selection',0),('small',.08),('medium',.16),('large',.28)]
LIMIT='Selection into communities with unequal comment lengths on the fixed writer count. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__)


def fixture(u):
    result=c.fixture()
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def ambiguity(author,room,style,rooms):
    # Exact deletion of all comments by this writer in this room, before standardization.
    slot=author*rooms+room
    def others(value):
        return np.bincount(room,value)[room]-np.bincount(slot,value)[slot]
    size=others(np.ones(len(style)))
    require(size.min()>1,'Sparse room')
    dispersion=np.maximum(0,others(style**2)/size-(others(style)/size)**2)
    p=np.clip(others((style>0).astype(float))/size,1e-8,1-1e-8)
    entropy=-p*np.log(p)-(1-p)*np.log1p(-p)
    return c.z(c.z(np.sqrt(dispersion))+c.z(entropy))


def panel(label,dose,i,r):
    n=868
    m=10
    author=np.repeat(np.arange(n),8)
    trait=r.normal(size=n)[author]
    weak=(r.random(len(author))<1/(1+np.exp(-.8*trait))).astype(int)
    # Two anchor comments give every writer exposure to both room types.
    weak[::8]=0
    weak[1::8]=1
    room=r.integers(m//2,size=len(author))+weak*(m//2)
    length=12+r.poisson(12+22*weak)
    style=r.normal(size=len(author))*(.4+.6*weak)+.5*(1-weak)
    ambiguity_index=ambiguity(author,room,style,m)
    slope=.25+dose*weak
    y=slope*trait+.07*np.log(length)+r.normal(size=m)[room]+r.normal(size=len(author))*np.sqrt(40/length)
    cross=trait*ambiguity_index
    return c.test(r,c.partial(cross,y,[np.log(length),ambiguity_index],author,(author,room)),both=False)


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows),LIMIT)
