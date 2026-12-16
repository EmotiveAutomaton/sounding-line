"""Cross-half links. All resampling keeps a person's two halves together."""
import numpy as np
from runners.stage14.common import filehash,read
from .week11_r44_common import ROOT,design_for,summary,check,interval,result

STANDING={'status_respected','status_criticised','status_upstaged'}


def design(unit):
    parents={'U13-build':[],'U13-cal':['U13-build'],'U13-table':['U13-build'],
             'U13-0057':['U13-cal'],'U13-0056':['U13-cal']}[unit]
    pins={}
    for k in ('0057','0056'):
        base=ROOT/('T21-'+k)
        meta=base/'execute_SUMMARY.json'
        pins[meta]=read(base/'COMPLETE.json')['results'][meta.name]
        pins[base/'local-weights.json']=read(meta)['local_files']['local-weights.json']
    return design_for('T21 held odd and even day departures and simulated profiles',parents,pins)


def inputs(k):
    names=result('T21-'+k)['panels']['all-features']['features']
    fits=read(ROOT/('T21-'+k)/'local-weights.json')
    x=np.array(fits['delta'])[0]*np.sign(fits['w'][0])
    return names,np.array([name in STANDING for name in names]),x


def links(x):
    z=x-x.mean(axis=1,keepdims=True)
    z/=np.sqrt(np.sum(z*z,axis=1,keepdims=True))
    m=z[0].T@z[1]
    return (m+m.T)/2


def grouping(m,group):
    i,j=np.triu_indices(len(group),1)
    in_need=group[i]==group[j]
    return m[i[in_need],j[in_need]].mean()-m[i[~in_need],j[~in_need]].mean()


def measure(x,group,rng,b):
    est=grouping(links(x),group)
    return interval(est,[grouping(links(x[:,rng.integers(x.shape[1],size=x.shape[1])]),group) for _ in range(b)])


def made(n,group,repeat,profile,rng,dial=True):
    # Loadings are on the correlation scale. Opposite profile signs produce
    # a within-minus-between difference of twice the profile variance.
    loading=np.maximum(0,repeat-profile/2) if dial else np.zeros(len(group))
    d=rng.normal(size=(n,1))*np.sqrt(loading)
    v=rng.normal(size=(n,1))*np.where(group,1.,-1.)*np.sqrt(profile/2)
    return d+v+rng.normal(size=(2,n,len(group)))*np.sqrt(1-loading-profile/2)


def fixture():
    g=np.array([True,True,False,False])
    a=np.arange(8.)
    x=np.tile(np.column_stack((a,a,-a,-a)),(2,1,1))
    assert np.isclose(grouping(links(x),g),2)
    assert np.isclose(grouping(links(x[::-1]),g),2)
    assert np.isclose(grouping(links(np.abs(x)),g),0)
    return dict(known_grouping=2,common_grouping=0,exchangeable_halves=True)


def run(unit,directory,mode):
    rng=np.random.default_rng(0)
    cells={}
    for k in ('0057','0056'):
        if unit[-4:].isdigit() and not unit.endswith(k):
            continue
        names,g,x=inputs(k)
        n=x.shape[1]
        m=links(x)
        r=np.diag(m)
        record=dict(people=n,features=names)
        if unit=='U13-build':
            record.update(repeat=r,within_pairs=sum(int(a)*(int(a)-1)//2 for a in [g.sum(),(~g).sum()]),
                          across_pairs=int(g.sum()*(~g).sum()),pilot_shape=made(n,g,r,0,rng).shape)
        elif unit=='U13-table':
            record.update(cross_half=m)
        elif unit=='U13-cal':
            rows={}
            for v,dial in [(0,True),(.05,False),(.1,False),(.2,False),(.05,True),(.1,True),(.2,True)]:
                tests=[measure(made(n,g,r,v,rng,dial),g,rng,200) for _ in range(20)]
                rows[f'{int(dial)}-{v}']=dict(passes=sum(int(t['lo']>0) for t in tests),worlds=20,
                                                margin=np.quantile([t['est'] for t in tests],.95))
            smallest=next((a for a in (.05,.1,.2) if rows[f'0-{a}']['passes']>=16),None)
            record.update(cells=rows,smallest=smallest,margin=rows['1-0']['margin'],
                          eligible=bool(rows['1-0']['passes']<2 and smallest))
        else:
            cal=result('U13-cal')['cells'][k]
            if not cal['eligible']:
                raise ValueError('No qualified profile contrast')
            record.update(grouping=measure(x,g,rng,2000))
        cells[k]=record
    summary(directory,unit,cells=cells,decision='cross-half operator',
            limit='Features stand in for needs. Shrinkage attenuates links. Simulated repeat variances have a zero floor. Pure profiles have independent errors and no dial.')
