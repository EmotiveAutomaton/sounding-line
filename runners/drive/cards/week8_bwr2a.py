"""Seven planned daily occasions in the Emotion Need Diary Study.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null an
unbound response range yields no estimate. Under the alternative matched
person and occasion keys permit the previously qualified diary operators.
The failure direction is converting file order into actual elapsed time.
Verdict bands, exhaustive: feeling weights follow NKY1; SAD1 on scheduled
occasions is descriptive because calendar adjacency is unverified.
"""
import csv
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook

from . import week8_adm2 as intake, week8_nky1 as nky, week8_sad1 as sad, week8_diary_items as diary
from . import week8_pbk2 as play, week8_cluster_ols as regression
from runners.stage14.common import filehash,freeze,read

SLUG='emotion-need-diary-bwr2a'
MANIFEST='f305c4a680bd6b59087a7d2c7c9bdcbc9ab4328acd7f582fe468f1cbc81abc49'
NEEDS={'belonging':{'str.satis_1':-1},'competence':{'str.satis_2':-1},'autonomy':{'str.satis_3':-1}}
FEELINGS={'sadness':{'emotions.daily_10':'sad','emotions.daily_11':'down'},
          'fear':{'emotions.daily_13':'afraid','emotions.daily_15':'anxious'},
          'anger':{'emotions.daily_16':'angry'}}
CODES=diary.gear.REPO/'docs/design/stage-15/week8/BWR2A_RESPONSE_CODES.json'
FORMS={'NKY1-bwr2a-daily-needs':'NKY1','SAD1-bwr2a-scheduled-occasions':'SAD1'}
FOLLOWUPS=tuple(f'followup{i} deidentified.csv' for i in range(1,8))


def columns():
    return [k for v in NEEDS.values() for k in v]+[k for v in FEELINGS.values() for k in v]


def binding():
    base=intake.data_root()
    folder=base/'open'/SLUG
    reg,=[r for r in read(base/'_registry/REGISTRY.json')['sources'] if r['slug']==SLUG]
    if reg['path']!='open/'+SLUG or reg['status']!='held':raise ValueError('Diary registration differs')
    manifest=folder/'MANIFEST.json'
    if filehash(manifest)!=MANIFEST:raise ValueError('Original diary manifest differs')
    entries={Path(r['path']).name:r for r in read(manifest)['files']}
    sources=[manifest,folder/'SCHEMA.json',folder/'SOURCE.json',folder/'REPORTING_R48.md',
             base/'_handoffs/repo-requests/DC-20261128-DIARY-BINDINGS/RETURN.md',CODES,
             *[Path(m.__file__) for m in (nky,sad,diary,play,regression,intake)]]
    pins={manifest:MANIFEST}
    for name in (*FOLLOWUPS,'question and varable list.xlsx'):
        row=entries[name]; file=(base/row['path']).resolve()
        if file.parent!=(folder/'raw').resolve():raise ValueError('Original member outside the edition')
        pins[file]=row['sha256'];sources.append(file)
    for name in FOLLOWUPS:
        with (folder/'raw'/name).open(encoding='utf-8-sig',newline='') as stream:
            header=next(csv.reader(stream))
        if any(header.count(c)!=1 for c in ['ID',*columns()]):raise ValueError('Missing or repeated diary field')
    book=load_workbook(folder/'raw/question and varable list.xlsx',read_only=True,data_only=True)
    try:
        labels=dict(book['followup variables'].values)
        for group in FEELINGS.values():
            for key,name in group.items():
                if labels[key].rsplit('-',1)[-1].strip().lower()!=name:raise ValueError('Affect label differs')
        for i,label in enumerate(('affiliation','competence','autonomy'),1):
            if label not in labels[f'str.satis_{i}'].lower():raise ValueError('Need label differs')
    finally:book.close()
    return folder,sources,pins


def design(unit):
    card=FORMS[unit]
    _,sources,pins=binding()
    validate_codes(read(CODES))
    return dict(inputs=sources,expected=pins,cap=11000 if card=='SAD1' else 4500,peak=.65,
                source='Yan, Monge and Berenbaum, seven deidentified OSF follow-ups (CC BY 4.0)')


