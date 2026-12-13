"""Bind questionnaire wording and same-occasion support before selecting a lattice fit."""
from pathlib import Path
import re

import numpy as np
import pandas as pd
from runners.stage14.common import filehash, read
from . import week11_lat2 as census, week11_bindings as diary
from . import week11_topup_gear as gear
from .week11_topup_diary import edition

SOURCE = 'LAT2 census, OpenESM provider dictionaries, answer and study-day columns'
CENSUS = gear.ROOT/'LAT2-census/execute_SUMMARY.json'
# Each pair has distinct questions, one respondent and one administration.
PAIRS = {'0039':('loneliness','depressed'), '0064':('lonely','sad'),
         '0056':('status_respected','int_pleasure'), '0072':('connected','parent_happy'),
         '0060':('lonely','sad'), '0062':('connected','happy_daily')}
CANDIDATES = ('0039','0064','0072','0060','0062')


def pins(unit):
    result={CENSUS:filehash(CENSUS),census.REGISTER:filehash(census.REGISTER),
            Path(census.__file__):filehash(census.__file__),Path(diary.__file__):filehash(diary.__file__)}
    for k in CANDIDATES if unit=='T23-lattice-bind' else PAIRS:
        meta=census.directory(k)/'DOCUMENTED_METADATA.json'
        result[meta]=filehash(meta);result.update(edition(diary.diary(k)))
    return result


def windows(frame):
    days=frame[['id','day']].dropna().drop_duplicates().sort_values(['id','day'])
    start=days.id.ne(days.id.shift()) | days.day.diff().ne(1)
    runs=days.groupby([days.id,start.cumsum()]).size()
    longest=runs.groupby(level=0).max()
    # Seven lag days and the target day. Gaps split a series.
    return dict(people=int(days.id.nunique()),observed_person_days=len(days),
                median_observed_days=float(days.groupby('id').size().median()) if len(days) else None,
                people_with_window=int(longest.ge(8).sum()),windows=int((runs-7).clip(lower=0).sum()))


def fixture():
    f=pd.DataFrame({'id':['a']*16+['b']*3,'day':[*range(8),*range(9,17),1,2,4]})
    x=windows(f);assert x['people_with_window']==1 and x['windows']==2
    return dict(gaps_split_windows=True,whole_people=True)


def bind(unit,d):
    cells={}
    inventory=read(CENSUS)
    roster={r['source'] for r in inventory['dispositions']}
    for k in CANDIDATES if unit=='T23-lattice-bind' else PAIRS:
        if k not in roster:raise ValueError('Unlisted census member '+k)
        features=read(census.directory(k)/'DOCUMENTED_METADATA.json')['features']
        lookup={e['name']:e for e in features}
        need,feeling=PAIRS[k]
        if unit=='T52-list':
            if lookup[need]['assessment_type']!=lookup[feeling]['assessment_type']:
                raise ValueError('Different questionnaire occasions: '+k)
            f=diary.get(k,['id','day',need,feeling]+(['interaction'] if k=='0056' else []))
            if k=='0056':f=f.loc[f.interaction.eq(1)]
            f=f.dropna(subset=[need,feeling])
            cell=windows(f)
            cell.update(need=need,feeling=feeling,occasion=lookup[need]['assessment_type'],
                        decision='eligible' if cell['people_with_window'] else 'no consecutive window')
        else:
            f=diary.get(k,['id','day'])
            days=float(f.groupby('id').day.nunique().median())
            same=[e for e in features if re.search(r'valence|unpleasant.*pleasant|very bad.*very good|negative.*positive',
                  ' '.join(str(e.get(s,'')) for s in ('description','coding','labels')),re.I)
                  and str(e.get('answer_categories','')).isdigit() and int(e['answer_categories'])>=5]
            # A currently-happy, depressed or situational-positivity item alone does
            # not establish that this question spans an overall bad-to-good rating.
            cell=dict(people=int(f.id.nunique()),median_observed_days=days,
                      general_valence_candidates=[e['name'] for e in same],
                      decision='No direct overall good-to-bad item with five levels binds.' if not same else
                               'Check the candidate wording and same-occasion features before fitting.')
        cells[k]=cell
    if unit=='T52-list':
        cells.update({k:{'decision':'Short calendar excluded by the sheet.'} for k in ('0063','0070','0057')})
    return dict(decision='Checked the named diaries separately against their calendars and dictionaries.',
                cells=cells,limit='Different questionnaires give differently directed need and feeling indicators.')
