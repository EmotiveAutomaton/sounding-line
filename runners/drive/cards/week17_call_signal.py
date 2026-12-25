"""Home-only, matched one- and five-second forecasts for DERIVE-2.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, repeated voices in both splits bias a gain upward. Under the alternative, shifting a target one tick can bias a gain downward. Reject drift in either direction. Hold unsupported measurements and degenerate intervals to prevent false precision.
Verdict bands per arm, exhaustive: refuse drift, hold missing support,
unqualified methods and flat comparisons, otherwise describe locally.
"""
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path

import numpy as np
from runners.stage14.common import REPO, read, freeze, filehash, now, atomic
from .week15 import require, digest
from . import week17_call_clock as clock, week17_joint_records as auth

c = clock.c
w = c.w
PARENTS = c.PARENTS
MEMORY, FORECAST = 6, 240
UNITS = ['W17-DERIVE-2-call4-forecast']
SIGNALS = ['f0', 'log_energy', 'onset_strength', 'is_speaking']
DOC = w.DESIGN/'CALL_SIGNAL.md'
TEST = REPO/'tests/test_week17_call_signal.py'


def bank_record():
    block = read(w.RAW/c.UNITS[0]/'RESERVATION.json')['block']
    return w.STATE/'inspections'/('call-verified-'+block+'.json')


def inputs(u):
    require(u in UNITS, 'Unknown call analysis')
    d = w.RAW/clock.UNITS[0]
    return (clock.inputs(clock.UNITS[0]) + [DOC, TEST, bank_record(),
            Path(auth.__file__), Path(clock.__file__)] +
            [d/name for name in ('cell-alignment.json', 'RESERVATION.json', 'COST.json',
                                 'COMPLETE.json', 'RESULT.json', 'CHECKS.json')])


def ready():
    c.home()
    bank = clock.review.inspect()
    require(read(bank_record()) == bank and any(bank['eligible'].values()) and
            not bank['release'], 'Gate changed')
    d = auth.engineering(clock.UNITS[0])
    event = read(d/'COMPLETE.json')
    check = read(d/'cell-alignment.json')
    require(check['review'] == event['review'] and check['unit'] == clock.UNITS[0]
            and check['aligned'] and not check['release'] and
            0 < check['charged']*2 <= c.graph.sealed.MAX_READ_BYTES, 'Clock not verified')
    require(read(d/'CHECKS.json')['files'] == {'cell-alignment.json': filehash(d/'cell-alignment.json')},
            'Clock checkpoint')
    return bank['eligible']


def schedule(pairs, times, ids):
    """Keep the synthetic block sizes and match both independent fold allocators."""
    rows = [(i,k,a,int(a>b),int(a<b)) for i,(k,a,b) in enumerate(pairs)]
    groups, assigned, _ = c.graph.link(rows)
    counts = Counter(groups.values())
    keys = sorted(counts, key=lambda v: (-counts[v], sha256(str(v).encode()).digest()))
    which = {k:i for i,k in enumerate(keys)}
    folds, _ = c.pack_folds([counts[k] for k in keys])
    require(len(times) == len(pairs) == len(ids) and len(set(pairs)) == len(pairs)
            and set(times) == {(k,a) for k,a,b in pairs}, 'Clock population')
    calls = sorted(((k,a,b) for k,a,b in pairs if a<b),
                   key=lambda t: (which[groups[t[0]]], t[0]))
    require(len(calls)*2 == len(ids), 'Incomplete pair')
    index = {}
    for i,(k,a,b) in enumerate(calls):
        group = which[groups[k]]
        require(ids[i*2,0] == ids[i*2+1,0] == group and folds[group] == assigned[k],
                'Different fold')
        t = clock.origin(times[k,a], times[k,b])
        require(t is not None, 'Unaligned pair')
        index[k,a], index[k,b] = (2*i,t), (2*i+1,t)
    require(set(index) == set(times), 'Invalid side census')
    return index


