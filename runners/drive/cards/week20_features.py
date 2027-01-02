"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import csv,hashlib,io,json,re,zipfile
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from .week20_gate import DEF,completed,admissible
from .week20_source import controls,entries,pin,need,tick,history,sha
from . import week20_bursts as v
FILES=DEF+['week20_bursts.py','week20_islands.py','../../../docs/design/stage-15/week20/ACOUSTIC_FRAME.md']
PEAK=5
HUMAN=False
def review(args):
    k,=args
    need(k in ('c3','c3b','crema','ravdess'),'Source')
    r=completed('islands-'+k)
    need(r['all_speakers'] and r['joint_history'],'Contributor support')
    return dict(bind=admissible(k),mask=r['mask'],reference=completed('voice04'if k in ('c3','c3b')else'voice03')['checks'][k])
def fixture():return controls() and v.fixture()
def execute(d,rec):
    k,=rec['args'];ref=rec['parameters']['reference']
    files={Path(e['path']).name:pin(e)for e in entries(k)if e['path'].endswith(('.zip','manifest.csv','.jsonl'))}
    p,=[t for n,t in files.items()if n.endswith('.zip')]
    rows=[];seen=set();who=[];what=[];sizes=[];raw=[]
    # Source support only. No emotion label is selected, saved or scored.
    with zipfile.ZipFile(io.BytesIO(p.read_bytes()))as z:
        if k=='crema':
            rows=[json.loads(l)for l in files['WAV_MANIFEST.jsonl'].read_text().splitlines()]
        elif k=='ravdess':
            rows=[dict(member=s) for s in z.namelist()if re.fullmatch(r'03-01-\d\d-\d\d-\d\d-\d\d-\d\d.wav',Path(s).name)]
        else:
            with files['wav_manifest.csv'].open(encoding='utf-8-sig',newline='')as f:rows=list(csv.DictReader(f))
        for i,row in enumerate(rows):
            member=row['member'];buf=z.read(member)
            key=hashlib.sha256(buf).hexdigest()
            if k!='ravdess':need(key==row.get('sha256',row.get('wav_sha256')),'WAV')
            if key in seen:continue
            seen.add(key)
            rate,y=wavfile.read(io.BytesIO(buf))
            if k=='ravdess':
                q=Path(member).stem.split('-');a,b=q[-1],q[4]
            elif k=='crema':a,b=Path(member).stem.split('_')[:2]
            else:a,b=row['speaker_token'],row.get('sentence_code','')
            who.append(a);what.append(b)
            w=v.windows(rate,y)
            sizes.append(len(w))
            raw.extend(np.r_[t,feat,resonance] for t,feat,resonance in w)
            if i%100==0:tick(d,'waveform support',i)
    need(len(rows)==ref['decoded'] and len(who)==ref['unique'],'Inventory drift')
    _,a=np.unique(who,return_inverse=True);_,b=np.unique(what,return_inverse=True)
    ok=np.array(sizes)>0;u=set(a);m=set(a[ok])
    parts=list(v.splits(a[ok],b[ok],k))
    need(np.all(np.sum([test for _,test in parts],axis=0)==1),'Unequal crossed coverage')
    from .week20_run import LOCAL
    p=LOCAL/('islands-'+k)/'work/support.npz'
    need(sha(p)==rec['parameters']['mask'],'Ungrounded wave frame')
    original=np.load(p,allow_pickle=False)
    for name,q in zip(('group','script','counts'),[a,b,sizes]):
        need(np.array_equal(q,original[name]),'Altered grouping')
    # Only training moments are audited. Never select labels or compare test responses.
    x=np.asarray(raw,dtype=float)
    n=np.repeat(np.arange(len(sizes)),sizes)
    need(x.shape==(len(n),21) and np.isfinite(x).all(),'Feature count')
    need(((np.diff(n)>0)|(np.diff(x[:,0])>0)).all(),'Window clock')
    z=np.column_stack([x[:,17:],np.eye(len(set(b)))[b[n]]])
    checked=0
    for train,held in v.splits(a[n],b[n],k):
        features=x[train,1:17]; nuisance=z[train]
        y,_=v.erase(features,nuisance,features[:1],nuisance[:1])
        cross=y.T@(nuisance-nuisance.mean(0))/len(y)
        need(np.max(abs(cross)/np.maximum(1.,np.std(nuisance,axis=0)))<1.e-6,'Training nuisance covariance')
        checked+=1
    out=d/'work/frame.npz'
    np.savez(out,actor=a[n],script=b[n],clip=n,offset=x[:,0],features=x[:,1:17],formants=x[:,17:])
    return dict(source=k,release=False,human_fold=False,verified_folds=checked,
                rows=len(n),frame=sha(out),mask=sha(p),labels=False)
