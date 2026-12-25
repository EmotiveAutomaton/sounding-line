"""Week 17. Project reviewed aggregate receipts onto R48 reports on W.

DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 3 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: dropping a failed control or treating
clusters as people can inflate support. Preserve all six Holm positions.
Verdict bands per arm, exhaustive: reject altered or incomplete inputs,
withhold unsupported quantities and file the rest at their registered scope.
No new fit, source query, disclosure selection or watcher acknowledgment.
"""
import argparse
import csv
import hashlib
import io
import math
from pathlib import Path
import time

from runners.drive.cards import week17 as w, week17_gate as gate
from runners.drive.cards import week17_companion_control as controls
from runners.drive.cards import week17_joint_records as joint
from runners.drive.cards import week17_family_review as family
from runners.drive.cards import week17_private_review as writers
from runners.drive.cards import week17_language as language
from runners.drive.cards.week15 import digest, require
from runners.stage14.common import REPO, filehash, freeze, now, read
from runners.stage9.process_identity import is_same_live_process
from tools import r48_reports as rr
from tools.week11_reports import field, save
from tools.week17_reports import proof

JOINT = ['SOCIAL-1', 'CHECK17-SOCIAL-1']
BATCHES = [JOINT, [w.HOLM], list(controls.NAMES), ['SOCIAL-4'], ['PERSON-3']]
CODES = [k for batch in BATCHES for k in batch]
QUESTIONS = {
    'PERSON-2': ('Could the stranger-rating test distinguish an error from a partner effect?',
                 'reciprocal ratings of status and liking'),
    'PERSON-5': ('Could the switch test rule out habit and missing observations?',
                 'changes in attention after a rule or setting change'),
    'PERSON-6': ('Could random priorities mimic a personality effect on bargaining?',
                 'personality and changing priorities during negotiation'),
    'NONFUNG-2': ('Could the spillover test rule out differences present before the event?',
                  'behavior after a setback in a game or public discussion'),
    'WASH-2': ('Did every task pass its false-alarm check?',
               'the effects of drugs or hormones on decisions')
}
LABEL = {'round-robin':'Reciprocal rating', 'habit':'Habit', 'gaps':'Missing observations',
         'random-priority':'Random priorities', 'preceding':'Earlier behavior',
         'simon':'Simon conflict', 'pst':'Probabilistic selection',
         'amphetamine':'Amphetamine learning', 'chakroun':'Chakroun crossover',
         'face':'Face ratings', 'disgust':'Disgust ratings'}


def receipt(k, batch):
    d, end, _ = gate.authenticated(k)
    meta, data = proof(k)
    res = read(d/'RESERVATION.json')
    root = w.STATE/'blocks'/res['block']
    plan = read(root/'PLAN.json')
    block = read(root/'BLOCK_DONE.json')
    names = ['W17-'+s for s in batch]
    require(block['block'] == root.name and block['plan'] == filehash(root/'PLAN.json')
            and plan['approval'] == digest(plan['items']) and res['review'] in plan['items']
            and [it['unit'] for it in plan['items']] == names
            and block['states'] == dict.fromkeys(names, 'complete'), 'Mixed batch')
    begin = read(d/'START.json')
    cost = read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds']
    require(end['unit'] == data['unit'] == 'W17-'+k == begin['card']
            and begin['review'] == res['review']
            and begin['reservation_sha256'] == filehash(d/'RESERVATION.json')
            and begin['gear'] == 2 and begin['threads'] == 1
            and not is_same_live_process(read(d/'CHILD.json')['native'])
            and meta['cpu_seconds'] == cost, 'Execution provenance')
    require(read(d/'CHECKS.json')['files'] ==
            {x.name:filehash(x) for x in d.glob('cell-*.json')}, 'Checkpoint set')
    meta.update(block_sha256=filehash(root/'BLOCK_DONE.json'))
    return d, meta, data


def card(k, scope, title, prediction, source, sample, method, verdict,
         basis, limit, withheld, status, table, source_class='P'):
    require(len(title.split()) <= 15 and table and len(table) ==
            len({r['quantity'] for r in table}), 'Report identity')
    spec = dict(week=17, question=title, short=title, prediction=prediction,
                source=source, sample=sample, method=method, verdict=verdict,
                basis=basis, limit=limit, withheld=withheld, status=status,
                headline=table[0]['quantity'], record=(w.PUB/(k+'.json')).relative_to(REPO).as_posix(),
                **{'class':source_class})
    return scope, spec, table


