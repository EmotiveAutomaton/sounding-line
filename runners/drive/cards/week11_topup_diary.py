"""First-hand binding of Ryvkina interaction ratings, clocks and trait forms."""
from pathlib import Path
import re

import numpy as np
import pandas as pd
from runners.stage14.common import filehash, read
from . import week11_bindings as previous
from . import week10_trd1 as traits, week11_bindings_clock as clock

SOURCE = 'OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases'
FEATURES = ['status_respected','comfort','status_criticised','status_sidelined','status_ignored','status_upstaged']
FEELINGS = ['int_'+s for s in ('proud','success','superior','angry','excluded','envious','resentful',
            'ashamed','insecure','enthusiastic','relaxed','anxious','sad','lonely')]
PARTNERS = [f'interaction_partner{n}' for n in range(1,6)]
FACETS = {'Organization':(-3,18),'Productiveness':(-8,23),'Responsibility':(13,-28)}


def static(k):
    path, = (previous.diary(k).parent).glob('*_static.tsv')
    return path


def edition(path):
    source = path.parents[1]/'SOURCE.json'
    digests = {x['sha256'] for x in read(source)['retrieved'] if Path(x.get('path','')).name == path.name}
    digest, = digests
    return {source:filehash(source),path:digest}


def pins(unit):
    keys = ('0056','0057') if unit in ('T21-bind','T91-bind') else ('0056',) if unit=='T81-bind-0056' else ('0057',)
    result = {Path(previous.__file__):filehash(previous.__file__),Path(traits.__file__):filehash(traits.__file__),Path(clock.__file__):filehash(clock.__file__)}
    for k in keys:
        result.update(edition(previous.diary(k)))
        book = previous.book(k)
        result[book] = traits.CODEBOOK_HASH if k=='0057' else filehash(book)
        if unit in ('T81-bind-0056','T23-facets-bind'):
            result.update(edition(static(k)))
    return result


def interactions(k, columns):
    path = previous.diary(k)
    frame = previous.get(k,['id','interaction','day','beep',*columns])
    frame = frame.loc[frame.interaction.eq(1)].copy()
    prompt_order = bool(set(columns).intersection(PARTNERS))
    frame, audit = clock.usable_clock(frame,prompt_order)
    previous.validate(frame if prompt_order else frame.drop(columns='beep'),k)
    frame = frame.sort_values(['id','day','beep'])
    frame.attrs['clock'] = audit
    for c in columns:
        valid = frame[c].dropna()
        if c in FEATURES + FEELINGS and not valid.isin(range(1,7)).all():
            raise ValueError('Unexpected diary response: '+c)
        if c in ('int_pleasure','int_activity') and not valid.between(0,100).all():
            raise ValueError('Unexpected slider response: '+c)
    return frame


def quartiles(v):
    return [float(q) for q in v.quantile([.25,.5,.75])]


def fields(k, candidates):
    header = pd.read_csv(previous.diary(k),sep='\t',nrows=0).columns
    return [v for v in candidates if v in header]


def weights(k,d):
    cols = fields(k,FEATURES)
    f = interactions(k,['int_pleasure',*cols])
    complete = f.dropna(subset=['int_pleasure',*cols])
    n = complete.groupby('id').size()
    days = complete.groupby('id').day.nunique()
    if n.empty or not cols:
        raise ValueError('No complete interaction feature panel')
    # Only unlabelled integers leave the worker for the source-shaped simulator.
    counts = d/(k+'-counts.txt')
    counts.write_text(''.join(str(int(i))+'\n' for i in sorted(n)),encoding='ascii')
    slider=complete.int_pleasure
    negative = [c for c in cols if c not in ('comfort','status_respected')]
    return dict(people=len(n), observed_interactions=len(f), complete_interactions=len(complete),
            all_people=int(f.id.nunique()), clock=f.attrs['clock'], features=cols, unavailable=sorted(set(FEATURES)-set(cols)),
            interactions_quartiles=quartiles(n), days_quartiles=quartiles(days),
            mean_interactions=float(n.mean()), mean_days=float(days.mean()),
            slider_zero=float(slider.eq(0).mean()), slider_hundred=float(slider.eq(100).mean()),
            negative_floor=float(complete[negative].eq(1).mean().mean()),
            answers={c:{str(i):int(f[c].eq(i).sum()) for i in range(1,7)} for c in cols},
            count_file=counts.name)


def anger():
    f=interactions('0057',['int_pleasure','int_angry','status_criticised','status_sidelined']).dropna(
        subset=['int_pleasure','int_angry','status_criticised','status_sidelined'])
    keep=f.int_pleasure.lt(50)
    prov=f.status_criticised.gt(1)|f.status_sidelined.gt(1)
    sides=f.loc[keep].groupby(['id',f.loc[keep,'day']%2]).size().unstack(fill_value=0).reindex(
        index=f.id.unique(),columns=[0,1],fill_value=0)
    return dict(people=int(f.id.nunique()),interactions=len(f),clock=f.attrs['clock'],mean_interactions=len(f)/f.id.nunique(),
            kept=int(keep.sum()),unpleasant_share=float(keep.mean()),provocation_among_kept=float(prov[keep].mean()),
            floor=float(f.int_angry.eq(1).mean()),kept_floor=float(f.int_angry[keep].eq(1).mean()),
            even_kept_quartiles=quartiles(sides[0]),odd_kept_quartiles=quartiles(sides[1]))


