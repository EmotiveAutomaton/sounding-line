"""Rebuild diary contributor sets without refitting either model.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: a matched marginal may hide a small
difference, regardless of effect direction under the null or alternative.
Verdict bands per arm, exhaustive: stop on any proof mismatch, exclude
unsafe partitions, hold all other rows for the remaining release checks.
"""
from collections import Counter, defaultdict
from pathlib import Path

from runners.stage14.common import REPO, freeze, read
from tools import week17_nonfung_check as paired
from . import week17 as w, week17_gate as gate
from . import week17_nonfung_1 as main, week17_check_nonfung_retry as retry
from . import week17_addendum as add, week17_addendum_bind as bind, week17_addendum_desc as desc
from tools import week17_addendum_reports as reports
from .week15 import digest, require

UNIT = 'W17-DIARY-support-audit'
PARENTS = ['NONFUNG-1', 'CHECK17-NONFUNG-1']


def inputs(u):
    require(u == UNIT, 'Wrong filing diagnostic')
    return [*main.inputs('W17-' + PARENTS[0]), *retry.inputs('W17-' + PARENTS[1]),
            Path(main.__file__), Path(retry.__file__), Path(paired.h.__file__),
            *(Path(m.__file__) for m in (add, bind, desc, reports)),
            *(add.completed(k) / name for k in [*add.LEADS, add.HOLM]
              for name in ('COMPLETE.json', 'RESULT.json', 'CHECKS.json', 'COST.json')),
            w.DESIGN / 'DIARY_DISCLOSURE.md', w.STATE / 'nonfung-subtable-review.json',
            REPO / 'tools/week17_diary_disclosure.py', REPO / 'tests/test_week17_diary_disclosure.py']


def original():
    paired.check()
    left, right = [read(gate.authenticated(k)[0] / 'RESULT.json')['rows'] for k in PARENTS]
    for a, b in zip(left, right, strict=True):
        for k in ('key', 'support', 'fold', 'status'):
            require(a.get(k) == b.get(k), 'Unmatched parent records')
    return {tuple(row['key']): row for row in left}


def divide(parts, members):
    """Fail closed on a small atom, including any complement."""
    refined = []
    for group in parts:
        for piece in (group & members, group - members):
            if 0 < len(piece) < 11:
                return None
            if piece:
                refined.append(piece)
    return refined


def screen(universe, candidates, prior=()):
    """Return the largest safe set of keys, breaking ties in table order."""
    base = tuple([frozenset(values)] for values in universe)
    require(len(base) == 2 and all(p[0] for p in base), 'Missing universe')

    def checked(pair):
        require(len(pair) == 2 and all(set(a) <= p[0] for a, p in zip(pair, base)),
                'Unknown member')
        return tuple(frozenset(a) for a in pair)

    masks = {key: checked(ids) for key, ids in candidates.items()}
    require(len(set(masks.values())) <= 12, 'Unexpected table size')

    def refine(parts, mask):
        result = tuple(divide(p, x) for p, x in zip(parts, mask))
        return result if all(result) else None

    parts = base
    for pair in prior:
        parts = refine(parts, checked(pair))
        require(parts is not None, 'Unresolved historic partition')

    # Identical masks across axes impose the same partition. Keep both or neither.
    order = list(dict.fromkeys(masks.values()))
    best = (0, ())
    kept = set()

    def search(pos, current, accepted):
        nonlocal best, kept
        if pos == len(order):
            flags = tuple(row in accepted for row in masks.values())
            rank = (sum(flags), flags)
            if rank > best:
                best = rank
                kept = {key for key, ok in zip(masks, flags) if ok}
            return
        row = order[pos]
        if all(len(group) >= 11 for group in row):
            next_parts = refine(current, row)
            if next_parts is not None:
                search(pos + 1, next_parts, accepted | {row})
        search(pos + 1, current, accepted)

    search(0, parts, set())
    return kept


def verify_selection(universe, candidates, selected, prior=()):
    """Independently count complete person and group signatures."""
    masks = list(prior) + [candidates[k] for k in selected]
    for i, subjects in enumerate(universe):
        members = [set(row[i]) for row in masks]
        require(all(s <= set(subjects) and len(s) >= 11 for s in members), 'Small row')
        groups = Counter(tuple(x in s for s in members) for x in set(subjects))
        require(not members or min(groups.values()) >= 11, 'Small joint group')


def project(source, frame, records):
    """Reconstruct contributors with both readers. Never compute a contrast."""
    people = frame.id.astype(str)
    clusters = frame.couple.astype(str) if source == 'couple' else people
    require(not people.str.strip().str.lower().isin(['', 'nan', 'null', 'none']).any()
            and not clusters.str.strip().str.lower().isin(['', 'nan', 'null', 'none']).any(),
            'Missing membership')
    universe = (set(people), set(clusters))
    require(len(set(zip(people, clusters))) == len(universe[0]), 'Ambiguous grouping')
    parts = dict(main.components(source, frame))
    tables = retry.first.collect(source, records)
    require(set(parts) == set(tables), 'Different definitions')
    order = sorted({v for z in parts.values() for v in z.cluster})
    require(order == sorted({key[0] for tab in tables.values() for key, _ in tab}),
            'Group key mismatch')
    result = {}
    for tag, data in parts.items():
        eligible = data.loc[data.groupby('who').x.transform('nunique') >= 2]
        expected = list(eligible[['cluster', 'who', 'origin', 'after']].itertuples(index=False, name=None))
        values = defaultdict(set)
        for key, row in tables[tag]:
            values[key[1]].add(row[0])
        actual = [key for key, row in tables[tag] if len(values[key[1]]) > 1]
        require(expected == actual, 'Different contributor links')
        mask = (set(eligible.who), set(eligible.cluster))
        support = [len(mask[0]), len(mask[1]), len(expected),
                   digest([[int(i), int(j)] for _, _, i, j in expected])]
        for axis in range(2 if 'q' in data else 1):
            result[(source, tag, axis)] = (mask, support, digest(order))
    return universe, result


