"""Ex post CaSiNo welfare accounting.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null an efficient settlement
has distance zero because it belongs to the enumerated frontier. Under the
alternative a dominated pair differs from every point on that frontier by
at least one integer point.
Failure direction: swapping roles makes distance too high on an efficient deal.
Reject any mismatch with the two recorded payoffs before comparison.
Verdict bands per arm, exhaustive: reject invalid reconstructions, otherwise describe only.
"""
from itertools import product
from pathlib import Path
import numpy as np
from . import week14_casino as base
from .week14 import DESIGN, REPO, read, require, report
from .week14_common import interval


def inputs(u):
    return {**base.inputs(u), Path(base.__file__): None, DESIGN/'SUNDAY.md': None,
            REPO/'tools/week14_sunday.py': None, REPO/'tools/week14_reserve.py': None}


def frontier(pairs):
    pts = set(pairs)
    front = {p for p in pts if not any(q != p and q[0] >= p[0] and q[1] >= p[1] for q in pts)}
    high = -1
    scan = set()
    for p in sorted(pts, reverse=True):
        if p[1] > high:
            high = p[1]
            scan.add(p)
    require(scan == front, 'Dominance mismatch')
    return front


def points(alloc, weights):
    return (sum(x*y for x, y in zip(alloc, weights[0])),
            sum((3-x)*y for x, y in zip(alloc, weights[1])))


def offer(z, roles):
    t = z['task_data']
    a, b = [tuple(int(t[key][issue]) for issue in ('Food', 'Water', 'Firewood'))
            for key in ('issue2youget', 'issue2theyget')]
    require(z['id'] in roles and all(0 <= x <= 3 and x+y == 3 for x, y in zip(a, b)), 'Offer')
    return a if z['id'] == roles[0] else b


def fixture(u):
    w = ((5, 4, 3), (3, 4, 5))
    a = points((1, 1, 2), w)
    b = points((2, 1, 1), w)
    require(min(x-y for x, y in zip(b, a)) > 0, 'Reciprocal trade')
    require(points((1, 1, 2), w) == a, 'Friendly language alone cannot cede points')
    require(frontier([(1, 1), (2, 1), (0, 4), (2, 1)]) == {(2, 1), (0, 4)}, 'Pareto versus sum')
    return dict(joint_gain=True, distinct_front=True, allocations=64)


def run(u, d):
    data = read(base.source())
    require(len({s['dialogue_id'] for s in data}) == len(data) == 1030, 'Dialogue coverage')
    distances, ratios, changes, totals = [], [], [], []
    count = maxed = walks = missed = uncoded = 0
    for s in data:
        info = s['participant_info']
        roles = sorted(info)
        require(len(roles) == 2, 'Roles')
        logs = s['chat_logs']
        weights = []
        for role in roles:
            record = info[role]
            rates = {record['value2issue'][k]: n for k, n in zip(('High','Medium','Low'), (5,4,3))}
            weights.append(tuple(rates[k] for k in ('Food','Water','Firewood')))
            missed += int(not str(record['outcomes']['satisfaction']).strip())
            uncoded += int(not str(record['outcomes']['opponent_likeness']).strip())
        offers = [points(offer(z, roles), weights) for z in logs if z['text'] == 'Submit-Deal']
        count += len(offers)
        if logs[-1]['text'] == 'Walk-Away':
            walks += 1
            continue
        require(logs[-1]['text'] == 'Accept-Deal' and logs[-2]['text'] == 'Submit-Deal'
                and logs[-1]['id'] != logs[-2]['id'], 'Terminal link')
        actual = tuple(info[r]['outcomes']['points_scored'] for r in roles)
        require(offers[-1] == actual, 'Score reconstruction')
        pairs = [points(alloc, weights) for alloc in product(range(4), repeat=3)]
        best = max(map(sum, pairs))
        distances.append(min(abs(a-actual[0])+abs(b-actual[1]) for a,b in frontier(pairs)))
        totals.append(sum(actual))
        ratios.append(sum(actual)/best)
        maxed += int(sum(actual) == best)
        if len(offers) >= 2:
            changes.append(tuple(x-y for x,y in zip(actual, offers[-2])))
    label = 'Mean distance to frontier'
    rows = [[label, float(np.mean(distances)), 'points per agreement'],
            ['Dialogues', len(data), 'dialogues'], ['Role records', 2*len(data), 'roles'],
            ['Formal offers', count, 'offers'], ['Walkaways', walks, 'dialogues'],
            ['Agreements', len(distances), 'dialogues'], ['Nondominated', distances.count(0), 'agreements'],
            ['Maximum total', maxed, 'agreements'], ['Mean sum', float(np.mean(totals)), 'points'],
            ['Mean attainable fraction', float(np.mean(ratios)), 'fraction'],
            ['With previous offer', len(changes), 'agreements'],
            ['Without previous offer', len(distances)-len(changes), 'agreements'],
            ['Both gained', sum(min(p)>0 for p in changes), 'agreements'],
            ['Blank satisfaction', missed, 'roles'], ['Blank partner rating', uncoded, 'roles']]
    if changes:
        rows.append(['Mean joint change from previous offer', float(np.mean([sum(v) for v in changes])), 'points'])
    return report('How far were agreements from any efficient allocation?',
        'Chawla et al., CaSiNo (CC BY 4.0). Count every dialogue. Score agreements only.',
        'Rebuild both scores from assigned priorities and offer direction. Enumerate 64 allocations and verify the Pareto set two ways. Measure minimum absolute point differences summed across parties. Compare consecutive formal offers in fixed roles. Resample 2,000 dialogue panels.',
        rows, 'Role codes repeat and cannot identify people. No participant transfer, subjective welfare, or claim that recognizing a priority caused a trade. Walkaways have no settlement.',
        sizes={label:len(distances)}, intervals={label:interval(distances,u)})