def adjacent(f):
    category=f[PARTNERS].bfill(axis=1).iloc[:,0]
    if not category.dropna().isin(previous.PARTNER).all():
        raise ValueError('Unbound partner code')
    same=(f.id==f.id.shift(-1)) & (f.day.shift(-1)-f.day).between(0,1) & category.eq(category.shift(-1))
    return {label:{'pairs':int((same & category.eq(code)).sum()),
                   'people':int(f.id[same & category.eq(code)].nunique()),
                   'angry_pairs':int((same & category.eq(code) & f.int_angry.gt(1)).sum()),
                   'angry_people':int(f.id[same & category.eq(code) & f.int_angry.gt(1)].nunique())}
            for code,label in previous.PARTNER.items()}


def sliders(k):
    names=fields(k,FEELINGS)
    f=interactions(k,[*names,'int_pleasure','int_activity'])
    return dict(people=int(f.id.nunique()), floors={n:dict(observed=int(f[n].count()),
        at_one=float(f[n].dropna().eq(1).mean())) for n in names},
        sliders={n:previous.reliability(f[n],f.id,f.day) for n in ('int_pleasure','int_activity')},
        repeat_definition='Across people, correlate their odd-day and even-day means. Each mean is formed within its person.')


def trait_binding(unit):
    if unit=='T23-facets-bind':
        f=pd.read_csv(static('0057'),sep='\t',usecols=['id',*traits.BASELINE],dtype={'id':str})
        if f.id.isna().any() or f.id.duplicated().any():
            raise ValueError('Trait roster contains ambiguous keys')
        scored=pd.DataFrame({'id':f.id})
        for name, pair in FACETS.items():
            items=[f[f'bfi2s_{abs(n)}'].where(f[f'bfi2s_{abs(n)}'].between(1,5)) for n in pair]
            scored[name]=sum(6-x if n<0 else x for x,n in zip(items,pair))/2
        return dict(items_in_form=len(traits.BASELINE),people=len(scored),facets={n:{
            'key':list(pair),'complete_people':int(scored[n].count()),'mean':float(scored[n].mean())}
            for n,pair in FACETS.items()}), scored
    book=' '.join(previous.pages('0056')).lower()
    if 'interpersonal adjective' not in book or 'neuroticism' not in book:
        raise ValueError('0056 form identification failed')
    names=[f'ialneuro_{j}' for j in range(1,17)]
    f=pd.read_csv(static('0056'),sep='\t',usecols=['id',*names],dtype={'id':str})
    if f.id.isna().any() or f.id.duplicated().any():raise ValueError('Ambiguous 0056 trait keys')
    present=f[names].notna().all(axis=1)
    return dict(people=len(f),neuroticism_adjective_items=len(names),complete_neuroticism_items=int(present.sum()),
                form='Interpersonal Adjective Scales and supplemental Neuroticism adjectives',
                extraversion_agreeableness_pair_bound=False,
                decision='No direct matched Extraversion and Agreeableness domain pair is documented on this form.'),None


def fixture():
    f=pd.DataFrame(dict(id=['a','a','a','b'],day=[1,2,4,4],int_angry=[2,1,2,2]))
    for p in PARTNERS:f[p]=np.nan
    f[PARTNERS[0]]=[5,5,5,5]
    assert adjacent(f)['friend or acquaintance']==dict(pairs=1,people=1,angry_pairs=1,angry_people=1)
    assert set(sum((list(v) for v in FACETS.values()),[]))==set(traits.DOMAINS['Conscientiousness'])
    return dict(no_cross_person_or_gap_pair=True,facet_key_checked=True)


def bind(unit,d):
    local={}
    if unit=='T21-bind':
        cells={k:weights(k,d) for k in ('0057','0056')}
        local={v['count_file']:filehash(d/v['count_file']) for v in cells.values()}
    elif unit=='T42-bind':cells={'0057':anger()}
    elif unit=='T43-bind':cells={'0057':adjacent(interactions('0057',['int_angry',*PARTNERS]))}
    elif unit=='T91-bind':cells={k:sliders(k) for k in ('0057','0056')}
    else:
        cell,scores=trait_binding(unit)
        cells={unit[-4:] if unit.endswith('0056') else '0057':cell}
        if scores is not None:
            p=d/'local-facets.tsv';scores.to_csv(p,sep='\t',index=False);local[p.name]=filehash(p)
    return dict(decision='Reviewed interaction or baseline fields and their observed support.', cells=cells,
                local_files=local, limit='Reports made at one prompt may share the mood of that moment.')
