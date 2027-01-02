"""Terminal markers for verified Week 18 blocks, independent of scientific disposition.

DESIGN CHECK (2026-12-27)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction: under the null a missing worker or
partial block must never acquire a success marker. Under the alternative
a full, verified block must end process supervision even on a scientific
hold. The failure direction is a false alarm when status is missing,
or false completion when the charge or worker set is incomplete.
Verdict bands per arm, exhaustive: reject missing or repeated workers,
wrong totals, unverified inputs and incomplete coverage. Otherwise emit
only the operational completion with its separate decision unchanged.
"""
from math import isfinite
from pathlib import Path
import re

from runners.drive.cards import week18_queue as w


def terminal(result, key, expected):
    """Call after the card's aggregate verifier. Never infer success from file presence."""
    need = w.require
    need(isinstance(expected, int) and expected > 0 and isinstance(result, dict)
         and not set(result).intersection(('at','status','scientific_verdict'))
         and isinstance(key, str) and re.fullmatch('[0-9a-f]{64}', key)
         and result.get('review') == key and result.get('release') is False
         and result.get('human_fold') is False, 'Unverified block')
    records = result.get('receipts')
    need(isinstance(records, list) and len(records)==expected, 'Incomplete receipts')
    seen = set()
    outputs = set()
    cpu = 0.
    for row in records:
        who = row['worker']
        ident = (who['pid'],who['created_ticks'])
        charge = row['cpu_seconds']
        need(ident not in seen and all(type(i) is int and i>0 for i in ident)
             and row['review']==key and isfinite(charge) and charge>0
             and re.fullmatch('[0-9a-f]{64}', row['terminal'])
             and row['terminal'] not in outputs, 'Worker receipt')
        seen.add(ident)
        outputs.add(row['terminal'])
        cpu += charge
    need(isfinite(cpu) and cpu==result['cpu_seconds'], 'Incomplete charge')
    return dict(**result, status='COMPLETE', scientific_verdict=False)


def seal(path, result, key, expected):
    """Write a fresh marker. Never replace or rewrite a historical terminal."""
    path = Path(path)
    w.require(path.parent.resolve().is_relative_to(w.STORE.resolve())
              and path.name in ('BLOCK_DONE.json','RECONCILED.json')
              and not path.exists() and not (path.parent/'FAILED.json').exists(),
              'Existing, conflicting or unrelated receipt')
    body = terminal(result,key,expected)
    record = dict(at=w.now(), **body)
    w.freeze(path,record)
    w.require(w.read(path)==record,'Unstable receipt')
    return w.filehash(path)


def fixture():
    key='f'*64
    row=dict(worker=dict(pid=21,created_ticks=1),review=key,
             cpu_seconds=1.,terminal='1'*64)
    second=dict(row,worker=dict(pid=22,created_ticks=2),terminal='2'*64)
    example=dict(receipts=[row,second],cpu_seconds=2.,review=key,release=False,
                 human_fold=False,decision={'state':'control hold'})
    ok=terminal(example,key,2)
    w.require(ok['status']=='COMPLETE' and ok['decision']==example['decision']
              and not ok['scientific_verdict'] and 'status' not in example, 'Notification scope')
    for change in [dict(receipts=[row]),dict(receipts=[row,row]),dict(cpu_seconds=3.),
                   dict(review='0'*64),dict(status='waiting'),dict(human_fold=True),
                   dict(release=True),dict(receipts=[row,dict(second,terminal=row['terminal'])])]:
        try:
            terminal({**example,**change},key,2)
        except RuntimeError:
            continue
        raise RuntimeError('Bad terminal accepted')
    return True
