"""Repair zero-padded session IDs in Experiment 2. No responses loaded.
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
import csv
import numpy as np
from . import week21_bank as bank
from . import week21_bind as b
from .week21_run import need, sha, LOCAL

HUMAN=False
PEAK=1
FILES=bank.FILES+['week21_bind.py']
def selected(s):
    return len(s)==3 and s.isdecimal() and int(s) in (25,26)

def review(args):
    need(args==['hardwick'] and bank.receipt('bind-streams')['checks']['hardwick']['rows']==0,'Parent')
    return dict(original=sha(LOCAL/'bind-streams/BLOCK_DONE.json'))

def fixture():
    return b.fixture() and [selected(s) for s in ('025','026','024','125','','25a')]==[True,True,False,False,False,False]

def execute(d,rec):
    src,=b.base_sources('hardwick')
    entry,=[x for x in src['local_files'] if x['path'].endswith('/Experiment2.tsv')]
    ids={};seen=set();seq=[]
    with b.prior.pin(entry).open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f,delimiter='\t'):
            if selected(row['Session']):
                i=ids.setdefault(row['Subject'],len(ids))
                group=(i,int(row['Session']))
                seen.add(group)
                seq.append(group)
    need(len(ids)==14 and len(seq)==14731,'Unexpected layout')
    p=d/'work/hardwick.npy';np.save(p,np.array(seq,dtype=np.int16))
    return dict(checks=dict(hardwick=dict(frame=b.proof(len(ids),[]),rows=len(seq),sessions=len(seen))),
                products={p.name:sha(p)},human_fold=False,release=False)
