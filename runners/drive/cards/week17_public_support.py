"""Reconcile contributor sets for SOCIAL-3 without recomputing a score.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: treating comments as people can overstate
support in either direction. Test chronology, eligibility and complements.
Verdict bands per arm, exhaustive: stop on changed parent or opportunity
counts. A small atom blocks the site. Require historical review separately.
"""
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from runners.stage14.common import REPO, read, atomic, filehash, freeze, now
from .week15 import digest, require
from . import week17_social_table as board
from . import week17_forums as forum, week17_dialogue_sources as chat

w = board.w
PUBLIC = ['W17-SOCIAL-3-CMV'] + list(forum.UNITS)
GRID = {u.replace('SOCIAL-3-', 'SOCIAL-support-'):u for u in PUBLIC}
UNITS = list(GRID)
PARENTS = [w.HOLM, 'SOCIAL-3-cal', 'SOCIAL-3']
MEMORY, FORECAST = 5, 900
DOC = w.DESIGN/'PUBLIC_SUPPORT.md'


def ready():
    forum.ready()
    require(board.w.completed('SOCIAL-3') == w.RAW/'W17-SOCIAL-3', 'Changed parent')


def inputs(u):
    k = GRID[u]
    mod, cell = board.OPEN[0 if k in forum.UNITS else 1]
    orig = w.RAW/k
    parent = board.parent(mod, k, cell)
    require(parent['threads'] >= 11 and parent['opportunities'] >= 22, 'Parent coverage')
    return [Path(x.__file__) for x in (board, forum, chat, board.auth)] + [
        DOC, REPO/'tools/week17_public_support.py', REPO/'tests/test_week17_public_support.py',
        Path(__file__), w.RAW/'W17-SOCIAL-3'/'COMPLETE.json', *mod.inputs(k),
        *[orig/name for name in (cell,'COMPLETE.json','RESERVATION.json','COST.json','CHECKS.json','RESULT.json')]]


def windows(turns):
    # The lexical context requires at least one earlier token. No token is retained.
    accounts, other, topics = set(), set(), 0
    past = False
    for i, (t, _, a, has_token) in enumerate(turns):
        if past and a > 0 and has_token and i + 4 < len(turns):
            tail = turns[i+1:i+5]
            who = {r[2] for r in tail} - {a}
            if (who and all(r[2] > 0 and r[3] for r in tail)
                    and all(turns[j][0] < turns[j+1][0] for j in range(i-1, i+4))):
                topics += 1
                accounts.add(a)
                other.update(who)
        past = past or has_token
    return topics, accounts, other


def supported(all_accounts, masks):
    groups = [set(all_accounts)]
    if not groups[0]:
        return False
    for mask in masks:
        if len(mask) < 11 or not mask <= all_accounts:
            return False
        groups = [p for g in groups for p in (g & mask, g-mask) if p]
        if any(len(q) < 11 for q in groups):
            return False
    return True


def counts(rooms, universe, minimum, callback):
    n = total = 0
    speakers, listeners = set(), set()
    for j, rows in enumerate(rooms):
        if j % 10000 == 0:
            callback('eligibility', j)
        if len(rows) < minimum:
            continue
        count, first, next_users = windows(sorted(rows))
        if count >= 2:
            speakers.update(first)
            listeners.update(next_users)
            n += 1
            total += count
    union = speakers | listeners
    ok = supported(universe, [speakers, listeners, union])
    return dict(threads=n, opportunities=total, eligible=ok, contributors=len(union) if ok else None)


