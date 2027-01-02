"""Workstation-only, read-only input coverage check for the original R2 blocks.

DESIGN CHECK (2026-12-27)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: duplicate membership can bias coverage
upward in either world. A swapped source can mask an omission at equal size.
Verdict bands per arm, exhaustive: refuse source or membership drift. An
incomplete block stays pending. Exact coverage permits joint review only.
"""
from collections import Counter, defaultdict

from runners.drive.cards.week15 import digest
from runners.stage14.common import filehash, read
from tools.week17_r2_audit import BLOCKS, ICSI, RAW, SPEECH, STATE, audit, check


def check_pins(units, paths):
    expected = {str(p.resolve()): filehash(p) for p in paths}
    for u in units:
        item = read(RAW/u/'RESERVATION.json')['review']
        review = STATE/'reviews'/item['review']
        check(item['unit'] == u and filehash(review) == item['hash'], 'Reservation mismatch')
        pins = read(review)['pins']
        check(all(pins.get(k) == v for k, v in expected.items()), 'Source changed')
    return expected


def exact_cover(groups, expected):
    flat = [key for part in groups for key in part]
    check(len(flat) == len(set(flat)) == len(expected) and set(flat) == set(expected),
          'Missing, duplicate or foreign assignment')


def meetings():
    from runners.drive.cards import week17_r2_icsi as source

    ch = source.ch
    check_pins(ICSI, [ch.MANIFEST, ch.CORE, ch.PRIOR, ch.transcript_archive()])
    rooms, _ = source.history.layout()
    raw = read(ch.MANIFEST)['local_files']
    by_meeting = defaultdict(list)
    for item in raw:
        by_meeting[item['meeting']].append(item)
    parts, _ = source.partition(raw)
    exact_cover(parts, by_meeting)
    exact_cover([[r['path'] for k in group for r in by_meeting[k]] for group in parts],
                {r['path'] for r in raw})
    check(set(rooms) <= set(by_meeting), 'Foreign meeting')
    total = Counter()
    for u, group in zip(ICSI, parts, strict=True):
        d = RAW/u
        check((d/'COMPLETE.json').is_file() and read(d/'RESULT.json')['partition'] == digest(parts),
              'Missing meeting group or changed partition')
        check(len(list(d.glob('cell-*.json'))) == len(group), 'Meeting count')
        for i, meeting in enumerate(group):
            members = by_meeting[meeting]
            cell = read(d/f'cell-{i:03d}.json')['data']
            linked = {item[2]['path'] for item in rooms.get(meeting, ())}
            assigned = {r['path'] for r in members if r['assigned_in_annotation_metadata']}
            check(linked <= assigned and len(linked) == len(rooms.get(meeting, ())), 'Ambiguous link')
            check(cell['roster'] == digest(sorted(r['sha256'] for r in members)), 'Meeting swap')
            expected = {'turn': len(linked), 'unresolved': len(assigned - linked),
                        'unassigned': len(members) - len(assigned)}
            check(all(cell['counts'].get(k+'_signals', 0) == n for k, n in expected.items()),
                  'Channel attribution mismatch')
            total.update(expected)
    check(len(by_meeting) == 75 and len(rooms) == 54 and len(raw) == 624 and
          total == Counter(turn=333, unresolved=135, unassigned=156), 'Meeting universe')
    return dict(channels=len(raw), meetings=len(by_meeting), linked_meetings=len(rooms),
                types=dict(total), partition=digest(parts))


def pair_groups(keys, width):
    partners = defaultdict(list)
    for key in keys:
        session, sep, side = key.rpartition('_')
        check(sep and session and side, 'Malformed side')
        partners[session].append(key)
    parts = [[] for _ in range(width)]
    for rank, session in enumerate(sorted(partners)):
        pair = sorted(partners[session])
        check(len(pair) == 2 and pair[0] != pair[1], 'Pair integrity')
        parts[rank % width].extend(pair)
    exact_cover(parts, keys)
    return parts


def signatures(keys, audio, activity, pairs=64):
    check(len(keys) % 2 == 0 and pairs > 0, 'Partial pair')
    return {i//2: digest([[audio[k]['sha256'], activity[k]['sha256']]
                         for k in keys[i:i+2*pairs]]) for i in range(0, len(keys), 2*pairs)}


def naturalistic():
    from runners.drive.cards import week17_r2_seamless as source

    _, _, text, audio = source.prompts.source_paths()
    check_pins(SPEECH, [text, audio])
    a, v = source.index(audio, 'audio'), source.index(text, 'vad')
    check(a.keys() == v.keys() and len(a) == 93620
          and sum(item['bytes'] for item in a.values()) == 3718219503560, 'Paired archive')
    parts = pair_groups(a, len(SPEECH))
    valid = 0
    closed = 0
    for u, part in zip(SPEECH, parts, strict=True):
        check(len(part) == 18724, 'Side count')
        d = RAW/u
        token = read(d/'RESERVATION.json')['review']['hash']
        expected = signatures(part, a, v)
        finished = (d/'COMPLETE.json').exists()
        paths = sorted(d.glob('cell-*.json'))
        check(len(paths) <= len(expected), 'Excess chunks')
        for i, path in enumerate(paths):
            receipt = read(path)
            body = receipt['body']
            offset = i*64
            check(path.name == f'cell-{offset:05d}.json' and body['offset'] == offset
                  and body['token'] == token and digest(body) == receipt['checksum']
                  and body['source'] == expected[offset]
                  and body['totals']['sides'] == min(128, len(part)-2*offset),
                  'Incorrect naturalistic source or checkpoint')
        if finished:
            check(len(paths) == len(expected) == 147, 'Incomplete final group')
            closed += 1
        valid += len(paths)
    return dict(assigned_pairs=len(a)//2, verified_chunks=valid, finished=closed)


def verify():
    state = audit()
    groups = {units: (STATE/'blocks'/block/'BLOCK_DONE.json').exists()
              for block, (units, _) in BLOCKS.items()}
    check(groups[ICSI], 'Await complete ICSI block')
    result = dict(audit=state, meetings=meetings(), naturalistic=naturalistic())
    if groups[SPEECH]:
        check(result['naturalistic']['finished'] == 5 and state['blocks'] == len(BLOCKS),
              'Reconcile final block before review')
    return result


def fixture():
    keys = ['b_R', 'a_R', 'c_L', 'b_L', 'c_R', 'a_L']
    parts = pair_groups(keys, 2)
    check(parts == [['a_L', 'a_R', 'c_L', 'c_R'], ['b_L', 'b_R']], 'Rank assignment')
    # Same bytes can recur at different positions. Coverage is by entry.
    a = {k: dict(sha256='same') for k in keys}
    v = {k: dict(sha256=k) for k in keys}
    ref = signatures(parts[0], a, v, pairs=1)
    check(set(ref) == {0, 1} and ref[0] != ref[1], 'Lost pair boundary')
    check(signatures(keys, a, v, pairs=2)[2] == digest([['same', 'c_R'], ['same', 'a_L']]),
          'Lost tail')
    for bad in (lambda: exact_cover([[1, 2], [2]], {1, 2, 3}),
                lambda: exact_cover([[1], [3]], {1, 2}),
                lambda: pair_groups(keys[:-1], 2), lambda: pair_groups(['x_L', 'x_L'], 2)):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError('Unbalanced roster passed')


if __name__ == '__main__':
    fixture()
    check_result = verify()
    print(check_result['audit']['state'], 'source inventories checked')