def closed(k, data):
    decision, rows = controls.refusal(k)
    require(data['status'] == 'held' and data['rows'] == rows and
            all(r['panels'] == 200 and r['refused'] == (r['calls'] > 10)
                for r in rows), 'Control gate')
    table = [field(LABEL[r['control']]+' · false calls', r['calls'], r['panels'],
                   kind='control', unit='simulated panels') for r in rows]
    title, purpose = QUESTIONS[k]
    failed = [LABEL[r['control']] for r in rows if r['refused']]
    require(not decision['passed'] and failed, 'No refusal')
    return card(k, 'synthetic', title,
        'Under each simulated null the procedure should make at most ten calls in 200 panels.',
        'Week 17 synthetic controls. The checks used no human outcomes.',
        f'The check covers {sum(r["panels"] for r in rows):,} simulated panels.',
        'Recount the binary decisions from every saved panel and compare each count separately with its registered limit.',
        'Held by calibration', 'The control limit was exceeded in '+', '.join(failed)+'.',
        'This measures false alarms. It cannot establish or rule out '+purpose+'.',
        'No human effect was estimated. A new qualified test would be required.', 'Simulation only', table)


def joint_check(k, data, docs):
    first, second = [docs[c][2] for c in JOINT]
    require(first['rows'] == second['rows'] == [dict(minimum=4, sources_examined=7, upper_bound=3)]
            and family.original.pair('SOCIAL-1', first['primary'], second['primary']) == 2000,
            'Eligibility disagreement')
    for code in JOINT:
        d, meta, obj = docs[code]
        v = read(d/'cell-eligibility.json')
        require(v['unit'] == obj['unit'] and v['review'] == meta['review']
                and v['audit'] == obj['primary']['membership'] and len(v['upper']) == 3
                and set(v['excluded']) == {'AMI','iq2','switchboard','tennis'}, 'Source audit')
    row, = data['rows']
    independent = k.startswith('CHECK17-')
    q = ('Does independent source reconstruction permit the hesitation test?' if independent
         else 'Can the available recordings test both benefits and costs of hesitation?')
    return card(k, 'support', q,
        'Hesitations should help uptake in collaborative settings but cost standing during evaluation. The comparison requires four eligible sources.',
        'AMI and ICSI meeting annotations, Seamless, IQ2, Switchboard, tennis and the CANDOR inventory. Only source availability is reported under the retained terms.',
        'Seven source families were examined. No participant outcome entered this check.',
        ('Rebuild the session graph and time fields independently.' if independent else
         'Match the recorded session graph to utterance times and acoustic availability.')+
        ' Check whether each edition could supply the registered outcome and timing controls together.',
        'Unsupported', 'Even counting every possible source leaves fewer than four. Both readers agree.',
        'An upper bound does not establish that every remaining source is eligible.',
        'No individual counts or voice measures are released. An aligned recording or clock and a qualifying endpoint would be needed.',
        'Source coverage', [field('Possible source families at most', row['upper_bound'],
                       row['sources_examined'], kind='support', unit='sources'),
                       field('Source families required', row['minimum'], row['sources_examined'],
                             kind='control', unit='sources')])

def correction(k, data):
    matched = family.verified_pairs()
    rows = family.adjudicate(matched)
    require(data['sample'] == 6 and data['rows'] == rows and
            [r['lead'] for r in rows] == w.LEADS and
            all(r['adjusted'] == 1 for r in rows) and
            [r['status'] for r in rows] ==
            ['unsupported', 'unsupported', 'estimated', 'held', 'unsupported', 'held'],
            'Changed correction')
    table = [field('Protected comparisons meeting all criteria',
                   sum(r['verdict'] == 'met' for r in rows), len(rows),
                   kind='control', unit='tests')]
    for r in rows:
        table.append(field(r['lead']+' · Holm value ('+r['status']+')',
                           r['adjusted'], len(rows), kind='control', unit='tests'))
    return card(k, 'replay', 'Which protected comparisons met every decision rule?',
        'Require the registered direction, size, interval, companion conditions and a Holm value below 0.05.',
        'Six paired Week 17 decisions. Only family-level checks are reported. Original source terms remain in force.',
        'Each comparison retains one position. The separate addendum is excluded.',
        'Match the two readers, verify the paired resamples where available and assign a tail of one to held or unsupported tests. Compare Holm step-down with all 63 nonempty subsets.',
        'No protected threshold met',
        'The play comparison missed the decision rule. Voice, hesitation and substitution lacked an eligible contrast. The trait and feedback controls prevented a human test.',
        'Held or unsupported tests provide no evidence against their prediction. The adjustment cannot establish equivalence.',
        'Individual estimates and unadjusted tails belong to the paired reports and require their own release checks.',
        'Family check', table)


