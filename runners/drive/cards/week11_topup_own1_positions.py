"""Bind encounter position to the registered OWN1 held-back split, locally.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null of the same source, each
visitor's four counts and positive-choice totals reproduce. Under the
alternative of a missing or duplicated key even equal pooled totals are
insufficient. Counting dimension records as separate choices inflates visit
length. Count distinct choice keys before expanding to dimensions. Verdict
bands per arm, exhaustive: exact match admits the position binding, a
disagreement refuses it. Missing or conflicting positions stay unavailable.
This preparatory unit supplies no preference or chronological verdict.
"""
from collections import Counter
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import groupby
from pathlib import Path
import gzip
import json
import sqlite3

from runners.stage14.common import atomic, filehash, now, read
from . import week10_own1 as parent, week11_topup_audit_refusals as positions

UNIT='TAUD-W10-OWN1-all-heldback-b2-bind-positions'
SOURCE='Moral Machine complete choices, returning B2 browsers, source position and visit counts'
PARENT=parent.gear.ROOT/parent.PARENT
ORIGINAL=parent.gear.REPO/'.agent-state/drive-20261205/week10/block-61/original-tools/week10_own1.py'


@lru_cache(maxsize=1)
def original_split():
    if filehash(ORIGINAL)!='cc08c9f7eb03410919222ed0b55671e9c2627fa18839dbc1787cf9c8245bcdfa':
        raise ValueError('Original held-back splitter changed')
    spec=spec_from_file_location(__package__+'._own1_split',ORIGINAL)
    module=module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.held_keys


def inputs():
    return Path(read(positions.SOURCE/'PLAN.json')['inputs']['source']['path'])


def pins(unit):
    if unit!=UNIT:
        raise ValueError(unit)
    terminal=PARENT/'COMPLETE.json'
    expected='054ccb2153d24b86c36d415588076f2d617a5f23c61a5f5d1770c3a124fef927'
    if filehash(terminal)!=expected:
        raise ValueError('Original OWN1 terminal changed')
    old=read(PARENT/'LOCAL_REVIEW.json')['pins']
    return {terminal:expected,PARENT/'LOCAL_REVIEW.json':read(terminal)['review_sha256'],
            PARENT/'execute_SUMMARY.json':read(terminal)['results']['execute_SUMMARY.json'],
            ORIGINAL:old[str(Path(parent.__file__))],
            **{p:old[str(p)] for p in (parent.DATA/'PRIVATE_COUNTS.jsonl.gz',parent.DATA/'SOURCE.json')},
            positions.SOURCE/'PLAN.json':read(positions.PUBLIC/'B2_SOURCE.json')['plan_sha256'],
            Path(positions.__file__):'996c7e19aef2972d93eb9bb6075ad78346475b1046d907c579a34cd794bea90e',
            Path(positions.moral.__file__):read(positions.SOURCE/'PLAN.json')['pins'][str(Path(positions.moral.__file__))],
            inputs():'4c8e32872b432831a4b8670b3a2b4b797f4af8f9b39543b784a939aaf49bd7a9'}


def visit_records(records,expected):
    user=records[0][0]
    lengths=Counter(row[2] for row in records)
    held=original_split()(records)
    checked={name:[0,0] for name in parent.DIMS}
    output=[]
    for owner,key,session,action,dim,levels,outcome,first,last in records:
        if owner!=user:
            raise ValueError('Mixed visitor records')
        checked['Intervention'][0]+=1
        checked['Intervention'][1]+=action
        if dim in parent.DIMS and dim!='Intervention' and levels==1:
            checked[dim][0]+=1
            checked[dim][1]+=outcome
        position=first if first==last and first>=0 else None
        output.append((key,lengths[session],position,int(key in held)))
    if any(counts!=expected[name][:2] for name,counts in checked.items()):
        raise ValueError('Visitor choices differ from original roster')
    return output


def fixture():
    records=[('a','r1','s',1,'Fitness',1,0,2,2),('a','r2','s',0,'',0,0,3,4)]
    expected=dict(Species=[0,0],Intervention=[2,1],Gender=[0,0],Fitness=[1,0])
    rows=visit_records(records,expected)
    assert rows==visit_records(records[::-1],expected)[::-1]
    assert [row[1:3] for row in rows]==[(2,2),(2,None)] and sum(row[3] for row in rows)==1
    try:
        visit_records(records,expected|{'Intervention':[3,1]})
    except ValueError:
        pass
    else:
        raise ValueError('Incorrect original choice count accepted')
    return dict(original_split=True,counted_choices_before_dimensions=True,discordant_position_excluded=True)


def bind(unit,directory):
    if unit!=UNIT:
        raise ValueError(unit)
    import tempfile
    output=directory/'private-held-choice-positions.sqlite'
    source=read(parent.DATA/'SOURCE.json')
    with gzip.open(parent.DATA/'PRIVATE_COUNTS.jsonl.gz','rt',encoding='utf8') as f:
        roster={x['user']:x['dimensions'] for x in map(json.loads,f) if x['eligible']}
    visitors=len(roster)
    if visitors!=source['common_returning_fingerprints']:
        raise ValueError('Original cohort changed')
    rows=choices=eligible=known=heldback=0
    with tempfile.TemporaryDirectory(dir=directory) as work:
        from contextlib import closing
        with closing(sqlite3.connect(Path(work)/'pairs.sqlite')) as db, closing(sqlite3.connect(output)) as out:
            db.execute('PRAGMA temp_store=FILE')
            db.execute('PRAGMA cache_size=-65536')
            db.execute(positions.CREATE)
            for frame in positions.frames(inputs()):
                positions.add_frame(db,frame)
                db.commit()
                rows+=len(frame)
                if rows%1000000==0:
                    atomic(directory/'BIND_PROGRESS.json',dict(at=now(),rows=rows))
            if rows!=source['rows']:
                raise ValueError('Original response row count changed')
            out.execute('CREATE TABLE positions (rid TEXT PRIMARY KEY, visit_choices INTEGER, scenario_position INTEGER, held_back INTEGER) WITHOUT ROWID')
            query=('SELECT usr,rid,session,chosen,dim,levels,positive,first_pos,last_pos FROM pairs WHERE '
                   +positions.GOOD+' ORDER BY usr,rid')
            for user,group in groupby(db.execute(query),key=lambda r:r[0]):
                records=list(group)
                choices+=len(records)
                if user not in roster:
                    continue
                keyed=visit_records(records,roster.pop(user))
                out.executemany('INSERT INTO positions VALUES (?,?,?,?)',keyed)
                eligible+=len(keyed)
                known+=sum(r[2] is not None for r in keyed)
                heldback+=sum(r[3] for r in keyed)
            if roster or choices!=source['complete_valid_pairs']:
                raise ValueError('Incomplete choice or visitor census')
            out.commit()
            if out.execute('PRAGMA quick_check').fetchone()!=('ok',):
                raise ValueError('Incomplete private position table')
    return dict(decision='binding complete',cells=dict(visitors=visitors,eligible_choices=eligible,
        positions_known=known,heldback_choices=heldback,elapsed_time_available=False),
        local_files={output.name:filehash(output)})
