"""File the home-only speech disposition and the two R47 voice comparisons.

DESIGN CHECK (2026-12-25)
Reporting checks follow LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: a changed reference panel can inflate
agreement under the null or dilute a real channel contrast. Verify the two
axes independently. Never infer a sealed estimate from a support flag.
Verdict bands per arm, exhaustive: reject drift, file a refusal on a failed
control, retain only verified descriptions. No protected inference.
"""
import csv
import hashlib
import io
import math
import time
from pathlib import Path

import numpy as np

from runners.drive.cards import week17 as w, week17_candor_pair as calls, week17_intake_pair as intake
from runners.drive.cards.week15 import require
from runners.stage14.common import REPO, filehash, freeze, now, read
from tools import r48_reports as rr, week17_advance as chain
from tools.week11_reports import field, save
from tools.week17_batch_reports import receipt

CALL = 'DERIVE-candor'
BATCH = ('DERIVE-emogator', 'DERIVE-cremad')
HEADER = (','.join(rr.FIELDS) + '\n').encode('utf8')


def verified(k):
    folder, meta, obj = receipt(k, [k] if k == CALL else BATCH)
    token = meta['review']
    review = read(w.STATE/'reviews'/read(folder/'RESERVATION.json')['review']['review'])
    module = calls if k == CALL else intake
    done = read(folder/'COMPLETE.json')
    for name in ('RESULT', 'CHECKS', 'COST'):
        require(done[name.lower()+'_sha256'] == filehash(folder/(name+'.json')), 'Terminal evidence')
    require(done['verified'] and read(folder/'EXECUTE_JOB_USAGE.json')['exit_code'] == 0
            and review['pins'][str(Path(module.__file__).resolve())] == filehash(Path(module.__file__))
            and obj == module.assemble('W17-'+k, folder, token, replay=True), 'Receipt replay')
    return folder, meta, obj


def pack(k, meta, spec, rows, scope):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rr.FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    payload = buf.getvalue().encode('utf8')
    require((k == CALL and not rows and payload == HEADER) or
            (k in BATCH and rows and len({r['quantity'] for r in rows}) == len(rows)), 'Release scope')
    if rows:
        spec['headline'] = rows[0]['quantity']
    spec.update(week=17, short=spec['question'], record=(w.PUB/(k+'.json')).relative_to(REPO).as_posix())
    spec['class'] = 'S' if k == CALL else 'P'
    return dict(meta, scope=scope, table_sha256=hashlib.sha256(payload).hexdigest(),
                disposition=spec['verdict'], released_rows=len(rows)), spec, payload


def check_private(obj):
    require(obj['unit'] == 'W17-'+CALL and obj['status'] == 'descriptive' and obj['sample'] == 1
            and len(obj['rows']) == 1 and obj['rows'][0]['release'] is False
            and obj['rows'][0]['passes'] == 2 and set(obj['rows'][0]) == {'charged', 'passes', 'release'},
            'Only a withheld status is eligible')


def home_report():
    folder, meta, obj = verified(CALL)
    check_private(obj)
    require(folder == chain.call_dir() and folder.name == 'W17-'+CALL+'-repair1', 'Review retry chain')
    failed = w.RAW/('W17-'+CALL)
    meta.update(previous_failure_sha256=filehash(failed/'FAILED.json'),
                previous_cpu_seconds=read(failed/'COST.json')['cpu_seconds'])
    spec = dict(
        question='Does vocal delivery add information beyond words in conversations between strangers?',
        prediction='The registered expectation was better prediction when vocal cues accompany the words. This comparison was descriptive.',
        source='CANDOR conversations and surveys. The access agreement protects individual records. The study registration confines numerical comparisons to the workstation.',
        sample='The analysis requires repeat speakers with matched text, voice measurements and survey responses. No analytical sample size has been cleared.',
        method='Compare a text model with a model that also uses one-second vocal measurements. Keep speakers and their conversation partners together in the same test fold. Evaluate changes in affect, other self-reports and partner ratings separately.',
        verdict='Withheld',
        basis='The repeated local computation passed its integrity check. The registered operator returned a closed release flag.',
        limit='The measurements lack the original waveform detail. The execution check establishes no direction or size for the comparison.',
        withheld='The home-only protocol returned release=false. No disclosure form was opened. A numerical report would require an authorized release design registered in advance, checks against earlier groupings and their complements, at least eleven distinct people per cell, and clearance through the installed gate.',
        status='Withheld under the home-only protocol', no_headline='No numerical release')
    return pack(CALL, meta, spec, [], 'support')


