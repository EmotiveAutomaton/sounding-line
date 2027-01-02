"""External-only TESS. Inspect native clocks and PCM integrity, no score.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
import csv,wave,hashlib
from io import BytesIO
from zipfile import ZipFile
from . import week21_bank as bank,week21_bind as bind
from .week21_run import sha,need,LOCAL,atomic,now
HUMAN=False
PEAK=1
FILES=bank.FILES+['week21_bind.py']

def review(args):
    need(args==['tess'] and not bank.receipt('bind-voice')['checks']['tess']['nominal']['floor'],'External only')
    source,=bind.base_sources('tess')
    need(source['status']=='held' and len(source['local_files'])==2,'Archive')
    return dict(bind=sha(LOCAL/'bind-voice/BLOCK_DONE.json'),files=[r['sha256']for r in source['local_files']])

def checked(data,row):
    need(len(data)==int(row['bytes']) and hashlib.sha256(data).hexdigest()==row['sha256'],'Wave hash')
    with wave.open(BytesIO(data),'rb') as f:
        need(f.getframerate()==int(row['rate_hz']) and f.getnframes()==int(row['frames']) and
             f.getsampwidth()==int(row['sample_width_bytes'])==2 and f.getnchannels()==int(row['channels'])==1,'PCM header')
        pcm=f.readframes(f.getnframes())
        need(len(pcm)==2*f.getnframes() and hashlib.sha256(pcm).hexdigest()==row['pcm_sha256'],'PCM hash')

def fixture():
    p=BytesIO()
    with wave.open(p,'wb') as f:
        f.setparams((1,2,24414,4,'NONE','not compressed'))
        f.writeframes(bytes(8))
    b=p.getvalue()
    row=dict(rate_hz=24414,frames=4,sample_width_bytes=2,channels=1,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),pcm_sha256=hashlib.sha256(bytes(8)).hexdigest())
    checked(b,row)
    try:checked(b,dict(row,rate_hz=96000))
    except ValueError:return True
    return False

def execute(d,rec):
    src,=bind.base_sources('tess')
    files={r['path'].split('/')[-1]:bind.prior.pin(r) for r in src['local_files']}
    with files['wav_manifest.csv'].open(encoding='utf-8-sig',newline='')as f:rows=list(csv.DictReader(f))
    words={v['word'] for v in rows}
    need(len(rows)==2800 and len(words)==200 and len({v['speaker']for v in rows})==2 and
         len({(v['speaker'],v['word'],v['emotion']) for v in rows})==2800 and
         len({v['emotion']for v in rows})==7 and sum(int(v['rate_hz'])==96000 for v in rows)==1,'Manifest structure')
    with ZipFile(files['TESS-pcm.zip'])as z:
        names=[e.filename for e in z.infolist() if not e.is_dir()]
        need(len(names)==len(set(names))==len(rows) and set(names)=={v['member'] for v in rows},'Inventory')
        for j,v in enumerate(rows,1):
            need(z.getinfo(v['member']).file_size==int(v['bytes'])<6_000_000,'Entry size')
            checked(z.read(v['member']),v)
            if j%100==0:atomic(d/'STEP.json',dict(completed=j,expected=len(rows),at=now()))
    return dict(inventory=True,payload=True,clock=True,external_only=True,release=False,human_fold=False)
