"""Verify two local terminals and release only the registered aggregates."""
import csv
import io

import numpy as np

from runners.drive.cards import week17_esm_cal as c
from runners.stage14.common import REPO, filehash, read
from tools import r48_reports as rr, week17_esm as queue
from tools.week11_reports import field, save

require = c.require
LABELS = ['2D null', '3D null', '+0.08 SD', '+0.15 SD', '+0.25 SD']


def proof(name):
    roots = [p for p in queue.RAW.glob(name + '*') if (p / 'COMPLETE.json').exists()]
    require(len(roots) == 1, 'Missing or duplicate terminal')
    d, = roots
    done = read(d / 'COMPLETE.json')
    cost = read(d / 'COST.json')
    plan = read(d / 'RESERVATION.json')
    start = read(d / 'START.json')
    spec = queue.validate(plan['review'])
    blk = queue.STATE / 'blocks' / plan['block']
    terminal = read(blk / 'BLOCK_DONE.json')
    require(terminal['states'][name] == 'complete' and terminal['plan'] == filehash(blk / 'PLAN.json')
            and plan['review'] in read(blk / 'PLAN.json')['items'], 'Block proof')
    require(done['verified'] and done['unit'] == spec['unit'] == name and
            done['review'] == start['review']['hash'] == plan['review']['hash'] and
            not (d / 'FAILED.json').exists(), 'Unit proof')
    for k in ('checks', 'cost', 'result'):
        require(filehash(d / (k.upper() + '.json')) == done[k + '_sha256'], k)
    require(cost['usage_sha256'] == filehash(d / 'EXECUTE_JOB_USAGE.json') and
            cost['reservation_sha256'] == filehash(d / 'RESERVATION.json') and
            cost['cpu_seconds'] > 0, 'Charge')
    checks = read(d / 'CHECKS.json')
    require(checks['replayed'] and len(checks['files']) == 2 and
            all(filehash(d / f) == h for f, h in checks['files'].items()), 'Checkpoint')
    require(start['threads'] == 1 and all(n == 1 for _, n in read(d / 'THREADS.json')['pools']), 'Threads')
    data = read(d / 'RESULT.json')
    require(data['unit'] == name and len(data['rows']) == 4, 'Wrong result')
    return dict(completed=done['at'], review=done['review'], cpu_seconds=cost['cpu_seconds'],
                terminal_sha256=filehash(d / 'COMPLETE.json')), data


def verify():
    audit = [proof(u) for u in (c.UNIT, c.CHECK)]
    a, b = [v[1] for v in audit]
    require(a['joint'] == b['joint'] and a['passed'] == b['passed'], 'Different decisions')
    errors = []
    for j, (x, y) in enumerate(zip(a['rows'], b['rows'], strict=True)):
        require(x['source'] == c.DIARIES[j % 2] and x['people'] >= 11, 'Release floor')
        require({k: v for k, v in x.items() if k != 'estimates'} ==
                {k: v for k, v in y.items() if k != 'estimates'}, 'Different pairs or bank')
        err = np.abs(np.asarray(x['estimates']) - np.asarray(y['estimates']))
        require(err.shape == (3 if j < 2 else 2, 3) and np.all(err <= 1e-8), 'Replay drift')
        errors.append(float(err.max()))
    return audit, errors


def summarize(v):
    return v['source'] + ' ' + {'negative': 'Contest minus Exclusion',
        'comfort': 'respect minus social comfort', 'proxy': 'elevated minus ordinary respect (proxy)'}[v['contrast']]


def table(data, errors, check):
    rows = []
    for v, error in zip(data['rows'], errors, strict=True):
        prefix = summarize(v) + ' · '
        def add(label, value, lo='', hi='', kind='descriptive'):
            rows.append(field(prefix + label, value, v['people'], lo, hi, kind, v['pairs']))
        if check:
            add('largest absolute estimate or interval discrepancy', error, kind='control')
            add('pair identity agreed', 1, kind='control')
            add('calibration counts agreed', 5, kind='control')
            continue
        names = {'negative': ['push', 'withdrawal', 'agency'],
                 'comfort': ['agency', 'giving help'], 'proxy': ['agency', 'reverse unfriendliness']}[v['contrast']]
        for name, values in zip(names, v['estimates'], strict=True):
            add(name, *values)
        for name, value in zip(['pleasure balance', 'activation balance'], v['balance'], strict=True):
            add(name + ' (SD)', value, kind='control')
        for name, value in zip(LABELS, v['counts'], strict=True):
            rows.append(field(prefix + name + ' detections', value, 200, kind='control', unit='panels'))
    if not check:
        for name, value in zip(LABELS, data['joint'], strict=True):
            rows.append(field('Both negative contrasts · ' + name + ' detections', value, 200,
                              kind='control', unit='panels'))
    return rows