def extract(stream, index):
    """Project only the 21 authenticated ticks per side, independent of batch boundaries."""
    import pyarrow as pa
    import pyarrow.compute as pc
    columns = clock.TIMES + SIGNALS
    require(all(stream.schema_arrow.names.count(k) == 1 for k in columns), 'Measurement schema')
    x = np.empty((len(index),21,4), dtype=np.float64)
    seen = np.zeros(x.shape[:2], dtype=bool)
    for batch in stream.iter_batches(columns=columns, batch_size=65536, use_threads=False):
        require(batch.schema.names == columns and not any(a.null_count for a in batch.columns[:3]),
                'Private keys')
        a,b = [pc.dictionary_encode(batch.column(i)) for i in (0,1)]
        width = len(b.dictionary)
        stamps = clock.seconds(batch.column(2))
        key = a.indices.to_numpy().astype(np.int64)*width+b.indices.to_numpy()
        order = np.argsort(key, kind='stable')
        values = []
        for j,col in enumerate(batch.columns[3:]):
            require(pa.types.is_floating(col.type) or pa.types.is_integer(col.type)
                    or (j==3 and pa.types.is_boolean(col.type)), 'Channel type')
            values.append(pc.cast(col, pa.float64()).to_numpy(zero_copy_only=False))
        block = np.column_stack(values)
        for p in np.split(order,1+np.flatnonzero(np.diff(key[order]))):
            i,j = divmod(int(key[p[0]]),width)
            r,start = index[a.dictionary[i].as_py(), b.dictionary[j].as_py()]
            offset = stamps[p]-start
            good = (offset >= 0) & (offset <= 20)
            t = offset[good]
            require(len(t) == len(np.unique(t)) and not seen[r,t].any(), 'Duplicate second')
            seen[r,t] = True
            x[r,t] = block[p[good]]
    require(seen.all(), 'Lost selected second')
    return x


def supported(x):
    require(x.ndim == 3 and x.shape[1:] == (21,4) and len(x) and len(x)%2 == 0, 'Signal shape')
    return bool(np.isfinite(x).all() and np.isin(x[:,:,3],[0,1]).all())


