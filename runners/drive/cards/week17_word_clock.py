"""Workstation-only check of the original transcript clocks, no measurements.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null and the alternative, broken
timing can bias contrasts in either direction. Check joins without outcomes.
Verdict bands per arm, exhaustive: accept exact reader agreement for review,
hold malformed inputs or mismatches. No scientific reading.
"""
from bisect import bisect_right
from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path

from . import week6_sealed_support_v1 as sealed
from .week15 import require


def links(intervals, items):
    """Return the exact link on the same side. Preserve ambiguity and missingness."""
    spans = sorted(intervals)
    starts = [a for a,_,_ in spans]
    longest = max((b-a for a,b,_ in spans),default=0)
    anchor = None
    for kind,start,stop in items:
        if kind==1 and start is None and stop is None:
            yield (5 if anchor is None else 4,anchor)
            continue
        anchor = None
        if start is None or stop is None or start>stop:
            yield (3,None)
            continue
        i = bisect_right(starts,start)
        hit = []
        while i and starts[i-1]+longest>=stop:
            i -= 1
            if spans[i][1]>=stop:
                hit.append(spans[i][2])
                if len(hit)>1:
                    break
        if len(hit)==1:
            anchor = hit[0]
        yield ((2,0,1)[len(hit)],anchor)


def crosscheck(intervals,items):
    """Independent sweep by onset. Restore source order before inheriting references."""
    active = {}
    queue = sorted(intervals,reverse=True)
    exact = {}
    for a,b,idx in sorted((a,b,i) for i,(k,a,b) in enumerate(items)
                          if a is not None and b is not None and a<=b):
        while queue and queue[-1][0]<=a:
            _,end,turn = queue.pop()
            active[turn] = end
        active = {k:v for k,v in active.items() if v>=a}
        covering = [k for k,v in active.items() if v>=b]
        exact[idx] = ((0,covering[0]) if len(covering)==1 else
                      (1,None) if covering else (2,None))
    last = None
    for i,(kind,a,b) in enumerate(items):
        if kind==1 and a is None and b is None:
            yield (4,last) if last is not None else (5,None)
        else:
            result = exact.get(i,(3,None))
            last = result[1]
            yield result


def fixture():
    spans = [(0,110,0),(100,200,2)]
    data = [(0,0,99),(1,None,None),(0,100,110),(1,None,None),(0,99,120),
            (0,110,200),(0,220,210),(1,None,None)]
    target = [(0,0),(4,0),(1,None),(5,None),(2,None),(0,2),(3,None),(5,None)]
    require(list(links(spans,data))==target==list(crosscheck(spans,data)),"Interval fixture")


def check_group(sides,turns,words,seen,users):
    channel = {}
    calls = defaultdict(list)
    for sid,call,user,number,pos in zip(*(sides[k] for k in
            ("side_id","conversation_id","user_id","channel","channel_position"))):
        require(sid not in seen and sid not in channel and user and call,"Invalid side key")
        channel[sid] = call
        calls[call].append((number,pos,user))
    require(len(calls)==24 and not set(calls).intersection(users),"Invalid aligned group")
    for rows in calls.values():
        require(len(rows)==2 and all({t[j] for t in rows}=={0,1} for j in [0,1])
                and rows[0][2]!=rows[1][2], "Side crosswalk")
    seen.update(channel)
    users.update(calls)
    times = defaultdict(list)
    sequence = defaultdict(list)
    keyset = set()
    for sid,tid,i,a,b in zip(*(turns[k] for k in
            ("side_id","turn_id","row_index","start_ms","stop_ms"))):
        require(sid in channel and (sid,tid) not in keyset and a<=b,"Turn key or clock")
        keyset.add((sid,tid))
        times[sid].append((a,b,tid))
        sequence[channel[sid]].append(i)
    require(set(sequence)==set(calls) and all(sorted(seq)==list(range(len(seq)))
            for seq in sequence.values()),"Turn source order")
    grouped = defaultdict(list)
    for sid,idx,k,a,b,mark,tid,code in zip(*(words[key] for key in
            ("side_id","item_index","kind","start_ms","stop_ms","marker","turn_id","link"))):
        require(sid in channel and k in (0,1) and mark in range(7),"Word code")
        grouped[sid].append((idx,(k,a,b),(code,tid)))
    for sid,stream in grouped.items():
        stream.sort(key=lambda t:t[0])
        require(all(j==t[0] for j,t in enumerate(stream)), "Channel item order")
        data = [t[1] for t in stream]
        require(list(links(times[sid],data))==[t[2] for t in stream]==list(crosscheck(times[sid],data)),
                "Exact containment or untimed reference mismatch")


def verify(machine,receipt):
    """Two passes together fit the installed allowance. No private records persist."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    from contextlib import ExitStack
    require(os.name=="nt" and sha256(os.environ["COMPUTERNAME"].casefold().encode()).hexdigest()==machine,
            "Wrong workstation")
    root = Path(os.environ["SOUNDING_LINE_DATA_ROOT"])
    require(root.is_absolute(),"Data root")
    # Reserve half the per-attempt budget for the independent child replay.
    ledger = sealed.ReadBudget(root,maximum=sealed.MAX_READ_BYTES//2)
    folder = root/"private"/"_handoffs"/"DC-20261223-W17-CANDOR-WORDS"

    def checked(path,expected):
        body = ledger.reserve(path).read_bytes()
        require(sha256(body).hexdigest()==expected,"Edition mismatch")
        return body

    try:
        delivery = json.loads(checked(folder/"READY.json",receipt["private_receipt"]))
        schema = json.loads(checked(folder/"SCHEMA.json",delivery["schema"]["sha256"]))
        require(delivery["access"]=="class S private only" and schema["version"]==1,"Reader contract")
        with ExitStack() as stack:
            files = {}
            for name in ("sides","turns","words"):
                info = delivery["files"][name]
                p = root/"private"/"candor-w17-words"/(name+".parquet")
                require(info["path"]==p.relative_to(root).as_posix(),"Path mismatch")
                data = checked(p,info["sha256"])
                require(len(data)==info["bytes"],"Length mismatch")
                f = stack.enter_context(pq.ParquetFile(pa.BufferReader(data)))
                table = schema["tables"][name]
                require(f.num_row_groups==69 and f.metadata.num_rows==table["rows"] and
                        [(x.name,str(x.type)) for x in f.schema_arrow]==
                        [(x["name"],x["type"]) for x in table["fields"]],"Schema mismatch")
                files[name] = f
            seen, calls = set(), set()
            for i in range(69):
                batch = [f.read_row_group(i,columns=[k for k in f.schema_arrow.names if k!="lex_id"],
                                         use_threads=False).to_pydict() for f in files.values()]
                check_group(*batch,seen,calls)
            require(len(seen)==3312 and len(calls)==1656,"Roster mismatch")
    except Exception:
        # Never put inputs or source exception text in a supervisor log.
        raise ValueError("Local clock verification failed. Inspect custody, schema and exact links on W.") from None
    return ledger.charged