def interval(label, row, n, unit='people', key='estimate', bounds=('low','high'), reading='descriptive'):
    v, lo, hi = [row[x] for x in (key, *bounds)]
    require(type(n) is int and n >= 11 and all(math.isfinite(x) for x in (v,lo,hi))
            and lo < hi, 'Unsafe aggregate')
    return field(label, v, n, lo, hi, kind=reading, unit=unit)


def participant_table(selected):
    require(list(selected) == ['four'] and len(selected['four']) == 4, 'Unreviewed form')
    labels = ['PANDORA · predictive R squared difference', 'PANDORA · openness and exploration',
              'PANDORA · extraversion plus agreeableness and relative assertion', 'PANDORA · conscientiousness minus neuroticism and relative hedging']
    out = []
    for label, row in zip(labels, selected['four'], strict=True):
        require(set(row) == {'n','estimate','lower','upper'} and row['n'] == 868, 'Writer roster')
        out.append(interval(label, row, row['n'], bounds=('lower','upper'), reading='positive'))
    return out


def writer_check(k, d, data):
    # One previously selected form. Do not call choose again or read any archive.
    rec = read(d/'cell-private.json')['form']
    table = participant_table(rec)
    require(data['form'] == 'four' and len(data['rows']) == 5, 'Projection mismatch')
    for entry, part in zip(data['rows'], language.UNITS, strict=True):
        root = joint.engineering(part)
        cell = read(root/'cell-language.json')
        info = cell['data']
        require(entry == dict(part=part, sha=cell['sha']) and
                digest(info) == cell['sha'] and info['status'] == 'local' and
                [x['term'] for x in info['terms']] == ['probe','hedge','defer'],
                'Site receipt')
        site = part.split('-')[-1].capitalize()
        require(language.assemble(part, root, read(root/'COMPLETE.json')['review'], replay=True)
                == read(root/'RESULT.json'), 'Site replay')
        for v, label in zip(info['terms'], ('questions','hedges','deference'), strict=True):
            table.append(interval(f'Stack Exchange · {site} · {label}', v, info['authors'], key='mean'))
    require(len(table) == 19 and all(r['lower'] <= 0 <= r['upper'] for r in table[:4]),
            'Writer summary changed')
    return card(k, 'description', 'Do traits predict language better under less uniform community norms?',
        'Differences in trait prediction and the three trait interactions should be positive in more ambiguous settings.',
        'Gjurković et al. (2021), PANDORA Talks, aggregate reporting only. The separate public Stack Exchange community dumps retain their CC BY-SA terms.',
        'The four sealed estimates use the same 868 writers. The other rows count eligible authors independently within each site. Do not sum them across sites.',
        'Remove the focal writer before measuring community norms. Compare five-fold predictive R squared across contexts. Estimate within-writer slopes for openness, extraversion plus agreeableness, and conscientiousness minus neuroticism. Site rows compare within-tag marker variance across the more and less ambiguous halves. Intervals use 2,000 whole-writer draws conditional on fitted predictions and norms.',
        'Descriptive only', 'All four PANDORA intervals include zero. The separate site comparisons describe language variability without personality scores.',
        'Writers choose communities. The site comparisons cannot establish a trait interaction or a change in personality.',
        'The original gate selected four aggregate comparisons on one roster. No user, individual post, subgroup, fitted vector or cross-site identity is released.',
        'Approved aggregate form and separate site summaries', table, 'S')

