"""Reconcile contributor sets for SOCIAL-3 without recomputing a score.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: treating comments as people can overstate
support in either direction. Test chronology, eligibility and complements.
Verdict bands per arm, exhaustive: stop on changed parent or opportunity
counts. A small atom blocks the site. Require reconstructed prior populations before release.
"""
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from runners.stage14.common import REPO, read, atomic, filehash, freeze, now
from .week15 import digest, require
from . import week17_social_table as board
from . import week17_forums as forum, week17_dialogue_sources as chat
from . import week17_public_support as previous, week17_language as lang, week16_repair_1 as old
from .week17_public_support import windows, supported
import numpy as np
import json
from zipfile import ZipFile
from tools import r48_reports as rr
from . import week15_bind as history, week14_edits as edits
from . import week5_go3_source_checkpointed as projection
import csv

w = board.w
PUBLIC = ['W17-SOCIAL-3-CMV'] + list(forum.UNITS)
GRID = {u.replace('SOCIAL-3-', 'SOCIAL-history-'):u for u in PUBLIC}
UNITS = list(GRID)
PARENTS = [w.HOLM,'SOCIAL-3','PERSON-3']
MEMORY, FORECAST = 5, 900
DOC = w.DESIGN/'PUBLIC_HISTORY.md'


def ready():
    forum.ready()
    require(board.w.completed('SOCIAL-3') == w.RAW/'W17-SOCIAL-3', 'Changed parent')


def inputs(u):
    k = GRID[u]
    mod, cell = board.OPEN[0 if k in forum.UNITS else 1]
    orig = w.RAW/k
    src = previous.UNITS[previous.PUBLIC.index(k)]
    base = board.auth.engineering(src)
    proof = [base/name for name in ('cell-support.json','COMPLETE.json','CHECKS.json','RESULT.json','COST.json')]
    if k in forum.UNITS:
        site = forum.SITES[forum.UNITS.index(k)]
        meta, path = next((m,p) for m,p in edits.sources() if m['site']==site)
        proof.extend([rr.OUT/'W17-PERSON-3.csv',edits.COL,path,Path(meta['root'])/'PLAN.json',Path(history.__file__),
                      Path(edits.__file__),Path(projection.__file__),Path(projection.base.__file__)])
        proof.extend(rr.OUT/('W15-COOL-edits'+suffix+'.csv') for suffix in ('','-half','-double'))
    else:
        proof.extend([old.w.completed('REPAIR-1')/'cell-ChangeMyView.json', rr.OUT/'W16-REPAIR-1.csv'])
    return [Path(x.__file__) for x in (board, forum, chat, board.auth, lang, previous, old, old.bind.cc)] + [
        *proof, DOC, REPO/'tools/week17_public_history.py', REPO/'tests/test_week17_public_history.py',
        Path(__file__), w.RAW/'W17-SOCIAL-3'/'COMPLETE.json', *mod.inputs(k),
        *[orig/name for name in (cell,'COMPLETE.json','RESERVATION.json','COST.json','CHECKS.json','RESULT.json')]]



N = {'english':5091,'worldbuilding':4079,'academia':2639,'philosophy':1273,'writers':724}



