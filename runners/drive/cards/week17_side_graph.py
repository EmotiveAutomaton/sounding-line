"""Home-only SOCIAL-1 dyad assignment. No outcome or exposure values.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, separating a recurrent
speaker or partner can inflate precision. Under the alternative, collapsing
unrelated calls can lower support. Compare both graph constructions.
Verdict bands per arm, exhaustive: refuse mismatched custody and pairings.
Keep support private and provisional. No contrast, verdict or release.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import os

from runners.stage14.common import REPO, read, filehash, freeze
from .week15 import require
from . import week17 as w, week17_gate as gate, week17_readers as prior
from tools import week17_readers as host, week17_social_sources as sources

UNIT = 'W17-SOCIAL-1-side-graph'
PARENTS = ['SOCIAL-bind','SOCIAL-1-cal']
CLOCK = prior.PREFIX+'clock'
CUSTODY = prior.ROOT/'custody.json'
SCHEMA = ('side_id','conversation_id','user_id','channel','channel_position')
sealed = prior.wc.sealed


def original():
    require(host.machine()==read(CUSTODY)['machine'] and
            read(CUSTODY)['owner']==read(w.STATE/'T0.json')['owner'], 'Home workstation only')
    require(gate.barrier()['SOCIAL-1']['passed'], 'Unqualified comparison')
    return host.terminal(CLOCK)


def inputs(u):
    require(u==UNIT, 'Unregistered source')
    d = original()
    return [*prior.inputs(CLOCK), *gate.protocol(), Path(gate.__file__),Path(prior.__file__),
            w.DESIGN/'SOCIAL_1.md',w.DESIGN/'SIDE_GRAPH.md',
            REPO/'tests/test_week17_side_graph.py',REPO/'tools/week17_side_graph.py',
            *(d/name for name in ('COMPLETE.json','COST.json','RESERVATION.json','CHECKS.json','RESULT.json'))]


def components(rows):
    """First route. Recurring people link whole conversations before filtering."""
    seen, calls = set(), defaultdict(list)
    for side,call,person,ch,pos in rows:
        require(side is not None and side not in seen and call and person, 'Side key')
        seen.add(side)
        calls[call].append((person,ch,pos))
    require(calls and all(len(v)==2 and len({a[0] for a in v})==2 and
            all({a[k] for a in v}=={0,1} for k in (1,2)) for v in calls.values()), 'Two sides')
    edges = {(c,p) for c,parts in calls.items() for p,_,_ in parts}
    groups,info = sources.voice_graph(edges)
    fold,sizes = prior.bind.alloc(Counter(groups.values()))
    require(sizes==info['room_folds'], 'Component split')
    assignment = {c:fold[g] for c,g in groups.items()}
    uses = Counter(p for c,p in edges)
    repeated = {groups[c] for c,p in edges if uses[p]>1}
    return groups,assignment,len(repeated)>=11


def traverse(rows):
    """Second route. Walk call adjacency and rebuild the deterministic bin packing."""
    links,users = defaultdict(set),defaultdict(set)
    for _,call,who,_,_ in rows:
        links[call].add(who)
        users[who].add(call)
    require(all(len(u)==2 for u in links.values()) and 2*len(links)==len(rows),'Pair coverage')
    remaining = set(links)
    parts = {}
    while remaining:
        room = remaining.pop()
        todo,shared,rooms = [room],set(),{room}
        while todo:
            for user in links[todo.pop()]-shared:
                shared.add(user)
                for other in users[user]&remaining:
                    remaining.remove(other)
                    rooms.add(other)
                    todo.append(other)
        parts[('person',min(shared))] = rooms
    sizes = [0]*5
    groups,folds = {},{}
    for key in sorted(parts,key=lambda x:(-len(parts[x]),sha256(str(x).encode()).digest())):
        j = min(range(5),key=lambda f:(sizes[f],f))
        sizes[j] += len(parts[key])
        for room in parts[key]:
            groups[room],folds[room] = key,j
    require(all(len({folds[c] for c in rooms})==1 for rooms in users.values()),'Held speaker leak')
    return groups,folds,sum(len(group)>1 for group in parts.values())>=11


def link(rows):
    first = components(rows)
    second = traverse(list(reversed(rows)))
    require(first==second, 'Independent speaker graph')
    return first


def fixture(u):
    require(u==UNIT, 'Wrong unit')
    rows = [(2*i+j,'call'+str(i),p,j,1-j) for i,pair in enumerate(
            [('a','b'),('c','d'),('b','c'),('e','f')]) for j,p in enumerate(pair)]
    groups,folds,ok = link(rows)
    require(len(set(groups.values()))==2 and len(set(folds.values()))==2 and not ok,
            'Indirect recurrence')
    return dict(paired=True,repeated=True,release=False)


def qualified():
    """Charge each pass before access. Emit no identifiers, text, sizes or folds."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    custody = read(CUSTODY)
    require(host.machine()==custody['machine'], 'Home only')
    src = custody['delivery']
    anchor = w.STATE/'inspections'/src['file']
    require(anchor.parent==w.STATE/'inspections' and filehash(anchor)==src['hash'],'Parent custody')
    receipt = read(anchor)
    root = Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    require(root.is_absolute(),'Data root')
    meter = sealed.ReadBudget(root,maximum=sealed.MAX_READ_BYTES//2)
    def checked(path,signature):
        body = meter.reserve(path).read_bytes()
        require(sha256(body).hexdigest()==signature,'Edition drift')
        return body
    try:
        folder = root/'private'/'_handoffs'/'DC-20261223-W17-CANDOR-WORDS'
        ready = json.loads(checked(folder/'READY.json',receipt['private_receipt']))
        schema = json.loads(checked(folder/'SCHEMA.json',ready['schema']['sha256']))
        require(ready['access']=='class S private only' and schema['version']==1,'Scope')
        target = root/'private'/'candor-w17-words'/'sides.parquet'
        item = ready['files']['sides']
        require(item['path']==target.relative_to(root).as_posix(),'Edition')
        data = checked(target,item['sha256'])
        require(len(data)==item['bytes'],'Length')
        with pq.ParquetFile(pa.BufferReader(data)) as stream:
            require(stream.num_row_groups==69 and stream.metadata.num_rows==3312 and
                    [(x.name,str(x.type)) for x in stream.schema_arrow]==
                    [(x['name'],x['type']) for x in schema['tables']['sides']['fields']], 'Layout')
            rows = []
            for j in range(69):
                cols = stream.read_row_group(j,columns=list(SCHEMA),use_threads=False).to_pydict()
                part = list(zip(*(cols[key] for key in SCHEMA),strict=True))
                require(len(part)==48 and len({r[1] for r in part})==24, 'Unaligned pairs')
                rows.extend(part)
        grouping,folds,support = link(rows)
        require(len(folds)==len(grouping)==1656,'Call coverage')
    except Exception:
        raise ValueError('Home-only join held. Check source receipt and side contract locally.') from None
    return dict(read_bytes=meter.charged,repeated_floor=support)


def assemble(u,d,token,replay=False):
    require(u==UNIT and original().is_dir(),'No clock')
    result = qualified()
    require(type(result['repeated_floor']) is bool and
            0<2*result['read_bytes']<=sealed.MAX_READ_BYTES, 'Accounting')
    record = dict(unit=u,review=token,release=False,**result)
    if not replay:
        freeze(d/'cell-graph.json',record)
    require(read(d/'cell-graph.json')==record,'Replay')
    return dict(unit=u,sample=1,rows=[dict(checked=True,release=False)],
                limit='Private speaker assignment only. No survey, transcript, audio or estimate.')
