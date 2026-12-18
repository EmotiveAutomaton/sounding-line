"""Compare the three detectors on preregistered simulated diary layouts.

DESIGN CHECK. LESSONS sections 3 through 5. A null call above one tenth
disqualifies a length. A learning rate is detected at four fifths or above.
Flat or decreasing recovery cannot supply a qualifying length. A missing
length before a qualified one prevents a claim about the shortest duration.
"""
from itertools import product
from runners.stage14.common import filehash,read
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
    pins={}
    for unit in grid_units():
        parent=w.c.ROOT/unit
        terminal=parent/'COMPLETE.json'
        proof=read(terminal)
        if not proof.get('verified') or proof['unit']!=unit:
            raise ValueError('Missing verified grid')
        pins[terminal]=filehash(terminal)
        pins[parent/'execute_SUMMARY.json']=proof['results']['execute_SUMMARY.json']
    return w.plan('Five finished X23 simulation tables only',pins,grid_units(),180,.6)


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


def collection(rows):
    """Matched design comparisons. Count full-rule successes, including
    all unsound designs in the denominator. There is no half of 365 on the grid.
    """
    result={}
    for rule in ('change','learning'):
        table={(r['people'],r['rate'],r['detector'],r['learning']):r['checks']
               for r in rows if r['rule']==rule}
        assert len(table)==72
        more=[];less=[]
        for (n,rate,detector,plant),series in table.items():
            for j in range(3):  # 14 to 30, 30 to 56, 56 to 120
                if n==150:
                    more.append((series[j],series[j+1],table[300,rate,detector,plant][j]))
                if rate==1.:
                    less.append((series[j+1],series[j],table[n,.5,detector,plant][j+1]))
        for label,triples in (('add',more),('cut',less)):
            result[rule+'_'+label]=dict(total=len(triples),
                qualified=[col.count('qualifies') for col in zip(*triples)])
    return result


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
    mock=[dict(people=n,rate=r,detector=f,learning=p,rule=rule,
               checks=['qualifies' if n==300 or (r==1 and i==3) else 'unclean'
                       for i in range(5)])
          for n,r,f,p,rule in product((150,300,1000,2122),DENSITIES,DETECTORS,
                                      WORLDS[4:],('change','learning'))]
    contrast=collection(mock)
    assert contrast['learning_add']==dict(total=54,qualified=[0,9,54])
    assert contrast['change_cut']==dict(total=108,qualified=[54,27,27])
    return dict(inclusive_limits=True,reversal=True,missing=True,shortest=True,matched=True)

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
    summary(d,u,decision='made diaries',rows=rows,lengths=LENGTHS,collection=collection(rows),
            limit='The simulated learners use one update rule on resampled days. Seasons and unrelated drift are absent.')