def validate_codes(spec):
    if not spec.get('evidence') or spec['direction']!='higher is more':
        raise ValueError('Unbound response coding')
    for family in ('affect','satisfaction'):
        data=spec[family]
        lo,hi=data['min'],data['max']
        if not isinstance(lo,int) or not isinstance(hi,int) or not 0<=lo<hi<=100:
            raise ValueError('Invalid bound rating scale')
    return spec


def decode(groups,spec):
    validate_codes(spec)
    frames=[]
    dropped=0
    for day,frame in groups:
        frame=frame.copy()
        keys=frame.ID.astype('string').str.strip()
        remove=keys.isna()|keys.eq('')|keys.duplicated(keep=False)
        dropped+=int(remove.sum())
        frame=frame.loc[~remove].copy()
        frame['id']=keys.loc[~remove]
        frame['ordinal']=day
        for k in columns():
            rule=spec['affect' if k.startswith('emotions.') else 'satisfaction']
            text=frame[k].astype('string').str.strip()
            present=text.notna() & ~text.isin(['',*rule.get('missing',[])])
            values=pd.to_numeric(text.where(present),errors='coerce')
            if (present & (values.isna()|~values.between(rule['min'],rule['max']))).any():
                raise ValueError('Unbound rating in the released file')
            frame[k]=values.astype(float)
        frames.append(frame[['id','ordinal',*columns()]])
    return pd.concat(frames,ignore_index=True),dropped


def fixture():
    row={k:'2' for k in columns()}; one=pd.DataFrame([dict(ID=a,**row) for a in ('a','b','b')])
    rule={'min':1,'max':5,'missing':['NA']}
    spec=dict(affect=rule,satisfaction=rule,evidence='constructed',direction='higher is more')
    f,discard=decode([(1,one),(3,one.copy())],spec)
    assert discard==4 and list(f.ordinal)==[1,3] and list(f.id)==['a','a']
    other=one.copy();other.loc[0,columns()[0]]='missing-unbound'
    try:decode([(1,other)],spec)
    except ValueError:pass
    else:raise ValueError('Unknown code was admitted')
    return dict(missing_occasion_preserved=True,duplicate_id_occasion_excluded=True,unknown_code_refuses=True,
                needs=nky.fixture(),steady=sad.fixture())


def run(unit,directory,mode):
    folder,_,_=binding()
    groups=((day,pd.read_csv(folder/'raw'/name,encoding='utf-8-sig',dtype='string',keep_default_na=False,
                             usecols=['ID',*columns()])) for day,name in enumerate(FOLLOWUPS,1))
    frame,lost=decode(groups,read(CODES))
    member='bwr2a'
    card=FORMS[unit]
    output=dict(member=member,excluded_key_records=lost,people=int(frame.id.nunique()),
                clock='Numbered scheduled daily occasions; actual calendar dates unavailable.')
    if card=='NKY1':
        # Register this source's immutable schema in the private worker process.
        if diary.NEEDS.setdefault(member,NEEDS)!=NEEDS:raise ValueError('Conflicting need schema')
        output['outcomes']={k:dict(feeling_family=family,**nky.analyze(frame,member,k,False,20261199))
                            for family,fields in FEELINGS.items() for k in fields}
    else:
        pairs=[]
        roster=pd.Index(sorted(frame.id.unique()))
        for family,spec in NEEDS.items():
            for need,sign in spec.items():
                for y in FEELINGS['sadness']:
                    days=sad.daily(frame,need,y,sign,1)
                    fit=sad.estimates(days,roster,20261199,1,False)
                    pairs.append(dict(family=family,need=need,feeling=y,**fit))
        output.update(pairs=pairs,scheduled_occasion_description=True)
    freeze(directory/(mode+'_'+card+'.json'),output)


def check(unit,directory):
    files=[directory/(k+'_'+FORMS[unit]+'.json') for k in ('execute','verify')]
    if read(files[0])!=read(files[1]):raise ValueError('Supplemental original replay differs')
    return {p.name:filehash(p) for p in files}
