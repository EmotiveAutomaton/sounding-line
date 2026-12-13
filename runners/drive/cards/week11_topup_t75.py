"""Report the three dating comparisons separately by the provider's gender groups.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null the descriptive slopes may
overlap. Under the alternative their within-group estimates can differ.
Failure direction: treating dates as independent people makes precision look
higher than justified. Classify from the rater's own source row and count
distinct contributors again after each complete-case filter.
Verdict bands per arm, exhaustive: descriptive with an interval, withheld
below eleven people, or unestimable. No group comparison receives a verdict.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from . import week9_bundle as band, week8_gat3 as keyed
from . import week11_topup_dating as dating, week11_topup_t72 as warmth
from . import week11_topup_t73 as thirds, week11_topup_t74 as preference
from . import week11_topup_worlds as worlds

FLOOR = 11


def supported(frame):
    return frame.iid.nunique()>=FLOOR and frame.pid.nunique()>=FLOOR


def fixture():
    proof=thirds.fixture()
    fake=pd.DataFrame({'iid':range(11),'pid':range(11)})
    assert supported(fake) and not supported(fake.iloc[:10])
    assert not supported(fake.assign(pid=1))
    return {**proof,'eleven_each_role':True}


def design(unit):
    if unit!='T75':raise ValueError(unit)
    inputs,pins=dating.pins()
    prior=band.materialize()
    return dict(source='Keyed Columbia release, group statistics under amendment HK',
                operations=['execute'],cap=2600,peak=1.5,requires=['T72','T73','T74'],
                inputs=[*inputs,Path(warmth.__file__),Path(thirds.__file__),Path(preference.__file__),
                        Path(band.__file__),*prior,*worlds.provenance('held'),*worlds.provenance('weights')],
                expected={**pins,**prior})


def group_codes():
    _,archive,rec=keyed.source()
    with ZipFile(archive) as z:
        data=z.read(rec['csv_member'])
        dictionary=z.read(rec['codebook_member']).decode('cp1252',errors='ignore')
    if sha256(data).hexdigest()!=rec['csv_sha256'] or 'Female=0' not in dictionary or 'Male=1' not in dictionary:
        raise ValueError('Original field dictionary or CSV differs')
    groups=pd.read_csv(BytesIO(data),encoding='latin1',usecols=['iid','gender']).dropna().drop_duplicates()
    if groups.iid.duplicated().any() or not groups.gender.isin([0,1]).all():
        raise ValueError('Ambiguous rater group')
    return groups.set_index('iid').gender


def difference(op,subsets):
    groups=[[g[['dec','c_amb','c_attr']].to_numpy(float) for _,g in sub.groupby('iid')] for sub in subsets]
    draws=[]
    rng=np.random.default_rng(43)
    for _ in range(1000):
        pair=[]
        for group in groups:
            sample=[group[i] for i in rng.integers(0,len(group),len(group))]
            who=np.repeat(np.arange(len(sample)),[len(x) for x in sample])
            pair.append(preference.slope(op,np.concatenate(sample),who))
        if any(v is None for v in pair):return None
        draws.append(pair[0]-pair[1])
    return np.quantile(draws,[.025,.975])


def describe(frame, received):
    held=worlds.operator('held')
    rows={}
    def put(name,est,lo,hi,people,dates=None):
        if people < FLOOR:raise ValueError('Release floor')
        if all(v is not None and np.isfinite(v) for v in (est,lo,hi)):
            rows[name]=dict(est=float(est),lo=float(lo),hi=float(hi),people=int(people),observations=dates)
    w=frame.dropna(subset=warmth.FIELDS);w=w[w.dec.isin([0,1])]
    if supported(w):
        fit=band.operator('band').run(*(w[k].to_numpy() for k in warmth.FIELDS),seed=39)
        if not fit.get('void'):
            for name in ('dist','below','above'):
                arm=fit[name]
                for kind,count in [('r',w.iid.nunique()),('p',w.pid.nunique())]:
                    put('warmth / '+name+' / '+('raters' if kind=='r' else 'partners'),
                        arm['est'],arm['lo_'+kind],arm['hi_'+kind],count,len(w))
    frame=frame.copy()
    frame['third'],_=thirds.third_by_rater(frame)
    frame['gap']=frame.c_intel-frame.c_amb
    h=frame[frame.dec.isin([0,1])].dropna(subset=['third','gap','c_attr'])
    h=h[h.groupby('iid').iid.transform('size')>=2]
    for third,sub in h.groupby('third'):
        if not supported(sub):continue
        fit=held.run(sub.dec,sub.gap,sub.iid,covars=[sub.c_attr],within=True,B=1000,n_shuffle=200,x_names=['gap'])
        if fit.get('held'):
            slope=fit['held']['gap']['beta']
            put('intelligence minus ambition / '+third,slope['est'],slope['lo'],slope['hi'],fit['counts']['people'],len(sub))
    shares=frame[['iid','amb1_1_share']].dropna().drop_duplicates().set_index('iid')
    if not shares.index.is_unique:raise ValueError('Ambiguous share in a group')
    pair=shares.join(received.rename('liked'),how='inner')
    if len(pair)>=FLOOR:
        lk=worlds.operator('weights').link(pair.liked,pair.amb1_1_share)
        put('received liking and ambition share',lk.get('est'),lk.get('lo'),lk.get('hi'),len(pair))
    own=frame.loc[frame.amb3_1.between(1,10),['iid','amb3_1']].drop_duplicates()
    own=own[~own.iid.duplicated(keep=False)].set_index('iid').amb3_1
    own=own[own.index.isin(shares.index)]
    f=frame[frame.dec.isin([0,1])].dropna(subset=['third','c_amb','c_attr']).copy()
    f['own']=f.iid.map(own);f=f.dropna(subset=['own']);f=f[f.groupby('iid').iid.transform('size')>=2]
    group=(f.third=='upper') & (f.own<=own.median())
    subs=[f[group],f[~group]];points=[]
    for name,sub in zip(('high share and lower self-rating','other raters'),subs):
        if not supported(sub):return rows
        fit=preference.slope(held,sub[['dec','c_amb','c_attr']].to_numpy(float),sub.iid.to_numpy(),True)
        if not fit.get('held'):return rows
        slope=fit['held']['ambition']['beta'];points.append(slope['est'])
        put('consensus ambition / '+name,slope['est'],slope['lo'],slope['hi'],fit['counts']['people'],len(sub))
    interval=difference(held,subs)
    if interval is not None:put('difference of ambition slopes',points[0]-points[1],*interval,f.iid.nunique(),len(f))
    return rows


def run(unit,directory,mode):
    f=dating.panel()
    valid=f[f['like'].between(1,10)].groupby(['pid','iid'])['like'].mean()
    received=valid.groupby('pid').mean()
    f['group_code']=f.iid.map(group_codes())
    report={}
    for code,label in [(0,'female'),(1,'male')]:
        group=f[f.group_code==code]
        if supported(group):report[label]=describe(group,received)
    worlds.summary(directory,unit,groups=report,floor=FLOOR,
                   limit='The labels are the two categories in this release. Each quantity describes a group of raters. No between-group difference was registered.')


check=worlds.check
