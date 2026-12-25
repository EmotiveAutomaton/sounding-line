"""Project authenticated public portions of the Week 17 multi-source companions.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: selective ranking can inflate a positive
claim under the null. Pooling clocks can hide a real difference. Retain ties
within one task. No global best, no unreviewed cells, no new tests or fits.
Verdict bands per arm, exhaustive: reject changed receipts or nonfinite
intervals. Keep source and coverage holds. Report eligible descriptions only.
"""
import csv
import hashlib
import io
import math
import time
from pathlib import Path
from runners.drive.cards import week17 as w, week17_derive_merge as merge
from runners.drive.cards import week17_social_table as social
from runners.drive.cards.week15 import digest, require
from runners.stage14.common import filehash, freeze, now, read
from tools import r48_reports as rr, week17_batch_reports as reports
from tools.week11_reports import field


def bounds(label, cell, n, obs, index=None):
    require(n >= 11 and obs >= n and 'hold' not in cell and not cell.get('withheld'),
            'Missing reviewed comparison')
    vals = [cell[k] for k in ('mean' if 'mean' in cell else 'estimate', 'low', 'high')]
    if index is not None:
        vals = [x[index] for x in vals]
    require(all(math.isfinite(x) for x in vals) and vals[1] < vals[2], 'Bad interval')
    return field(label, vals[0], n, *vals[1:], obs=obs)


def forecasts(label, panel, manifest, n, obs, paired=False):
    table = panel['table']
    require(panel['draws'] == 2000 and table['order'] == ['drift','axes'], 'Rival mismatch')
    ties = merge.order(table)
    if paired:
        require(manifest['role'] == 'register change', 'Unpaired cultures')
    else:
        require(ties == manifest['ranks'], 'Unverified order')
    result = []
    for pos, methods in enumerate(ties, 1):
        for m in methods:
            title = label + ('' if paired else ' rank '+str(pos)) + ' M'+str(m)
            for i, other in enumerate(('drift','two axes')):
                result.append(bounds(title+' vs '+other, table['methods'][str(m)], n, obs, i))
    return result


def parent(k, module):
    d, meta, obj = reports.receipt(k,[k])
    path = Path(module.__file__).resolve()
    pin = read(d/'RESERVATION.json')['review']['review']
    require(read(w.STATE/'reviews'/pin)['pins'][str(path)] == filehash(path)
            and module.assemble('W17-'+k, d, meta['review'], replay=True) == obj,
            'Unauthenticated parent')
    return d,meta,obj


def ballots(matrix):
    stamp = merge.retained.layout_summary()
    require((stamp['records'],stamp['eligible'],stamp['comments'],stamp['raters']) ==
            (207814,207682,58009,82), 'Retained chart')
    out = []
    for i, u in enumerate(merge.ballot.UNITS):
        path = merge.source(u)/'cell-votes.json'
        record = matrix['static'][i]
        require(filehash(path) == record['reference'] and not record['held']
                and record['primary'] == (i == 0), 'Changed static prediction')
        r = read(path)['data']
        require(merge.ballot_size(stamp,r) == 57877 and r['people'] == stamp['raters'],
                'Incomplete rater support')
        run = 'Primary' if not i else 'Sensitivity '+str(i)
        for j, reference in enumerate(('single category', 'marginal prior')):
            for cluster in ('comment','rater'):
                item = r[cluster][j]
                if not item.get('withheld'):
                    label = run+' M11 vs '+reference+' by '+cluster
                    out.append(bounds(label,item,r['people'],r['eligible']))
    return out


def pack(meta, item):
    scope, spec, rows = item
    require(spec['class'] == 'P' and len({r['quantity'] for r in rows}) == len(rows)
            and rows and all(r['unit'] == 'people' and r['size'] >= 11 for r in rows),
            'Review aggregate support')
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rr.FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = buf.getvalue().encode()
    record = dict(meta, scope=scope, table_sha256=hashlib.sha256(data).hexdigest(),
                  disposition=spec['verdict'], released_rows=len(rows))
    return record, spec, data


