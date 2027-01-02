"""Week 20 · R1 control accounting. No human scoring or external release.

DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Check every source in either direction. Replacing a failed bank with
a passing one biases eligibility upward. Dropping verified positives
biases it downward. Reject any mismatch in the original source hashes.
Under the null, an absent or partial receipt cannot license a comparison.
Under the alternative, verified evidence for one cohort must not silently
qualify a different one. Skipping a failed depth can inflate support and
yield a false positive. Dropping a successful cohort can hide a real signal.
Verdict bands per arm, exhaustive:
Exact source, depth, approval and artifact chain or fail the handoff.
An instrument hold has positive evidence. Missing data remain pending.
Only the full verified mode can propose R1. No release follows here.
"""
from . import week20_assurance as audit
from . import week20_depth_check as depth
from .week20_gate import (DESIGN, HOLDS, LOCAL, R, STAGE, completed, controls,
                          need, read, sha, tick)

FILES = audit.FILES + depth.FILES + ['week20_assurance.py','week20_depth_check.py',
    '../../../docs/design/stage-15/week20/RESERVE_HANDOFF.md',
    '../../../results/phase_2_4_stage_15/WEEK20/CONTROL_RECOUNT.json',
    '../../../results/phase_2_4_stage_15/WEEK20/WAVE_INPUT_AUDIT.json',
    '../../../results/phase_2_4_stage_15/WEEK20/MASK_REHEARSAL.json']
HUMAN = False
PEAK = 1
SOURCES = depth.bank.SOURCES
DEPTHS = list(depth.bank.DEPTHS)
BASE = dict(rt='rt-primary',c1='actual-c1-repair1',urai='actual-urai')
TAGS = dict(audit.PARENTS, chess='pace01',case='mix-case',c2='mx-c2',
            c2b='mx-c2b',sun='mx-sun',**{'0019':'lag-0019','0052':'lag-0052'})


def receipt(tag):
    d = LOCAL/tag
    v = completed(tag)
    m = read(d/'REVIEW.json')
    u = read(d/'EXECUTE_JOB_USAGE.json')
    need(m['tag']==tag and m['fixture'] is True and not m['release'] and not m['gpu']
         and m['threads']==1 and u['includes_all_descendants_and_exited_processes']
         and not v['release'], 'Unverified attempt')
    return v, sha(d/'BLOCK_DONE.json')


def candidate(tag,k):
    v,stamp = receipt(tag)
    need(v['human_fold'] and v['draws']==2000 and v['source']==k and
         v['candidate']==sha(LOCAL/tag/'CANDIDATE.json'), 'Candidate identity')
    return stamp


def local():
    holds = read(DESIGN/'BIND_VERIFIED.json')['holds']
    records = read(STAGE/'CONTROL_RECOUNT.json')
    need(holds==HOLDS and len(records)==len(TAGS) and
         set(R['arms'])==set(TAGS)|set(holds)|set(SOURCES) and
         len(TAGS)+len(holds)+len(SOURCES)==len(R['arms']), 'Unaccounted source')
    rows = {k:dict(verified=True,eligible=False,depths=[],reason=r) for k,r in holds.items()}
    for k,tag in TAGS.items():
        record = records['W20-'+R['arms'][k]+'-'+k]
        v,stamp = receipt(tag)
        need(record['terminal']==stamp and record['review']==sha(LOCAL/tag/'REVIEW.json')
             and v['panels']==record['n']==200 and v['source']==record['source']==k
             and v['chunks']==record['panel_hashes'] and v['counts']==record['counts']
             and v['eligible'] is record['eligible'] is (k in BASE)
             and not v['human_fold'], 'Parent mismatch '+k)
        need([sha(LOCAL/tag/'work'/('%04d.json'%j)) for j in range(0,200,10)]==v['chunks'],
             'Control chunks')
        row = rows[k] = dict(verified=True,eligible=False,calibration=stamp,depths=[200])
        if k in BASE:
            t = 'recount-'+k
            v,digest = receipt(t)
            need(v==audit.audit(k) and v['verified'] and v['prefix_verified']
                 and read(STAGE/('R1_'+k.upper()+'_RECOUNT.json'))==dict(v,check_terminal=digest)
                 and sorted(map(int,v['checkpoints']))==DEPTHS, 'Independent decisions')
            row.update(parent=candidate(BASE[k],k),depths=DEPTHS,eligible=v['eligible'],recount=digest)
            if k!='rt':
                ext,proof = receipt('distant-'+k)
                row['extension_check'] = proof
                if ext['eligible']:
                    row['extension_parent'] = candidate('mask-'+k,k)
    return rows


