"""Film timing and calibrated prediction inputs. Explicit separation by release.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: alignment offsets or shared raters can
inflate empirical gains. Missing annotation series can destroy true support.
Verdict bands per arm, exhaustive: hold unaligned pairs and incomplete cells,
refuse changed bytes and unknown clocks, otherwise retain local signals only.
"""
from collections import Counter,defaultdict
from pathlib import Path
import gzip
import io
import json
import hashlib
import numpy as np
import pandas as pd

from runners.stage14.common import REPO,now,read,atomic,freeze,filehash
from .week15 import require,digest
from . import week17 as w,week17_gate as gate,week17_bind as bind
from . import week17_cal_derive_2 as bank,week17_dynamics as dyn,week17_ridge as ridge

SLUGS=('emo-film-annotations','emo-film-fmri-nonimages')
PARENTS=[w.HOLM,'DERIVE-bind','DERIVE-2-cal']
UNITS=['W17-DERIVE-2-film-ratings']+['W17-DERIVE-2-film-viewers-'+str(i+1) for i in range(5)]
MEMORY,FORECAST=5,2600


def ready():
    gate.authenticated(w.HOLM)
    bank.bind()
    r=read(gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    for k in ('film5','viewer5'):
        require(all(r[k+'-M%02d'%m]['status']=='CALIBRATED_NULL' for m in range(1,11)),'Control')


def inputs(u):
    require(u in UNITS,'Part')
    root=bind.folder(SLUGS[int(u!=UNITS[0])])
    item=read(gate.authenticated('DERIVE-bind')[0]/'RESERVATION.json')['review']
    pins=read(w.STATE/'reviews'/item['review'])['pins']
    files=[root/x for x in ('SOURCE.json','MANIFEST.json','REPORTING_R48.md')]
    for p in files:
        require(pins[str(p.resolve())]==filehash(p),'Changed manifest')
    return files+[Path(m.__file__) for m in (bank,dyn,ridge,bind,gate)]+[
        w.DESIGN/'FILM.md',REPO/'tools/week17_companion_slots.py',REPO/'tests/test_week17_film.py']


def inventory(edition):
    root=bind.folder(SLUGS[edition])
    receipt=read(root/'SOURCE.json')
    prefix='open/'+SLUGS[edition]+'/raw/'
    paths={v['path'].removeprefix(prefix):v for v in receipt['local_files'] if v['path'].startswith(prefix)}
    require(len(paths)==(7496,8837)[edition],'File list')
    return paths


def load(pins,key):
    ref=pins[key]
    p=bind.BASE/ref['path']
    require(p.resolve().is_relative_to(bind.BASE.resolve()) and p.stat().st_size==ref['bytes'],'Custody')
    data=p.read_bytes()
    require(len(data)==ref['bytes'] and hashlib.sha256(data).hexdigest()==ref['sha256'],'Source bytes')
    return data


def roster(pins):
    df=pd.read_csv(io.BytesIO(load(pins,'participants.tsv')),sep='\t',usecols=['participant_id'])
    require(not df.participant_id.duplicated().any() and not df.isna().any().any(),'Roster')
    return sorted(df.participant_id.tolist())


def task(key):
    return key.split('_task-',1)[1].split('_')[0]


def index(pins):
    m=defaultdict(list)
    for k in sorted(pins):
        if k.startswith('sub-') and k.endswith('.tsv.gz'):
            m[k.split('/')[0],task(k)].append(k)
    return m


FILMS='AfterTheRain BetweenViewings BigBuckBunny Chatter FirstBite LessonLearned Payload Sintel Spaceman Superhero TearsOfSteel TheSecretNumber ToClaireFromSonny YouAgain'.split()
ALIASES={'ToClairefromSonny':'ToClaireFromSonny'}


def frames(values,hz):
    # Native time contains pre-roll. Only a full second is eligible, never a cross-gap window.
    if values.ndim!=2 or values.shape[1]!=3 or len(values)<hz:
        return None,'layout'
    time=values[:,0]
    if not np.isfinite(time).all() or not np.all(np.diff(time)>0):
        return None,'nonmonotonic'
    if abs(np.median(np.diff(time))*hz-1)>.01:
        return None,'sampling'
    ticks=np.rint(time*hz).astype(np.int64)
    if np.max(np.abs(time*hz-ticks))>.25:
        return None,'phase'
    starts=np.flatnonzero((ticks>=0)&(ticks%hz==0))
    starts=starts[starts+hz<=len(values)]
    keep=[]
    for k in starts:
        sl=values[k:k+hz,1:]
        if not np.isfinite(sl).all() or not np.all(np.diff(ticks[k:k+hz])==1):
            continue
        cardiac,resp=sl.T
        if np.ptp(cardiac)<=0 or np.ptp(resp)<=0:
            continue
        keep.append([int(ticks[k]//hz),float(cardiac.std()),float(resp.mean()),float(resp.std())])
    return (keep,'ok') if keep else (None,'no complete epochs')


def viewer(pins,key):
    meta=json.loads(load(pins,key.replace('.tsv.gz','.json')))
    cols=meta['Columns']
    hz=meta['SamplingFrequency']
    if (hz!=1000 or len(cols)<4 or cols[0]!='time' or not cols[1].startswith('PPG')
            or cols[3]!='RESP'):
        return None,'channel layout'
    f=io.BytesIO(load(pins,key))
    data=pd.read_csv(f,compression='gzip',sep='\t',header=None,usecols=[0,1,3],dtype=float,
                     na_values=['n/a','NaN'],engine='c')
    return frames(data.to_numpy(),int(hz))


def rating(pins,key):
    meta=json.loads(load(pins,key.replace('.tsv.gz','.json')))
    item=key.split('_recording-')[-1].split('_')[0]
    if meta['Columns']!=[item] or meta['SamplingFrequency']!=1 or meta['StartTime']!=0:
        return None,'annotation clock'
    rows=gzip.decompress(load(pins,key)).decode('utf-8-sig').splitlines()
    try:
        v=np.array([float(q) for q in rows])
    except ValueError:
        return None,'nonnumeric'
    if not np.isfinite(v).all() or len(v)<22:
        return None,'incomplete'
    return (item,v.tolist()),'ok'


def select(pins,people,i):
    index0=index(pins)
    require(set(k[0] for k in index0)==set(people),'Unexpected roster')
    kept=[]
    omit=Counter()
    for (person,movie),keys in sorted(index0.items()):
        person_no=people.index(person)
        if i and person_no%5!=i-1:
            continue
        base=ALIASES.get(movie,movie)
        if base not in FILMS:
            omit[movie]+=len(keys)
            continue
        for key in keys:
            kept.append((person_no,FILMS.index(base),key))
    keyset=[(j,k) if i else (j,k,p.split('_recording-')[-1].split('_')[0]) for j,k,p in kept]
    freq=Counter(keyset)
    omit['ambiguous']=sum(n for n in freq.values() if n>1)
    return [v for v,k in zip(kept,keyset) if freq[k]==1],omit


def measure(u,d,token):
    i=UNITS.index(u)
    ready()
    pins=inventory(int(bool(i)))
    people=roster(pins)
    require(len(people)==(30 if i else 44),'Cohort size')
    keys,omitted=select(pins,people,i)
    require(len(keys)>0,'Missing inventory')
    reason=Counter()
    expected=Counter()
    records=defaultdict(list)
    for j,(person,movie,k) in enumerate(keys):
        if j%max(1,(1 if i else 20))==0:
            atomic(d/'WORK.json',dict(at=now(),read=j,total=len(keys),usable=reason['ok']))
        data,state=(viewer if i else rating)(pins,k)
        reason[state]+=1
        if data is None:
            continue
        expected[movie]+=1
        records[movie].append([person,data])
    rows=[]
    for j in range(14):
        r=records[j]
        cell=dict(unit=u,token=token,film=j,records=r,sha=digest(r))
        path=d/('cell-film-%02d.json'%j)
        freeze(path,cell)
        rows.append(dict(film=j,signals=len(r),sha=cell['sha']))
    require(sum(expected.values())==reason['ok'],'Signal counts')
    result=dict(unit=u,part=i,token=token,people=(6 if i else 44),
                files=len(keys),omitted=dict(omitted),checks=dict(reason),rows=rows)
    freeze(d/'cell-index.json',result)


def fixture(u):
    require(u in UNITS,'Unit')
    data=np.arange(-10,30)/10
    x=np.stack([data,data**2,data+1],axis=1)
    rows,k=frames(x,10)
    require(k=='ok' and [v[0] for v in rows]==[0,1,2],'Preroll')
    require(len(frames(np.delete(x,13,axis=0),10)[0])==2,'Gap')
    require(frames(x[::-1],10)[0] is None,'Clock')
    return dict(phase='native',crossed=True,sites=14)


def assemble(u,d,token,replay=False):
    if not replay:
        measure(u,d,token)
    r=read(d/'cell-index.json')
    require(r['unit']==u and r['part']==UNITS.index(u) and r['token']==token and
            sum(r['checks'].values())==r['files'] and len(r['rows'])==14,'Index')
    for j,m in enumerate(r['rows']):
        row=read(d/('cell-film-%02d.json'%j))
        require(row['film']==j==m['film'] and row['unit']==u and row['token']==token and
                len(row['records'])==m['signals'] and row['sha']==m['sha']==digest(row['records']),'Replay')
    return dict(unit=u,sample=r['files'],rows=[dict(verified=True)],
                limit='Private intermediate timing and quality checks only. No film-event alignment assumed.')
