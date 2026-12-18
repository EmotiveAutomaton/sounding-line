"""Assemble the registered Week 12 checks from verified aggregate reports."""
from math import isfinite
from pathlib import Path

from runners.stage14.common import read, filehash
from . import week12 as w
from .week11_r44_common import ROOT, check, result, summary

PUBLIC = ROOT.parent.parent / 'WEEK12'
INVENTORY = w.PREFIX + 'HARD-list-retry1'
LEGS = ('replay', 'halves', 'early')


def records():
    inventory = result(INVENTORY)['rows']
    if len({r['key'] for r in inventory}) != 42 or [sum(r[s] for r in inventory) for s in LEGS] != [42,42,19]:
        raise ValueError('HARD inventory changed')
    for row in inventory:
        for leg in LEGS:
            if not row[leg]:
                continue
            key = 'HARD-' + row['key'] + '-' + leg
            path = PUBLIC / (key + '.json')
            record = read(path)
            unit = record['attempt']
            if w.name(unit) != key or record['unit'] != key or record['aggregate']['unit'] != unit:
                raise ValueError('Wrong attempt for ' + key)
            if filehash(ROOT/unit/'COMPLETE.json') != record['terminal_sha256'] or result(unit) != record['aggregate']:
                raise ValueError('Receipt mismatch for ' + key)
            yield row, leg, path, record


def design(u):
    if w.name(u) != 'HARD-table':
        raise ValueError(u)
    parents = [INVENTORY]
    pins = {}
    for _, _, path, record in records():
        pins[path] = filehash(path)
        parents.append(record['attempt'])
    for unit in parents:
        terminal = ROOT/unit/'COMPLETE.json'
        proof = read(terminal)
        if not proof.get('verified') or proof['unit'] != unit:
            raise ValueError('Unverified parent ' + unit)
        pins[terminal] = filehash(terminal)
        pins[ROOT/unit/'execute_SUMMARY.json'] = proof['results']['execute_SUMMARY.json']
    return w.plan('HARD inventory and 103 verified aggregate checks', pins, parents, 600, 1, [Path(__file__)])


def assemble(inventory, checks):
    rows = []
    for fit in inventory:
        key = fit['key']
        row = dict(key=key, report=fit['report'], call=fit['call'])
        original = None
        for leg in LEGS:
            if not fit[leg]:
                row[leg] = 'not applicable'
                continue
            check = checks[key, leg]
            vals = [q['val'] for q in check['quantities']]
            if not all(isfinite(x) for x in vals):
                raise ValueError('Missing estimate for ' + key)
            if leg == 'replay':
                original, replay = vals
                match = abs(original - replay) <= .005 if key in (
                    'W10-OWN1-all-heldback-b2-c2', 'T91-rank-0056', 'T91-rank-0057'
                ) else format(original, '.3f') == format(replay, '.3f')
                decision = 'reproduces' if match else 'differs'
            else:
                filed, left, right = vals
                if filed != original:
                    raise ValueError('Split uses a different original for ' + key)
                signs = {(v > 0) - (v < 0) for v in (filed, left, right)}
                decision = 'sign kept' if len(signs) == 1 else 'sign changed'
            if decision != check['decision']:
                raise ValueError('Decision mismatch for ' + key + ' ' + leg)
            row[leg] = decision
        row['exception'] = any(row[k] in ('differs','sign changed') for k in LEGS)
        rows.append(row)
    return sorted(rows, key=lambda r: (not r['exception'], r['key']))


def fixture():
    def entry(word, *vals):
        return dict(decision=word, quantities=[dict(val=v) for v in vals])
    inv = [dict(key=k, report=k, call='test', replay=True, halves=True, early=k=='C') for k in 'ABC']
    checks = {(k,'replay'):entry('reproduces',-.1,-.1001) for k in 'ABC'}
    checks.update({(k,'halves'):entry('sign kept',-.1,-.3,-.2) for k in 'ABC'})
    checks['B','replay'] = entry('differs',-.1,-.102)
    checks['C','early'] = entry('sign changed',-.1,-.1,.1)
    rows = assemble(inv, checks)
    assert [r['key'] for r in rows] == ['B','C','A'] and rows[-1]['early'] == 'not applicable'
    checks['C','early']['decision'] = 'sign kept'
    try:
        assemble(inv, checks)
    except ValueError as exc:
        assert 'Decision mismatch' in str(exc)
    else:
        raise AssertionError('Accepted a contradictory sign')
    return dict(exceptions_first=True, ineligible=True, contradictory_sign_rejected=True)


def run(u,d,mode):
    checks = {(r['key'],leg):rec['aggregate'] for r,leg,_,rec in records()}
    rows = assemble(result(INVENTORY)['rows'], checks)
    quantities = []
    for leg, label, word in zip(LEGS, ('Estimates reproduced','Sign kept in both person halves',
                                      'Sign kept on earlier and later days'), ('reproduces','sign kept','sign kept')):
        applicable = [r for r in rows if r[leg] != 'not applicable']
        quantities.append(dict(label=label, val=sum(r[leg]==word for r in applicable), n=len(applicable), unit='estimates'))
    exceptions = sum(r['exception'] for r in rows)
    quantities.append(dict(label='Estimates with any disagreement', val=exceptions, n=len(rows), unit='estimates'))
    summary(d,u,rows=rows,quantities=quantities,decision='description',
            source='The Week 12 inventory and the released replay and split tables.',
            sample='42 estimates from 32 reports. Only 19 estimates support a within-person split by day.',
            method='Match the original estimate to three decimals or within 0.005 for randomized fits. Compare each half with the original sign without a magnitude threshold.',
            basis=f'{exceptions} of {len(rows)} estimates had a replay difference or a change of sign. [All estimates and checks](../WEEK12_HARD_TABLE.md).',
            limit='These checks reuse the original sources. A matching sign can accompany a smaller estimate and does not establish replication in a new population.')
