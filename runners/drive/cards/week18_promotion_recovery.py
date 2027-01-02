"""Resume only the unclaimed multiparty bind after a peer lease disappeared.
DESIGN CHECK (2026-12-27)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction: under the null, duplication can inflate precision.
Under the alternative, conflating an aggregate and a list can erase disagreement.
The failure direction is false support from repeated copies or lost genuine variation.
Reject changed files in either world and hold unmatched contributors.
Verdict bands per arm, exhaustive: missing provenance or failed support holds
that branch. Failed control bars scoring. Success still needs independent replay.

"""
import sys
import time
from pathlib import Path
from runners.drive.cards import week18_promotion_queue as x

w, D, ROOM = x.w, x.D, x.ROOM
KEY = '429ffdf167b67c1805e8ed61559c4cfa5cd1cd425d7e20b9d55905047714e6fc'
REC = D / 'recovery01'
TARGET = D / ROOM


def accepted(unit):
    d = D / unit
    end = w.read(d / 'EXIT.json')
    job = w.read(d / 'EXECUTE_JOB_USAGE.json')
    a = w.read(d / 'STRUCTURE.json')
    w.require(not (d / 'FAILED.json').exists() and not end['release']
              and end['review'] == a['review'] == KEY and not a['human_fold'] and not a['release']
              and a['unit'] == 'W18-' + unit + '-bind'
              and end['usage'] == w.filehash(d / 'EXECUTE_JOB_USAGE.json')
              and end['structure'] == w.filehash(d / 'STRUCTURE.json')
              and job['exit_code'] == 0 and job['cpu_seconds'] > 0
              and a['sources'] == {s: w.filehash(d / (s + '.json')) for s in x.p.GROUPS[unit]},
              'Incomplete promoted source')
    return w.filehash(d / 'EXIT.json')


def preconditions():
    x.check(KEY, metadata=True)
    first = w.read(D / 'LAUNCH.json')
    w.require(first['review'] == KEY and not w.is_same_live_process(first['native'])
              and w.read(D / 'FAILED.json')['reason'] == 'AccountingReadError'
              and not (D / 'BIND_BATCH.json').exists() and not TARGET.exists(), 'Duplicate or wrong failure')
    trace = (D / 'launch.err').read_text(errors='replace')
    w.require('FileNotFoundError' in trace and 'slot-7.json' in trace and 'memory_reserve' in trace,
              'Different failure')
    w.require(w.read(x.BATCH)['state'] == {u: 'structural audit' for u in w.b.ORDER}, 'Core audits')
    return dict(code=w.filehash(Path(__file__)), review=KEY, failure=w.filehash(D / 'FAILED.json'),
                trace=w.filehash(D / 'launch.err'), core=w.filehash(x.BATCH), july=x.july_source(),
                existing={u: accepted(u) for u in x.p.GROUPS if u != ROOM},
                fixture=w.fixture(), gpu=False, threads=1, human_fold=False, only=ROOM)


def resume(pin):
    w.require(w.filehash(REC / 'REVIEW.json') == pin and preconditions() == w.read(REC / 'REVIEW.json'),
              'Resume evidence changed')
    w.freeze(REC / 'LAUNCH.json', dict(at=w.now(), native=w.native_identity(), review=pin))
    retries = 0
    try:
        while True:
            w.check_stop()
            w.require(not TARGET.exists(), 'New attempt exists')
            try:
                # Each retry takes the ordinary admission lock and a fresh snapshot.
                lease = None if w.prior() else w.claim(TARGET, ROOM, KEY)
            except w.q.R.AccountingReadError as exc:
                if TARGET.exists() or not isinstance(exc.__cause__, FileNotFoundError) or retries >= 3:
                    raise
                retries += 1
                lease = None
            if lease:
                break
            w.atomic(REC / 'WAITING.json', dict(at=w.now(), retries=retries))
            time.sleep(10)
        w.require(x.run(KEY, ROOM, lease) == 'structural audit', 'Child failed')
        exits = {u: accepted(u) for u in x.p.GROUPS}
        w.require(all(exits[u] == h for u,h in w.read(REC / 'REVIEW.json')['existing'].items()),
                  'Earlier exit changed')
        w.freeze(REC / 'BIND_BATCH.json', dict(at=w.now(), status='COMPLETE', review=pin,
                 exits=exits, retries=retries, release=False, human_fold=False))
    except Exception as exc:
        w.freeze(REC / 'FAILED.json', dict(at=w.now(), status='FAILED', reason=type(exc).__name__))
        raise


if __name__ == '__main__':
    if sys.argv[1:] == ['review']:
        receipt = preconditions()
        REC.mkdir()
        w.freeze(REC / 'REVIEW.json', receipt)
        print(w.filehash(REC / 'REVIEW.json'))
    elif len(sys.argv) == 3 and sys.argv[1] == 'resume':
        resume(sys.argv[2])
    else:
        raise SystemExit(2)
