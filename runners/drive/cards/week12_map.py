"""Compare the three detectors on preregistered simulated diary layouts.

DESIGN CHECK. LESSONS sections 3 through 5. A null call above one tenth
disqualifies a length. A learning rate is detected at four fifths or above.
Flat or decreasing recovery cannot supply a qualifying length. A missing
length before a qualified one prevents a claim about the shortest duration.
"""
from itertools import product
from . import week12 as w
from .week11_r44_common import check,summary,result

LENGTHS=(14,30,56,120,365)
WORLDS=('fixed','trait','jump','patch','0.02','0.05','0.1')
DETECTORS=('exposure','rise','repair')
DENSITIES=(1.,.5)
RULES={'change':(0,1),'learning':(0,1,2,3),'trait_only':(1,)}


def grid_units():
    return [w.PREFIX+'X23-grid-'+str(length) for length in LENGTHS]


def design(u):
    if w.name(u)!='X23-map':raise ValueError(u)
    return w.plan('Five finished X23 simulation tables only',{},grid_units(),180,.6)


def one(counts,total,control,plant):
    if counts is None:return 'missing'
    if not (counts[4]<=counts[5]<=counts[6] and counts[4]<counts[6]):return 'unsound'
    if any(10*counts[i]>total for i in control):return 'unclean'
    return 'qualifies' if 5*counts[plant]>=4*total else 'below sensitivity'


def earliest(checks):
    for length,state in zip(LENGTHS,checks,strict=True):
        if state=='missing':return 'cell not run'
        if state=='qualifies':return str(length)
    return 'none'


def fixture():
    good=[10,9,11,10,10,50,80]
    assert one(good,100,RULES['change'],6)=='qualifies'
    assert one(good,100,RULES['learning'],6)=='unclean'
    assert one(good,100,RULES['trait_only'],5)=='below sensitivity'
    assert one(good[:4]+[80,80,80],100,(1,),6)=='unsound'
    assert one(good[:4]+[30,10,90],100,(1,),6)=='unsound'
    assert earliest(['unsound','missing']+['qualifies']*3)=='cell not run'
    assert earliest(['unclean','qualifies']+['missing']*3)=='30'
    assert earliest(['below sensitivity']*5)=='none'
    return dict(inclusive_limits=True,reversal=True,missing=True,shortest=True)

def calculate(tables):
    by={}
    sizes={}
    counts=set()
    for i,t in enumerate(tables):
        if t['length']!=LENGTHS[i] or len(t['cells'])!=56:raise ValueError('Incomplete length')
        for cell in t['cells']:
            a,b,c,z=cell['seed']
            if a!=i or not 0<=b<4 or not 0<=c<2 or not 0<=z<7:raise ValueError('Cell indices')
            if cell['rate']!=DENSITIES[c] or cell['world']!=WORLDS[z]:raise ValueError('Cell label')
            if sizes.setdefault(b,cell['people'])!=cell['people']:raise ValueError('Sample size changed')
            if set(cell['passes'])!=set(DETECTORS):raise ValueError('Detector missing')
            if t['draws']!=cell['draws'] or not all(0<=v<=cell['draws'] for v in cell['passes'].values()):
                raise ValueError('Invalid detection count')
            counts.add(cell['draws'])
            if tuple(cell['seed']) in by:raise ValueError('Duplicate cell')
            by[i,b,c,z]=cell['passes']
    total,=counts
    if len(by)!=280 or total not in (50,100,200):raise ValueError('Incomplete grid')
    output=[]
    for b,c,f in product(range(4),range(2),DETECTORS):
        series=[[by[i,b,c,z][f] for z in range(7)] for i in range(5)]
        for plant in (4,5,6):
            for rule,control in RULES.items():
                if rule=='trait_only' and f!='repair':continue
                states=[one(values,total,control,plant) for values in series]
                output.append(dict(people=sizes[b],rate=DENSITIES[c],detector=f,learning=WORLDS[plant],
                                   rule=rule,shortest=earliest(states),checks=states))
    return output


def run(u,d,mode):
    rows=calculate([result(k) for k in grid_units()])
    assert len(rows)==168
    summary(d,u,decision='made diaries',rows=rows,lengths=LENGTHS,
            limit='The simulated learners use one update rule on resampled days. Seasons and unrelated drift are absent.')
