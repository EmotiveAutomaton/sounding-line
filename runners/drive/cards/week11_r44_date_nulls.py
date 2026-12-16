"""
DESIGN CHECK (2026-12-16) · Round 44 historical controls.
Lessons read: sections 2–5, L73 and L132. Compare each frozen interval
with the absolute 95th percentile under broken alignment. A stable effect
can clear either boundary. Full inclusion is gone, overlap is inconclusive.
Changing the eligible roster or splitting a response vector can narrow the
reference and favour retention. Check exact support and replay before use.
"""

from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd

from runners.stage14.common import read
from . import week11_topup_gat1 as gate, week11_topup_gat3 as consensus
from . import week11_topup_bnd1 as band, week11_topup_spd1 as speed
from .week11_r44_common import result, design_for
from .week11_r44_record_nulls import cell


def center(x,groups):
    values=np.asarray(x,float)
    sizes=np.bincount(groups)
    means=np.column_stack([np.bincount(groups,c)/sizes for c in values.T])
    return values-means[groups]


def regression(x,groups,y):
    z=center(x,groups)
    if np.linalg.matrix_rank(z)!=z.shape[1]:
        raise ValueError('Lost one of the registered terms')
    return np.linalg.solve(z.T@z,z.T@center(y[:,None],groups)[:,0])


def design(u,parent,verdict):
    rng=np.random.default_rng(0)
    g=np.repeat(np.arange(50),10)
    x=rng.normal(size=(500,2))
    y=x[:,1]+g*.01
    assert np.allclose(regression(x,g,y),[0,1])
    assert max(abs(regression(x,g,rng.permutation(y))))<.25
    if 'BND1' in u:
        band.fixture()
        spec=band.design(parent)
    else:
        m=gate if u.endswith('GAT1') else consensus if 'GAT3' in u else speed
        m.fixture()
        pins=m.pins(parent)
        spec=design_for(m.SOURCE,[parent],pins,cap=600,peak=.95)
    spec['inputs']=list(spec['inputs'])+[Path(x.__file__) for x in (gate,consensus,band,speed,consensus.original)]
    return spec


def load(columns):
    if not set(columns)<=set(['iid','pid','order','round','wave','dec','like','attr','intel','amb',
                              'amb3_1','shar',*consensus.original.RATINGS]):
        raise ValueError('Unexpected source column')
    with ZipFile(gate.archive()) as z,z.open('Speed Dating Data.csv') as f:
        return pd.read_csv(f,usecols=columns,encoding='latin1').apply(pd.to_numeric,errors='raise')


def refit(y, fit, point):
    if not np.allclose(fit(y),point,atol=1e-9,rtol=0):
        raise ValueError('Original coefficient did not reproduce')
    rng=np.random.default_rng(0)
    return np.asarray([fit(rng.permutation(y)) for _ in range(200)],dtype=float)


def product(prior,verdict):
    f=load(gate.COLUMNS)
    f=f.loc[f.dec.isin([0,1])&f[gate.RATINGS].ge(1).all(axis=1)&f[gate.RATINGS].le(10).all(axis=1)]
    f=f.loc[f.groupby('iid').iid.transform('size')>=2]
    groups=pd.factorize(f.iid,sort=True)[0]
    if (len(f),len(np.unique(groups)))!=(prior['encounters'],prior['raters']):
        raise ValueError('GAT1 cohort changed')
    reason=f[gate.RATINGS[:3]].mean(axis=1).to_numpy()
    match=f.shar.to_numpy(float)
    def fit(y):
        x=gate.original_design(groups,y,reason,match)
        return gate.week7_gat2.slope(x,y,np.ones(len(y)))
    c=prior['cells']['original']
    draws=refit(f.dec.to_numpy(float),fit,c['estimate'])
    return [cell('Rating product',c['estimate'],c['interval'],draws,prior['raters'],len(f),verdict)]


