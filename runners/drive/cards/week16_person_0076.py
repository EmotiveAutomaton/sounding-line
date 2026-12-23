"""Week 16 descriptive comparison of directly measured interaction ratings.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, same-person paired gaps
average to zero. Under the alternative they can have either sign. Both need
unique occasions, known codes and shared support. Failure in either direction
can arise when frequent respondents create or mask a gradient. Require
whole-person weighting and exact size pairing. Disjoint focus respondents
cannot form a valid pair under either hypothesis.
Verdict bands per arm, exhaustive: reject invalid keys or levels, withhold
unsupported comparisons, otherwise describe both signs without selection.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from . import week16 as reg, week16_audit as audit
from .week15 import require
from runners.stage14.common import read, filehash

KEYS = ['id', 'day', 'beep']
FOCUS = 'focus_activity'
SIZE = 'interaction_number'
LABELS = {1:'1', 2:'2', 3:'3', 4:'4', 5:'5', 6:'6 to 10', 11:'11 or more'}
ITEMS = ['interaction_meaningful', 'interaction_pleasant', 'interaction_playful']
TITLES = ['Meaning', 'Pleasantness', 'Playfulness']
GAPS = ['Meaning minus pleasantness', 'Meaning minus playfulness']
DESIGN = reg.DESIGN/'PERSON_0076.md'


def sources():
    f = audit.source('openesm-0076', '*ts.tsv')
    meta = f.parent.parent/'DOCUMENTED_METADATA.json'
    require(filehash(meta)=='b611651862599e5ffa6d1720f422fb4f16bb511826b7d0d605222b2f9016fc6a',
            'Unreviewed Bayer metadata')
    m = read(meta)
    fields = {r['name']:r for r in m['features']}
    require(m['dataset_version']=='1.0.0' and m['license']=='CC-BY 4.0'
            and all(str(fields[k]['answer_categories'])=='5' for k in ITEMS+[FOCUS])
            and '11. 11+' in fields[SIZE]['labels'], 'Unverified item coding')
    return f,meta


def inputs(u):
    f,meta = sources()
    return [DESIGN,meta, *audit.registered('PERSON-bind',[f])]


def prepare(frame):
    x = frame[KEYS+[FOCUS,SIZE]+ITEMS].copy()
    require(x[KEYS].notna().all().all() and not x.duplicated(KEYS).any(), 'Invalid assessment key')
    for k in ITEMS+[FOCUS,SIZE]:
        x[k] = pd.to_numeric(x[k], errors='raise')
        allowed = list(LABELS) if k==SIZE else range(1,6)
        require(x[k].dropna().isin(allowed).all(), 'Unknown response code')
    rated = x.dropna(subset=[SIZE]+ITEMS).copy()
    focus = set(x.loc[x[FOCUS].notna(),'id'])
    require(focus.isdisjoint(rated.id), 'Focus support changed. Recheck the design.')
    return rated,len(focus)


def profiles(x):
    """Each row is one contributor. Average tied ordinal comparisons as zero."""
    v = x[ITEMS].to_numpy(dtype=float)
    signed = np.sign(v[:, :1]-v[:, 1:])
    return pd.DataFrame(np.column_stack([v,signed]),index=x.id).groupby(level=0,sort=True).mean()


def gaps(v):
    return v[..., :1]-v[..., 1:3]


def controls(values,rng):
    """Simulate the null distribution of the two paired gaps in group means."""
    n = len(values)
    cov = np.cov(values[:, :3],rowvar=False)
    sd = np.sqrt(np.diag(cov))
    error = np.full((3,3),-.10)
    np.fill_diagonal(error,1.)
    noise = rng.standard_normal((200,n,3))
    for label,matrix in [('Smooth',cov), ('Correlated error',sd[:,None]*error*sd)]:
        eig,axes = np.linalg.eigh(matrix)
        require(eig.min()>=-1e-9,'Covariance mismatch')
        mean = (noise.mean(axis=1)*np.sqrt(np.maximum(eig,0)))@axes.T
        yield label,gaps(mean)


def summarize(prefix,people,seed,obs=None,change=False):
    n = len(people)
    require(n>=11 and people.index.is_unique, 'Contributor floor')
    v = people.to_numpy(dtype=float)
    require(v.shape==(n,5) and np.isfinite(v).all(), 'Incomplete ratings')
    y = gaps(v)
    names = list(GAPS)
    if not change:
        y = np.column_stack([y,v])
        names += TITLES+['Net sign against pleasantness','Net sign against playfulness']
    rng = np.random.default_rng(seed)
    means = y.mean(axis=0)
    draws = y[rng.integers(0,n,size=(2000,n))].mean(axis=1)
    result = []
    def emit(name,point,samples,kind):
        lo,hi = np.quantile(samples,[.025,.975])
        row = dict(name=prefix+' · '+name,point=float(point),low=float(lo),high=float(hi),
                   people=int(n),obs=obs,kind=kind)
        result.append(row)
    for i,name in enumerate(names):
        emit(name,means[i],draws[:,i],'descriptive')
    for label,null in controls(v,rng):
        for i,name in enumerate(GAPS):
            emit(label+' null · '+name,null[:,i].mean(),null[:,i],'control')
    return result


def describe(frame):
    x,focus = prepare(frame)
    overall = profiles(x)
    require(focus>=11 and len(overall)>=11,'Small sample')
    out = summarize('All sizes',overall,0,len(x))
    sizes = {k:profiles(x[x[SIZE]==k]) for k in LABELS}
    # Require all source categories to avoid release by subtraction.
    require(all(len(v)>=11 for v in sizes.values()), 'Insufficient size support')
    for k,label in LABELS.items():
        out += summarize('Others '+label,sizes[k],k,int((x[SIZE]==k).sum()))
        if k==1:
            continue
        ids = sizes[k].index.intersection(sizes[1].index)
        require(len(ids)>=11,'Insufficient paired support')
        delta = sizes[k].loc[ids]-sizes[1].loc[ids]
        out += summarize('Change from 1 to '+label,delta,100+k,change=True)
    return dict(sample=len(overall),occasions=len(x),focus=focus,overlap=0,rows=out,
                limit='The focus and interaction samples are disjoint, and the size comparisons cannot establish causation.')


def fixture(u):
    rows = [[str(i),1,k,None,k,4,3,5] for i in range(12) for k in LABELS]
    rows += [['other'+str(i),1,1,4,None,None,None,None] for i in range(12)]
    x = pd.DataFrame(rows,columns=KEYS+[FOCUS,SIZE]+ITEMS)
    result = describe(x)
    table = {r['name']:r for r in result['rows']}
    require(len(table)==124 and result['sample']==12 and result['occasions']==84
            and table['All sizes · Meaning minus pleasantness']['low']==1.
            and table['All sizes · Meaning minus playfulness']['high']==-1.
            and table['Change from 1 to 11 or more · Meaning minus playfulness']['point']==0.,
            'Incorrect pairing or category mapping')
    return dict(codes=7,contributors=12,controls=200,paired_draws=2000,focus_separate=True)


def assemble(u,d,token,replay=False):
    def build():
        f,_ = sources()
        audit.registered('PERSON-bind',[f])
        frame = pd.read_csv(f,sep='\t',usecols=KEYS+[FOCUS,SIZE]+ITEMS,
                            dtype={'id':str},keep_default_na=False,na_values=['NA'])
        return describe(frame)
    return audit.persist(d,token,replay,build)
