"""Verify the W-only compact projection receipts and Parquet footers.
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
import json
from hashlib import sha256
from pathlib import Path
from . import week21_bank as bank,week21_bind as bind,week6_sealed_support_v1 as gate
from .week21_run import LOCAL,sha,need,read
FILES=bank.FILES+['week21_bind.py']
HUMAN=False
PEAK=2
ROOT='_handoffs/repo-requests/DC-20261223-W17-CANDOR-WORDS/READY.json'
PUBLIC='3439a1a81409fd0ed74fe5d52a51b0a96adc075311163af99856786927dd340e'
PRIVATE='d3b19420427d23c6a4529d66582671f8735aaa535c1f6c03ec6c7b26e6617589'
CAP=2_000_000_000

def review(args):
    need(args==['candor'] and sha(bind.prior.path(ROOT))==PUBLIC,'Pointer')
    proof=bank.receipt('bind-voice')['checks']['candor']
    need(proof['inventory']==[1,0],'Projection manifest')
    return dict(pointer=PUBLIC,scope='private W only',reader_limit=CAP,bind=sha(LOCAL/'bind-voice/BLOCK_DONE.json'))

def fetch(meter,entry):
    p=meter.reserve(bind.prior.path(entry['path']))
    need(p.stat().st_size==entry['bytes'],'Byte count')
    payload=p.read_bytes()
    need(len(payload)==entry['bytes'] and sha256(payload).hexdigest()==entry['sha256'],'Pinned projection')
    return payload

def fixture():
    p=Path(__file__).resolve()
    try:gate.ReadBudget(p.parent,maximum=p.stat().st_size-1).reserve(p)
    except gate.SealedFailure:return True
    return False

def execute(d,rec):
    import pyarrow as pa
    import pyarrow.parquet as pq
    meter=gate.ReadBudget(bind.prior.path('private'),maximum=CAP)
    public=read(bind.prior.path(ROOT))
    e=public['private_receipt']
    need(public['class_s'] and public['workstation_only'] and e['sha256']==PRIVATE,'Custody')
    q=json.loads(fetch(meter,e))
    need(q['processed_on']=='W' and not q['cross_host'] and q['reader_review_required'],'W-only')
    spec=json.loads(fetch(meter,q['schema']))['tables']
    cost=json.loads(fetch(meter,q['read_cost']))
    need(cost['limit']==CAP and cost['oversize_control_rejected'] and
         sum(o['bytes'] for o in q['files'].values())==53573156,'Reader charge')
    src='private/candor-w16-acoustics'
    meta=bind.PINS['candor'][src]
    manifest=json.loads(fetch(meter,dict(path=src+'/SOURCE.json',**meta)))
    sound,=manifest['local_files']
    need(sound['path']==src+'/prosody_seconds.parquet','Prosody edition')
    need(set(q['files'])==set(spec)=={'sides','turns','words'},'Table set')
    for key,entry in {**q['files'],'prosody':sound}.items():
        if key!='prosody':
            need(entry['path']=='private/candor-w17-words/'+key+'.parquet','Scope')
        # Single charged pass. Never decode a row or export a data-dependent count.
        with pq.ParquetFile(pa.BufferReader(fetch(meter,entry))) as table:
            names=table.schema_arrow.names
            need(len(names)==len(set(names)) and table.metadata.num_rows>0,'Empty or ambiguous schema')
            if key=='prosody':
                need(set('f0 jitter log_energy shimmer onset_strength is_speaking'.split())<=set(names),'Prosody map absent')
            else:
                need(names==[f['name'] for f in spec[key]['fields']] and
                     table.metadata.num_rows==spec[key]['rows'],'Word edition')
    return dict(attempt='footers_only',checked=True,charged_bytes=meter.charged,
                release=False,human_fold=False,admission=False,requires='Feature map, clock and historical partition')