def shared(prior,verdict):
    op=speed.historical()
    f=load(['iid','dec','attr','shar']).dropna(subset=['iid'])
    features=speed.FEATURES
    f=f.loc[f.dec.isin([0,1])&f.attr.between(1,10)&f.shar.between(1,10)].copy()
    f[features]=op.standard(f,features)
    f=f.dropna(subset=features)
    g=pd.factorize(f.iid,sort=True)[0]
    c=prior['cells']['original']
    if (len(f),len(np.unique(g)))!=(c['occasions'],c['people']):
        raise ValueError('SPD1 cohort changed')
    x=f[features].to_numpy(float)
    def fit(y):
        a,b=regression(x,g,y)
        return [a,b,a-b]
    refs=[c['terms'][k] for k in features]+[c['first_minus_second']]
    draws=refit(f.dec.to_numpy(float),fit,[v['estimate'] for v in refs])
    return [cell(k,v['estimate'],[v['lo'],v['hi']],z,c['people'],len(f),verdict)
            for k,v,z in zip(features+['attr minus shar'],refs,draws.T,strict=True)]


def external(prior,verdict):
    op=consensus.original
    f=load(['iid','pid','dec','like',*op.RATINGS]).dropna(subset=['iid','pid']).reset_index(drop=True)
    f=op.consensus(f)
    cells=[]
    for model in ('B','L'):
        c=prior['cells'][model]['original']
        x=f[['c_'+k for k in op.RATINGS]].to_numpy(float)
        if model=='L':
            x=np.column_stack((x,f.like.where(f.like.between(1,10))))
        valid=np.isfinite(x).all(axis=1)&f.dec.isin([0,1]).to_numpy()
        panel=f[valid]
        repeat=panel.groupby('iid').iid.transform('size').to_numpy()>=2
        panel=panel[repeat]
        x=x[valid][repeat]
        g=pd.factorize(panel.iid,sort=True)[0]
        if [len(panel),panel.iid.nunique(),panel.pid.nunique()]!=[c[k] for k in ('dates','raters','partners')]:
            raise ValueError('GAT3 cohort changed')
        draws=refit(panel.dec.to_numpy(float),lambda y:regression(x,g,y),c['point'])
        for label in ('rater','partner'):
            for k,p,ci,z in zip(c['terms'],c['point'],c['intervals'][label]['intervals'],draws.T,strict=True):
                cells.append(cell(model+' '+label+' '+k,p,ci,z,c[label+'s'],len(panel),verdict,label+'s'))
    return cells


def bands(prior,verdict):
    f=load(['iid','pid','dec','intel','amb','attr','amb3_1'])
    f=band.dating.original.consensus(f.dropna(subset=['iid','pid']))
    panel=f.loc[f.dec.isin([0,1])&f.amb3_1.between(1,10)].dropna(subset=band.FIELDS)
    c=prior['original']
    if [len(panel),panel.iid.nunique(),panel.pid.nunique()]!=[c[k] for k in ('n_dates','n_raters','n_partners')]:
        raise ValueError('BND1 cohort changed')
    op=band.load_operator()
    values=[panel[k].to_numpy(float) for k in band.FIELDS]
    g=np.unique(values[1],return_inverse=True)[1]
    partners=np.unique(values[2],return_inverse=True)[1]
    matrix,_=op._build(values[0],g,partners,*values[3:])
    def fit(y):
        matrix[:,op._Y]=y
        data=center(matrix,g)
        gram=(data.T@data)[None]
        return [op._fit(gram,op._FITS[model])[0,op._FITS[model].index(col)] for _,model,col in op._TERMS]
    draws=refit(values[0],fit,[c[k]['est'] for k,_,_ in op._TERMS])
    cells=[]
    for label,j in [('rater','r'),('partner','p')]:
        for (k,_,_),z in zip(op._TERMS,draws.T,strict=True):
            cells.append(cell(k+' '+label,c[k]['est'],[c[k]['lo_'+j],c[k]['hi_'+j]],z,
                              c['n_'+label+'s'],len(panel),verdict,label+'s'))
    return cells


def sample(u,parent,d,verdict):
    fn=product if u.endswith('GAT1') else external if 'GAT3' in u else bands if 'BND1' in u else shared
    cells=fn(result(parent),verdict)
    return (cells,'Fisman et al., Columbia Speed Dating Experiment. Original keyed encounters.',
            'Replayed the registered coefficients on the same encounters and reassigned decisions across '
            'all eligible dates across raters. Each refit recomputes any decision-based controls. '
            'Rater and partner intervals, when present, are assessed separately.',
            'The control mixes raters with different willingness to meet again. It cannot establish why people chose a date.')
