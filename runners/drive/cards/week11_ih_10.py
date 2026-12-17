"""AQ10. Distinguish consecutive interactions from consecutive answered prompts."""
import numpy as np
import pandas as pd
from runners.stage14.common import filehash,read
from . import week11_ih_diary as di
from .week11_ih import design_for, complete, check
from . import week11_lat2 as lat

LIMITS=(30,60,90,120,180,240)
OCC=['pleasant','bored','motivated','fun','overwhelmed']


def design(unit):
    p=di.pins(False)
    p[lat.directory('0057')/'DOCUMENTED_METADATA.json']=read(lat.CROSSWALK)['openesm']['0057']['dictionary_sha256']
    return design_for(unit,10,'0057 Wave 1 answered prompt clock and separate form levels',p,
                      ['U10-clock','U28-AQ2-bind'],peak=1.6,modules=[lat])


def timing(x):
    out=di.volume(x)
    for tag in ('created','answered'):
        v=(x['b_'+tag]-x.a_answered)/60
        out[tag+'_quartiles_minutes']=v.quantile([.25,.5,.75]).tolist()
        if tag=='created':
            out['overlap']=di.volume(x.loc[v.lt(0)])
            out['under_minutes']={t:di.volume(x.loc[v.lt(t)]) for t in LIMITS}
            out['nonnegative_under_minutes']={t:di.volume(x.loc[v.ge(0)&v.lt(t)]) for t in LIMITS}
    return out


def following(f):
    here=f.interaction.eq(1)
    available=here&di.clock.pairs(f).shift(-1,fill_value=False)
    branch=f.interaction.shift(-1)
    yes=available&branch.eq(1)
    k=f[di.KINDS].bfill(axis=1).iloc[:,0]
    if not k.dropna().isin(di.prev.PARTNER).all():
        raise ValueError('Partner key changed')
    next_kind=k.shift(-1)
    valid=yes&k.notna()&next_kind.notna()
    masks={'interaction_reports':here,'next_held':available,'none_same_day':here&~available,
           'next_interaction':yes,'next_no_interaction':available&branch.eq(2),
           'next_unclassified':available&~branch.isin([1,2]),'both_kinds_known':valid,
           'same_kind':valid&k.eq(next_kind),'next_kind_missing':yes&next_kind.isna()}
    out={key:di.volume(f.loc[m],'reports') for key,m in masks.items()}
    out['next_kinds']={str(code)+' '+name:di.volume(f.loc[yes&next_kind.eq(code)],'reports')
                       for code,name in di.prev.PARTNER.items()}
    assert sum(x['reports'] for x in out['next_kinds'].values())+out['next_kind_missing']['reports']==int(yes.sum())
    return out


def fixture():
    a=pd.DataFrame(dict(id=[1,1,1,1,2,2],day=[1,1,1,2,1,1],interaction=[1,2,1,1,1,1],
                        created=[0,100,1800,4000,100,1900],answered=[0,102,1810,4010,110,1920]))
    for k in di.KINDS:a[k]=np.nan
    a[di.KINDS[1]]=[1,None,3,4,8,8]
    q=following(a)
    assert q['next_no_interaction']['reports']==1 and q['same_kind']['reports']==1
    y=timing(di.paired(a,['created','answered']))
    assert y['pairs']==2 and y['under_minutes'][30]['pairs']==1
    return dict(distinct_clocks=True,strict_cut=True,first_recorded_kind=True)


def run(unit,d,mode):
    cols=list(pd.read_csv(di.prev.diary('0057'),sep='\t',nrows=0).columns)
    ratings=[k for k in OCC if k in cols]+[k for k in cols if k.startswith('occup_')]
    f=di.sequence('0057',di.KINDS+di.FEATURES+ratings+['beh_help'])
    f['created']=f.created_esm.map(di.clock.clock.seconds)
    p=di.paired(f,['created','answered',*di.FEATURES])
    di.check_prior(p)
    interaction=f.loc[f.interaction.eq(1)]
    other=f.loc[f.interaction.eq(2)]
    out=dict(adjacent=timing(p),both_features_complete=timing(p.dropna()),next_prompt=following(f),
             help=di.marginal(interaction,'beh_help',range(1,7)),no_interaction=di.volume(other,'reports'),
             no_interaction_levels={k:di.marginal(other,k,range(1,7) if k not in
                 ('occup_pleasure','occup_activity') else None) for k in ratings},
             absent=sorted(set(OCC)-set(ratings)))
    assert out['both_features_complete']['pairs']==di.ih.common.result('U28-AQ2-bind')['cells']['complete']['pairs']
    complete(d,unit,out)
