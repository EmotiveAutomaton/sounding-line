"""W20 CHECK20, independent implementation.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null of equivalent implementations differences vanish. Under
the alternative a scale, lag, coding or identity error yields a mismatch,
in either direction. Reversing coding can create false support. A misplaced
trial or incomplete sample can erase support or leak an adjacent choice.
Verdict bands per arm, exhaustive:
Require source, prior membership, bootstrap count and score dimensions to
agree exactly, and absolute numeric discrepancies strictly below 1e-8.
Any disagreement holds the row. Non-finite or partial draws are invalid.
"""
import math
import itertools
from .week20_gate import (controls, completed, need, read, sha, LOCAL, DEF, R, DESIGN, freeze)
FILES = DEF + ['../../../docs/design/stage-15/week20/REPLAY.md',
               '../../../docs/design/stage-15/week20/RESERVE_LOCAL.md']
HUMAN = False
PEAK = 1
FAMILY = ('W20-MODEL-1', 'W20-DERIVE-1', 'W20-BLEND-1', 'W20-SPILL-1', 'W20-WASH-1')
PARENTS = {'c1':'choice-c1', 'urai':'choice-urai', 'rt':'rt01'}


def recount(rows, n, minimum):
    need(n in (200, 1000, 2000) and len(rows) == n and minimum in (180, 185), 'Depth')
    need(all(len(r) == 5 and all(type(x) is int and x in (0,1) for x in r) for r in rows),
         'Invalid call')
    a,b,c,d,e = values = list(map(sum, zip(*rows)))
    factor = n//200
    return values, dict(null_1=a<=10*factor, null_2=b<=10*factor, joint=a+b<=18*factor,
                        monotonic=c<=d<=e, recovery=d>=minimum*factor)


def audit(k):
    need(k in PARENTS, 'Source')
    ts = (PARENTS[k], 'deep-'+k)
    prior, deeper = [completed(t) for t in ts]
    rows = []
    depths = {}
    for t, v, n in zip(ts, (prior, deeper), (200, 2000)):
        path = LOCAL/t
        rv = read(path/'REVIEW.json')
        need(v['panels']==n and len(v['chunks'])==n//10 and v['source']==k
             and v['grid']==prior['grid'] and not v['human_fold'] and not v['release']
             and rv['fixture'] and not rv['human_fold'], 'Bank identity')
        if n==2000:
            need(rv['module']=='deep' and rv['args']==[k,ts[0]] and
                 rv['parameters']['bank']==sha(LOCAL/ts[0]/'BLOCK_DONE.json') and
                 prior['eligible'] and v['chunks'][:20]==prior['chunks'], 'Changed prefix')
        rows = []
        for i,digest in enumerate(v['chunks']):
            p = path/'work'/('%04d.json'%(i*10))
            need(sha(p)==digest, 'Chunk digest')
            chunk = read(p)
            need(len(chunk)==10, 'Chunk size')
            rows.extend(chunk)
            if len(rows) in (200,1000,2000):
                counts, gates = recount(rows,len(rows),180 if k=='rt' else 185)
                need(v['gates'][str(len(rows))]==gates, 'Depth decision')
                depths[str(len(rows))] = dict(counts=counts, checks=gates, passed=all(gates.values()))
        need(v['counts']==counts and v['eligible']==all(x['passed'] for x in depths.values()),
             'Overall decision')
    return dict(source=k, prefix_verified=True, checkpoints=depths, eligible=deeper['eligible'],
                terminals=[sha(LOCAL/t/'BLOCK_DONE.json') for t in ts],
                additional_panels=1800, verified=True, human_fold=False, release=False)


def resolve(pairs):
    """Each slot needs two qualified probabilities or a documented hold."""
    need(tuple(R['holm'])==FAMILY and R['m']==5 and set(pairs)==set(FAMILY), 'Fixed five')
    first, second, holds = {}, {}, {}
    for key in FAMILY:
        v = pairs[key]
        if set(v)=={'hold'}:
            need(isinstance(v['hold'],str) and v['hold'].strip(), 'Missing basis')
            first[key] = second[key] = 1.
            holds[key] = v['hold']
        else:
            need(set(v)=={'primary','independent'}, 'Absent replay')
            a, b = v['primary'], v['independent']
            need(all(type(x) in (float,int) and math.isfinite(x) and 0 <= x <= 1 for x in (a,b)),
                 'Invalid probability')
            need(abs(a-b)<1e-8, 'Raw mismatch')
            first[key],second[key] = a,b
    ordered = sorted(FAMILY,key=first.get)
    adjusted = {}
    peak = 0.
    for i,name in enumerate(ordered):
        peak = max(peak,(5-i)*first[name])
        adjusted[name] = min(1.,peak)
    # Closed testing. A hypothesis is rejected only if all sets containing it reject.
    closed = dict.fromkeys(FAMILY,0.)
    for size in range(1,6):
        for subset in itertools.combinations(FAMILY,size):
            value = min(1.,size*min(second[k] for k in subset))
            for k in subset:
                closed[k] = max(closed[k],value)
    delta = max(abs(adjusted[k]-closed[k]) for k in FAMILY)
    need(delta < 1e-8 and all((adjusted[k]<=.05)==(closed[k]<=.05) for k in FAMILY),
         'Family decision mismatch')
    return dict(order=list(FAMILY), m=5, alpha=.05, raw=first, withheld=holds, adjusted=adjusted,
                independent=closed, max_error=delta, reject={k:adjusted[k]<=.05 for k in FAMILY})


def example(values):
    return {k:dict(primary=p,independent=p) if p is not None else dict(hold='fixture')
            for k,p in zip(FAMILY,values)}


def fixture():
    a = example([.01, .01, .022, None, .5])
    need(list(resolve(a)['reject'].values())==[True,True,False,False,False], 'Includes ties')
    b = example([None]*5)
    need(set(resolve(b)['adjusted'].values())=={1.}, 'All held')
    constructed = lambda n,counts: [[int(i<c) for c in counts] for i in range(n)]
    for n in (200,1000,2000):
        m=n//200
        for vals,ok in [((10*m,8*m,21*m,185*m,199*m),True),
                        ((10*m,8*m+1,21*m,185*m,199*m),False),
                        ((0,0,185*m,185*m-1,199*m),False),
                        ((0,0,21*m,185*m,184*m),False)]:
            need(all(recount(constructed(n,vals),n,185)[1].values())==ok,'Gate boundary')
    for v in (dict(list(a.items())[1:]),dict(a,**{FAMILY[2]:dict(hold='')}),
              example([float('nan')]*5),dict(b,**{FAMILY[1]:dict(primary=.01,independent=.010000001)})):
        try:resolve(v)
        except (ValueError, RuntimeError, AssertionError):continue
        raise ValueError('Malformed family accepted')
    return controls()


def review(args):
    need(args==['fixture'] or (len(args)==1 and args[0] in PARENTS), 'Mode')
    if args==['fixture']:return dict(scope='constructed only')
    k = args[0]
    return dict(terminals=[sha(LOCAL/t/'BLOCK_DONE.json') for t in (PARENTS[k], 'deep-'+k)])


def execute(d,rec):
    k, = rec['args']
    if k!='fixture':return audit(k)
    cases = 0
    for vals in itertools.product([0.,.009,.01,.018,.05,1.,None], repeat=5):
        resolve(example(vals))
        cases+=1
    return dict(constructed_families=cases, intersections=31, verified=True, human_fold=False, release=False)
