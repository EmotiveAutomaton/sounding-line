"""Week 16 WASH source qualification. Never compare outcomes in this stage.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from . import week16_support as s
from .week16_inventory import SOURCES, safe, locate
from .week15 import require
import numpy as np
import pandas as pd

KEYS=SOURCES['WASH'].split()


def assemble(u,d,token,replay=False):
    return s.bundle(d,token,replay,bind)


def fixture(u):
    a=pd.DataFrame({'id':[1]*12+[2]*10,STATE:[1]*4+[2]*3+[3]*5+[1]*5+[3]*5,'beep_start':range(22)})
    for k in MOTOR:
        a[k]=1
    require(eligible(a).tolist()==[2],'Transitions must not enter stable support')
    return s.fixture(u)


import zipfile
import openpyxl
import pyreadstat

MOTOR='slowness mobility_well walk_well act_problemless cheerful relaxed'.split()
GROUP='N CON PGEN'.split()
ASSAYS='TEST1 TEST2 TEST3 PROG1 PROG2 PROG3'.split()
STATE='parkinson_onoff'


def files():
    return [s.raw(KEYS[i],pat) for i,pat in [(0,'*.tsv'),(0,'*.xlsx'),(1,'*.sav'),(1,'*.syc'),
            (2,'*.csv'),(3,'*.csv'),(4,'*.zip'),(5,'*.tsv'),(6,'*.zip')]]


def inputs(u):
    return s.pinned(KEYS,files()+[s.Path(pyreadstat.__file__)])


def eligible(frame):
    use=frame.dropna(subset=MOTOR+[STATE,'beep_start','id'])
    use=use[use[STATE].isin([1,3])]
    sizes=use.groupby(['id',STATE]).size().unstack(fill_value=0).reindex(columns=[1,3],fill_value=0)
    return sizes.index[sizes.min(axis=1)>=5]


def bind():
    diary,book,sav,syntax,face,disgust,mmash,coffee,taper=files()
    code={str(r[0]):str(r[2]) for sh in openpyxl.load_workbook(book,read_only=True)
          for r in sh.values if len(r)>=3}
    require('1=OFF' in code['sanpar_onoff'] and '3 = ON' in code['sanpar_onoff'] and
            'Yes' in code['sanpar_medic'],'Clinical state labels')
    t=pd.read_csv(diary,sep='\t',usecols=MOTOR+['id','beep_start','beep','day',STATE,'parkinson_medication'])
    rows=s.table('0014',t,'id',MOTOR+['beep_start',STATE,'parkinson_medication'])
    valid=t[MOTOR+['beep_start']].notna().all(axis=1)
    for i in (1,2,3,4):
        rows.append(s.count('0014.state'+str(i),t.id,valid&(t[STATE]==i)))
    rows.append(s.count('0014.five_both',eligible(t)))
    _,meta=pyreadstat.read_sav(str(sav),metadataonly=True)
    text=syntax.read_text(encoding='utf-16').lower()
    labels=meta.variable_value_labels
    identified=(labels.get('CON')=={1:'Amazon',2:'Bridges',3:'Godfather'} and
                'con = 2 then let con$="2 affiliation"' in text and 'con = 3 then let con$="3 power"' in text
                and set(GROUP+ASSAYS)<=set(meta.column_names) and set(labels.get('PGEN',{}))=={1,2})
    if identified:
        a,_=pyreadstat.read_sav(str(sav),usecols=GROUP+ASSAYS)
        require(a.N.is_unique,'Duplicate randomized key')
        rows+=s.table('film',a,'N',['CON']+ASSAYS)
        valid=a[GROUP+ASSAYS].notna().all(axis=1)
        for g in (1,2,3):
            rows.append(s.count('film.complete'+str(g),a.N,valid&(a.CON==g)))
    for name,p,cols in [('face',face,'block date progesterone estradiol testosterone cortisol rating'),
                        ('disgust',disgust,'block date prog estr test cort rating'),
                        ('0017',coffee,'date coffee hr_var hr_mean positive_energy negative_energy occupational_stress')]:
        key='id' if name=='0017' else 'oc_id'
        data=pd.read_csv(p,sep='\t' if key=='id' else ',',usecols=[key]+cols.split())
        rows+=s.table(name,data,key,cols.split())
    with zipfile.ZipFile(mmash) as z:
        members=[s.Path(f) for f in z.namelist() if safe(f) and f.endswith('.csv')]
        for k in sorted({f.name for f in members}):
            rows.append(s.count('MMASH.'+k,[f.parent.name for f in members if f.name==k]))
    with zipfile.ZipFile(taper) as z:
        require(any(safe(x) for x in z.namelist()),'Taper archive missing')
    return dict(rows=rows,sample=int(t.id.nunique()),identified=bool(identified),
        dictionary={} if identified else meta.column_names_to_labels,
        limit='Only stable OFF and ON codes enter support. Medication records intake since the previous beep, without an exact dose time. The single-person series stays private.')
