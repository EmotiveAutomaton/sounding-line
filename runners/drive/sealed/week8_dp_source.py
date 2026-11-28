"""Repair DP records inside the existing seal before the reader sees them.

DESIGN CHECK. The archive and column checks precede all repairs. Duplicate
profiles require five comparable bounded values. Keep the first such profile.
Count source faults by distinct identifiable author only.
"""
import csv
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import heapq
import json
import math
import sqlite3

from runners.drive.sealed import week8_tmp2_source as dj
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure


def clock(text):
    value = text.strip()
    try:
        n = Decimal(value)
    except InvalidOperation:
        try:
            d = datetime.fromisoformat(value.replace('Z', '+00:00'))
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            return 'date', d.timestamp()
        except (ValueError, OSError, OverflowError):
            return 'unreadable', None
    if not n.is_finite():
        return 'unreadable', None
    kind = 'milliseconds' if abs(n) >= 100_000_000_000 else 'seconds'
    try:
        seconds = float(n / 1000 if kind == 'milliseconds' else n)
        datetime.fromtimestamp(seconds, timezone.utc)
    except (ValueError, OverflowError, OSError):
        return 'unreadable', None
    return kind, seconds


def profile_table(rows, groups):
    people = {}
    for author, *raws in rows:
        if not author.strip() or author.casefold() in ('[deleted]', '[removed]'):
            continue
        groups['profiles'].add(author)
        values = []
        for raw in raws:
            if raw.strip().casefold() in dj.MISSING:
                values.append(None)
                continue
            try:
                v = float(raw)
            except ValueError:
                groups['nonnumeric'].add(author)
                values.append(None)
                continue
            if not math.isfinite(v) or not 0 <= v <= 100:
                groups['range'].add(author)
                v = None
            values.append(v)
        people.setdefault(author, []).append(values)
    scored = {}
    totals, above = [0]*5, [0]*5
    for author, records in people.items():
        if len(records) > 1:
            groups['duplicate_profiles'].add(author)
            if any(None in col or max(col)-min(col)>1 for col in zip(*records)):
                continue
        first = records[0]
        for i, v in enumerate(first):
            if v is not None:
                totals[i] += 1
                above[i] += v > 1
        if None not in first:
            scored[author] = first
    if any(n == 0 or 10*k < n for n, k in zip(totals, above)):
        raise SealedFailure(24, 'Unbound score scale')
    return scored


MEASURES = ('profiles','duplicate_profiles','seconds','milliseconds','date','unreadable',
            'repeated_id','nonnumeric','range','scored','kept')


def repair(root, pins, scratch, projection=None, part=None):
    groups = {k:set() for k in MEASURES}
    with dj.selected(root,pins,'profiles',('author',*dj.TRAITS)) as rows:
        scored = profile_table(rows, groups)
    groups['scored'] = set(scored)
    universe = set(groups['profiles'])
    excluded = set()
    conn = sqlite3.connect(scratch/'ids.db')
    try:
        conn.execute('PRAGMA journal_mode=OFF')
        conn.execute('PRAGMA synchronous=OFF')
        conn.execute('CREATE TABLE ids (id TEXT PRIMARY KEY, ordinal INTEGER, author TEXT) WITHOUT ROWID')
        with dj.selected(root,pins,'comments',dj.COMMENT_COLS) as rows:
            for i,(author,body,community,created,ident) in enumerate(rows):
                known = bool(author.strip()) and author.casefold() not in ('[deleted]','[removed]')
                kind, stamp = clock(created)
                if known:
                    universe.add(author)
                    groups[kind].add(author)
                if not ident.strip():
                    continue
                inserted = conn.execute('INSERT OR IGNORE INTO ids VALUES (?,?,?)',(ident,i,author if known else None))
                if not inserted.rowcount:
                    original = conn.execute('SELECT author FROM ids WHERE id=?',(ident,)).fetchone()[0]
                    if known: groups['repeated_id'].add(author)
                    if original is not None: groups['repeated_id'].add(original)
                    continue
                if not known or stamp is None or not community.strip():
                    continue
                community = community.strip().casefold()
                if dj.BY_NAME.search(community) or (author in scored and dj.reporting(body)):
                    excluded.add(community)
        conn.commit()
        heaps = {}
        with dj.selected(root,pins,'comments',dj.COMMENT_COLS) as rows:
            for i,(author,body,community,created,ident) in enumerate(rows):
                if author not in scored or not ident.strip() or not community.strip() or community.strip().casefold() in excluded:
                    continue
                if body.strip().casefold() in ('','[deleted]','[removed]') or dj.TEST_NAMES.search(body) or dj.reporting(body):
                    continue
                _, stamp = clock(created)
                if stamp is None:
                    continue
                heap = heaps.setdefault(author, [])
                if len(heap)>=1000 and (stamp,ident)<=heap[0][:2]:
                    continue
                first = conn.execute('SELECT ordinal FROM ids WHERE id=?',(ident,)).fetchone()
                if not first or first[0]!=i:
                    continue
                words=sum(1 for _ in dj.WORDS.finditer(body))
                if words:
                    item=(stamp,ident,words,i)
                    if len(heap)<1000: heapq.heappush(heap,item)
                    else: heapq.heapreplace(heap,item)
        kept = {a for a,h in heaps.items() if len(h)>=100 and sum(r[2] for r in h)>=5000}
        groups['kept'] = kept
    finally:
        conn.close()
    if projection is not None:
        import hashlib
        selected = {a for a in kept if part is None or
                    int.from_bytes(hashlib.sha256(a.encode('utf8')).digest()[:4],'big')%10 in part}
        ordinals = {r[3]:r[0] for a in selected for r in heaps[a]}
        projection.mkdir()
        with (projection/'traits.csv').open('w', encoding='utf8', newline='') as out:
            w=csv.writer(out); w.writerow(('author',*dj.TRAITS))
            for a in sorted(selected): w.writerow((a,*scored[a]))
        (projection/'excluded_communities.json').write_text(json.dumps(sorted(excluded)),encoding='utf8')
        with (projection/'comments.csv').open('w',encoding='utf8',newline='') as out:
            w=csv.writer(out); w.writerow(('author','id','day','community','text'))
            with dj.selected(root,pins,'comments',dj.COMMENT_COLS) as rows:
                for i,(author,body,community,_,ident) in enumerate(rows):
                    if i in ordinals:
                        stamp=ordinals.pop(i)
                        w.writerow((author,ident,datetime.fromtimestamp(stamp,timezone.utc).date().isoformat(),community,body))
        if ordinals: raise SealedFailure(14, 'Projection mismatch')
    return universe, groups