def certify(universe, derived, saved, prior=()):
    require(set(derived) == set(saved), 'Wrong subtable keys')
    candidates = {}
    for key, (mask, support, order) in derived.items():
        row = saved[key]
        if row['status'] == 'unsupported':
            require('support' not in row and 'fold' not in row, 'Unexpected support')
            continue
        require(row['status'] == 'descriptive' and row['support'] == support
                and row['fold'] == order, 'Support drift')
        candidates[key] = mask
    return screen(universe, candidates, prior)


ALIASES = {'0057': 'prompt', '0075': 'day', 'couples': 'couple', 'neubauer': 'need'}


def prior_mask(frame, groups, source, n, subset):
    """Map released integer labels to the same source in its original row order."""
    cluster = frame.couple if source == 'couple' else frame.id
    require(len(frame) == len(groups) and set(groups) == set(range(n))
            and len(set(zip(groups, cluster))) == cluster.nunique() == n, 'Different historic roster')
    ids = set(subset)
    require(len(ids) == len(subset) and ids <= set(range(n)) and len(ids) >= 11, 'Historic group')
    rows = [i for i, v in enumerate(groups) if v in ids]
    return set(frame.id.iloc[rows]), set(cluster.iloc[rows])


def history(frames):
    prior = defaultdict(list)
    approved = reports.publishable()
    maps = {}
    for lead in add.LEADS:
        _, values = reports.proof(lead)
        for i, row in enumerate(values['rows']):
            label = row['source']
            if label not in ALIASES or not approved[lead, i]:
                continue
            source = ALIASES[label]
            frame = frames[source]
            if label not in maps:
                # Derive labels from the former reader, never from sorted new IDs.
                old = bind.table(label)
                field = 'couple' if label == 'couples' else 'id'
                require(old[field].astype(str).tolist() == frame[field].astype(str).tolist(),
                        'Historic identity order changed')
                maps[label] = desc.groups(old[field])
            for field in ('membership', 'other'):
                if field in row:
                    prior[source].append(prior_mask(frame, maps[label], source, row['universe'], row[field]))
    return prior


def walk(frames, records, saved, previous):
    require(len(saved) == 24, 'Wrong number of cells')
    rows = []
    for source in main.m.COLUMNS:
        universe, derived = project(source, frames[source], records[source])
        parent = {k: v for k, v in saved.items() if k[0] == source}
        prior = previous.get(source, [])
        allowed = certify(universe, derived, parent, prior)
        verify_selection(universe, {k: v[0] for k, v in derived.items()}, allowed, prior)
        for key in derived:
            status = ('unsupported' if parent[key]['status'] == 'unsupported'
                      else 'eligible' if key in allowed else 'suppress')
            rows.append(dict(key=list(key), status=status))
    require(len(rows) == 24 and {tuple(r['key']) for r in rows} == set(saved), 'Missing decision')
    return rows


def fixture(u):
    require(u == UNIT, 'Unexpected diagnostic')
    frames = main.m.fake()
    data = {k: v.to_dict('records') for k, v in frames.items()}
    saved = {tuple(r['key']): r for r in main.trial(frames)}
    rows = walk(frames, data, saved, {})
    space = (set(range(80)),) * 2
    masks = {i: (set(x for x in range(80) if x & (1 << i)),) * 2 for i in range(3)}
    require(screen(space, masks) == {0, 1}, 'Unsafe combination')
    require(screen(space, {1: (set(range(11)),) * 2}) == {1}, 'Exact floor')
    require(not screen(space, {1: (set(range(70)),) * 2}), 'Small complement')
    return dict(matched=len(rows), local_only=True, decisions=digest(rows))


def assemble(u, d, token, replay=False):
    require(u == UNIT, 'Unknown diagnostic')
    path = d / 'cell-support.json'
    saved = original()
    proof = digest([[*key, row['status'], row.get('fold'), row.get('support')]
                    for key, row in saved.items()])
    if not replay:
        frames = main.raw()
        rows = walk(frames, retry.records(), saved, history(frames))
        freeze(path, dict(token=token, parents=proof, rows=rows, seal=digest(rows), public=False))
    data = read(path)
    require(data['token'] == token and data['parents'] == proof and data['public'] is False
            and data['seal'] == digest(data['rows']) and len(data['rows']) == 24
            and {tuple(r['key']) for r in data['rows']} == set(saved)
            and all(set(r) == {'status', 'key'} and r['status'] in ('eligible', 'suppress', 'unsupported')
                    and (r['status'] == 'unsupported') == (saved[tuple(r['key'])]['status'] == 'unsupported')
                    for r in data['rows']), 'Bad disclosure receipt')
    return dict(unit=u, sample=len(data['rows']), rows=[dict(checked=True, release=False)],
                limit='Internal screening only. Hold for historical review, Holm and R48.')
