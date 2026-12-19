"""Price only the unfinished W14 history exchanges after a metered stop.

DESIGN CHECK (LESSONS sections 3–5): on an intact partial bank, expect
the same ordered panel IDs and charges from both attempts. A stale path,
changed pin, live process, other failure, repeat, or late start must fail
closed. Counting a completed panel twice inflates the forecast. Omitting
an unfinished panel would underprice it. No new estimator or decision.
"""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path

from tools import week14_transport as q
from tools.week14_panel_forecast import inspect_bank
from runners.stage14.common import filehash, freeze, read
from runners.drive.cards.week14 import require

UNIT = 'OVERLAY-exchange'
BLOCK = '1797678328131359700'


def remaining_spec(original, bank):
    route, peak, cap, full, parents = original
    forecast = bank['remaining_wall_estimate']
    require(bank['unit'] == UNIT and route == 'stationary' and
            bank['settled_failure'] and not bank['complete'] and
            not bank['retry_already_used'] and bank['cap'] == cap == 42000 and
            3 <= bank['finished'] < 200 and bank['finished'] + bank['missing'] == 200
            and 120 < forecast <= cap, 'Invalid continuation')
    # The native admission clock still doubles this and adds release time.
    return route, peak, cap, forecast, parents


def evidence():
    root = q.RAW / UNIT
    folder = q.STATE / 'blocks' / BLOCK
    bank = inspect_bank(UNIT)
    remaining_spec(q.units[UNIT], bank)
    done = read(folder / 'BLOCK_DONE.json')
    plan = folder / 'PLAN.json'
    reservation = read(root / 'RESERVATION.json')
    review = reservation['review']
    require(done['block'] == BLOCK and done['plan'] == filehash(plan)
            and done['states'][UNIT] == 'failed' and review in read(plan)['items']
            and read(folder / 'STATUS.json')['native'] == reservation['native'],
            'Original block mismatch')
    require(not q.stopped() and q.closed() and q.width() == 1, 'Check current gear and stops')
    require(q.path_for(UNIT).name == UNIT + '-repair1', 'Not the sole retry')
    require(q.w.completed(q.COMMON) is not None, 'Diary has priority')
    for source in ('RESERVATION', 'CHILD', 'PROFILE'):
        require(not q.is_same_live_process(read(root / (source + '.json'))['native']),
                'Original process still live')
    require(not any(read(p).get('card') == UNIT for p in q.R.lease_paths()), 'Existing lease')
    charge = read(root / 'COST.json')['cpu_seconds']
    require(read(root / 'FAILED.json')['reason'] == 'Time or stop' and
            read(root / 'EXECUTE_JOB_USAGE.json')['cpu_seconds'] == charge
            and bank['cap'] - 10 <= charge <= bank['cap'], 'Not a charged CPU stop')
    require(q.verify(review)['seed'] == 0, 'Original fixture mismatch')
    sources = [Path(__file__), Path(__file__).with_name('week14_panel_forecast.py'),
               Path(q.__file__), root / 'FAILED.json', root / 'COST.json',
               root / 'EXECUTE_JOB_USAGE.json', folder / 'BLOCK_DONE.json']
    return dict(original=review, original_charge=charge, first_missing=bank['finished'],
                remaining=bank['missing'], prefix=bank['prefix_digest'],
                forecast=bank['remaining_wall_estimate'], cap=bank['cap'],
                pins={p.name: filehash(p) for p in sources}), bank


@contextmanager
def priced(bank):
    # Same in-process registry extension used by Week 14 dispatchers.
    # Only planning duration changes. Leave the pinned files untouched.
    old = q.units[UNIT]
    q.units[UNIT] = remaining_spec(old, bank)
    try:
        yield
    finally:
        q.units[UNIT] = old


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--arm-reviewed', metavar='REVIEW_DIGEST')
    args = p.parse_args()
    record, bank = evidence()
    digest = q.w.digest(record)
    with priced(bank):
        require(q.eligible(UNIT, q.FREEZE) == 'clock', 'Expired clock admitted')
        hold = q.eligible(UNIT)
        print(json.dumps(dict(review=digest, evidence=record, hold=hold)), flush=True)
        if args.arm_reviewed is None:
            return
        require(args.arm_reviewed == digest and hold is None, 'Changed or held continuation')
        require(evidence()[0] == record, 'Changed evidence')
        folder = q.arm([UNIT])
        freeze(folder / 'CONTINUATION.json', dict(review=digest, evidence=record))
        q.serve(folder)


if __name__ == '__main__':
    main()
