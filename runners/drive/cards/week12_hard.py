"""Independent HARD estimates. No estimator or operator from the bundle.

DESIGN CHECK. LESSONS sections 2 to 5, CONTROLS section 1.
Null and alternative: reproduce the filed estimate to three decimals for
deterministic calls or .005 for a random fit. Otherwise report a difference.
Split sign never promotes a claim. Missing support is explicitly identified.
"""
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np
from runners.stage14.common import filehash,read
from . import week12 as w, week12_inventory as inv
from .week11_r44_common import summary,check,result

WRITERS = {'SL-D12-accept':'SUMMARY.json','SL-D17':'D17_WEIGHTS.json','SL-S4b-rel':'PRIVATE_BANKS.json.gz'}
LIST = w.PREFIX+'HARD-list-retry1'


def bind(u):
    name,leg = w.name(u)[5:].rsplit('-',1)
    fit, = [v for v in result(LIST)['rows'] if v['key']==name]
    if not fit[leg]:
        raise ValueError('Unregistered branch')
    public = inv.PRIOR/(fit['report']+'.json')
    row = read(public)
    review = inv.review(row)
    pins = inv.sources(row)
    if name.startswith(('T21-','T91-rank-')):
        from . import week12_diary_estimates as diaries
        ref=diaries.reference(name,row['aggregate'])
        return name,leg,fit,ref,pins,public,review
    cells = row['aggregate']['cells']
    ref = cells[fit['component']] if isinstance(cells,list) else cells
    return name,leg,fit,ref,pins,public,review


def design(u):
    name,leg,fit,ref,pins,public,review = bind(u)
    from . import week12_diary_estimates
    if name in week12_diary_estimates.KEYS:
        return week12_diary_estimates.design((name,leg,fit,ref,pins,public,review))
    from . import week12_visitors
    if name in week12_visitors.KEYS:
        return week12_visitors.design((name,leg,fit,ref,pins,public,review))
    from . import week12_repeat_play
    if name in week12_repeat_play.KEYS:
        return week12_repeat_play.design((name,leg,fit,ref,pins,public,review))
    from . import week12_writer_checks
    if name in week12_writer_checks.KEYS:
        return week12_writer_checks.design((name,leg,fit,ref,pins,public,review))
    from . import week12_pauses
    if name in week12_pauses.FILES:
        return week12_pauses.design((name,leg,fit,ref,pins,public,review))
    if name=='SL-CA5r':
        from . import week12_preferences
        return week12_preferences.design((name,leg,fit,ref,pins,public,review))
    from . import week12_ratings_replay as ratings, week12_first_play as games
    if name in games.KEYS:
        return games.design((name,leg,fit,ref,pins,public,review))
    if name in ratings.FILES:
        return ratings.design((name,leg,fit,ref,pins,public,review))
    if name.startswith(('S15-W6-LB4-','S15-W6-LD1-','S15-W6-PRD1-')):
        from . import week12_diary_replay as diaries
        return diaries.design(bind(u))
    if name.startswith('SL-ES1'):
        from . import week12_es
        return week12_es.design(u)
    if name.startswith('CRV1-pitch-'):
        from . import week12_pitch as pitch
        dependencies=[LIST]
        if name=='CRV1-pitch-c2' and leg=='halves':
            dependencies.append(w.PREFIX+'HARD-CRV1-pitch-c1-halves')
        return w.plan(fit['source'],{**pins,**pitch.expected(review)},dependencies,1200,2.,
                      [public,review,Path(inv.__file__),Path(pitch.__file__)])
    from . import week12_pairs as pairs
    if pairs.family(name) in pairs.NOTES:
        peak=1.5 if name.startswith('S15-W6-WLG') else 1.
        return w.plan(fit['source'],pins,[LIST],600,peak,
                      [public,review,Path(inv.__file__),Path(pairs.__file__)])
    if name not in WRITERS:raise ValueError('Unbuilt independent estimator')
    assert sum(p.name==WRITERS[name] for p in pins)==1
    return w.plan(fit['source'],pins,[LIST],600,.6,[public,review,Path(inv.__file__),Path(pairs.__file__)])


def half(key):
    return hashlib.sha256(str(key).encode('utf8')).digest()[0]%2


def fixture():
    from . import week12_diary_estimates
    from . import week12_visitors
    from . import week12_repeat_play
    from . import week12_writer_checks
    from . import week12_preferences, week12_pauses
    from . import week12_pairs,week12_pitch,week12_es,week12_diary_replay
    from . import week12_ratings_replay as ratings, week12_first_play as games
    pairs=week12_pairs.fixture()
    audio=week12_pitch.fixture()
    assert abs(statistic('SL-D12-accept',np.array([[0,1],[1,3],[2,5]]))-1)<1e-10
    assert half('abc')==0 and half('1')==1
    assert np.isclose(statistic('SL-D17',np.array([[2,0,0],[2,2,2],[2,4,8]])),1)
    assert classify(.1022,.1024,False) and not classify(.1022,.1026,False)
    return dict(hash=True,correlation=True,unequal_sessions_formula=True,decimal_boundary=True,
                diary_estimates=week12_diary_estimates.fixture(),
                visitors=week12_visitors.fixture(),
                repeat_play=week12_repeat_play.fixture(),
                writers=week12_writer_checks.fixture(),
                pairs=pairs,audio=audio,diary=week12_es.fixture(),historical=week12_diary_replay.fixture(),
                ratings=ratings.fixture(),games=games.fixture(),preferences=week12_preferences.fixture(),
                pauses=week12_pauses.fixture())