def bank(arm):
    results = {mode: intake.component(name) for name, (a, mode) in intake.cal.GRID.items() if a == arm}
    require(set(results) == {'null', 'planted'} and all(0 <= n <= 200 for n in results.values()),
            'Calibration layout')
    passed = results['null'] <= 10 and results['planted'] >= 160
    table = [field(label, results[name], 200, kind='control', unit='simulated panels')
             for name, label in [('null', 'Positive calls without a signal'),
                                 ('planted', 'Positive calls with a known signal')]]
    return passed, table


def memberships(universe, groups):
    """Every nonempty joint group, including people absent from all rows."""
    from collections import Counter
    require(all(g <= universe and len(g) >= 11 for g in groups), 'Unknown or sparse membership')
    counts = Counter(tuple(x in group for group in groups) for x in universe)
    return bool(counts) and all(n >= 11 for n in counts.values())


def support():
    # Read only the grouping keys. Never read a response or the recording here.
    keys = intake.cal.layout('C1')
    actors, _, clip, channel, judge = keys
    keep, _, side, _ = intake.cal.split(keys)
    used = set(actors[keep])
    require(memberships(set(actors), [used]), 'Actor release boundary')
    layout = []
    for role in (0, 1):
        universe = set(judge[side == role])
        panels = [set(judge[(side == role) & keep[clip] & np.isin(channel, modes)])
                  for modes in ([0, 1], [0], [1], [2])]
        layout.append((universe, panels))
    require(not layout[0][0] & layout[1][0], 'Scoring panel overlap')
    return len(used), int(keep.sum()), layout


def paired_rows(results, speakers, clips, layout):
    require(len(results) == 4 and speakers >= 11 and clips >= speakers, 'Unpaired comparison')
    names = ['Voice minus face', 'Voice alone', 'Face alone', 'Voice and face']
    table = []
    # A contrast and either component would recover the other by subtraction.
    # Check the individual modalities as a pair, never greedily one at a time.
    def permitted(indices):
        return all(memberships(people, [groups[j] for j in indices]) for people, groups in layout)

    require(permitted([0]), 'Review contrast support')
    included = [0, 3] if permitted([0, 3]) else [0]
    if permitted([*included, 1, 2]):
        included.extend([1, 2])
    for i, (item, name) in enumerate(zip(results, names, strict=True)):
        expected = len(layout[1][1][i])
        require(item['n'] == speakers and item['judges']['n'] == expected
                and math.isclose(item['mean'], item['judges']['mean'], abs_tol=1.e-10, rel_tol=0),
                'Axis mismatch')
        for axis in (item, item['judges']):
            require(axis['draws'] == 2000 and axis['n'] >= 11 and axis['lo'] < axis['hi']
                    and all(math.isfinite(axis[k]) for k in ('mean', 'lo', 'hi')), 'Unsupported interval')
        if i not in included:
            continue
        for label, axis, unit in [('actors', item, 'actors'), ('judges', item['judges'], 'scoring judges')]:
            table.append(field(name+' · resampling '+label, axis['mean'], axis['n'],
                               axis['lo'], axis['hi'], obs=clips, unit=unit))
    require(0 in included and len(table) == 2*len(included), 'Paired result requires a disclosure review')
    return table, [s for i, s in enumerate(names) if i not in included]


