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
FILES=DEF+['week20_bursts.py']
PEAK=5
HUMAN=False
def review(args):
    k,=args
    need(k in ('c3','c3b','crema','ravdess'),'Source')
    return dict(bind=admissible(k),reference=completed('voice04'if k in ('c3','c3b')else'voice03')['checks'][k])
def fixture():return controls() and v.fixture()
def execute(d,rec):
    k,=rec['args'];ref=rec['parameters']['reference']
    files={Path(e['path']).name:pin(e)for e in entries(k)if e['path'].endswith(('.zip','manifest.csv','.jsonl'))}
    p,=[t for n,t in files.items()if n.endswith('.zip')]
    rows=[];seen=set();who=[];what=[];sizes=[]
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
            sizes.append(len(v.windows(rate,y)))
            if i%100==0:tick(d,'waveform support',i)
    need(len(rows)==ref['decoded'] and len(who)==ref['unique'],'Inventory drift')
    _,a=np.unique(who,return_inverse=True);_,b=np.unique(what,return_inverse=True)
    ok=np.array(sizes)>0;u=set(a);m=set(a[ok])
    parts=list(v.splits(a[ok],b[ok],k))
    need(np.all(np.sum([test for _,test in parts],axis=0)==1),'Unequal crossed coverage')
    dest=d/'work/support.npz'
    np.savez(dest,group=a,script=b,counts=sizes)
    return dict(source=k,human_fold=False,release=False,mask=sha(dest),n_unique=len(who),
                windows=int(sum(sizes)),nonempty=int(ok.sum()),splits=len(parts),joint_history=history(u,[u]if k in ('crema','ravdess')else [],[m]),all_speakers=u==m)
