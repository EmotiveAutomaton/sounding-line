"""Recheck the corrected twelve-diary atlas and replay its previously unread conflict cell.

DESIGN CHECK (2026-12-13). Lessons read: LESSONS sections 3 through 5.
Gates, null/alternative/direction: the null of exchangeability puts the observed slope within the chance band about 95% of the time. Under the alternative a positive slope can exceed its upper end. Reversing the association, dropping voids or counting previously examined diaries could falsely favor retention. Hash, support and replay disagreements are engineering failures.
Verdict bands per arm, exhaustive: a point below, inside or above its pointwise reference is reported in that position. With no matched null simulation none qualifies as kept; the audit is could not say. An undefined cell has no comparison. An unrelated event within a person produces a
chance reference around zero. An association can exceed it. Check the exact
original permutation bank, including incomplete fits and all planned cells.
The original result concerns one previously unread diary. Without an applicable
source-sized null simulation it cannot be retained as a passed audit.
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import filehash, read
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

UNIT='TAUD-S15-W7-ATL-DIARIES'
PUB=audit.STAGE/'WEEK7'
RAW=audit.ROOT.parent/'drive-week7-20261122'
HIST=audit.REPO/'.agent-state/drive-20261115/week7-phase1'
ORIG=PUB/'ATL_DIARY_ATLAS_20261123.json'
COR=PUB/'ATL_0003_EVENT_SCOPE_CORRECTION.json'
HEAL=PUB/'ATL_0060_FLOOR_CORRECTION_20261123.json'
MEMBERS='0003 0042 0043 0044 0056 0057 0060 0063 0070 0072 0073 0076'.split()
KEY='argument_stress/irritated'


def directory(m):
    if m=='0060 correction':return RAW/'ATL-floor-heal1-0060-20261123'
    kind='status' if m in ('0056','0057') else 'extended'
    return RAW/f'ATL-{kind}-{m}-20261123'


def table(kind):
    return COR.with_name(COR.stem+'_'+kind+'.csv')


def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def yard(m,values):
    if m=='0003':values={k:v for k,v in values.items() if k.split('/')[0] not in ('study_time','sleep_duration')}
    n=len(values); comparable=outside=0
    for x in values.values():
        if x['status']!='measured' or m=='0070':continue
        ref=x['free_shuffle']
        if ref['interval'] is None:continue
        if ref['valid']!=200:raise ValueError('A defined interval lacks 200 valid shuffles')
        lo,hi=ref['interval']
        if not np.isfinite([lo,hi,x['point']]).all() or hi<lo:raise ValueError('Invalid saved reference')
        comparable+=1;outside+=int(not lo<=x['point']<=hi)
    return [n,comparable,outside]


def fixture():
    def measured(v):return dict(status='measured',point=v,free_shuffle=dict(interval=[-1,1],valid=200))
    cells={'event/f':measured(2),'event/g':measured(1),'event/h':dict(status='void'),'study_time/f':measured(2)}
    if yard('0003',cells)!=[3,2,1] or yard('0070',cells)!=[4,0,0]:raise ValueError('Scope or endpoint fixture')
    try:yard('0042',{'a/f':dict(status='measured',point=1,free_shuffle=dict(interval=[0,1],valid=199))})
    except ValueError:pass
    else:raise ValueError('Incomplete bank accepted')


def design(u):
    if u!=UNIT:raise ValueError(u)
    fixture()
    expected={ORIG:'695e21d7502d4218f20a7a488d4e41fe165cc2dc6287f8ee4abdc38817756285',
              COR:'614275d1d7e4d37c5d6ef4249832d788091d893475045a779b8474f4110dc695',
              HEAL:'43bbdfa25cbb227d22ba5aa9e70791f3a4fd8a6167fc20c186fd2d6baf5e64c2',audit.INPUT:audit.SHA}
    atlas=read(ORIG);c=read(COR)
    if set(atlas['inputs'])!=set(MEMBERS)|{'0060 correction'} or c['original']!=expected[ORIG]:raise ValueError('Historical roster')
    for kind,digest in c['replacements'].items():expected[table(kind)]=digest
    for m,digest in atlas['inputs'].items():
        folder=directory(m)
        receipt=HEAL if m=='0060 correction' else PUB/f'ATL_{m}_UNIT_20261123.json'
        v=read(receipt);terminal=read(folder/'COMPLETE.json')
        if digest!=v['result_sha256'] or digest!=terminal['result_sha256'] or not terminal['fresh_replay']:raise ValueError('Historical replay '+m)
        expected[folder/'COMPLETE.json']=v['terminal_sha256']
        expected[folder/'verify_INTERNAL.json']=digest
    review=directory('0003')/'LOCAL_REVIEW.json'
    expected[review]=read(directory('0003')/'COMPLETE.json')['review']
    use={'0003_hawks_ts.tsv','0003.json','atl_other.py','atl_status.py','cal_shuffle.py','week7_status_v1.py'}
    old={Path(k):v for k,v in read(review)['pins'].items() if Path(k).name in use}
    if {p.name for p in old}!=use:raise ValueError('Source or operator pin missing')
    expected.update(old)
    return dict(source='Corrected Week 7 twelve-diary atlas, source-pinned 0003 conflict and irritation replay',
                operations=['execute'],peak=.8,cap=7200,requires=['TAUD-class'],
                inputs=[Path(__file__),Path(audit.__file__),Path(worlds.__file__),audit.REPO/'runners/drive/cards/week6_lattice_diary_v1.py',*expected],expected=expected)


def run(u,d):
    if u!=UNIT:raise ValueError(u)
    fixture()
    controls={r['member']:r for r in rows(table('shuffle'))}
    if set(controls)!=set(MEMBERS):raise ValueError('Corrected public roster')
    coverage=[]
    for m in MEMBERS:
        vals=read(directory(m)/'verify_INTERNAL.json')
        if m=='0060':
            fix=read(directory('0060 correction')/'verify_INTERNAL.json')
            if len(fix)!=26 or set(fix)-vals.keys():raise ValueError('Loneliness correction scope')
            vals.update(fix)
        counts=yard(m,vals)
        if counts!=[int(controls[m][k]) for k in ('planned','comparable','outside')]:raise ValueError('Archive coverage '+m)
        coverage.append(dict(member=m,planned=counts[0],comparable=counts[1],outside=counts[2]))
    candidates=[r for r in rows(table('members')) if r['event']=='conflict' and r['feeling']=='RAGE' and not r['previous']]
    if len(candidates)!=1 or candidates[0]['member']!='0003' or candidates[0]['eligible_items']!='1':raise ValueError('Unread roster changed')
    sys.path.insert(0,str(HIST))
    import atl_other as orig
    p,digest=orig.source('0003')
    if filehash(p)!=digest:raise ValueError('Original diary differs')
    f=pd.read_csv(p,sep='\t',usecols=['id','day','argument_stress','irritated'],dtype=str,keep_default_na=False)
    f=f[~f.id.isin(['','NA'])].reset_index(drop=True)
    ids=pd.factorize(f.id)[0]
    def numbers(k):
        raw=f[k].replace({'TRUE':'1','FALSE':'0','True':'1','False':'0'})
        v=pd.to_numeric(raw,errors='coerce')
        if (v.isna() & ~raw.isin(['','NA','nan','NaN'])).any():raise ValueError('Unbound '+k)
        return v.to_numpy(float)
    blocks=orig.Blocks(ids);rng=np.random.default_rng(202611231004)
    order=[blocks.indices(rng).astype('int32') for _ in range(200)]
    if any(not np.array_equal(ids[ix],ids) for ix in order):raise ValueError('Permutation crossed a person boundary')
    replay=orig.one(ids,numbers('day'),numbers('argument_stress'),numbers('irritated'),order,202611231103)
    old=read(directory('0003')/'verify_INTERNAL.json')[KEY]
    for key in ('people','prompts','status'):
        if replay[key]!=old[key]:raise ValueError('Replay support differs')
    for key,n in [('free_shuffle',200),('bootstrap',2000)]:
        if replay[key]['valid']!=n or old[key]['valid']!=n or not np.allclose(replay[key]['interval'],old[key]['interval'],atol=1e-10,rtol=0):raise ValueError('Replay distribution differs')
    if not np.allclose(replay['point'],[old['point'],float(candidates[0]['estimate'])],atol=1e-10,rtol=0):raise ValueError('Conflict estimate differs')
    worlds.summary(d,u,coverage=coverage,people=old['people'],prompts=old['prompts'],estimate=old['point'],
        interval=old['bootstrap']['interval'],null95=old['free_shuffle']['interval'],deals=200,reading='could not say',
        limit='One previously unread diary contributed to the conflict and irritation prediction. The within-person reference is pointwise. No matched source-sized null simulation was identified for this atlas. Same-prompt reports do not establish time order.')