def classify(x,y,random):
    return abs(x-y)<=.005 if random else format(x,'.3f')==format(y,'.3f')


def pairs(name,pins):
    path, = [p for p in pins if p.name==WRITERS[name]]
    if name=='SL-D17':
        by={}
        for row in read(path):
            by.setdefault(row['writer'],[]).append(row['slowest_weight'])
        return [(k,(len(y),sum(y),np.dot(y,y))) for k,y in sorted(by.items()) if len(y)>=2]
    if name=='SL-S4b-rel':
        with gzip.open(path,'rt',encoding='utf8') as f:
            rows=json.load(f)['writers']
        return [(r['writer'],r['half_shares']) for r in rows if None not in r['half_shares']]
    return [(r['writer'],[s['accept'] for s in r['halves']]) for r in read(path)['profiles']]


def statistic(name,x):
    if name!='SL-D17':
        return np.corrcoef(x.T)[0,1]
    # Independent sufficient statistics for an unbalanced one-way random effect.
    count,total,squares=x.T
    n=count.sum()
    k=len(x)
    pooled=(total**2/count).sum()
    msw=(squares.sum()-pooled)/(n-k)
    msb=(pooled-total.sum()**2/n)/(k-1)
    scale=(n-(count@count)/n)/(k-1)
    return (msb-msw)/(msb+(scale-1)*msw)


def run(u,d,mode):
    bound=bind(u)
    name,leg,fit,ref,pins,_,_ = bound
    from . import week12_diary_estimates
    if name in week12_diary_estimates.KEYS:
        return week12_diary_estimates.run(bound,u,d,classify)
    from . import week12_visitors
    if name in week12_visitors.KEYS:
        return week12_visitors.run(bound,u,d,classify)
    from . import week12_repeat_play
    if name in week12_repeat_play.KEYS:
        return week12_repeat_play.run(bound,u,d,classify)
    from . import week12_writer_checks
    if name in week12_writer_checks.KEYS:
        return week12_writer_checks.run(bound,u,d,classify)
    from . import week12_pauses
    if name in week12_pauses.FILES:
        return week12_pauses.run(bound,u,d,classify)
    if name=='SL-CA5r':
        from . import week12_preferences
        return week12_preferences.run(bound,u,d,classify)
    from . import week12_ratings_replay as ratings, week12_first_play as games
    if name in games.KEYS:
        return games.run(bound,u,d,classify)
    if name in ratings.FILES:
        return ratings.run(bound,u,d,classify)
    if name.startswith(('S15-W6-LB4-','S15-W6-LD1-','S15-W6-PRD1-')):
        from . import week12_diary_replay as diaries
        return diaries.run(bound,u,d,classify)
    if name.startswith('SL-ES1'):
        from . import week12_es
        return week12_es.run(u,d,mode)
    if name.startswith('CRV1-pitch-'):
        from . import week12_pitch
        return week12_pitch.run(bound,u,d,half,classify,summary)
    if name not in WRITERS:
        from . import week12_pairs
        return week12_pairs.run(bound,u,d,half,classify,summary)
    people=pairs(name,pins)
    assert len(set(k for k,x in people))==len(people)==ref['people']
    original=ref['estimate']
    quantities=[dict(label='Filed estimate',val=original,n=len(people),iv=ref['interval'])]
    if leg=='replay':
        x=np.array([y for _,y in people],float)
        point=statistic(name,x)
        rng=np.random.default_rng(45)
        dist=np.array([statistic(name,x[rng.integers(len(x),size=len(x))]) for _ in range(2000)])
        if not np.isfinite(dist).all():raise ValueError('Undefined bootstrap estimate')
        quantities.append(dict(label='Independent replay',val=point,n=len(x),iv=np.quantile(dist,[.025,.975])))
        decision='reproduces' if classify(point,original,False) else 'differs'
        basis='Agreement is measured to three decimals. The new 95% interval uses 2,000 whole-writer draws and does not decide agreement.'
    else:
        same=True
        for side in range(2):
            x=np.array([y for k,y in people if half(k)==side],float)
            point=statistic(name,x)
            same &= bool(np.sign(point)==np.sign(original))
            quantities.append(dict(label='Hashed writer half '+str(side),val=point,n=len(x)))
        decision='sign kept' if same else 'sign changed'
        basis='The first SHA-256 byte of each original writer key determines the half. Only the sign is compared.'
    call={'SL-D12-accept':'Correlate the two acceptance shares across writers.',
          'SL-D17':'Use count, sum and squared sum of slow-component weights per writer with at least two sessions. Estimate a one-way intraclass correlation with unequal group sizes.',
          'SL-S4b-rel':'Correlate observed exclusive-navigation shares in both session halves across writers with two available shares.'}
    summary(d,u,source=fit['source'],sample='The original eligible CoAuthor writers.',method=call[name],
            decision=decision,basis=basis,quantities=quantities,
            limit='Reusing the measured source profiles can detect an estimator error but shares the original extraction and design.')