def packet(rows):
    need(set(rows)==set(R['arms']), 'Open source')
    for k,v in rows.items():
        need(v['verified'] is True and type(v['eligible']) is bool, 'Unverified disposition')
        if k in HOLDS:
            need(v['depths']==[] and not v['eligible'] and v.get('reason')==HOLDS[k], 'Hold')
        else:
            need(v['depths'] in ([200],DEPTHS) and v.get('calibration'), 'Incomplete bank')
            if v['depths']==[200]:
                need(not v['eligible'] and not v.get('parent'), 'Premature eligibility')
            else:
                need(v.get('parent') and v.get('recount'), 'Missing parent or depth verification')
    return dict(tier='R1',complete=True,verified=True,sources=rows,human_fold=False,release=False)


def remote_block(batch,keys):
    folder = depth.parent.SPARK/batch
    root = folder/'control'
    end = read(root/'BLOCK_DONE.json')
    need(not (root/'FAILED.json').exists() and end['release'] is False
         and end['ticket']==sha(folder/'TICKET.json') and set(end['exits'])==set(keys)
         and all(end['exits'][k]==read(root/k/'EXIT.json') and end['exits'][k]['exit']==0
                 for k in keys), 'Incomplete or conflicting host receipt')
    return sha(root/'BLOCK_DONE.json')


def review(args):
    mode, = args
    need(mode in ('local','full'), 'Mode')
    need(depth.parent.ticket('geometry02')['jobs']==list(SOURCES), 'Wrong B assignment')
    evidence = dict(inputs={k:sha(STAGE/('R1_'+k.upper()+'_RECOUNT.json')) for k in BASE},
                    bind=sha(DESIGN/'BIND_VERIFIED.json'))
    if mode=='full':
        evidence['local'] = receipt('reserve-local-check')[1]
        evidence['bank'] = remote_block('geometry02',SOURCES)
        passed = []
        for k in SOURCES:
            v,proof = receipt('readback-'+k)
            evidence[k] = dict(initial=proof)
            if v['eligible']:
                passed.append(k)
                evidence[k].update(parent=candidate('acoustic-'+k,k),
                                   recount=receipt('depth-'+k)[1])
        if passed:
            evidence['deep'] = remote_block(depth.ATTEMPT,passed)
    return evidence


def execute(d,rec):
    rows = local()
    tick(d,'original controls and independent decisions',len(rows))
    pending = dict(verified=True,complete=False,sources=rows,waiting=list(SOURCES),
                   human_fold=False,release=False)
    if rec['args']==['local']:
        return pending
    need(receipt('reserve-local-check')[0]==pending, 'W receipts changed')
    for k in SOURCES:
        v,proof = receipt('readback-'+k)
        need(v==depth.parent.recount_source('geometry02',k), 'Parent readback')
        row = rows[k] = dict(verified=True,eligible=False,calibration=proof,depths=[200])
        if v['eligible']:
            w,stamp = receipt('depth-'+k)
            need(w==depth.audit(k) and w['verified'] and sorted(map(int,w['depths']))==DEPTHS
                 and w['depths']['200']['counts']==v['counts']
                 and w['depths']['200']['eligible'] is True and w['depths']['200']['leakage']==v['leakage'],
                 'Changed acoustic prefix')
            row.update(recount=stamp,depths=DEPTHS,eligible=w['eligible'],parent=candidate('acoustic-'+k,k))
        tick(d,'authenticated decisions',len(rows))
    need(rec['parameters']==review(rec['args']), 'Changed during inspection')
    return packet(rows)


def fixture():
    sample = {k:dict(verified=True,eligible=False,depths=[200],calibration='known')
              for k in R['arms']}
    for k,r in HOLDS.items():
        sample[k].update(reason=r,depths=[])
    full = dict(verified=True,eligible=True,depths=DEPTHS,parent='known',
                recount='known',calibration='known')
    sample['c1'] = full
    sample['c3'] = dict(full,eligible=False)
    need(packet(sample)['complete'], 'Mixed outcomes')
    for mutation in (None,dict(full,verified=False),dict(full,depths=[200]),
                     dict(full,recount=None),dict(full,depths=[200,2000])):
        bad = sample.copy()
        bad.pop('c3')
        if mutation is not None:
            bad['c3']=mutation
        try:
            packet(bad)
        except ValueError:
            continue
        raise ValueError('Incomplete packet accepted')
    return bool(controls())