def file_reports():
    audit, errors = verify()
    specs = read(rr.SPECS)
    for check, (proof_record, data) in enumerate(audit):
        key = data['unit']
        rows = table(data, errors, check)
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=rr.FIELDS, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        body = buf.getvalue().encode('utf8')
        csv_path = rr.OUT / (key + '.csv')
        require(not csv_path.exists() or csv_path.read_bytes() == body, 'Projection changed')
        csv_path.write_bytes(body)
        path = c.base.PUB / (key[4:] + '.json')
        record = dict(unit=key, scope='replay' if check else 'descriptive follow-up',
                      **proof_record, released=rows, table_sha256=filehash(csv_path),
                      calibration_passed=data['passed'], paired_replay=True)
        require(not path.exists() or read(path) == record, 'Evidence drift')
        save(path, record)
        source = ('OpenESM [0057](https://zenodo.org/records/17361658) and '
                  '[0056](https://zenodo.org/records/17386601), CC BY 4.0. '
                  'The size counts people and observations count one-use pairs. Synthetic rows count panels.')
        sample = ('Match within people and communication mode on separate satisfaction and activation deciles. '
                  'Use the original full-range encounter pairs for the negative contrast. '
                  'For the positive contrasts require both ratings at or above their diary medians. '
                  '0057 omits positive matches in historical groups that would create a cell below eleven people.')
        limit = ('Same-interaction self-reports cannot establish causality. Social comfort approximates belonging. '
                 '0056 lacks the literal mirror. Low hostility cannot establish affection or giving.')
        if check:
            question = 'Did a separate implementation reproduce the diary differences and controls?'
            prediction = 'Every pair and control count should match. Require absolute errors at most 1e-8.'
            method = ('Rebuild strata by ordered lists, recompute item scores, resample whole people by indexing '
                      'and interpolate sorted percentile bounds. The implementations share source validation, '
                      'disclosure checks, seed schedule, synthetic stimuli and decision rules.')
            verdict, basis = 'reproduced', 'All ten estimates and twenty interval bounds agreed. The bank decisions matched.'
            limit += ' Numerical replication does not supply a second human sample.'
        else:
            question = 'How do paired actions differ across social encounters at similar pleasure and activation?'
            prediction = ('Contest should show more push and agency and less withdrawal than Exclusion. '
                          'Respect should show more agency and less giving than social comfort. '
                          'The separate 0056 proxy compares elevated with ordinary respect.')
            method = ('Compare reports of being criticized or upstaged with those of being ignored or sidelined. '
                      'In 0057 compare the larger positive person-centered lift, respect or social comfort. '
                      'In 0056 contrast above-median with exactly median respect within person. '
                      'Use means of standardized items. Resample whole people 2,000 times for pair-weighted '
                      'differences with marginal 95% percentile intervals. Require all predicted signs with '
                      'oriented lower limits above zero. The matched-layout errors-in-variables simulation '
                      'uses .65 reliability. Allow at most 10 calls per null, 18 pooled and require '
                      'nondecreasing recovery reaching 170/200 at .15 SD. Require at least 20 people and '
                      'absolute state differences below .05 SD for qualification. The joint row requires '
                      'both negative contrasts on the same panel. The two-diary registration defines the simulators and gates.')
            verdict = 'descriptive'
            basis = ('All calibration gates cleared. Prior observations informed this follow-up.' if data['passed']
                     else 'Joint recovery reached 110/200 at .15 SD against 170 required. Only the 0057 positive procedure cleared calibration. Contest coincided with more push, less withdrawal and more agency in both diaries. Agency was also higher with respect. Both care intervals included zero.')
            basis += ' The separate implementation reproduced all estimates, intervals and counts.'
        spec = dict(week=17, question=question, short=question, record=path.relative_to(REPO).as_posix(),
                    prediction=prediction, source=source, sample=sample, method=method, verdict=verdict,
                    basis=basis, limit=limit, headline=rows[0]['quantity'], status=verdict.capitalize(),
                    withheld='Only aggregate cells with at least eleven contributors and safe historical differences. '
                             'No rows, pair keys or individual values are released.', **{'class': 'P'})
        require(key not in specs or specs[key] == spec, 'Report changed')
        specs[key] = spec
    save(rr.SPECS, specs)
    rr.build()
    rr.build(check=True)


if __name__ == '__main__':
    file_reports()
