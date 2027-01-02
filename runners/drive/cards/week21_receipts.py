"""Rolling control receipt check. Never grants scientific admission or an ACK.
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
from math import isfinite
import json
from . import week21_run as runner, week21_bank as bank
from .week21_run import need,sha,read,LOCAL,STAGE,REPO

def decide(counts,minimum,leak=None):
    need(len(counts) in (5,8) and all(type(v)==int and 0<=v<=200 for v in counts),'Invalid control totals')
    ok=counts[0]<=10 and counts[1]<=10 and sum(counts[:2])<=18
    for a in range(2,len(counts),3):
        low,mid,high=counts[a:a+3]
        ok=ok and low<=mid<=high and mid>=minimum
    if leak is not None:
        need(len(leak)==4 and all(isfinite(v) and v>=0 for v in leak),'Leakage values')
        ok=ok and all(v<.15 for v in leak[1:])
    return ok

def fixture():
    ok=[10,8,101,180,199]
    need(decide(ok,180) and not decide(ok,185) and not decide(ok,180,[1,.15,0,0]),'Boundary')
    need(all(not decide(a,180)for a in ([11,0,101,198,199],[10,9,101,180,199],
        [0,0,190,180,193],ok+[100,179,200],[0,0,177,180,178])),'Gate reversal')
    return True

def audit_control(tag):
    d=LOCAL/tag
    module,review=runner.verify(d)
    o=bank.receipt(tag)
    prefix,source=tag.removesuffix('-repair1').split('-',1)
    need(source==o['source']==review['args'][0] and not review['human_fold'] and not module.HUMAN
        and not o['human_fold'] and not o['release'],'Scope')
    n=8 if prefix=='nu' else 5
    threshold=185 if prefix=='nv' else (170 if tag=='ns-c2b' else 180)
    need(o['start']==0 and o['stop']==o['panels']==200 and len(o['chunks'])==40 and
         threshold==o['power'],'Control design')
    need(read(d/'NATIVE.json')['threads']==1 and not read(d/'NATIVE.json')['gpu'],'Execution profile')
    need(read(d/'EXECUTE_JOB_USAGE.json')['includes_all_descendants_and_exited_processes'],'Incomplete accounting')
    totals=[0]*n
    for j,sig in enumerate(o['chunks']):
        p=d/'work'/f'{5*j:04}.json'
        need(sha(p)==sig,'Panel chunk digest')
        chunk=read(p)
        need(len(chunk)==5,'Chunk length')
        for row in chunk:
            need(len(row)==n and all(type(v) is bool for v in row),'Non-Boolean call')
            for col,call in enumerate(row):
                if call:totals[col]+=1
    peak=None
    if prefix=='nt':
        p=d/'work/leakage.json'
        need(sha(p)==o['leakage'],'Leakage pin')
        rows=read(p)
        need(len(rows)==200 and all(len(row)==4 and all(isfinite(v) and v>=0 for v in row) for row in rows),'Leakage panel')
        peak=[max(row[j]for row in rows)for j in range(4)]
        need(peak==o['peak'] and o['leakage_gate']==(max(peak[1:])<.15),'Leakage decision')
    ok=decide(totals,threshold,peak)
    need(o['counts']==totals and ok==o['eligible'],'Recount mismatch')
    return dict(eligible=ok,counts=totals,terminal=sha(d/'BLOCK_DONE.json'),review=sha(d/'REVIEW.json'))

def audit_extraction(tag):
    d=LOCAL/tag
    _,src,part=tag.split('-')
    need(src in ('ami','icsi') and int(part) in range(3),'Audio source')
    lib,rev=runner.verify(d)
    o=bank.receipt(tag)
    files=lib.members(src)
    want=list(range(int(part),len(files),3))
    need(not o['clock_joined'] and len(want)==rev['parameters']['count']==len(o['receipt_pins']),'Inventory')
    for i,h in zip(want,o['receipt_pins']):
        p=d/'work'/f'{i:05}.json'
        need(sha(p)==h,'Channel receipt')
        r=read(p)
        need(r['index']==i and files[i]['sha256']==r['input'],'Channel mismatch')
        dest=p.with_suffix('.npz')
        if r['channels']==2:
            need(r['status']=='stereo_hold' and not dest.exists(),'Stereo used')
        else:
            need(r['status']=='clock_unjoined' and r['channels']==1 and sha(dest)==r['product'],'Frame digest')
    return len(want)

def check():
    fixture()
    records=read(STAGE/'PREFLIGHT_REPORTS.json')
    status=read(STAGE/'ROW_STATUS.json')
    need(set(records)=={k for k,row in status['positions'].items() if row[0] in ('local','closed')},'Unreported position')
    for k,entry in records.items():
        path=REPO/'docs/exchange/r48'/(k+'.md')
        need(sha(path)==entry['source'],'Report digest')
    covered=[];pending=[];audio={}
    for path in sorted(LOCAL.glob('*/BLOCK_DONE.json')):
        tag=path.parent.name
        if tag.startswith(('ns-','nu-','nv-','nw-','nt-')):
            x=audit_control(tag)
            p=STAGE/(tag.removesuffix('-repair1').upper()+'_CHECK.json')
            if not p.exists():pending.append(tag);continue
            obj=read(p)
            need(all(obj[k]==v for k,v in x.items()),'Report recount')
            covered.append(tag)
        elif tag.startswith('frames-'):
            audio[tag]=audit_extraction(tag)
    return dict(reports=len(records),recounted=covered,needs_filing=pending,inventory=audio,
                human_admission=False,independent_estimator_replay=False,release=False)

if __name__=='__main__':
    print(json.dumps(check(),sort_keys=True))
