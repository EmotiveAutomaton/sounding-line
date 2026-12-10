"""Qualify the newly delivered cleaning-game schedule using only the scheduled prompts.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null a level change or session restart can look like a fall in progress. Under the alternative five consecutive well-being ratings from one session have an ordered, comparable rate. Failure direction: conflating menu reports or clocks can introduce a false effect. Verdict bands per arm, exhaustive: count qualified sequences and log each exclusion; withhold the kernel until its own made world qualifies.
"""
from pathlib import Path
from zipfile import ZipFile
import pandas as pd,numpy as np
from runners.stage14.common import read,atomic,filehash
from . import week11_bundle as bundle
KEY=['pid','Time_utc','CurrentSessionLength','CurrentJobName','LevelProgressionAmount','LastStudyPromptType','response']
def root():return Path(read(bundle.gear.REPO/'.agent-state/data_collection_root.json')['root'])/'open/powerwash-simulator-research'
def design(unit):
    if unit!='GEN3-pws-bind':raise ValueError(unit)
    d=root();inputs=[d/z for z in ('SCHEMA.json','SOURCE.json','MANIFEST.json','LICENCE.md','REPORTING_R48.md','raw/codebook.xlsx','raw/data.zip')]
    return dict(inputs=inputs,expected={inputs[-1]:'1b4d1f7daf61548d9f40b9b0b6ac9fe3e44ed0dff5d0d496fc002d08ac3aec41'},operations=['execute'],cap=1200,peak=1.5,source='PowerWash Simulator, Vuorre and colleagues, CC0 1.0. Only scheduled prompts are bound.')
def ordered(f):
    f=f.copy();f['clock']=pd.to_datetime(f.Time_utc,utc=True,format='mixed',errors='coerce')
    for col in ('CurrentSessionLength','LevelProgressionAmount','response'):f[col]=pd.to_numeric(f[col],errors='coerce')
    f=f.sort_values(['pid','clock'],kind='stable')
    # A session age rounded to a minute resolves the launch only up to one minute.
    # A changed mission or a clock discrepancy beyond the combined rounding error breaks the chain.
    groups=f.groupby('pid',sort=False);elapsed=groups.clock.diff().dt.total_seconds().div(60);age=groups.CurrentSessionLength.diff()
    valid=f[KEY].notna().all(axis=1)&f.clock.notna()&f.CurrentSessionLength.ge(0)
    badtime=f.duplicated(['pid','clock'],keep=False)
    prior_valid=valid.groupby(f.pid).shift(fill_value=False)&~badtime.groupby(f.pid).shift(fill_value=True)
    delta=groups.LevelProgressionAmount.diff()
    ok=valid & prior_valid & ~badtime & elapsed.gt(0)&age.ge(0)&age.sub(elapsed).abs().le(1)&f.CurrentJobName.eq(groups.CurrentJobName.shift())&delta.ge(0)
    f['series']=(~ok).groupby(f.pid).cumsum();f['rate']=delta.div(elapsed).where(ok)
    return f
def fixture():
    x=pd.DataFrame(dict(pid=[1]*9,Time_utc=pd.date_range('2026-01-01',periods=9,freq='2min'),CurrentSessionLength=[0,2,4,6,8,10,12,0,2],CurrentJobName=['a']*9,LevelProgressionAmount=[0,2,4,6,8,10,12,1,3],LastStudyPromptType=['Wellbeing']*9,response=[2]*9))
    q=ordered(x);assert q.rate.notna().sum()==7 and pd.isna(q.rate.iloc[7]) and q.series.nunique()==2
    return dict(restart_breaks_rate=True,known_rate_recovered=bool(q.rate.dropna().eq(1).all()))
def run(unit,d,mode):
    if mode!='execute' or unit!='GEN3-pws-bind':raise ValueError(unit)
    with ZipFile(root()/'raw/data.zip') as z:
        with z.open('data/study_prompt_answered.csv') as f:q=pd.read_csv(f,usecols=KEY,low_memory=False)
    types=['Wellbeing','Enjoyment','Focus','Autonomy','Competence','Immersion']
    if not q.LastStudyPromptType.dropna().isin(types).all():raise ValueError('Unbound prompt type')
    a=ordered(q);v=a[a.LastStudyPromptType.eq('Wellbeing')&a.rate.notna()];cnt=v.groupby(['pid','series']).size();eligible=cnt[cnt>=5]
    atomic(d/'execute_SUMMARY.json',dict(unit=unit,prompt_rows=len(q),people=int(q.pid.nunique()),six_types={k:int(q.LastStudyPromptType.eq(k).sum()) for k in types},wellbeing_with_rate=len(v),people_with_five=int(eligible.index.get_level_values('pid').nunique()),qualified_segments=len(eligible),decision='Only the scheduled Wellbeing item is the registered rating. The rate is nonnegative within one job and compatible launch clock. Five observed well-being/rate pairs in a segment are required. Voluntary menu reports are excluded.',limit='The server clock includes receipt delays. Whole-minute play age includes menus, and a change of job or ambiguous timing breaks a sequence.'))
def check(unit,d):
    p=d/'execute_SUMMARY.json';assert read(p)['unit']==unit
    return {p.name:filehash(p)}
