"""Week 14 section 6, source and day-count checks without an outcome fit.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2 to 5.
Gates, null/alternative/direction: under the null and under the alternative
both calendar implementations must agree with the same frozen binding.
Failure direction: under the null, counting across a missing day creates
a false positive by placing support above its true value. Under the
alternative, dropping a complete repeat before checking the two fields
causes a false negative by pushing the count below its true value.
A positive error always inflates support. A negative error hides coverage.
Verdict bands per arm, exhaustive: exact agreement is a source check only.
A changed input, nonintegral day, invalid level or mismatch holds that source.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import read
from .week14 import REPO, DESIGN, require, report
from . import week11_topup_lattice as lattice
from . import week11_topup_diary as diary

BIND = lattice.gear.ROOT/'T52-list/execute_SUMMARY.json'
META = {'0039':'9229f614ad80e600b24c87586868faf67dacf9e9cc75b435d57c55e5d00967ee',
        '0072':'0086a6bb082826acf4e5b14e7c20775059c2edb281a51854a0544cc259339dbb'}
RAW_PINS = {'0039':'e5881d535fc47e02c6d13ac658152e99465892ea84f2ee935f6f5346bfc6ed75',
            '0072':'767cc1edcdfdf48b799499f07f02a1d3e3978dc10148c20f530e3b126afc284e'}
FIELDS = {'0039':('loneliness','depressed',0,10,424,12932),
          '0072':('connected','parent_happy',1,7,272,2195)}


def inputs(u):
    k = u[-4:]
    path = lattice.diary.diary(k)
    src = diary.edition(path)
    require(src[path] == RAW_PINS[k], 'T52 edition')
    return {**src, path.parents[1]/'DOCUMENTED_METADATA.json': META[k],
            BIND:'71928a8159891f1b209468244d4e68c3c395c319e89a82104bd76542b0c23a0e',
            Path(lattice.__file__):None, Path(lattice.diary.__file__):None,
            Path(lattice.gear.__file__):None, Path(diary.__file__):None,
            DESIGN/'DAILY_CLOCKS.md':None, REPO/'tools/week14_calendars.py':None,
            REPO/'tools/week14_policy_block.py':None, REPO/'tools/week14_two_block.py':None,
            REPO/'tools/week14_look_block.py':None, REPO/'tools/week14_checks.py':None,
            REPO/'tools/week14_verification.py':None, REPO/'tools/week14_transport.py':None,
            REPO/'tools/week14_scaled.py':None, REPO/'tools/week14_next.py':None}


def count(frame, code):
    a,b,lo,hi,_,_ = FIELDS[code]
    keys = frame.dropna(subset=['id','day'])
    require(keys.day.mod(1).eq(0).all(), 'Invalid day')
    for col in (a,b):
        require(keys[col].dropna().between(lo,hi).all(), 'Invalid rating')
    first = keys.dropna(subset=[a])
    both = first.dropna(subset=[b])
    days = both[['id','day']].drop_duplicates().sort_values(['id','day'])
    require(len(days)>0, 'No days')
    cut = days.id.ne(days.id.shift()) | days.day.diff().ne(1)
    spans = days.groupby(cut.cumsum()).size().to_numpy()
    pairs = np.maximum(spans[:,None]-np.arange(1,8),0).sum(axis=0)
    audit = np.zeros(7,dtype=int)
    ends = np.zeros(7,dtype=int)
    people = np.zeros(7,dtype=int)
    for _,group in days.groupby('id'):
        available = set(map(int,group.day))
        starts = available.copy()
        for j in range(7):
            shifted = {t-j-1 for t in available}
            ends[j] += len(available & shifted)
            starts = starts & shifted
            audit[j] += len(starts)
            people[j] += bool(starts)
    require(np.array_equal(audit,pairs) and (ends>=pairs).all(), 'Calendar disagreement')
    return dict(rows=len(frame),keys=len(keys),first=len(first),both=len(both),days=len(days),
                people=int(days.id.nunique()),runs=len(spans),seen=people.tolist(),
                pairs=pairs.tolist(),broken=(ends-pairs).tolist())


def fixture(u):
    k = u[-4:]
    a,b,lo,hi,_,_ = FIELDS[k]
    f = pd.DataFrame({'id':['X']*19+['Y']*2,
                      'day':[*range(8),*range(9,17),5,8,8,17,18],a:lo,b:hi})
    f.loc[17,a] = np.nan
    f.loc[18,b] = np.nan
    z = count(f.sample(frac=1,random_state=0),k)
    require(z['days']==18 and z['both']==19 and z['pairs']==[15,12,10,8,6,4,2]
            and z['seen'][-1]==1 and z['broken'][1]==1,'Split or repeated days')
    for col,value in [('day',1.5),(a,lo-1),(b,hi+1)]:
        bad = f.copy()
        bad[col] = bad[col].astype(float)
        bad.loc[0,col] = value
        try:
            count(bad,k)
        except ValueError:
            continue
        raise ValueError('Invalid day or answer accepted')
    return dict(calendar=True,split_pair_excluded=True,duplicate=True,invalid_rejected=True)


def run(u,d):
    k = u[-4:]
    a,b,_,_,n,m = FIELDS[k]
    prior = read(BIND)['cells'][k]
    book = read(lattice.diary.diary(k).parents[1]/'DOCUMENTED_METADATA.json')
    names = {x['name']:x['assessment_type'] for x in book['features'] if x['name'] in ('day',a,b)}
    require(names==dict.fromkeys(('day',a,b),'Daily') and prior['decision']=='eligible'
            and (prior['need'],prior['feeling'])==(a,b)==lattice.PAIRS[k], 'Item mapping')
    z = count(lattice.diary.get(k,['id','day',a,b]),k)
    require((z['days'],z['people'],z['seen'][-1],z['pairs'][-1])==
            (prior['observed_person_days'],prior['people'],prior['people_with_window'],prior['windows'])
            and (z['seen'][-1],z['pairs'][-1])==(n,m), 'T52 support mismatch')
    rows = [[label,z[key],unit] for key,label,unit in (
        ('rows','Released rows','rows'),('keys','Known person and day','rows'),
        ('first','Also observed first item','rows'),('both','Both items on one row','rows'),
        ('days','Distinct complete days','person-days'),('people','People with complete days','people'),
        ('runs','Unbroken runs including single days','runs'))]
    for j in range(7):
        label = 'Lag '+str(j+1)+' days'
        rows.extend([[label+' uninterrupted pairs',z['pairs'][j],'pairs'],
                     [label+' contributing people',z['seen'][j],'people'],
                     [label+' excluded across gaps',z['broken'][j],'pairs']])
    rows.append(['Four through seven days combined',sum(z['pairs'][3:]),'pairs'])
    return report('Which daily intervals can be reconstructed in diary '+k+'?',
                  'Class P OpenESM '+k+', previously released T52 daily roster. '+a+' and '+b+'.',
                  'Require both answers on one record, then collapse person-days. Check consecutive run counts by exact day membership and reconcile eight-day support with T52.',
                  rows,'Calendar coverage only. No separate consent, form route, creation, submission, overlap or event-time clock. No recovery or reference-item inference.',
                  headline='Lag 7 days uninterrupted pairs')
