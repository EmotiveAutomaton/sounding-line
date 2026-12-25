"""R47 outcomes on W after all companions and the applicable 200-panel controls.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null an actor predicting their own
category mean biases apparent agreement in the positive direction. Under the alternative, incompatible
units or repeated judges can attenuate the channel difference.
Verdict bands per arm, exhaustive: stop on drift or an unidentified response.
Hold an unsuccessful control, insufficient contributors or a collapsed interval.
Remaining results are descriptions on W. No scoring rule or primary changes.
"""
from pathlib import Path
import io,json,wave,zipfile
from hashlib import sha256
import numpy as np
from runners.stage14.common import REPO,read,freeze,filehash,now,atomic
from .week15 import require,digest
from . import week17_intake_bank as cal
w=cal.w
PARENTS=[w.HOLM,*w.COMPANIONS]
MEMORY,FORECAST=5,900
GRID={'W17-DERIVE-emogator':'A4','W17-DERIVE-cremad':'C1'}
UNITS=list(GRID)
DOC=w.DESIGN/'R47_OUTCOMES.md'


def component(name):
    path=w.RAW/name
    done=read(path/'COMPLETE.json')
    require(done['verified'] and done['unit']==name and not (path/'FAILED.json').exists(),'Control status')
    for k in ('COST','CHECKS','RESULT'):
        require(done[k.lower()+'_sha256']==filehash(path/(k+'.json')),'Changed control')
    item=read(path/'RESERVATION.json')['review']
    require(item['hash']==done['review']==filehash(w.STATE/'reviews'/item['review']),'Control review')
    check=read(path/'CHECKS.json')
    require(check['replayed'] and check['files']=={f.name:filehash(f) for f in path.glob('cell-*.json')},'Control checkpoints')
    result=read(path/'RESULT.json')
    require(result==cal.assemble(name,path,done['review'],True) and result['sample']==200,'Control replay')
    return result['rows'][0]['calls']


def controls(arm):
    calls={mode:component(name) for name,(k,mode) in cal.GRID.items() if k==arm}
    return calls['null']<=10 and calls['planted']>=160


def ready():
    cal.ready()
    for k in PARENTS:
        cal.gate.authenticated(k)


def inputs(u):
    arm=GRID[u]
    out=[DOC,cal.DOC,Path(cal.__file__),REPO/'tools/week17_final_slots.py',REPO/'tests/test_week17_intake_pair.py']
    for name,(k,_) in cal.GRID.items():
        if arm!=k:continue
        out.extend(cal.inputs(name))
        out.extend((w.RAW/name).glob('*.json'))
    return out


def rep(seconds,rms,peak,rate):
    require(seconds>0 and 0<=rms<=peak+1e-8 and peak<=1 and 0<=rate<=1,'Feature scale')
    return [seconds/(1.+seconds),rms,peak,rate]


def extract(raw):
    with wave.open(io.BytesIO(raw),'rb') as f:
        require((f.getsampwidth(),f.getnchannels(),f.getframerate(),f.getcomptype())==(2,1,16000,'NONE'),'PCM')
        y=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)/32768.
        require(len(y)==f.getnframes() and len(y)>1,'PCM length')
    return rep(len(y)/16000,float(np.sqrt(y@y/len(y))),float(np.max(abs(y))),
               float(np.mean(np.signbit(y[1:])!=np.signbit(y[:-1]))))


def a4(keys):
    import pandas as pd
    q=pd.read_csv(cal.raw('A4','features.csv'),dtype={'speaker_token':str,'category_code':str})
    require(len(q)==32090 and np.array_equal(cal.labels(q.speaker_token),keys[0]) and
            np.array_equal(cal.labels(q.category_code),keys[1]),'Changed speaker alignment')
    signal=np.array([rep(v.duration_s,v.rms_full_scale,v.peak_full_scale,v.zero_crossing_fraction)
                    for v in q.itertuples(index=False)])
    return cal.compare('A4',keys,signal,7374711)


def c1(keys,d):
    import pandas as pd
    cols=['localid','clipName','queryType','respEmo']
    q=pd.read_csv(cal.raw('C1','finishedResponses.csv'),usecols=cols,dtype=str,keep_default_na=False)
    names,clip=np.unique(q.clipName.to_numpy(),return_inverse=True)
    require(len(names)==7404 and np.array_equal(clip.reshape(-1),keys[2]) and
            np.array_equal(q.queryType.to_numpy(int)-1,keys[3]) and
            np.array_equal(cal.labels(q.localid),keys[4]),'Changed vote order')
    choices={s.strip().lower() for s in q.respEmo.unique()}
    allowed=[set('adfhns'),set('123456'),set('ang dis fea hap neu sad'.split()),
             set('anger disgust fear happy neutral sad'.split())]
    require(choices in allowed,'Unverified categorical alphabet')
    answer=cal.labels(q.respEmo.str.strip().str.lower())
    meta={}
    with cal.raw('C1','WAV_MANIFEST.jsonl').open(encoding='utf8') as f:
        for line in f:
            r=json.loads(line)
            require(r['member'] not in meta,'Repeated audio')
            meta[r['member']]=r
    result=[]
    with zipfile.ZipFile(io.BytesIO(cal.raw('C1','AudioWAV.zip').read_bytes())) as z:
        require(set(meta)==set(z.namelist()) and len(meta)==len(z.namelist())==len(names),'Clips')
        for i,x in enumerate(names):
            if i%250==0:atomic(d/'WORK.json',dict(at=now(),completed=i,total=len(names)))
            key='AudioWAV/'+x+'.wav'
            payload=z.read(key)
            require(sha256(payload).hexdigest()==meta[key]['sha256'],'Clip drift')
            result.append(extract(payload))
    return cal.compare('C1',keys,np.array(result),7374741,cal.split(keys),answer)


def fixture(u):
    require(u in GRID,'Arm')
    require(rep(1.,.5,.5,0.)==[.5,.5,.5,0.],'Scale check')
    return dict(arm=GRID[u],protected=False,actors_held=True,training_votes=False)


def assemble(u,d,token,replay=False):
    arm=GRID[u]
    cal.home.home()
    p=d/'cell-source.json'
    if not replay:
        ready()
        if controls(arm):
            keys=cal.layout(arm)
            estimates=a4(keys) if arm=='A4' else c1(keys,d)
            out=[]
            for item in estimates:
                axes=[item]+([item['judges']] if arm=='C1' else [])
                if all(a['n']>=11 and a['lo']<a['hi'] and np.isfinite([a['mean'],a['lo'],a['hi']]).all() for a in axes):
                    out.append(item)
                else:out.append(dict(hold='Support or interval'))
            result=dict(rows=out,release=False,held='hold' in out[0])
        else:
            result=dict(held=True,release=False,rows=[dict(hold='Synthetic calibration')])
        freeze(p,dict(review=token,unit=u,data=result,sha=digest(result)))
    item=read(p)
    result=item['data']
    require(item['review']==token and item['unit']==u and digest(result)==item['sha'] and
            not result['release'] and len(result['rows']) in (1,4),'Source summary')
    return dict(unit=u,status='held' if result['held'] else 'descriptive',sample=1,
                rows=[dict(release=False,held=result['held'])],
                limit='Descriptive only. Controls and conditional intervals apply. No public cell here.')