def verified_panels():
    """Count only raters with observed values in contributing bins."""
    import numpy as np
    code = merge.one.film
    root = merge.one.auth.engineering(code.film.UNITS[0])
    films = []
    for k in range(14):
        block = read(root/('cell-film-%02d.json' % k))
        require(block['film'] == k and digest(block['records']) == block['sha'], 'Annotation receipt')
        trajectories = {name:[] for name in code.KEYS}
        for index,(field,y) in block['records']:
            if field in trajectories:
                x = np.asarray(y,float)
                trajectories[field].append((index, np.isfinite(x) & (x>=0) & (x<=100)))
        films.append(list(trajectories.values()))
    panel = code.color([[i for i,_ in item] for film in films for item in film],44)
    saved = merge.one.original('film')
    require(all(x['groups'] == digest(panel.tolist()) for x in saved), 'Rater assignment')
    counts = {tuple(row['panel']):row['n'] for part in saved for row in part['rows']}
    contributors = set()
    for k, film in enumerate(films):
        for j in range(3):
            columns = [[(i,ok) for i,ok in series if panel[i]==j] for series in film]
            valid = np.stack([np.any([ok for _,ok in col],axis=0) for col in columns],axis=1)
            t = np.arange(15, len(valid)-5)
            hist = t[:,None]+np.arange(-15,1)
            use = valid[hist].all((1,2)) & valid[t+5,9:14].all(1)
            require(use.sum()==counts[k,j], 'Changed windows')
            for col, records in enumerate(columns):
                for i,ok in records:
                    if ok[hist[use]].any() or (col>=9 and ok[t[use]+5].any()):
                        contributors.add(i)
    # Check the stimulus inputs for transfer separately. Never count
    # a viewer as an annotator or use physiological values for selection.
    ends = [set() for _ in films]
    _, *runs = merge.one.transfer.sources()
    for path in runs:
        series = read(path/'cell-stimulus.json')
        require(digest(series['data']) == series['sha'], 'Timing digest')
        for _, movie, records in series['data']['records']:
            ends[movie].update(int(r[0])-5 for r in records)
    other = set()
    for k,film in enumerate(films):
        valid = np.stack([np.any([ok for _,ok in col],axis=0) for col in film],axis=1)
        t = np.asarray(sorted(i for i in ends[k] if 15<=i<len(valid)),int)
        hist = t[:,None]+np.arange(-15,1)
        use = valid[hist].all((1,2))
        for col in film:
            for i,ok in col:
                if ok[hist[use]].any():
                    other.add(i)
    return disclosure(contributors,other)


def disclosure(rating, predictors):
    # Fixed priority for direct ratings, then transfer. Check the full
    # partition against the published rater inventory and each other.
    universe = set(range(44))
    require(rating <= universe and predictors <= universe, 'Unknown rater')
    atoms = [universe]
    out = []
    for mask in (rating,predictors):
        refined = [x for group in atoms for x in (group & mask,group-mask) if x]
        if len(mask)>=11 and all(len(x)>=11 for x in refined):
            atoms = refined
            out.append(len(mask))
        else:
            out.append(None)
    return tuple(out)


def complete_cross(source):
    parts = merge.one.original(source)
    keys, weights, _ = merge.one.crossed(parts, 1 if source=='film' else 5)
    expected = (42,14,3,27843) if source=='film' else (410,14,30,272938)
    require((len(keys),len({x for x,_ in keys}),len({y for _,y in keys}),sum(weights))
            == expected, 'Coverage differs')
    return expected[3]