def editor_check(site, target, writers, tick):
    # Check a necessary condition. A failing witness is enough to hold a
    # site. This screen can never grant clearance on its own.
    meta, path = next((m,p) for m,p in edits.sources() if m['site']==site)
    require(filehash(path)==meta['projection_sha256'], 'Editor source changed')
    root = Path(meta['root']).resolve()
    require(root.is_relative_to(edits.FIVE.parent.resolve()) and
            filehash(root/'COMPLETE.json')==meta['complete_sha256'], 'Changed history')
    plan = read(root/'PLAN.json')
    require(plan['module']=='runners.drive.cards.week5_go3_source_checkpointed'
            and plan['config']['site']==site, 'Wrong history')
    field = plan.get('inputs',{}).get('salt') if isinstance(plan.get('inputs'),dict) else None
    if isinstance(field,dict):
        field = field.get('path')
    if not isinstance(field,str):
        return 'missing forward namespace evidence'
    sp = Path(field).resolve()
    if not sp.is_relative_to(REPO) or not sp.is_file() or filehash(sp)!=meta['salt_sha256']:
        return 'unverified forward namespace'
    def forward(accounts):
        salt = sp.read_bytes()
        require(len(salt)==32, 'Wrong projection version')
        return {projection.base.salted(salt,site+'-user',str(x)) for x in accounts}
    current, previous = forward(target), forward(writers)
    require(len(current)==len(target) and len(previous)==len(writers), 'Namespace collision')
    baseline = set()
    observed = Counter()
    for n, group in enumerate(history.histories(path,observed)):
        if n%25000==0:
            tick('editor census',n)
        for i,r in enumerate(group):
            regime = history.regime(group,i)
            if regime is not None:
                gap = (r['time']-group[i-1]['time']).total_seconds()/60
                baseline.add((r['editor'],regime,gap))
    # The published raw cells contain all owners for the corresponding
    # site, regime and time band. No revision label or effect is read.
    witness = False
    signatures = defaultdict(int)
    bit = 0
    require({x[0] for x in baseline} & current, 'Unmatched source')
    for suffix, scale in [('',1),('-half',.5),('-double',2)]:
        edges = np.array([30,120,720,1440,4320])*scale
        grouped = defaultdict(set)
        for editor,g,gap in baseline:
            band = int(np.searchsorted(edges,gap))+1
            label = 'prompted' if g else 'routine'
            grouped[f'{site} raw {label} band {band} owners'].add(editor)
        with (rr.OUT/('W15-COOL-edits'+suffix+'.csv')).open(encoding='utf8',newline='') as stream:
            earlier = {x['quantity']:int(float(x['estimate'])) for x in csv.DictReader(stream)
                       if x['quantity'].startswith(site+' raw ') and x['quantity'].endswith(' owners')}
        require(earlier and earlier == {q:len(v) for q,v in grouped.items() if len(v)>=11},
                'Unverified editor groups')
        for q in earlier:
            ref=grouped[q]
            for user in ref:
                signatures[user] |= 1 << bit
            bit += 1
            for atom in (ref, ref & previous, ref - previous):
                if len(atom)>=11 and any(0<len(z)<11 for z in (atom & current, atom-current)):
                    witness=True
    # A genuinely new small piece of an older large joint cell also
    # prevents release, even when every simple overlap was large.
    counts = Counter((bits,user in previous) for user,bits in signatures.items())
    included = Counter((bits,user in previous) for user,bits in signatures.items() if user in current)
    for q,n in counts.items():
        if n >= 11 and any(0 < v < 11 for v in (included[q], n-included[q])):
            witness = True
    return 'small historical partition' if witness else 'more prior editor sets required'


def writer_members(totals):
    # Recover the membership threshold only. Neither outcome variance nor
    # a resampled effect enters this operation.
    candidates = defaultdict(list)
    for members in totals.values():
        items = sorted((i,v) for i,v in members.items() if v[0]>=3)
        if len(items)<12:
            continue
        keys, data = zip(*items)
        a = np.array(data,dtype=float)
        for actor, norm in zip(keys, lang.stats(a[:,1:]/a[:,0,None])):
            candidates[actor].append(norm)
    keep = set()
    for actor, values in candidates.items():
        n = len(values)//2
        values.sort()
        if n and values[-n]-values[n-1]>=1.e-9:
            keep.add(actor)
    return keep


def counts(rooms, universe, minimum, callback, previous, site=None, tick=None):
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
    ok = supported(universe, [speakers, listeners, union]) and supported(universe, [*previous, union])
    disposition = 'prior partition eligible' if ok else 'small partition'
    if ok and site is not None:
        disposition = editor_check(site, union, previous[0], tick)
        ok = False  # Further historical sources must clear before these sites can be released.
    return dict(threads=n, opportunities=total, eligible=ok, contributors=len(union) if ok else None,
                disposition=disposition)


def sites(site, tmp, tick):
    forum.extraction(site, tmp)
    questions, tags = {}, {}
    for i, item in enumerate(forum.rows(tmp/'Posts.xml')):
        if i % 50000 == 0:
            tick('post links', i)
        kind = item['PostTypeId']
        if kind in ('1','2'):
            k = int(item['Id'])
            require(k not in questions, 'Duplicate post')
            questions[k] = k if kind == '1' else int(item['ParentId'])
            if kind == '1':
                tags[k] = lang.first(item.get('Tags',''))
    epoch = datetime(1970,1,1)
    rooms, universe = defaultdict(list), set()
    totals = defaultdict(dict)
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
        text = item.get('Text','')
        has = bool(forum.TOKEN.search(text.casefold()))
        tag = tags.get(key)
        if tag and user > 0 and forum.TOKEN.search(text):
            stats = totals[tag].setdefault(user,[0]*4)
            stats[0] += 1
            for a,pat in enumerate(lang.TOKENS):
                stats[a+1] += int(bool(pat.search(text)))
        rooms[key].append((t, int(item['Id']), user, has))
    del questions
    prior = writer_members(totals)
    require(len(prior)==N[site], 'Historical writer denominator')
    return counts(rooms.values(), universe, 7, tick, [prior], site, tick)