def measure(ids):
    import pyarrow as pa
    import pyarrow.parquet as pq
    c.home()
    root = Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    require(root.is_absolute(), 'Archive path')
    meter = c.graph.sealed.ReadBudget(root, maximum=c.graph.sealed.MAX_READ_BYTES//2)

    def source(relative, expected):
        data = meter.reserve(root/'private'/relative).read_bytes()
        require(sha256(data).hexdigest() == expected, 'Changed edition')
        return pa.BufferReader(data)

    try:
        with pq.ParquetFile(source('candor/processed/surveys/survey.parquet',c.EDITION)) as f:
            frame = f.read(columns=clock.KEYS, use_threads=False)
            require(frame.column_names == clock.KEYS and not any(v.null_count for v in frame.columns),
                    'Key columns')
            pairs = list(zip(*(v.to_pylist() for v in frame.columns),strict=True))
            require(c.structure(pairs) == read(c.SHAPE)['sizes'], 'Component support')
        with pq.ParquetFile(source('candor-w16-acoustics/prosody_seconds.parquet',clock.AUDIO)) as f:
            index = schedule(pairs,clock.decode(f),ids)
            x = extract(f,index)
        require(meter.charged == read(w.RAW/clock.UNITS[0]/'cell-alignment.json')['charged'],
                'Byte accounting')
    except Exception:
        raise ValueError('Home-only call read held. Check custody, channel types, keys and timing on W.') from None
    return x,meter.charged

def reduce_folds(out, ids, methods):
    """Pair both comparisons inside a component before drawing it with replacement."""
    require(len(out) == 5 and methods, 'Incomplete folds')
    sizes = np.bincount(ids[:,0])
    require(len(sizes) >= 11 and np.all(sizes >= 2), 'Insufficient linked groups')
    gains = np.empty((len(sizes),len(methods)+1))
    held = False
    for r,(_,test) in zip(out,c.splits(ids),strict=True):
        if 'hold' in r:
            require(r == dict(hold='Degenerate common variance'), 'Unexpected hold')
            held = True
            continue
        labels,counts = np.unique(ids[test,0], return_counts=True)
        require(np.array_equal(r['labels'],labels) and np.array_equal(r['counts'],counts)
                and np.array_equal(sizes[labels],counts) and
                r['means'].shape == (len(labels),len(methods)+1)
                and np.isfinite(r['means']).all(), 'Incomplete test fold')
        gains[labels] = r['means']
    if held:
        return dict(hold='Degenerate common variance')
    diff = np.c_[gains[:,1:], gains[:,1:]-gains[:,[0]]]
    n = len(sizes)
    rng = np.random.default_rng(17251225)
    estimates = []
    for _ in range(20):
        draws = rng.multinomial(n,np.full(n,1/n),size=100)
        weights = draws*sizes
        rep = (weights@diff)/weights.sum(1)[:,None]
        take = np.repeat(np.arange(n),draws[0])
        require(np.allclose(rep[0],np.average(diff[take],axis=0,weights=sizes[take]),
                            atol=1.e-12,rtol=1.e-10), 'Paired bootstrap check')
        estimates.append(rep)
    lo,hi = np.quantile(np.vstack(estimates),[.025,.975],axis=0)
    main = np.average(diff,axis=0,weights=sizes)
    alt = diff.mean(0)
    require(np.isfinite([lo,hi,main,alt]).all(), 'Bootstrap support')
    return dict(paired=[dict(side=float(v),component=float(a),lo=float(l),hi=float(h))
                        if h-l>1.e-12 else dict(hold='Flat interval')
                        for v,a,l,h in zip(main,alt,lo,hi,strict=True)])


def forecast(x,ids,keep,tick):
    require(supported(x) and len(x)==len(ids) and set(keep)=={'1','5'}, 'Unsupported call inputs')
    results = {}
    for h in (1,5):
        methods = keep[str(h)]
        require(methods == [j for j in c.METHODS if j in methods], 'Changed method order')
        if not methods:
            results[str(h)] = dict(hold='No eligible method')
            continue
        src = c.pack(x[:,:16],x[:,15+h])
        rows = [c.estimate(src,ids,f,methods,lambda j: tick(h,f,j)) for f in range(5)]
        results[str(h)] = reduce_folds(rows,ids,methods)
    return results


def fixture(u):
    require(u in UNITS, 'Unknown call task')
    x = np.arange(8*21*4,dtype=float).reshape(8,21,4)
    x[:,:,3] %= 2
    require(supported(x), 'Positive control')
    for h in (1,5):
        data = c.pack(x[:,:16],x[:,15+h])
        z = x.copy()
        z[:,16:] += 19
        changed = c.pack(z[:,:16],z[:,15+h])
        require(np.array_equal(data['other'][::2],x[1::2,:16]) and
                np.array_equal(data['future'],x[:,15+h]) and
                all(np.array_equal(v,changed[k]) for k,v in data.items() if k!='future'),
                'Partner or forecast leakage')
    return dict(paired=True, history=16, horizons=[1,5], private=True, release=False)


def compute(d):
    c.home()
    ids = c.layout()
    keep = read(bank_record())['eligible']
    x,charged = measure(ids)

    def tick(h,f,j):
        atomic(d/'WORK.json',dict(at=now(),horizon=h,outer=f,inner=j))

    if not supported(x):
        result = dict(hold='Measurement support', nonfinite=(~np.isfinite(x)).any((0,1)).tolist(),
                      binary=bool(np.isin(x[:,:,3],[0,1]).all()))
    else:
        result = forecast(x,ids,keep,tick)
    return dict(data=result,charged=charged,methods=keep,release=False)


def assemble(u,d,token,replay=False):
    require(u in UNITS, 'Invalid forecast')
    path = d/'cell-forecast.json'
    if not replay:
        original = compute(d)
        require(compute(d) == original, 'Full call replay differed')
        freeze(path,dict(unit=u,review=token,sha=digest(original),checkpoint=original))
    cell = read(path)
    payload = cell['checkpoint']
    require(cell['unit']==u and cell['review']==token and digest(payload)==cell['sha']
            and not payload['release'] and 0 < 2*payload['charged'] <= c.graph.sealed.MAX_READ_BYTES
            and payload['methods']==read(bank_record())['eligible'], 'Changed call checkpoint')
    return dict(unit=u,sample=1,rows=[dict(release=False,passes=2,charged=2*payload['charged'],
                support='hold' not in payload['data'])],
                limit='Private component only. Historical comparisons required before any human release.')