def derive():
    k = 'DERIVE-2'
    d, meta, obj = parent(k, merge)
    matrix = read(d/'cell-ranking.json')['data']
    require(obj['status']=='descriptive' and not matrix['protected']
            and len(matrix['panels'])==10 and len(matrix['static'])==5,
            'Receipt coverage')
    failed = w.RAW/('W17-'+k)
    require(d.name==failed.name+'-repair1' and read(failed/'FAILED.json')['cost_sha256']
            ==filehash(failed/'COST.json'), 'Unexpected repair')
    meta.update(earlier_cpu_seconds=read(failed/'COST.json')['cpu_seconds'],
                earlier_terminal_sha256=filehash(failed/'FAILED.json'))
    # These populations were all previously released in W17-DERIVE-bind.
    with (rr.OUT/'W17-DERIVE-bind.csv').open(encoding='utf8',newline='') as handle:
        src = {r['quantity']:int(r['size']) for r in csv.DictReader(handle) if r['unit']=='people'}
    require([src[q] for q in ['Actors with spoken trials','Film raters','Separate film viewers',
            'Raters of comments']] == [24,44,30,82], 'Original roster')
    require(matrix == merge.matrix(), 'Parent replay failed')
    totals = merge.one.original('actor')
    require([n for piece in totals for n in piece[0]['weights']]==[60]*24, 'Acted coverage')
    raters, predictors = verified_panels()
    rows = []
    approved = [('actor','Speech','RAVDESS speech',24,1440)]
    limits = []
    if raters:
        approved.append(('film','film','Emo-FilM ratings',raters,complete_cross('film')))
    else:
        limits.append('The film rating panel did not clear the contributor partition check.')
    if predictors:
        approved.append(('transfer','transfer','Emo-FilM physiology',30,complete_cross('transfer')))
    else:
        limits.append('The film stimulus panel for physiology did not clear the contributor partition check.')
    for tag, arm, caption, n, obs in approved:
        unit, = [u for u,name in merge.one.GRID.items() if name==tag]
        filename = merge.source(unit)/'cell-compare.json'
        cell = read(filename)
        proof = matrix['panels'][tag][arm]
        require(filehash(filename)==proof['reference'] and digest(cell['data'])==cell['sha']
                and cell['unit']==unit and not cell['release'], 'Changed comparison')
        rows.extend(forecasts(caption,cell['data'][arm],proof,n,obs))
    rows.extend(ballots(matrix))
    require(rows and len({r['quantity'] for r in rows})==len(rows), 'Incomplete projection')
    rater_summary = read(merge.source(merge.ballot.UNITS[0])/'cell-votes.json')['data']
    screened = read(merge.source(merge.ballot.UNITS[0])/'RESULT.json')['sample']
    require(screened==211225, 'Pre-exclusion ballot inventory')
    require([r['size'] for r in rows] == [24]*2+[82]*20, 'Reviewed scope changed')
    def relation(row):
        return ('above' if row['lower']>0 else 'below' if row['upper']<0 else 'across')
    def compare(row):
        return {'above':'lies above zero','below':'lies below zero',
                'across':'includes zero'}[relation(row)]
    basis = ('For speech the interval relative to smooth drift '+compare(rows[0])+
             ' and the interval relative to the two-axis rival '+compare(rows[1])+'. '
             'For judgments, the primary interval against one category '+compare(rows[2])+
             ' with comment resampling and '+compare(rows[3])+' with judge resampling.')
    return pack(meta, reports.card(k, 'descriptive',
        'Which forecasts improve on simple alternatives within each measurement setting?',
        'Fast changes should matter for individual traces. Shared dynamics should matter for interacting groups. The separate annotation task tests whether a mixture predicts another judgment better.',
        '[RAVDESS](https://zenodo.org/records/1188976) under CC BY-NC 4.0, Emo-FilM under the archived research terms and GoEmotions under Apache 2.0. Only aggregate comparisons appear.',
        'People count actors for speech and judges for annotation. Observations count spoken clips or retained votes. '
        f"The annotation analysis screened {screened:,} ballots and retained {rater_summary['eligible']:,} votes on {rater_summary['comments']:,} comments. A comment needs another marked vote.",
        'Positive differences in held log score favor the candidate. Forecast speech spectra one second ahead. Compare each method with both rivals on identical clips and rank within outcome by gain over smooth drift, retaining ties. For annotation, compare a mixture with a single latent label and a marginal prior. Give comments equal weight. The first vote draw is primary and four more check sensitivity. Brackets span the central 95% of 2,000 resamples of actors, comments or judges. See the [registered methods](../../design/stage-15/week17/SHEET_2026-12-23.md).',
        'Descriptive', basis,
        'Intervals condition on the fitted models. The annotation task measures agreement about comments. These tasks cannot establish a common ranking across time scales.',
        (' '.join(limits)+' R48 requires at least eleven people per nonempty intersection and complement. Song and the paired registers leave small complements. Flat intervals have no rank. Therapy sessions and meeting counts do not establish unique people. Connected speech and diary subsets need historical membership checks. Private calls require a separate approved disclosure on the workstation. A verified roster with safe partitions would permit reporting eligible comparisons.').strip(),
        'Partial · verified contributor sets', rows))


def screen(service, name):
    """Verify the entire exact input and terminal chain, including retry charges."""
    op = service.register(name)
    if name == 'public_history':
        service.cpu_only()
    eligible = {}
    for u in op.UNITS:
        d = w.RAW/u
        while (d/'FAILED.json').exists():
            fail = read(d/'FAILED.json')
            cost = read(d/'COST.json')
            require(fail['unit'] == u and fail['cost_sha256'] == filehash(d/'COST.json')
                    and cost['usage_sha256'] == filehash(d/'EXECUTE_JOB_USAGE.json')
                    and cost['reservation_sha256'] == filehash(d/'RESERVATION.json')
                    and not (d/'COMPLETE.json').exists(), 'Prior attempt mismatch')
            n = int(d.name.split('-repair')[-1]) if d.name != u else 0
            d = w.RAW/(u+'-repair'+str(n+1))
        reservation = read(d/'RESERVATION.json')
        item = reservation['review']
        service.b.validate(item)
        folder = w.STATE/'blocks'/reservation['block']
        plan, done = read(folder/'PLAN.json'), read(folder/'BLOCK_DONE.json')
        require(plan['approval'] == digest(plan['items']) and item in plan['items']
                and done['plan'] == filehash(folder/'PLAN.json') and done['states'][u] == 'complete',
                'Historical block mismatch')
        t, cost, replay = (read(d/(k+'.json')) for k in ('COMPLETE','COST','CHECKS'))
        require(item['attempt'] == d.name and t['unit'] == item['unit'] == reservation['unit'] == u
                and t['verified'] and t['review'] == item['hash']
                and t['review'] == filehash(w.STATE/'reviews'/item['review'])
                and all(t[x+'_sha256'] == filehash(d/(x.upper()+'.json')) for x in ('checks','cost','result'))
                and cost['reservation_sha256'] == filehash(d/'RESERVATION.json')
                and cost['usage_sha256'] == filehash(d/'EXECUTE_JOB_USAGE.json')
                and cost['cpu_seconds'] == read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds']
                and replay['replayed'] and replay['files'] == {'cell-support.json':filehash(d/'cell-support.json')}
                and op.assemble(u,d,item['hash'],True) == read(d/'RESULT.json'), 'Changed screen')
        data = read(d/'cell-support.json')['data']
        if data['eligible']:
            eligible[op.GRID[u]] = data
    return eligible