def dyad_check(k, data):
    from runners.drive.cards import week17_burst_join as joined
    table = []
    counts = dict(hassles=100, daily1=44, daily2=86)
    labels = {'vulnerable':'Partner sadness outside conflict', 'angry':'Partner anger',
              'cheerful':'Partner cheerfulness', 'care_centered':'Personal warmth deviation',
              'vulnerability_care':'Sadness by warmth', 'rfpos':'positive relationship feelings',
              'sexact':'same-day activity log odds'}
    upheld = []
    for row, (_, part, kind, width) in zip(data['rows'], joined.PARTS, strict=True):
        folder = joint.engineering(part)
        record = read(folder/('cell-'+kind+'.json'))['data']
        require(row['arm'] == part and row['source'] == digest(record)
                and row['terms'] == width and not row['release'], 'Unexpected coverage')
        if kind == 'conversation':
            # A dialogue or a therapy session is not a distinct person.
            continue
        name = part.rsplit('-', 1)[1]
        for entry in record['rows']:
            if not joined.audit(entry):
                continue
            n = entry['groups']
            require(11 <= n <= record['couples'] <= counts[name], 'Unverified pair count')
            # Do not infer the size of a missing contributor set by doubling
            # the number of absent couples. Exclude small residual groups.
            if 0 < counts[name]-n < 11 or 0 < record['couples']-n < 11:
                continue
            require(name == 'daily1' and n == counts[name], 'Unreviewed contributor set')
            cause, response = entry['term'].split(' to ')
            title = labels[cause]+' and '+labels[response]
            table.append(interval(title, entry, n, 'couples'))
            upheld.append(entry['term'])
    require(len(table) == 8 and 'vulnerability_care to sexact' in upheld,
            'Unexpected complete-set contrasts')
    focal = table[upheld.index('vulnerability_care to sexact')]
    if focal['upper'] < 0:
        meaning = 'The sadness by warmth interval lies below zero for reported activity.'
    elif focal['lower'] > 0:
        meaning = 'The sadness by warmth interval lies above zero for reported activity.'
    else:
        meaning = 'The sadness by warmth interval includes zero for reported activity.'
    return card(k, 'description', 'Does partner sadness coincide with warmth and less reported sexual activity?',
        'Support should follow vulnerability, and the combination of vulnerability and care should predict less reported activity.',
        'The Levavi and Francy daily couple diaries, couples daily hassles, ESConv and AnnoMI retain their original terms. No text or questionnaire items are copied.',
        f'The released estimates cover all {table[0]["size"]} couples in the first daily study. Size counts independent dyads, each with a contributing respondent.',
        'Match partner reports by couple and day. Estimate within-person warmth slopes and conditional log odds for sexual activity on discordant days. Include conflict, energy and diary phase. Resample whole couples 2,000 times for 95% intervals.',
        'Descriptive only', meaning+' The sources measure different responses and are kept separate.',
        'Warmth is a proxy for care. The activity report covers the preceding day. Fatigue, weekday, desire and causal direction remain unresolved.',
        'Dialogue and session totals cannot verify distinct people. Listening failed support checks. Hassles, next-day estimates and the second study leave small or unverified complements. Release requires valid support and at least eleven people in every nonempty grouping.',
        'Complete-cohort diary descriptions only', table)


def verify():
    from runners.drive.cards import week17_burst_join as joined
    docs = {k:receipt(k, batch) for batch in BATCHES for k in batch}
    require(len({meta['block_sha256'] for _, meta, obj in docs.values()}) == len(BATCHES),
            'Block count')
    bundle = {}
    for k, (d, meta, obj) in docs.items():
        if k in JOINT:
            item = joint_check(k, obj, docs)
        else:
            op = {w.HOLM:family, 'PERSON-3':writers, 'SOCIAL-4':joined}.get(k, controls)
            review = read(d/'RESERVATION.json')['review']
            pins = read(w.STATE/'reviews'/review['review'])['pins']
            path = Path(op.__file__).resolve()
            require(pins[str(path)] == filehash(path), 'Review mismatch')
            require(op.assemble('W17-'+k, d, meta['review'], replay=True) == obj, 'Replay')
            if k == 'PERSON-3':
                item = writer_check(k, d, obj)
            elif k == 'SOCIAL-4':
                item = dyad_check(k, obj)
            elif k == w.HOLM:
                item = correction(k, obj)
            else:
                item = closed(k, obj)
        scope, spec, rows = item
        buf = io.StringIO()
        out = csv.DictWriter(buf, fieldnames=rr.FIELDS, lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
        payload = buf.getvalue().encode('utf8')
        record = dict(meta, scope=scope, table_sha256=hashlib.sha256(payload).hexdigest(),
                      disposition=spec['verdict'], released_rows=len(rows))
        bundle[k] = record, spec, payload
    return bundle


def prepare(bundle):
    specs, locks = read(rr.SPECS), read(rr.SEALED)
    for k, (record, spec, table) in bundle.items():
        key = 'W17-'+k
        out = rr.OUT/(key+'.csv')
        label = w.PUB/(k+'.json')
        require((not out.exists() or out.read_bytes() == table) and
                (not label.exists() or read(label) == record) and
                (key not in specs or specs[key] == spec), 'Existing release differs')
        if spec['class'] == 'S':
            require(key == 'W17-PERSON-3' and locks.get(key, record['table_sha256']) ==
                    record['table_sha256'], 'Changed protected projection')
            locks[key] = record['table_sha256']
        specs[key] = spec
    for k, (record, spec, table) in bundle.items():
        dest = rr.OUT/('W17-'+k+'.csv')
        if not dest.exists():
            dest.write_bytes(table)
        save(w.PUB/(k+'.json'), record)
        rr.rows_for('W17-'+k, spec, locks)
    save(rr.SEALED, locks)
    save(rr.SPECS, specs)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--prepare', action='store_true')
    options = cli.parse_args()
    try:
        docs = verify()
        print('Authenticated', len(docs), 'records', sum(meta['cpu_seconds']
              for meta, _, _ in docs.values()), 'worker CPU seconds')
        if options.prepare:
            prepare(docs)
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(), kind='Batch report review', cpu_seconds=time.process_time()))
