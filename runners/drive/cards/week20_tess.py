"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_gate import (DEF,STAGE,DESIGN,read,sha,need,history,controls,tick)
from .week20_source import path,pin
from collections import Counter
import zipfile, csv, io, wave, hashlib
FILES=DEF+['../../../docs/design/stage-15/week20/TESS.md',
           '../../../docs/design/stage-15/week20/TESS_FORM.json',
           '../../../results/phase_2_4_stage_15/WEEK20/R50_VERIFIED.json']
HUMAN=False
PEAK=2
ROOT='_handoffs/repo-requests/DC-20261229-R50/'
SLUG='tess-e8h2mf'
SRC='open/'+SLUG+'/'

def fixture():
    buf=io.BytesIO()
    with wave.open(buf,'wb') as f:
        f.setparams((1,2,96000,0,'NONE','raw'))
        f.writeframes(bytes(50))
    return controls() and not history(set(range(2)),[],[set(range(2))]) and decode(buf.getvalue())==(96000,25,hashlib.sha256(bytes(50)).hexdigest())

def decode(buf):
    with wave.open(io.BytesIO(buf),'rb')as f:
        need(f.getnchannels()==1 and f.getsampwidth()==2 and f.getcomptype()=='NONE','Audio format')
        n=f.getnframes()
        b=f.readframes(n)
        need(n>0 and len(b)==2*n,'Audio truncation')
        return f.getframerate(),n,hashlib.sha256(b).hexdigest()

def review(args):
    need(args==['structural'],'Structural only')
    h=read(DESIGN/'TESS_FORM.json')
    ready=path(ROOT+'READY.json')
    bind=read(STAGE/'R50_VERIFIED.json')
    need(sha(ready)==bind['ready']==h['r50'] and
         sha(path(ROOT+'checks/'+SLUG+'/STATUS.json'))==bind['status'][SLUG]['status_sha256'],'Promotion')
    receipt,=[row for row in read(ready)['entries']if row['slug']==SLUG]
    need(receipt['status']=='promoted'and receipt['ready']and receipt['external_transfer_target_only']
        and not receipt['standalone_primary']and not receipt['spark_eligible'] and
        not receipt['scientific_admission'],'Excluded use')
    need(all(sha(path(SRC+k))==v for k,v in h['pins'].items()),'Source')
    rows=read(path(SRC+'SOURCE.json'))['local_files']
    need(sorted(v['path']for v in rows)==[SRC+'raw/TESS-pcm.zip',SRC+'wav_manifest.csv']and
         all(v['transfer_class']=='P' for v in rows),'Scope')
    return dict(entries=rows,receipt=h['r50'])

def execute(d,rec):
    records={r['path']:pin(r)for r in rec['parameters']['entries']}
    with records[SRC+'wav_manifest.csv'].open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    voice=set();words=set();cats=set();scope=set();pcm=set();rates=Counter()
    with zipfile.ZipFile(io.BytesIO(records[SRC+'raw/TESS-pcm.zip'].read_bytes()))as z:
        need(len(rows)==len(set(r['member']for r in rows))==2800 and
             sorted(r['member']for r in rows)==sorted(n for n in z.namelist()if n.lower().endswith('.wav')),'Inventory')
        for i,r in enumerate(rows):
            b=z.read(r['member'])
            need(hashlib.sha256(b).hexdigest()==r['sha256']and len(b)==int(r['bytes']),'Digest')
            rate,n,value=decode(b)
            need((rate,n,value)==(int(r['rate_hz']),int(r['frames']),r['pcm_sha256']),'Decoded data')
            rates[rate]+=1
            pcm.add(value)
            a,w,c=(r[k] for k in ('speaker','word','emotion'))
            need(a and w and c,'Empty fields')
            scope.add((a,w,c));voice.add(a);words.add(w);cats.add(c)
            if i%200==0:tick(d,'external WAV structure',i)
    need(len(pcm)==len(scope)==2800 and (len(voice),len(words),len(cats))==(2,200,7)
         and rates=={24414:2799,96000:1},'Grid')
    need(not history(voice,[],[voice]),'Unexpected permission')
    return dict(audio_files=len(rows),verified_pcm=len(pcm),word_clusters=len(words),eligible=False,
                reason='Below the Week 20 speaker floor',human_fold=False,release=False)