def clear(source, support, history):
    """Require agreement on the original opportunities, sites and membership."""
    key = 'W17-SOCIAL-3-CMV'
    require(set(history) == {key} and key in support, 'Review the exact eligible releases')
    active = history[key]
    require(active['eligible'] and support[key]['eligible'] and active['contributors'] >= 11
            and active['contributors'] == support[key]['contributors']
            and all(source[x] == active[x] == support[key][x] for x in ('threads','opportunities')),
            'Contributing population mismatch')
    return active['contributors']



def discussion():
    from tools import week17_public_support as base, week17_public_history as past
    k = 'SOCIAL-3'
    _, meta, result = parent(k, social)
    parts = social.gather()
    require(result['sample'] == len(result['rows']) == 14 and not result['release']
            and len({x['part'] for x in result['rows']}) == 14, 'Source roster')
    support = screen(base, 'public_support')
    history = screen(past, 'public_history')
    source = parts['W17-SOCIAL-3-CMV']
    n = clear(source, support, history)
    obs = source['opportunities']
    factors = dict(compression='Context overlap', novelty='Word surprise', link='Explicit link')
    outcomes = dict(entry_speed='faster response', exploration='questioning authors',
                    new_authors='new authors', others='other authors')
    require(len(source['terms']) == 12 and {(x['term'],x['endpoint']) for x in source['terms']}
            == {(a,b) for a in factors for b in outcomes}, 'Unexpected comparisons')
    rows = [bounds(factors[x['term']]+' and '+outcomes[x['endpoint']],x,n,obs)
            for x in source['terms'] if not x.get('withheld')]
    require(rows, 'No eligible discussion estimate')
    from collections import Counter
    counts = Counter('above' if r['lower'] > 0 else 'below' if r['upper'] < 0 else 'across' for r in rows)
    return pack(meta, reports.card(k, 'descriptive',
        'Do other authors join sooner when a comment echoes earlier discussion?',
        'If a comment makes earlier discussion easier to follow, more authors may join sooner. Surprising words or explicit connections might account for that pattern.',
        '[Winning Arguments](https://www.convokit.cornell.edu/documentation/winning.html), the ChangeMyView archive in ConvoKit. Local research use under the archived terms. Only aggregate statistics are reproduced.',
        f'{n:,} distinct contributing accounts across {source["threads"]:,} threads and {obs:,} eligible four-comment windows. Accounts stand in for people. Each window includes at least one other author.',
        'Each row gives the adjusted change in outcome standard deviations for a one standard deviation increase in one cue within this archive. Context overlap measures how much the current words help predict the preceding words. Word surprise measures how unexpected the current words are. Enter both with explicit links, controlling for thread, recent activity, emphatic language, size, clock time, last gap and position. Response speed is minus the log of one plus seconds to the next other author. Higher values mean faster replies. Count distinct other authors who ask a question or propose a hypothesis, who are new to the discussion, or who contribute at all. Brackets cover the middle 95% of 2,000 whole-thread resamples with nuisance adjustments fixed.',
        'Descriptive',
        f'Of {len(rows)} eligible intervals, {counts["above"]} lie above zero, {counts["below"]} lie below and {counts["across"]} include zero. Each compares one cue and one response within a single forum.',
        'The design conditions on participation. It cannot estimate the probability of a reply, identify who read a comment or establish a causal effect. These are overlapping opportunities and descriptive intervals.',
        'The five other sites require safe historical intersections and complements of at least eleven contributors per nonempty group. Meetings need distinct speaker support, phone transcripts lack clocks and private calls need a separate disclosure decision. Omit unidentified terms or collapsed intervals.',
        'Partial · eligible discussion windows only', rows))


if __name__ == '__main__':
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument('--prepare', action='store_true')
    args = cli.parse_args()
    try:
        bundles = {'DERIVE-2':derive(), 'SOCIAL-3':discussion()}
        if args.prepare:
            reports.prepare(bundles)
        print('Verified', len(bundles), 'public projections')
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(kind='Companion report verification', at=now(), cpu_seconds=time.process_time()))
