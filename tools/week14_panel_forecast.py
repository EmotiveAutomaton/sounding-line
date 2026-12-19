"""Read-only Week 14 panel inventory and remaining-time estimate.

The native dispatcher still owns every admission decision. No scores are
reported here. A partial-bank estimate never authorizes a second attempt.
"""
from datetime import datetime
import json
import math
import time

from tools import week14_transport as queue
from runners.drive.cards import week14 as w
from runners.stage14.common import read, filehash


def prefix(directory, pin, start, columns):
    """Require a complete, stable sequence, including the last atomic write."""
    progress = read(directory/'progress-panels.json')
    n = progress['finished']
    w.require(progress['total'] == 200 and type(n) is int and 3 <= n <= 200,
              'Need a cold panel and at least two warm panels')
    paths = [directory/f'panel-{j:03}.json' for j in range(n)]
    w.require(set(directory.glob('panel-*.json')) == set(paths), 'Panel inventory changed')
    hashes = []
    intervals = []
    for i, path in enumerate(paths):
        rec = read(path)
        values = rec['values']
        w.require(rec['id'] == i and rec['pin'] == pin and len(values) == columns
                  and all(type(x) in (float, int) and math.isfinite(x) for x in values)
                  and rec['digest'] == w.digest(values), 'Invalid checkpoint')
        end = path.stat().st_mtime
        w.require(end > start, 'Invalid checkpoint clock')
        intervals.append(end - start)
        start = end
        hashes.append(filehash(path))
    w.require(progress == read(directory/'progress-panels.json'), 'Concurrent progress, recheck')
    # Keep a full cold start and the release allowance even near completion.
    warm = max(intervals[1:])
    remaining = math.ceil(1.25 * (intervals[0] + (200-n) * warm) + 120)
    return dict(finished=n, missing=200-n, prefix_digest=w.digest(hashes),
                first_seconds=intervals[0], slowest_warm_seconds=warm,
                remaining_wall_estimate=remaining)


def inspect_bank(unit):
    route, _, cap, full, _ = queue.units[unit]
    w.require(route in ('stationary','recovery_controls'), 'Wrong panel family')
    root = w.RAW/unit
    res = read(root/'RESERVATION.json')
    review = res['review']
    path = w.STATE/'reviews'/review['review']
    meta = read(path)
    w.require(res['unit'] == meta['unit'] == review['unit'] == unit
              and meta['attempt'] == review['attempt'] == unit and res['campaign'] == 'W14'
              and cap == meta['cap'] == res['cap'] and filehash(path) == review['hash']
              and meta['pins'] == w.pins(unit), 'Broken review chain')
    start = datetime.fromisoformat(res['at']).timestamp()
    view = prefix(root, w.digest(meta['pins']), start, 4 if route == 'recovery_controls' else 5)
    failed = (root/'FAILED.json').exists()
    complete = (root/'COMPLETE.json').exists()
    w.require(not (failed and complete), 'Contradictory exit')
    if failed:
        failure = read(root/'FAILED.json')
        cost = read(root/'COST.json')
        w.require(failure['review'] == review['hash'] and failure['unit'] == unit
                  and failure['cost_sha256'] == filehash(root/'COST.json')
                  and cost['reservation_sha256'] == filehash(root/'RESERVATION.json')
                  and 0 <= cost['cpu_seconds'] <= cap, 'Unsettled failure')
    attempted = (w.RAW/(unit+'-repair1')).exists()
    t = time.time()
    return dict(unit=unit, **view, complete=complete, settled_failure=failed,
                retry_already_used=attempted, cap=cap,
                full_clock_open=t < queue.FREEZE and t+2*full+120 < queue.DRAIN,
                initial_bank_cutoff=min(queue.FREEZE,queue.DRAIN-2*full-120),
                native_disposition=queue.eligible(unit), advisory_only=True)


if __name__ == '__main__':
    for name in ('OVERLAY-exchange','OVERLAY-stationary','OVERLAY-common',*queue.CALIBRATIONS):
        print(json.dumps(inspect_bank(name), sort_keys=True))
