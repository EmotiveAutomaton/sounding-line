"""Reviewed diary fields for the November 28 studies. Only named columns are read."""
import csv
from pathlib import Path
import numpy as np
import pandas as pd

from runners.stage14.common import read
from . import week8_gear as gear
from . import week8_adm2, week8_adm3
from . import week6_lb456_source_v1 as earlier

# Positive means higher numbers indicate more shortfall. Separate items retain their own names.
DAILY_NEEDS = {'belonging': {'excluded_ostracized':1,'connected':-1},
               'competence': {'failure':1,'mastered_challenges':-1},
               'autonomy': {'against_own_will':1,'own_way':-1},
               'respect': {'unappreciated':1}}
STATUS_NEEDS = {'respect': {'status_respected':-1,'status_admired':-1}}
NEEDS = {
    '0039': {'belonging':{'loneliness':1}},
    '0056': STATUS_NEEDS, '0057': STATUS_NEEDS,
    '0060': {'belonging':{'lonely':1}}, '0062': DAILY_NEEDS,
    '0063': {'autonomy':{'chose_doing':-1},'competence':{'good_at_this':-1},
             'respect':{'appreciated':-1},'belonging':{'part_of_company':-1}},
    '0064': {'belonging':{'lonely':1}},
    '0070': {'competence':{'productive':-1,'useful':-1}}, '0072': DAILY_NEEDS}
SAD = {'0039':['depressed'],'0056':['int_sad'],'0057':['int_sad'],
       '0060':['sad','depressed'],'0062':['sad_daily'],'0063':['down'],
       '0064':['sad'],'0070':['sad','gloomy'],'0072':['parent_sad']}
# Status need/meeting appraisals are answered at interaction prompts.
PLAY = {'0056':('int_sad','int_anxious','intellectual','fun'),
        '0057':('int_sad','int_anxious','intellectual','fun'),
        '0070':('sad','nervous','enthusiastic','silly'),
        '0072':('parent_sad','parent_afraid','parent_lively','parenting_fun')}
BOUNDS = {'0039':(0,10),'0056':(1,6),'0057':(1,6),'0060':(1,5),'0062':(1,7),
          '0063':(1,7),'0064':(1,5),'0070':(0,100),'0072':(1,7)}
DAILY = {'0039','0062','0072'}


def binding(member, fields):
    if member not in BOUNDS: raise ValueError('Unknown diary')
    base=week8_adm2.data_root()
    registry=base/'_registry/REGISTRY.json'
    rights=base/'_registry/REPORTING_R48_INDEX.json'
    slug='openesm-'+member
    registered,=[r for r in read(registry)['sources'] if r['slug']==slug]
    terms,=[r for r in read(rights)['sources'] if r['slug']==slug]
    if registered['path']!='open/'+slug or registered['status']!='held' or terms['r48_class']!='P':
        raise ValueError('Source is outside its reviewed open edition')
    folder=(base/registered['path']).resolve()
    source=(base/registered['source']).resolve()
    source.relative_to(folder)
    local,=[r for r in read(source)['local_files'] if r['path'].lower().endswith('_ts.tsv')]
    table=(base/local['path']).resolve()
    table.relative_to(folder)
    meta=folder/'DOCUMENTED_METADATA.json'
    dictionary=read(meta)['features']
    names=[r['name'] for r in dictionary]
    with table.open(encoding='utf-8-sig',newline='') as f:
        header=next(csv.reader(f,delimiter='\t'))
    fields=list(dict.fromkeys(fields))
    required=['id',*fields]+(['interaction'] if member in ('0056','0057') else [])
    if any(header.count(k)!=1 or names.count(k)!=1 for k in required):
        raise ValueError('Missing or ambiguous diary field')
    by={r['name']:r for r in dictionary}
    for field in fields:
        r=by[field]
        binary=member=='0060' and field=='lonely'
        if r['assessment_type']!=('Daily' if member in DAILY else 'ESM') or r['variable_type']!=('binary' if binary else 'rating_scale'):
            raise ValueError('Assessment or item type differs: '+field)
    clocks=[k for k in ('day','date','datetime') if header.count(k)==1 and names.count(k)==1]
    pins=[source,registry,rights,meta,table,Path(__file__),Path(week8_adm2.__file__),gear.ADDENDUM]
    if member=='0070':
        if earlier.MEMBERS[member].low!=0 or earlier.MEMBERS[member].high!=100:
            raise ValueError('Previously reviewed rating scale differs')
        pins.append(Path(earlier.__file__))
    return table, list(dict.fromkeys([*required,*clocks])), pins, {table:local['sha256'],gear.ADDENDUM:gear.ADDENDUM_SHA256}


def load(member, fields):
    table,cols,_,_=binding(member,fields)
    f=pd.read_csv(table,sep='\t',usecols=cols,dtype='string',na_values=['NA','N/A','NaN'])
    f=f[f.id.notna() & f.id.str.strip().ne('')].copy()
    if member in ('0056','0057'):
        f=f[pd.to_numeric(f.interaction,errors='coerce')==1].copy()
    for key in fields:
        x=pd.to_numeric(f[key],errors='coerce')
        lo,hi=(0,1) if member=='0060' and key=='lonely' else BOUNDS[member]
        f[key]=x.where(x.between(lo,hi)).astype(float)
    day=pd.Series(np.nan,index=f.index)
    kind=None
    if 'day' in f:
        v=pd.to_numeric(f.day,errors='coerce').astype(float)
        v=v.where(v.between(0,9999)&v.eq(v.round()))
        if v.notna().any(): day,kind=v,'original study day'
    if kind is None:
        for key in ('date','datetime'):
            if key not in f: continue
            dates=pd.to_datetime(f[key].str.extract(r'^(\d{4}-\d{2}-\d{2})(?:$|[ T])',expand=False),errors='coerce',format='%Y-%m-%d')
            if dates.notna().any():
                day=(dates-dates.groupby(f.id).transform('min')).dt.days+1
                kind='calendar days since first observed date'
                break
    f['ordinal']=day
    return f,kind
