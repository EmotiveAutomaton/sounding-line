"""Workstation-only structural precheck for the registered CaSiNo companion.

DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 6.
Gates, null/alternative/direction: under the null, splitting one worker across
units can understate uncertainty. Under the alternative, merging unrelated
seats can erase support. The failure direction is false independence or lost
support. Match the entire authenticated seat map using two graph constructions.
Verdict bands per arm, exhaustive: refuse missing keys, overlap or disagreement.
A changed layout requires a new calibration. An identical layout still needs
the original validation, disclosure and admission checks. No score or release.
"""
from collections import defaultdict


SEATS = ('mturk_agent_1', 'mturk_agent_2')


def require(ok):
    if not ok:
        raise ValueError('Unverified or inconsistent negotiation linkage')


def valid_key(value):
    return (type(value) is int and value >= 0) or (type(value) is str and bool(value.strip()))


def connected(pairs):
    """Partition negotiations by transitive shared worker, ignoring seat order."""
    first, parent = {}, {d: d for d in pairs}

    def root(n):
        while n != parent[n]:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n

    for d, workers in pairs.items():
        for person in workers:
            i, j = root(d), root(first.setdefault(person, d))
            parent[max(i, j)] = min(i, j)
    return {d: root(d) for d in pairs}


def check_components(seats):
    """Independently traverse the worker-to-negotiation graph."""
    occupied, incidents = defaultdict(set), defaultdict(set)
    for (d, role), worker in seats.items():
        occupied[d].add(worker)
        incidents[worker].add(d)
    labels = {}
    for start in sorted(occupied):
        if start in labels:
            continue
        todo = [start]
        while todo:
            d = todo.pop()
            if d not in labels:
                labels[d] = start
                for worker in occupied[d]:
                    todo.extend(incidents.pop(worker, ()))
    return labels


def layout(dialogues, mapping, validation_speakers):
    """Use only after source authentication. Keep all inputs and labels on W.

    dialogues is the ordered list of original eligible dialogue IDs.
    mapping is the existing evidence file's sequence of (seat key, worker)
    pairs. Repeated worker IDs are valid. A repeated seat key is not.
    """
    order = tuple(dialogues)
    require(order and all(type(i) is int and i >= 0 for i in order))
    require(len(order) == len(set(order)))
    expected = {(d, s) for d in order for s in SEATS}
    seats = {}
    for (d, seat), worker in mapping:
        key = d, seat
        require(type(d) is int and key in expected and key not in seats and valid_key(worker))
        seats[key] = worker
    require(set(seats) == expected)
    people = set(seats.values())
    require(len({type(p) for p in people}) == 1)
    held = tuple(validation_speakers)
    kind = type(next(iter(people)))
    require(all(valid_key(p) and type(p) is kind for p in held))
    require(people.isdisjoint(held))
    pairs = {d: tuple(seats[d, seat] for seat in SEATS) for d in order}
    require(all(left != right for left, right in pairs.values()))
    groups = connected(pairs)
    require(groups == check_components(seats))
    # The opportunity reader uses source order. The fit sorts by key.
    # Relabel both explicitly, even when the source has dialogue zero.
    codes = {d: i for i, d in enumerate(sorted(set(groups.values())))}
    source = tuple(codes[groups[d]] for d in order for _ in SEATS)
    fit = tuple(codes[groups[d]] for d in sorted(order) for _ in SEATS)
    return source, fit, len(codes) != len(order)


def verify_metadata(evidence, dialogues):
    """Preflight only. Caller authenticates records and holds the W job lease."""
    require(evidence['unit'] == 'W18-EXT-SPECIFICITY' and evidence['independent_blinded'] is True)
    require(evidence['history_complete'] is True and evidence['source_evidence'])
    require(len(evidence['history']) == len(evidence['history_evidence']))
    require(len(dialogues) == 1030)
    excluded = set(evidence['excluded'])
    design = layout(dialogues, evidence['seats'], excluded)
    # The frozen reader checks both independent codes and both rule replays.
    from .week18_companion_analysis import validation
    validation(evidence['examples'], excluded, {worker for _, worker in evidence['seats']})
    return design


def fixture():
    order = [3, 2, 0, 4]
    def build(ids):
        return [([d, seat], v) for d, row in zip(order, ids) for seat, v in zip(SEATS, row)]

    independent = build([(0, 1), (2, 3), (4, 5), (6, 7)])
    require(layout(order, independent, [8]) == ((2, 2, 1, 1, 0, 0, 3, 3),
                                                (0, 0, 1, 1, 2, 2, 3, 3), False))
    linked = build([(0, 1), (2, 3), (4, 2), (5, 4)])
    # An indirect link joins 2 and 4 even though they share no worker.
    expected = ((1, 1, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 1, 1, 0, 0), True)
    require(layout(order, reversed(linked), [6]) == expected)
    for candidate, excluded in [(linked[:-1], []), (linked + linked[:1], []),
                                (linked, [0]), (linked, ['0']),
                                (linked[:-1] + [(linked[-1][0], 5)], []),
                                (linked[:-1] + [(linked[-1][0], '')], []),
                                (linked[:-1] + [([False, SEATS[1]], 9)], [])]:
        try:
            layout(order, candidate, excluded)
        except ValueError:
            continue
        raise RuntimeError('Invalid constructed map accepted')
    return True


if __name__ == '__main__':
    fixture()
    print('Constructed linkage tests passed. No archive input or admission.')