def source_report(k):
    folder, meta, obj = verified(k)
    arm = intake.GRID[obj['unit']]
    proof = intake.cal.receipt(arm)
    require(proof['unit'] == obj['unit'] and proof['trigger'] == arm, 'Source mismatch')
    require(proof['terms'] == {
        'A4': 'd88741f2c8ccc62aabfe0dfdb8f4d13af8bec179721bcc9d16813cba97cf854d',
        'C1': '6bf0401ee5e16a8ca0f09ff932557c33f991e5f44610822f39c6c7b09be1e96b'
    }[arm], 'Recheck retained terms')
    passed, controls = bank(arm)
    meta.update(controls={mode: filehash(w.RAW/name/'COMPLETE.json')
                         for name, (a, mode) in intake.cal.GRID.items() if a == arm})
    data = read(folder/'cell-source.json')['data']
    gates = ('Each control used 200 simulated panels. Admission required at most ten positive calls '
             'under the null and at least 160 with the planted signal.')
    if arm == 'A4':
        require(not passed and data == dict(held=True, release=False, rows=[dict(hold='Synthetic calibration')])
                and obj['status'] == 'held' and (proof['records'], proof['groups'], proof['categories']) ==
                (32090, 357, 30), 'Expected calibration closure')
        failures = []
        if controls[0]['estimate'] > 10:
            failures.append('the null exceeded its false-call limit')
        if controls[1]['estimate'] < 160:
            failures.append('recovery fell below its floor')
        reason = ' and '.join(failures)
        spec = dict(
            question='Do short vocal sounds resemble their intended category across speakers?',
            prediction='A held-out sound should fall closer to its own category than to competing categories.',
            source='[EmoGator contributors](https://github.com/fredbuhl/EmoGator), [original study](https://arxiv.org/abs/2301.00508). Apache 2.0. The acoustic projection stays local.',
            sample=f"The inventory covers {proof['groups']} speakers and {proof['records']:,} sounds in {proof['categories']} categories after removing duplicate recordings. Only the grouping layout entered the controls.",
            method='Hold out whole speakers. Compare squared distances to the intended category and the average rival using category means learned from other speakers. Count a positive call when the lower speaker bound exceeds zero. '+gates,
            verdict='Calibration hold',
            basis='The comparison stopped before human acoustic scoring because '+reason+'.',
            limit='The controls test the measurement procedure. The human prediction remains open.',
            withheld='No human estimate or interval was computed. A new comparison requires a separately validated calibration. The original gate stands.',
            status='Control counts in full')
        return pack(k, meta, spec, controls, 'synthetic')
    require(passed and obj['status'] == 'descriptive' and not data['held']
            and (proof['actors'], proof['clips'], proof['rater_tokens'], proof['responses'], proof['omitted']) ==
            (91, 7404, 2443, 218565, 38), 'C1 support')
    schema = read(intake.cal.location('C1')/'SCHEMA.json')
    require(schema['schema']['channel'] == {'1':'voice only', '2':'face only', '3':'audiovisual'}, 'Channel coding')
    speakers, clips, layout = support()
    table, omitted = paired_rows(data['rows'], speakers, clips, layout)
    require(omitted == ['Voice alone', 'Face alone'], 'Review channel support')
    spec = dict(
        question='Do clearer acoustic cues predict more agreement from voices than from faces?',
        prediction='Acoustic resemblance to the intended emotion should track agreement more strongly in the voice condition. This is descriptive.',
        source='[CREMA-D](https://github.com/CheyneyComputerScience/CREMA-D), [Cao and colleagues (2014)](https://doi.org/10.1109/TAFFC.2014.2336244). ODbL 1.0 and DbCL 1.0. Recordings and responses stay local.',
        sample=f"After {proof['omitted']} exclusions the archive contains {proof['clips']:,} clips, {proof['responses']:,} responses and {proof['rater_tokens']:,} judges. Both judge panels covered every modality on {clips:,} clips from {speakers} actors.",
        method='Measure resemblance by the squared distance advantage of the intended emotion over other emotions, using duration, root mean square amplitude, peak amplitude and sign changes. Learn category means on other actors. For each clip, a scoring judge earns the fraction of independent reference judges who chose the same label. Center resemblance within actor, multiply by agreement and average equally across actors. The first contrast uses voice agreement minus face agreement. Each 95% interval uses 2,000 draws on the named axis. '+gates,
        verdict='Descriptive',
        basis='Both controls passed. The two resampling schemes estimate the same contrast while varying different groups.',
        limit='The reference panel stays fixed. Neither interval captures both actor and judge variation together. Agreement can reflect a shared mistake.',
        withheld='The separate voice and face estimates are withheld together. The reference groups would leave a complement below eleven, and either component could reveal the other by subtraction. Releasing both requires adequate support in every intersection and complement.',
        status='Paired and audiovisual estimates only')
    return pack(k, meta, spec, table + controls, 'descriptive')


def prepare():
    bundle = {CALL: home_report(), **{k:source_report(k) for k in BATCH}}
    specs, locks = read(rr.SPECS), read(rr.SEALED)
    for k, (meta, spec, payload) in bundle.items():
        key = 'W17-'+k
        table = rr.OUT/(key+'.csv')
        record = w.PUB/(k+'.json')
        require((not table.exists() or table.read_bytes() == payload)
                and (not record.exists() or read(record) == meta)
                and specs.get(key, spec) == spec, 'Existing release differs')
        if k == CALL:
            require(payload == HEADER and locks.get(key, meta['table_sha256']) == meta['table_sha256'],
                    'Sealed table drift')
            locks[key] = meta['table_sha256']
        specs[key] = spec
    for k, (meta, spec, payload) in bundle.items():
        key = 'W17-'+k
        table = rr.OUT/(key+'.csv')
        if not table.exists():
            table.write_bytes(payload)
        require(len(rr.rows_for(key, spec, locks)) == meta['released_rows'], 'Check released rows')
        save(w.PUB/(k+'.json'), meta)
    save(rr.SEALED, locks)
    save(rr.SPECS, specs)


if __name__ == '__main__':
    try:
        prepare()
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(), kind='Week 17 voice publication review', cpu_seconds=time.process_time()))
