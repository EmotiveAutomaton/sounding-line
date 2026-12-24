"""Frozen item definitions and test fixtures shared by two independent diary readers.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from pathlib import Path
import pandas as pd
import numpy as np
from runners.stage14.common import filehash,read
from tools import week17_nonfung_keys as key
from . import week17 as w,week17_gate as gate,week17_bind as bind
from .week15 import require

COLUMNS={
 'prompt':('id day created_esm interaction type_activity int_angry int_sad status_criticised status_upstaged '
           'status_ignored int_lonely int_excluded int_pleasure int_relaxed occup_pleasure occup_relaxed '
           'occup_angry occup_sad occup_success beh_criticism beh_unfriendly beh_reserved beh_help comfort status_respected').split(),
 'day':('id day date had_stress affective_valence needs_competence_satisfied needs_competence_frustrated '
        'needs_relatedness_satisfied needs_relatedness_frustrated gaming_progress how_stressful_argument '
        'how_stressful_discrimination how_stressful_friend_rel how_stressful_health how_stressful_home_issue '
        'how_stressful_other how_stressful_work_school').split(),
 'need':['id','day']+[f'{a}{i}' for a in ('pa','na') for i in range(1,6)]+[
         f'{a}_{j}_{i}_dd' for a in ('rel','com') for j in ('sat','dis') for i in range(1,4)],
 'couple':'id couple trial angr down nerv hassle_a MoNA MOclose speak'.split()}
SEED={'prompt':175701,'day':177501,'need':171102,'couple':170100}
STRESS=[v for v in COLUMNS['day'] if v.startswith('how_stressful_')]
CONTROL=w.STATE/'hassles-disposition.json'


def inputs(u):
    proof=read(CONTROL)
    require(proof['operator']==filehash(w.REPO/'tools/week17_hassles.py') and
            proof['original']==filehash(key.LOG) and read(key.LOG)['operator']==filehash(Path(key.__file__)),
            'Diary or instrument review changed')
    directory=bind.BASE/'_handoffs/repo-requests/DC-20261223-W17-HASSLES'
    for name,sha in proof['handoff'].items():
        require(Path(name).name==name and filehash(directory/name)==sha,'Changed instrument decision')
    dictionary=bind.one('neubauer-need-diary-ewhvs','data dictionary.docx')
    source=read(bind.folder('neubauer-need-diary-ewhvs')/'SOURCE.json')
    require(any((bind.BASE/r['path']).resolve()==dictionary.resolve() and filehash(dictionary)==r['sha256']
                for r in source['local_files']),'Dictionary changed')
    return [Path(__file__),Path(gate.__file__),*gate.protocol(),Path(bind.__file__),Path(key.__file__),
        w.REPO/'tools/week17_pairs.py',w.REPO/'tools/week17_nonfung_check.py',w.REPO/'tools/week17_hassles.py',w.DESIGN/'NONFUNG_KEYS.md',
        key.LOG,CONTROL,directory/'EVIDENCE.json',*key.inventory().values(),
        bind.one('neubauer-need-diary-ewhvs','data dictionary.docx'),bind.folder('openesm-0057')/'DOCUMENTED_METADATA.json']


def fake(seed=1757):
    r=np.random.default_rng(seed)
    frames={}
    for name,cols in COLUMNS.items():
        people=80
        days=48
        person=np.repeat(np.arange(people),days)
        seq=np.tile(np.arange(days),people)
        d=pd.DataFrame({c:r.normal(size=len(person))+3 for c in cols})
        d['id']=person.astype(str)
        if name=='prompt':
            d['day']=seq//8
            d['created_esm']=pd.to_datetime(seq*3600,unit='s',utc=True)
            d.loc[seq==2,'created_esm']=pd.to_datetime(3600,unit='s',utc=True)
            d['interaction']=np.where(seq%4==2,2,1)
            d['type_activity']=1
            hit=(d.status_criticised+d.status_upstaged)/2-(d.status_ignored+d.int_lonely+d.int_excluded)/3
            d['occup_angry']=d.occup_sad+1.7*np.roll(hit,1)+.1*r.normal(size=len(person))
        elif name=='couple':
            d['couple']=(person//2).astype(str)
            d['trial']=seq+1+(seq>=10)
            d['hassle_a']=(seq%3>0).astype(int)
            d['speak']=(d.speak>3).astype(int)
        else:
            d['day']=seq+1+(seq>=11)
            if name=='day':
                d['date']=pd.to_datetime(seq*86400,unit='s',utc=True)
                d['had_stress']=np.where(seq%2==0,'Yes','No')
                d.loc[seq%2!=0,STRESS]=np.nan
                d.loc[seq%5==0,'gaming_progress']=np.nan
        frames[name]=d.sample(frac=1,random_state=seed).reset_index(drop=True)
    return frames
