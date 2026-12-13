"""Bind the four ATUS years, held ultimatum-game studies and keyed Columbia ratings."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import io
import re

import pandas as pd
import pymupdf
from runners.stage14.common import filehash, read
from . import week8_mng1 as atus, week8_gat3 as dating, week11_open_sources as games

SOURCE = 'Held public ATUS, Columbia or ultimatum-game release and its original dictionary'
SCALES = ['WUMEANING','WUHAPPY','WUSTRESS','WUTIRED','WUSAD','WUPAIN']
QUALITIES = ['attr','sinc','intel','fun','amb','shar']
SPLIT = [q+'1_1' for q in QUALITIES]


def pins(unit):
    if unit=='T31-bind':
        _,p,docs=atus.sources()
        return {**p,**{d:filehash(d) for d in [*docs,Path(atus.__file__)]}}
    if unit=='T71-bind':
        cap,archive,_=dating.source()
        return {cap:filehash(cap),archive:dating.PIN,Path(dating.__file__):filehash(dating.__file__)}
    paths=games.ugm_inputs()
    base=next(iter(paths)).parents[2]
    for slug in ('ultimatum-epe-2021','ultimatum-affect-lifespan'):
        for n in ('SOURCE.json','SCHEMA.json','CARD.md'):
            p=base/slug/n
            paths[p]=filehash(p)
    return paths


def care(code):
    family=code.astype('int64').astype(str).str.zfill(6).str[:4]
    return (family.isin(['0301','0302','0303','0401','0402','0403']),
            family.isin(['0304','0305','0404','0405']))


def scales():
    result={}
    for path in atus.sources()[1]:
        if path.suffix!='.pdf':continue
        with pymupdf.open(path) as doc:
            pages=[' '.join(p.get_text().split()) for p in doc]
        for field, word in zip(SCALES,['meaningful','happy','stress','tired','sad','pain']):
            valid=[i+1 for i,t in enumerate(pages) if re.search(r'\b'+field+r'\b',t) and
                   any(re.search(r'\b'+word, m['question'],re.I) for m in re.finditer(
                       r'(?=(?P<question>(?:from 0 to 6|scale (?:from|of) 0 to 6).{0,240}?\?))',t,re.I))]
            if not valid:raise ValueError('Unresolved 0–6 codebook range: '+path.name+' '+field)
            result.setdefault(path.name,{})[field]=valid
    return result


def episodes():
    annual,_,_=atus.sources()
    all_years=[]
    for year,spec in annual.items():
        weight='WUFNACTWT' if year==2021 else 'WUFNACTWTC'
        r=atus.read_source(spec['wb'],[*atus.KEYS,*SCALES,weight])
        act=atus.read_source(spec['act'],[*atus.KEYS,'TRCODE'])
        who=atus.read_source(spec['who'],[*atus.KEYS,'TUWHO_CODE'])
        f=r.merge(act,on=atus.KEYS,how='left',validate='one_to_one')
        if f.TRCODE.isna().any():raise ValueError('Rated episode lacks an activity')
        for c in SCALES:f[c]=f[c].where(f[c].isin(range(7)))
        f=f[f[weight].gt(0) & f.WUMEANING.notna() & f.WUHAPPY.notna()].copy()
        groups=who.groupby(atus.KEYS).TUWHO_CODE.agg(atus.company)
        f=f.merge(groups.rename('company'),on=atus.KEYS,how='left',validate='one_to_one')
        f['company_known']=f.company.map(lambda x:isinstance(x,frozenset) and bool(x))
        for c,i in [('partner_present',1),('child_present',2)]:
            f[c]=f.company.map(lambda x:float(i in x) if isinstance(x,frozenset) and x else float('nan'))
        f['family']=f.TRCODE.astype('int64').astype(str).str.zfill(6).str[:2]
        f['child'],f['adult']=care(f.TRCODE)
        f['year']=year
        all_years.append(f.drop(columns=['company',weight]))
    f=pd.concat(all_years,ignore_index=True)
    f['person']=f.groupby(['year','TUCASEID'],sort=True).ngroup()
    return f


def timeuse():
    codebooks=scales()
    f=episodes()
    g=f.groupby('person')
    n=g.size()
    stress=g.WUSTRESS.agg(['count','nunique'])
    stress=stress[stress['count']>=2]
    return dict(people=len(n),rated_episodes=len(f),people_two_or_more=int(n.ge(2).sum()),
        episodes_per_person={str(k):int(v) for k,v in n.value_counts().items()},
        families={str(k):int(v) for k,v in f.family.value_counts().items()},
        caring={c:{'episodes':int(f[c].sum()),'people_care_and_other':int(g[c].nunique().eq(2).sum())}
                for c in ('child','adult')},
        distinct_stress_people=len(stress),varying_stress_share=float(stress['nunique'].gt(1).mean()),
        company_observed=int(f.company_known.sum()),codebooks=codebooks,
        scale=[0,6],valid_by_field={c:int(f[c].count()) for c in SCALES})


def columbia():
    _,path,rec=dating.source()
    with ZipFile(path) as z:raw=z.read(rec['csv_member'])
    if hashlib.sha256(raw).hexdigest()!=rec['csv_sha256']:raise ValueError('Source member changed')
    header=pd.read_csv(io.BytesIO(raw),encoding='latin1',nrows=0).columns
    allowed=['iid','pid','dec','wave','order','like',*QUALITIES,*SPLIT,*[q+'3_1' for q in QUALITIES]]
    columns=[c for c in allowed if c in header]
    f=pd.read_csv(io.BytesIO(raw),encoding='latin1',usecols=columns)
    return f,columns


def dating_support(d):
    f,cols=columbia()
    have=set(cols)
    splits=[]
    files={}
    complete=set(SPLIT)<=have
    if complete:
        complete_rows=f[['iid','wave',*SPLIT]].dropna().drop_duplicates()
        conflicts=complete_rows.duplicated(['iid','wave'],keep=False)
        q=complete_rows[~conflicts].copy()
        q['sum']=q[SPLIT].sum(axis=1)
        q=q[q['sum'].gt(0)].copy()
        for c in SPLIT:q[c+'_share']=q[c]/q['sum']
        p=d/'local-preference-shares.tsv';q.to_csv(p,sep='\t',index=False);files[p.name]=filehash(p)
        for wave,g in q.groupby('wave'):
            splits.append(dict(wave=int(wave),raters=len(g),minimum=float(g['sum'].min()),
                median=float(g['sum'].median()),maximum=float(g['sum'].max()),sums_at_100=int(g['sum'].sub(100).abs().lt(.02).sum())))
    return dict(rows=len(f),raters=int(f.iid.nunique()),column_counts={c:int(f[c].count()) for c in cols},
                split_by_wave=splits,split_available=complete,warmth_columns={'sinc','fun','sinc3_1','fun3_1'}<=have,
                like_available='like' in have),files


def game():
    paths=games.ugm_inputs()
    base=next(iter(paths)).parents[2]
    first=base/'ultimatum-epe-2021'
    names=sorted(p.name for p in (first/'raw').glob('*.csv'))
    other=read(base/'ultimatum-affect-lifespan/SCHEMA.json')
    col=next(e['columns'] for e in other['files'] if e['path'].endswith('agePE_data.csv'))
    need=['sub','trial','reward','RP','feedback_X1']
    return dict(heffner_released_tables=names,second_study_in_same_release=any(n!='study1_ug.csv' for n in names),
        other_release='Ultimatum affect lifespan',unbound_registered_fields_in_other=[c for c in need if c not in col],
        owner='Archive to identify a second ordered responder release with offer and expectation.',
        first_study_is_an_independent_replication=False)


def fixture():
    a,b=care(pd.Series([30101,40501,50101,40101]))
    assert list(a)==[True,False,False,True] and list(b)==[False,True,False,False]
    assert atus.company([20,22])==frozenset({1,2}) and not atus.company([-1])
    return dict(care_prefix=True,companions_not_duplicated=True)


def bind(unit,d):
    local={}
    if unit=='T31-bind':key,cell='ATUS',timeuse()
    elif unit=='T51-bind':key,cell='ultimatum',game()
    else:key='Columbia';cell,local=dating_support(d)
    return dict(cells={key:cell},local_files=local,decision='Source support and registered field availability recorded.')
