"""LD and LE physical column contract. Read identity, schedule and observation masks only.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
from pathlib import Path
import os
import tempfile
from collections import Counter
from zipfile import ZipFile
from contextlib import contextmanager
import re

import pandas as pd
import pyreadstat
from runners.stage14.common import filehash,freeze,read,REPO
from . import week17_addendum as a
from .week15 import require,digest

ROOT=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])/'open'
CROWD=REPO/'corpora/store/external/week5/crowd_envent.zip'
CROWD_HASH='61c22527795669a0556df8d7441d3a7bf13ef8b2266b0433881645e92bf885e6'
MEMBER='corpus/crowd-enVent_generation.tsv'
A='0057 0056 isear 0073 couples crowd film'.split()
B='0075 neubauer 0063 0076 0057'.split()
SLUG=dict(isear='isear',couples='couples-daily-hassles',neubauer='neubauer-need-diary-ewhvs',
          film='emo-film-annotations',crowd='repository-crowd-envent')
COMMON=('id day beep created_esm interaction communication no_interactionpartner int_pleasure int_activity '
        'int_relaxed status_criticised status_upstaged status_ignored status_sidelined status_respected '
        'status_admired int_angry int_sad int_ashamed beh_criticism beh_unfriendly beh_leadership int_success '
        'beh_selfesteem beh_reserved beh_uninvolved motivated concentrated').split()
ISEAR='PLEA INTS ERGO TROPHO SELF PLAN FAIR RELA COPE MOVE EXP10 EXP2 VERBAL CON'.split()
MAP={(f'{k}_{i}' if k in ['TROPHO','VERBAL'] else f'{k}{i}_1'):f'{k}{i}' for i in range(1,8) for k in ISEAR}
COLS={
 '0057':COMMON+'beh_help int_excluded int_lonely comfort occup_pleasure occup_activity occup_relaxed done overwhelmed occup_success'.split(),
 '0056':COMMON,
 '0073':('id day beep affect_grid_x affect_grid_y out_of_control behavior_control_difficulty emotions_out_of_control '
         'task_difficulty ashamed_emotion weak_emotion guilty_emotion negative_event impulse_contact_emotion_regulation '
         'seek_contact_affect impulse_self_regulation').split(),
 'couples':'couple id trial hassle_a imp angr down disa nerv MoNA prevC speak listen MOclose'.split(),
 'crowd':('prolific_id emotion unpleasantness pleasantness urgency effort self_control other_control chance_control '
          'standards not_consider').split(),
 'film':('PleasantSelf Alert Heartrate Urgency Controlled Strong Tackle Command Oppose Support Care Stop Undo Anger '
         'Sad Fear Guilt').split(),
 'isear':['ID','SUBJ','COUNTRY',*MAP],
 '0075':'id day date affective_valence sleep_quality day_type'.split()+
        [f'needs_{v}_{t}' for v in ['competence','relatedness','autonomy'] for t in ['satisfied','frustrated']],
 'neubauer':['id','day']+[f'{k}{i}' for k in ('pa','na') for i in range(1,6)]+[
             f'{k}_{e}_{i}_dd' for k in ['com','rel','aut'] for e in ['dis','sat'] for i in range(1,4)],
 '0063':('id day beep datetime missing_beep good_at_this doubt appreciated part_of_company misunderstood happy '
         'satisfied down energetic tired chose_doing feels_like_obligation goal_pursuit social_company').split(),
 '0076':('id day beep start_time problem_progress productive interaction_pleasant pa energy fidgety time_available').split()
}
KEYS={'isear':['ID','COUNTRY','SUBJ'],'crowd':['prolific_id'],'couples':['couple','id','trial']}


def check(header,columns):
    counts=Counter(header)
    bad=[k for k in columns if counts[k]!=1]
    require(not bad and len(columns)==len(set(columns)),f'Field mismatch {bad}')
    return len(columns)


def names(u):
    return A if u=='W17-NONFUNG-3-bind' else B


def folder(s):
    return ROOT/SLUG.get(s,'openesm-'+s)


def files(s):
    if s=='crowd':
        return [CROWD]
    meta=read(folder(s)/'SOURCE.json')
    require(meta['class'] in ('open-clean','open-tests-only') and meta['status']=='held','Source gate')
    raw=folder(s)/'raw'
    pat={'neubauer':'data study 2.dat','couples':'ESM data_disclosing daily hassles.sav',
         'isear':'ISEAR SPSS Databank.zip','film':'participants.tsv'}.get(s,'*_ts.tsv')
    out=list(raw.glob(pat))
    require(len(out)==1,'Source cardinality '+s)
    if s=='isear':
        out.append(raw/'ISEAR Questionnaire & Codebook.doc')
    if s=='film':
        out+=sorted((raw/'derivatives').glob('Annot_*_stim.json'))
        require(len(out)>1,'No film sidecars')
    return out


def inputs(u):
    return [v for s in names(u) for v in [folder(s)/'SOURCE.json',*files(s)]]


def validate(s):
    meta=read(folder(s)/'SOURCE.json')
    if s=='crowd':
        require(filehash(CROWD)==CROWD_HASH,'IN-source changed')
        return
    pins={k['path']:k for k in meta['local_files']}
    for path in files(s):
        spec=pins[path.relative_to(ROOT.parent).as_posix()]
        require(path.stat().st_size==spec['bytes'] and filehash(path)==spec['sha256'],'Changed source '+s)


@contextmanager
def sav(s):
    if s=='couples':
        yield str(files(s)[0])
    else:
        with tempfile.TemporaryDirectory(dir=a.STATE) as td,ZipFile(files(s)[0]) as z:
            f=Path(td)/'file.sav'
            f.write_bytes(z.read('ISEAR SPSS Databank.sav'))
            yield str(f)


def table(s):
    cols=COLS[s]
    if s in ('isear','couples'):
        with sav(s) as p:
            _,m=pyreadstat.read_sav(p,metadataonly=True)
            check(m.column_names,cols)
            if s=='isear':
                for i in range(1,8):
                    labels=m.variable_value_labels[f'COPE{i}_1']
                    require(labels[5]=='POS INFLUENCE' and labels[1]=='POWERLESS' and labels[2]=='ESCAPE','Coping map')
                    require(m.variable_value_labels[f'MOVE{i}_1'][1]=='APPROACH','Direction mismatch')
            x=pyreadstat.read_sav(p,usecols=cols)[0]
    elif s=='crowd':
        with ZipFile(CROWD) as z:
            check(z.open(MEMBER).readline().decode('utf-8-sig').strip().split('\t'),cols)
            x=pd.read_table(z.open(MEMBER),usecols=cols)
    else:
        p=files(s)[0]
        with p.open(encoding='utf-8-sig') as f:
            check([v.strip('"') for v in f.readline().strip().split('\t')],cols)
        x=pd.read_table(p,usecols=cols,na_values=['NA','NaN','-999','-9999'])
    check(list(x),cols)
    return x[cols]


def film():
    fileset=files('film')
    tag=read(folder('film')/'SOURCE.json')
    for p in fileset[1:]:
        check(read(p)['Columns'],COLS['film'])
    check(pd.read_table(fileset[0],nrows=0).columns,['participant_id'])
    raters=pd.read_table(fileset[0],usecols=['participant_id']).participant_id
    design={}
    for row in tag['local_files']:
        m=re.search(r'/([^/]+)/beh/[^/]+_task-([^_]+)_recording-([^_]+)_stim.tsv.gz$',row['path'])
        if m:
            r,f,k=m.groups()
            design.setdefault((r,f),set()).add(k)
    check(set.union(*design.values()),COLS['film'])
    n=raters.nunique()
    require(n>=11 and len(design)>0,'Film coverage')
    return dict(source='film',records=len(design),groups=int(n),fields=len(COLS['film']),
                films=len(fileset)-1,complete_item_sets=sum(set(COLS['film'])<=v for v in design.values()),
                mode='Rater by film coverage from intake metadata. No pooled curve substituted.'),[]


def bind(s):
    validate(s)
    if s=='film':
        return film()
    x=table(s)
    key=KEYS.get(s,['id'])
    who=key if s=='isear' else key[:1]
    keep=x[who].notna().all(axis=1)
    if s=='isear':
        keep &= ~x.duplicated(who,keep=False)
    sizes=x.loc[keep].groupby(who).size().to_list()
    if s=='isear':
        sizes=[7]*len(sizes)
    require(len(sizes)>=11,'Insufficient clusters '+s)
    row=dict(source=s,records=len(x),groups=len(sizes),fields=len(COLS[s]),
             usable_records=int(keep.sum()),mode='Respondent')
    if s=='isear':
        row.update(mode='Unique country and respondent. Seven episode slots. SPSS 5 positive, 1 powerless.',
                   countries=int(x.COUNTRY.nunique()))
    if s=='couples':
        row.update(mode='Couple',people=int(x[['couple','id']].drop_duplicates().shape[0]))
    if 'beep' in x:
        row.update(clock_nonmissing=int(x.beep.notna().sum()))
    if s in ('0056','0057'):
        row.update(timestamps=int(x.created_esm.notna().sum()))
    if s=='0076':
        row.update(joint_support=int(x[['interaction_pleasant','problem_progress','productive']].notna().all(axis=1).sum()))
    return row,sorted(map(int,sizes))


def fixture(u):
    for cols in COLS.values():
        check(cols,cols)
        for header in (cols[1:],cols+cols[:1]):
            try:
                check(header,cols)
            except (ValueError,RuntimeError,AssertionError):
                continue
            raise AssertionError('Bad header accepted')
    require(len(MAP)==98 and len(set(MAP.values()))==98,'Wide names')
    return dict(sources=len(names(u)),strict=True,aliases=len(MAP),missing_and_duplicate_rejected=True)


def assemble(u,d,token,replay=False):
    rows=[]
    for s in names(u):
        path=d/f'cell-{s}.json'
        if not replay:
            row,sizes=bind(s)
            freeze(path,dict(token=token,shape=Counter(map(str,sizes)),record=row,check=digest(row)))
        raw=read(path)
        require(raw['token']==token and raw['check']==digest(raw['record']) and raw['record']['source']==s,'Replay')
        rows.append(raw['record'])
    return dict(unit=u,sample=len(rows),rows=rows,limit='Fields and coverage only. No human outcome comparisons.')