def cmv(tick):
    slug = 'change-my-view'
    path = forum.bind.one(slug, '*.zip')
    require(filehash(path) == chat.PINS[slug][0], 'Changed archive')
    labels, seen, bad, roots, first = {}, set(), set(), set(), Counter()
    with ZipFile(path) as archive:
        posts = json.loads(archive.read(old.bind.cc.member(archive,'conversations.json')))
    past, selected, markers = set(),set(),set()
    records = 0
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
        if row['meta'].get('success') is not None and row['reply-to']==row['root']:
            require(row['id'] not in markers and k in posts, 'Prior thread membership')
            markers.add(row['id'])
            if (old.valid(row['user'], text) and not row['meta'].get('edited')
                    and row['user'] != posts[k]['op-userID']):
                # Use one site-local account namespace. Excluded bot identifiers
                # never qualify as participants in a disclosed cell.
                past.add(str(row['user']).strip().casefold())
                selected.add(k)
                records += 1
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
    require(len(markers)==8106, 'Changed message layout')
    audit = read(old.w.completed('REPAIR-1')/'cell-ChangeMyView.json')
    summary = audit['value']
    require(digest(summary)==audit['sha'] and len(selected)==summary['groups']
            and records==summary['observations'] and summary['people']==3589,
            'Historical challenger denominator')
    old_members = {labels[x] for x in past if x in labels}
    unknown = past.difference(labels)
    answer = counts((rows for k, rows in rooms.items() if k not in bad and first[k] == 1),
                    set(labels.values()), 6, tick, [old_members])
    if unknown or len(past) != 3589 or records != 6800 or len(selected) != 2962:
        answer.update(eligible=False, contributors=None, disposition='account namespace unresolved')
    return answer


def fixture(u):
    require(u in GRID, 'Unknown unit')
    base = {k:[3, k%3, 0, 0] for k in range(1,19)}
    require(not writer_members({'a':base, 'b':base}), 'Identical rooms')
    changed = {k:[3,0,0,0] for k in base}
    require(writer_members({'a':base,'b':changed})==set(base), 'Separate rooms')
    rows = [(j, j, a, True) for j,a in enumerate([1,2,2,3,2,1,1])]
    require(windows(rows) == (2, {2}, {1,3}), 'Other author')
    rows[3] = (2,3,3,True)
    require(windows(rows)[0] == 0, 'Simultaneous responses')
    require(supported(set(range(22)), [set(range(11))]) and
            not supported(set(range(21)), [set(range(11))]), 'Complement')
    return dict(eligibility=True, history=True, sealed=False)


def assemble(u, d, token, replay=False):
    k = GRID[u]
    mod, cell = board.OPEN[0 if k in forum.UNITS else 1]
    parent = board.parent(mod, k, cell)
    proof = [r for r in read(w.completed('SOCIAL-3')/'RESULT.json')['rows'] if r['part'] == k]
    require(proof == [dict(part=k, sha=filehash(w.RAW/k/'COMPLETE.json'))], 'Original unit')
    src = previous.UNITS[previous.PUBLIC.index(k)]
    first = read(board.auth.engineering(src)/'cell-support.json')['data']
    dest = d/'cell-support.json'
    if not replay:
        ready()
        def tick(label,n):
            atomic(d/'WORK.json', dict(stage=label, position=n, at=now()))
        with TemporaryDirectory(dir=d, prefix='audit-') as tmp:
            data = sites(forum.SITES[forum.UNITS.index(k)], Path(tmp), tick) if k in forum.UNITS else cmv(tick)
        require(all(data[q]==first[q] for q in ('threads','opportunities')) and
                (not data['eligible'] or (first['eligible'] and data['contributors']==first['contributors'])),
                'Original support population')
        freeze(dest, dict(unit=u, review=token, parent=proof[0]['sha'], data=data, sha=digest(data)))
    rec = read(dest)
    data = rec['data']
    require(rec['unit'] == u and rec['review'] == token and rec['parent'] == proof[0]['sha']
            and rec['sha'] == digest(data) and data['threads'] == parent['threads']
            and data['opportunities'] == parent['opportunities']
            and (data['contributors'] >= 11 if data['eligible'] else data['contributors'] is None),
            'Support mismatch')
    return dict(unit=u, sample=data['threads'], rows=[dict(verified=True,release=False)],
                limit='Local historical screen. No coefficient, person or group membership is released.')
