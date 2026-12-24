"""Social play diary schemas and invented-data controls. No person data in a return.DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week17_bind as bb,week17 as w,week17_gate as g

IDS=('0076','0057','0075')
SCHEMAS={
 '0076':'id day beep start_time interaction_playful interaction_pleasant interaction_meaningful want_other_people self_esteem productive',
 '0057':'id day created_esm fun occup_success occup_pleasure',
 '0075':'id day date played24hr gaming_progress gaming_relationships gaming_toxic needs_competence_satisfied needs_relatedness_satisfied needs_relatedness_frustrated affective_valence'}
CLOCKS=dict(zip(IDS,('start_time','created_esm','date')))
SEEDS=dict(zip(IDS,(170276,170257,170275)))


def path(k):
    return bb.one('openesm-'+k,'*_ts.tsv')


def inputs():
    return g.protocol()+[w.REPO/'tools/week17_pairs.py',Path(__file__),Path(bb.__file__),Path(g.__file__),w.DESIGN/'PLAY.md',
            w.STATE/'verified-clock-keys.json',*[path(k) for k in IDS]]


def artificial(k,seed=81,n=96):
    m=48
    r=np.random.default_rng(seed)
    i=np.repeat(np.arange(n),m)
    tick=np.tile(np.arange(m),n)
    a,b,c,d,e,f,h,j=r.normal(size=(8,n*m))
    t=pd.DataFrame(dict(id=i.astype(str),day=tick//6+1,beep=tick%6+1))
    t[CLOCKS[k]]=pd.to_datetime((tick*3600 if k!='0075' else tick*86400)+1800000000,unit='s',utc=True)
    if k=='0076':
        t['interaction_playful']=a
        t['interaction_pleasant']=b
        t['want_other_people']=c+.9*np.roll(a,1)
        t['self_esteem']=np.where(tick%6==3,d+.8*np.roll(a,1),np.nan)
        t['productive']=np.where(tick%6==2,e+.8*np.roll(a,1),np.nan)
        t['interaction_meaningful']=b+c-a*t.want_other_people+.5*f
        t.loc[tick==12,'start_time']=pd.NaT
    if k=='0057':
        t['fun']=a
        t['occup_success']=np.roll(a,1)+c
        t['occup_pleasure']=b
        t.loc[tick==12,'fun']=np.nan
        t.loc[tick==3,'created_esm']=t.loc[tick==4,'created_esm'].iloc[0]
    if k=='0075':
        t['day']=tick+1+(tick>=25).astype(int)
        t['played24hr']=np.where(tick%2==0,'Yes','No')
        t['gaming_progress']=a
        t['gaming_relationships']=c
        t['gaming_toxic']=d
        t['affective_valence']=b
        t['needs_competence_satisfied']=np.roll(a,1)+e
        t['needs_relatedness_satisfied']=np.roll(c-d,1)+f
        t['needs_relatedness_frustrated']=h
    return t[SCHEMAS[k].split()].sample(frac=1,random_state=seed).reset_index(drop=True)
