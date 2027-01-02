"""Reconcile Experiment 2 coverage without selecting on responses.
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
from collections import Counter
import numpy as np
from . import week21_bank as bank, week21_bind as b
from .week21_run import need, sha, LOCAL
HUMAN=False
PEAK=1
FILES=bank.FILES+['week21_bind.py']
def session(s):
    s=s.strip()
    return int(s) if s.isascii() and s.isdecimal() else None

def review(args):
    need(args==['hardwick'] and bank.receipt('bind-streams')['checks']['hardwick']['rows']==0,'Parent')
    need(bank.receipt('bind-hardwick-layout')['checks']['hardwick']['rows']==17076,'Response inventory')
    return dict(layout=sha(LOCAL/'bind-hardwick-layout/BLOCK_DONE.json'),failed=sha(LOCAL/'bind-hardwick-repair1/FAILED.json'),original=sha(LOCAL/'bind-streams/BLOCK_DONE.json'))

def fixture():
    return b.fixture() and [session(s) for s in ('025','026','25','125','','25a')]==[25,26,25,125,None,None]

def execute(d,rec):
    src,=b.base_sources('hardwick')
    entry,=[x for x in src['local_files'] if x['path'].endswith('/Experiment2.tsv')]
    ids={};seen=Counter();seq=[];missing=0;whole=set();trials=set();response=set();primary=set();repeats=0
    with b.prior.pin(entry).open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f,delimiter='\t'):
            s=session(row['Session'])
            if s is None:missing+=1;continue
            who=row['Subject']
            need(who.strip(),'Blank subject')
            whole.add(who)
            if s in (25,26):
                i=ids.setdefault(who,len(ids))
                seen[i,s]+=1
                seq.append((i,s))
                key=(row['source_file'],row['Trial'])
                trials.add(key)
                reply=key+(row['ResponseNum'],)
                if reply in response:repeats+=1
                response.add(reply)
                if session(row['ResponseNum'])==1:primary.add(key)
    consistent=(missing==0 and len(ids)==14 and len(seq)==17076 and len(seen)==28 and len(trials)==14731 and primary==trials and repeats==0)
    checks=dict(hardwick=dict(whole=len(whole),people=len(ids),sessions=len(seen),rows=len(seq),invalid=missing,
          trials=len(trials),first=len(primary),duplicates=repeats,
          matches=consistent,frame=b.proof(len(whole),[],[i for i,k in enumerate(sorted(whole)) if k in ids])))
    return dict(checks=checks,products={},human_fold=False,release=False)
