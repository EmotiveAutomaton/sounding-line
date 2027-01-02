"""W only. Count connected sides behind the verified private reader.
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
from collections import defaultdict
from . import week21_compact as compact, week21_bank as bank, week21_official as graph
from .week21_run import LOCAL, sha, need,read
FILES=compact.FILES+graph.FILES+['week21_compact.py','week21_official.py']
HUMAN=False
PEAK=1

def review(args):
    need(args==['candor'] and compact.review(args)['pointer']==compact.PUBLIC,'Private edition')
    prior=bank.receipt('candor-footer')
    need(prior['checked'] and not prior['admission'] and prior['attempt']=='footers_only','Reader')
    return dict(parent=sha(LOCAL/'candor-footer/BLOCK_DONE.json'),scope='W only, pairing columns only',
        available=compact.CAP-prior['charged_bytes'])

def fixture():
    q=graph.assignment({'call1':{'a','b'},'call2':{'c','b'},'call3':{'d','e'}})
    return compact.fixture() and q['call1']==q['call2']!=q['call3']

def execute(d,rec):
    import pyarrow as pa
    import pyarrow.parquet as pq
    meter=compact.gate.ReadBudget(compact.bind.prior.path('private'),maximum=rec['parameters']['available'])
    p=read(compact.bind.prior.path(compact.ROOT))['private_receipt']
    need(p['sha256']==compact.PRIVATE,'Edition')
    item=json.loads(compact.fetch(meter,p))['files']['sides']
    need(item['path']=='private/candor-w17-words/sides.parquet','Side projection')
    with pq.ParquetFile(pa.BufferReader(compact.fetch(meter,item))) as f:
        pairs=f.read(columns=['side_id','conversation_id','user_id'],use_threads=False)
    need(len(pairs)==3312 and all(not c.null_count for c in pairs.columns),'Side coverage')
    by_call=defaultdict(set);index=set()
    for sid,call,speaker in zip(*[c.to_pylist()for c in pairs.columns]):
        need(sid not in index and str(call).strip() and str(speaker).strip(),'Ambiguous membership')
        index.add(sid);by_call[call].add(speaker)
    need(len(by_call)==1656 and all(len(v)==2 for v in by_call.values()),'Not reciprocal')
    groups=graph.assignment(by_call)
    count=len(set(groups.values()))
    need(count>=11,'Insufficient components')
    # Only an internal calibration dimension, without a released population figure.
    return dict(groups=count,extra_bytes=meter.charged,historical_mask=False,admission=False,
                release=False,human_fold=False)
