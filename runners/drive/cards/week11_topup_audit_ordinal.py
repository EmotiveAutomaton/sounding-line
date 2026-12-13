"""Reassign complete response profiles or a single verified trait per writer.

Constructed checks preserve joint outcomes and prompt rosters for the
crossover. The fixed trait has no within-writer contrast.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read
from . import week5_in11_math_v1 as cross, week5_in12_math_v1 as trait
from . import week11_topup_audit_appraisals as donor, week11_topup_taud as audit, week11_topup_worlds as worlds

OLD=audit.ROOT.parent/'drive-week5-20261107'


def contrast(x,y,index):
    beta,_,rank,_=np.linalg.lstsq(x,y,rcond=1e-11)
    if rank!=x.shape[1]:
        raise ValueError('Rank-deficient crossover')
    a,b=beta[index]
    c,d=beta[index+1]
    return float(a-b+d-c)


def fixture():
    rng=np.random.default_rng(43)
    x=rng.normal(size=(60,4))
    weights=np.array([[0,0],[.2,-.2],[-.1,.1],[0,0]])
    assert np.isclose(contrast(x,x@weights,1),.6)
    ids=np.repeat(np.arange(20),3)
    labels=np.tile([0,1,2],20)
    y=np.column_stack([ids,ids+3])
    moved=donor.deal(y,donor.roster_matrices(ids,labels),rng)
    assert np.all(moved[:,1]-moved[:,0]==3) and not np.array_equal(y,moved)


def paths(u):
    card=u.split('-')[-1]
    fit=OLD/(card+'-reporting-v1-full-continuation-1-20261115')
    source=OLD/(card+'-source-reporting-v1-continuation-1-20261115')
    public=audit.STAGE/'WEEK5'/(card+'_COMPLETE_20261115.json')
    return fit,source,public


def design(u):
    fixture()
    fit,source,public=paths(u)
    doc=read(public)
    original=doc['completion_sha256' if u.endswith('IN11') else 'original_completion_sha256']
    plan=read(fit/'PLAN.json')
    if Path(plan['inputs']['prepared_run']).resolve()!=source.resolve():
        raise ValueError('Wrong prepared source')
    pins={fit/'COMPLETE.json':original,fit/'output/RESULT.json':read(fit/'COMPLETE.json')['outputs']['output/RESULT.json'],
          source/'output/TABLE.json':read(source/'COMPLETE.json')['outputs']['output/TABLE.json']}
    return dict(source='Crowd-enVENT original qualified numeric appraisal projection',operations=['execute'],requires=['TAUD-class'],
                cap=1200,peak=1.2,inputs=[public,source/'COMPLETE.json',fit/'PLAN.json',Path(__file__),Path(cross.__file__),
                Path(trait.__file__),Path(donor.__file__),*pins],expected=pins)


def run(unit,d):
    fit,source,_=paths(unit)
    frame=pd.DataFrame(read(source/'output/TABLE.json')['rows'])
    expected=read(fit/'output/RESULT.json')['primary']
    rng=np.random.default_rng(43)
    within=None
    if unit.endswith('IN11'):
        p=cross.prepare(frame);x,y,ids=p['x'],p['y'],p['people'];j=p['index_column']
        observed=contrast(x,y,j)
        groups=donor.roster_matrices(ids,np.argmax(x[:,:j],axis=1))
        null=[contrast(x,donor.deal(y,groups,rng),j) for _ in range(200)]
        ids_unique, inv, counts=np.unique(ids,return_inverse=True,return_counts=True)
        panel=np.column_stack((x[:,1:],y))
        sums=np.zeros((len(counts),panel.shape[1]));np.add.at(sums,inv,panel)
        panel=(panel-sums[inv]/counts[inv,None])[counts[inv]>1]
        if np.linalg.matrix_rank(panel[:,:-2])==panel.shape[1]-2:
            within=contrast(panel[:,:-2],panel[:,-2:],j-1)
        within_n=int((counts>1).sum())
        limit='The within-writer reading uses repeat reporters. Event duration is ordinal and both outcomes come from the same report.'
    else:
        table,_=trait.fixed_table(frame)
        p=trait.design(table,trait.NEGATIVE);x,y,ids=p['x'],p['y'],p['people']
        ids_unique,indices,inv=np.unique(ids,return_index=True,return_inverse=True)
        values=x[indices,1]
        if not np.array_equal(values[inv],x[:,1]):
            raise ValueError('Trait varies within writer')
        observed=float(np.linalg.lstsq(x,y,rcond=1e-11)[0][1])
        null=[]
        for _ in range(200):
            x[:,1]=rng.permutation(values)[inv]
            null.append(float(np.linalg.lstsq(x,y,rcond=1e-11)[0][1]))
        within_n=0
        limit='This two-item trait is constant within each writer. The outcome is reported intensity; the comparison does not measure duration.'
    if not np.isclose(observed,expected['estimate'],atol=1e-9,rtol=0):
        raise ValueError('Original registered contrast did not replay')
    worlds.summary(d,unit,people=len(ids_unique),observations=len(y),estimate=observed,interval=expected['interval'],
                   deals=200,null95=np.quantile(null,[.025,.975]),within=within,within_people=within_n,
                   reading='gone' if observed<=np.quantile(null,.975) else 'could not say',limit=limit+' No source-sized matched world supplies an audit margin.')
