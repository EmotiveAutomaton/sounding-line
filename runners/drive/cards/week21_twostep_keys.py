"""OSF v1 two-step behavioral identity, lag masks and history only. W.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null combining repeats can inflate evidence. Under the alternative
a synthetic lag across a boundary can erase real signal. The failure direction
is false support or missed recovery. Verify on omission and reunion examples.
Verdict bands per arm, exhaustive:
Require exact 189-file, person and historical scope and the original
availability mask. Every other case holds. Admission is separate.
"""
import csv,re
from collections import Counter,defaultdict
from pathlib import Path
from . import week21_bank as bank, week21_bind as bind
from .week21_run import sha,read,need,LOCAL,DESIGN,REPO
HUMAN=False
PEAK=2
FILES=bank.FILES+['week21_bind.py','week16_wash_habit_prune.py','week21_twostep_run.py']
REF='_handoffs/repo-requests/DC-20261230-R51/W21-SUPPORT-03/READY.json'
DIGEST='d725af8e49d5c88ca2f30ebaa8b3934a7adc7d937653a7c927b56afb495eea48'
HISTORY=REPO/'docs/exchange/r48/W16-WASH-habit-prune.md'
def keys(filename):
    m=re.fullmatch(r'sub([0-9]{4})s[0-9]f[0-9]\.csv',filename)
    need(m,'Filename shape')
    return m[1]
def profile():
    p=bind.prior.path(REF)
    need(sha(p)==DIGEST,'Archive supplement')
    r=read(p)
    bind.prior.pin(r['notes'])
    evidence=read(bind.prior.pin(r['evidence']))
    pages=[bind.prior.pin(v) for v in evidence['local_metadata'] if 'OSF_FOLDER_0_PAGE_' in v['path']]
    need(len(pages)==2,'Pages')
    roster={}
    for page in pages:
        for x in read(page)['entries']:
            key=keys(x['name'])
            s=x['hashes']['sha256']
            need(x['version']==1 and x['kind']=='file' and s and s not in roster,'Edition or duplicate')
            roster[s]=(key,x['bytes'])
    who=[k for k,_ in roster.values()]
    need(len(roster)==len(set(who))==len(set(map(int,who)))==189,'Subject identities')
    return roster
def review(args):
    need(args==['twostep'],'Identity')
    bank.accept('nv-twostep-repair1')
    need(len(profile())==189,'Unmatched coverage')
    need(sha(HISTORY)=='f0d5d19281b2adeac755320d8738d0fdae592f2ccda174a131e546decb537f2d','Historical receipt')
    return dict(control=sha(LOCAL/'nv-twostep-repair1/BLOCK_DONE.json'),archive=DIGEST,
                prior=sha(HISTORY),notes=sha(DESIGN/'TWOSTEP_KEYS.md'))
def missing(x):
    return x.strip().lower() in ('','na','nan','n/a')
def fixture():
    need(keys('sub0071s1f1.csv')==keys('sub0071s2f2.csv')=='0071' and missing('NaN') and not missing('0'),'Key')
    try:keys('sub071s1f2.csv')
    except ValueError:return bind.fixture()
    return False
def execute(d,rec):
    raw,=bind.base_sources('twostep')
    files=sorted([v for v in raw['local_files'] if v['path'].endswith('.csv')],key=lambda v:v['path'])
    roster=profile()
    need(len(files)==189 and set(roster)=={v['sha256']for v in files},'Incomplete match')
    full=set();old=set();target=set();blocks=0;rows=0;omits=0;retained=0
    for entry in files:
        who,size=roster[entry['sha256']]
        need(size==entry['bytes'] and who not in full,'Provider identity')
        full.add(who)
        visits=defaultdict(list);past=None;included=0
        with bind.prior.pin(entry).open(encoding='utf-8-sig',newline='') as stream:
            for row in csv.DictReader(stream):
                block=row['runID']
                index=float(row['trialID'])
                need(block and index.is_integer() and (past==block or block not in visits),'Interleaved clock')
                need(not visits[block] or index==visits[block][-1][0]+1,'Trial ordering')
                ok=not missing(row['Resp1'])
                need(ok==(not missing(row['outcomeBin'])),'Choice and feedback support')
                need(not ok or (float(row['Resp1']) in (1,2) and float(row['outcomeBin']) in (0,1)
                     and float(row['doRareTrans']) in (0,1) and float(row['RT1'])>0),'Event vocabulary')
                if past==block and all(not missing(row[k])for k in ('isStay','isPrevWin','isPrevRare')):
                    included+=1
                rows+=1;omits+=int(not ok);past=block
                visits[block].append((index,ok))
        need(len(visits)==3 and sum(map(len,visits.values()))==259,'Within-person frame')
        if included:old.add(who)
        retained+=included
        count=0
        for seq in visits.values():
            if any(all(x[1] for x in seq[t-6:t+1]) for t in range(6,len(seq))):count+=1
        blocks+=count
        if count>=2:target.add(who)
    need(rows==48951 and omits==897 and retained==46789,'Availability reconciliation')
    need(full==target==old and len(full)==189,'Nonmatching histories')
    need(bind.prior.history(full,[old],[target]),'Joint atom')
    return dict(provider_ids=len(full),files=len(files),boundaries=blocks,raw_rows=rows,
                prior_rows=retained,omissions=omits,mask_agreement=True,prior_whole=True,
                minimum_atom=len(full),physiology=False,admission=False,products={},human_fold=False,release=False)
