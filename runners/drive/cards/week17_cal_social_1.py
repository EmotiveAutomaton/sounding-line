"""Speaker and transcription confounds in matched hesitation and silence opportunities.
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
from . import week17_paired as paired
WORLDS=[('rate',0),('silence',0),('small',.08),('medium',.18),('large',.30)]
LIMIT='Speaker and transcription confounds in matched hesitation and silence opportunities. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__,[paired.__file__])


def fixture(u):
    result=dict(c.fixture(),**paired.fixture())
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def site(r,n,label,dose):
    # Event opportunity is a voiced hesitation or matched silence before a content word.
    person=np.repeat(np.arange(n*4),36)
    group=person//4
    m=len(person)
    context=np.tile(np.repeat([0.,1.],18),4*n)
    length=1+r.poisson(5,size=m)
    duration=np.log1p(length)+.3*r.normal(size=m)
    surprisal=c.z(length*.24+r.normal(size=m))
    speed=r.normal(size=4*n)[person]+.17*r.normal(size=m)
    category=r.integers(2,size=4*n)[person]
    um=r.random(m)<np.where(category==1,.6,.2)
    prob=(.25+.035*length) if label=='silence' else (.36+.12*category-.07*speed)
    filled=r.random(m)<np.clip(prob,.08,.92)
    hm=filled*um
    hu=filled*(~um)
    high=(surprisal>0)*(context==0)
    low=(surprisal<0)*(context==1)
    baseline=r.normal(size=4*n)[person]
    partner=r.normal(size=m)
    uptake=baseline-.15*length+.3*surprisal-.2*speed+r.normal(size=m)+dose*high*filled
    standing=baseline+.3*speed+.10*length+r.normal(size=m)-dose*low*filled
    pitch=baseline+.25*partner-.1*speed+r.normal(size=m)-dose*context
    controls=[speed,speed**2,speed**3,length,length**2,length**3,surprisal,duration,context,partner]
    # Two coefficients against the common silence reference, averaged at equal weight.
    effects=[]
    for good,y in ((high,uptake),(low,standing)):
        for left,right in ((hm,hu),(hu,hm)):
            k=good
            num,den=c.partial(left[k],y[k],[v[k] for v in controls]+[right[k]],person[k],(person[k],))
            _,who=np.unique(person[k],return_inverse=True)
            rows=np.unique(person[k])//4
            effects.append((np.bincount(rows,num,minlength=n),np.bincount(rows,den,minlength=n)))
    effects.append(c.partial(context,pitch,controls[:8]+[partner],group,(person,)))
    q=paired.paired(r,*effects)
    return paired.combine(q,[.5,.5,-.5,-.5,0]),q[-1]


def panel(label,dose,i,r):
    data=[site(r,n,label,dose) for n in [108,75,171,27]]
    index=paired.combine([x for x,y in data])
    pitch=paired.combine([y for x,y in data])
    return dict(call=bool(paired.positive(index) and pitch[0]<0),index=index[0],
                clamping=-pitch[0],lower=float(paired.bounds(index)[0]))


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows,pool=18,thresholds={3:160}),LIMIT)