def sites(site, tmp, tick):
    forum.extraction(site, tmp)
    questions = {}
    for i, item in enumerate(forum.rows(tmp/'Posts.xml')):
        if i % 50000 == 0:
            tick('post links', i)
        kind = item['PostTypeId']
        if kind in ('1','2'):
            k = int(item['Id'])
            require(k not in questions, 'Duplicate post')
            questions[k] = k if kind == '1' else int(item['ParentId'])
    epoch = datetime(1970,1,1)
    rooms, universe = defaultdict(list), set()
    for i, item in enumerate(forum.rows(tmp/'Comments.xml')):
        if i % 50000 == 0:
            tick('comment clocks', i)
        user = int(item.get('UserId') or -1)
        if user > 0:
            universe.add(user)
        key = questions.get(int(item['PostId']))
        if key is None or questions.get(key) != key:
            continue
        dt = datetime.fromisoformat(item['CreationDate']) - epoch
        t = dt.days*86400000 + dt.seconds*1000 + dt.microseconds//1000
        has = bool(forum.TOKEN.search(item.get('Text','').casefold()))
        rooms[key].append((t, int(item['Id']), user, has))
    del questions
    return counts(rooms.values(), universe, 7, tick)


def cmv(tick):
    slug = 'change-my-view'
    path = forum.bind.one(slug, '*.zip')
    require(filehash(path) == chat.PINS[slug][0], 'Changed archive')
    labels, seen, bad, roots, first = {}, set(), set(), set(), Counter()
    rooms = defaultdict(list)
    n = logged = 0
    for j, row in enumerate(chat.commands(path, slug)):
        if j % 25000 == 0:
            tick('reply clocks', j)
        n += 1
        logged += int(row.get('timestamp') is not None)
        k = row['root']
        roots.add(k)
        pair = (k,row['id'])
        if pair in seen:
            bad.add(k)
        seen.add(pair)
        text = row.get('text')
        actor = chat.original(row.get('user'), text, labels)
        if row.get('reply-to') is None:
            first[k] += 1
            continue
        ts = chat.clock(row.get('timestamp'))
        if ts is None:
            bad.add(k)
            continue
        has = actor > 0 and bool(forum.TOKEN.search(text.casefold()))
        rooms[k].append((ts, j, actor, has))
    require((n, len(roots), logged) == chat.PINS[slug][-3:], 'Archive inventory')
    return counts((rows for k, rows in rooms.items() if k not in bad and first[k] == 1),
                  set(labels.values()), 6, tick)


def fixture(u):
    require(u in GRID, 'Unknown unit')
    rows = [(j, j, a, True) for j,a in enumerate([1,2,2,3,2,1,1])]
    require(windows(rows) == (2, {2}, {1,3}), 'Other author')
    rows[3] = (2,3,3,True)
    require(windows(rows)[0] == 0, 'Simultaneous responses')
    require(supported(set(range(22)), [set(range(11))]) and
            not supported(set(range(21)), [set(range(11))]), 'Complement')
    return dict(eligibility=True, sealed=False)


def assemble(u, d, token, replay=False):
    k = GRID[u]
    mod, cell = board.OPEN[0 if k in forum.UNITS else 1]
    parent = board.parent(mod, k, cell)
    proof = [r for r in read(w.completed('SOCIAL-3')/'RESULT.json')['rows'] if r['part'] == k]
    require(proof == [dict(part=k, sha=filehash(w.RAW/k/'COMPLETE.json'))], 'Original unit')
    dest = d/'cell-support.json'
    if not replay:
        ready()
        def tick(label,n):
            atomic(d/'WORK.json', dict(stage=label, position=n, at=now()))
        with TemporaryDirectory(dir=d, prefix='audit-') as tmp:
            data = sites(forum.SITES[forum.UNITS.index(k)], Path(tmp), tick) if k in forum.UNITS else cmv(tick)
        freeze(dest, dict(unit=u, review=token, parent=proof[0]['sha'], data=data, sha=digest(data)))
    rec = read(dest)
    data = rec['data']
    require(rec['unit'] == u and rec['review'] == token and rec['parent'] == proof[0]['sha']
            and rec['sha'] == digest(data) and data['threads'] == parent['threads']
            and data['opportunities'] == parent['opportunities']
            and (data['contributors'] >= 11 if data['eligible'] else data['contributors'] is None),
            'Support mismatch')
    return dict(unit=u, sample=data['threads'], rows=[dict(verified=True,release=False)],
                limit='Local contributor audit only. Historical membership remains a separate check.')
