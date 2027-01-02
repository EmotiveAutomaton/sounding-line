"""Read-only verification of the three constructed selection jobs.
DESIGN CHECK (2026-12-31 UTC)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the 59 split identities and every hash match exactly.
Under the alternative, duplicated folds inflate coverage or missing
evidence hides disagreement. Reject either even at equal total size.
Verdict bands per arm, exhaustive:
Verify only the complete manifest and finite discrepancies below 1e-8.
Anything else is incomplete or failed. No release, start or ACK here.
"""
import json
import math
import sys

from . import week21_run as worker
from . import week21_selection as selection
from .week21_run import LOCAL, DESIGN, need, read, sha

ADMISSION = LOCAL.parent / 'inspections/selection-admission-01.json'
DIGEST = 'd46e383a99c0aff2a2f62fe9cedb33915324d422f05c635fd3da7314dd218729'
LAYOUT = {'c3b': 25, 'crema': 10, 'ravdess': 12, 'c3': 11, 'a2': 1}
NAMES = [f'{k}-{i:02d}' for k, n in LAYOUT.items() for i in range(n)]


def check_fold(name, record):
    key, j = name.split('-')
    need(record['layout'] == key and type(record['fold']) is int and record['fold'] == int(j),
         'Wrong fold')
    need(record['candidates'] == 192 and record['starts'] == 16
         and record['stream_match'] is True and record['order'] in selection.ORDERS
         and record['method'] in selection.g.METHODS and record['smooth'] in (3, 4), 'Grid')
    tr, va = record['training'], record['validation']
    need(type(tr) is type(va) is int and tr >= 20 and va > 0
         and tr + va < selection.g.SIZES[key][-1], 'Split population')
    error = record['max_abs_error']
    need(type(error) in (int, float) and math.isfinite(error) and 0 <= error < 1.e-8, 'Parity')
    return error


def check_identity(d, digest, lane):
    need(not (d/'FAILED.json').exists() and not d.is_symlink(), 'Failed or redirected attempt')
    need(sha(d/'REVIEW.json') == digest, 'Review hash')
    mod, rec = worker.verify(d)
    need(mod is selection and rec['args'] == [str(lane)] and rec['host'] == 'W'
         and rec['fixture'] is True and rec['human_fold'] is False and rec['release'] is False,
         'Attempt scope')
    owner, start, child = [read(d/(f + '.json')) for f in ('OWNER', 'START', 'NATIVE')]
    need(start['family'] == 'W21' and start['card'] == 'W21-' + d.name
         and start['attempt_root'] == str(d/'work')
         and start['native'] == owner['native'] == child['owner']
         and start['review'] == owner['review'] == child['review'] == digest
         and child['threads'] == rec['threads'] == 1 and child['gpu'] is rec['gpu'] is False
         and rec['at'] <= owner['at'] <= start['at'] <= child['at'], 'Native identity')
    return start, child


def check_lane(d, digest, lane):
    start, child = check_identity(d, digest, lane)
    terminal = read(d/'BLOCK_DONE.json')
    need(terminal['review'] == digest and terminal['tag'] == d.name
         and terminal['result'] == sha(d/'RESULT.json')
         and terminal['usage'] == sha(d/'EXECUTE_JOB_USAGE.json')
         and terminal['at'] >= child['at'], 'Terminal')
    rec, usage = read(d/'RESULT.json'), read(d/'EXECUTE_JOB_USAGE.json')
    need(all(x['release'] is False and x['human_fold'] is False for x in (rec, terminal))
         and rec['artificial'] is rec['verified'] is True and rec['registered_panels'] == 0
         and rec['lane'] == lane and usage['exit_code'] == 0
         and usage['includes_all_descendants_and_exited_processes'] is True
         and math.isfinite(usage['cpu_seconds']) and usage['cpu_seconds'] > 0, 'Scope or accounting')
    expected = NAMES[lane::3]
    step = read(d/'STEP.json')
    need(step['completed'] == step['total'] == len(expected)
         and step['phase'] == 'verified' and step['fold'] == expected[-1]
         and step['method'] == 24 and step['at'] <= terminal['at'], 'Final progress')
    need(set(expected) == set(rec['folds']) == {p.stem for p in (d/'work').glob('*.json')}
         and rec['candidates'] == 192*len(expected)
         and rec['starts'] == 16*rec['candidates'], 'Partial or duplicated grid')
    peak = 0.
    for name in expected:
        path = d/'work'/(name + '.json')
        need(not path.is_symlink() and sha(path) == rec['folds'][name], 'Fold digest')
        peak = max(peak, check_fold(name, read(path)))
    need(rec['max_abs_error'] == peak, 'Lane maximum')
    return dict(review=digest, start=start['at'], stop=terminal['at'],
                terminal=sha(d/'BLOCK_DONE.json'), usage=terminal['usage'], result=terminal['result'],
                cpu_seconds=usage['cpu_seconds'], folds=len(expected), max_abs_error=peak)


def inspect(progress=False):
    need(sha(ADMISSION) == DIGEST, 'Admission digest')
    doc = read(ADMISSION)
    tags = [f'selection-replay-{lane}' for lane in range(3)]
    need(set(doc['tags']) == set(tags) and doc['grid'] == len(set(NAMES)) == len(NAMES) == 59
         and doc['design'] == sha(DESIGN/'SELECTION_REPLAY.md')
         and doc['source'] == sha(worker.HERE/'week21_selection.py')
         and doc['selection_only'] is True and doc['protected'] == 2
         and doc['uses_archive'] is doc['public_release'] is False, 'Admission scope')
    receipts = {}
    for lane, tag in enumerate(tags):
        d, pin = LOCAL/tag, doc['tags'][tag]
        if progress:
            check_identity(d, pin, lane)
            step = read(d/'STEP.json')
            need(step['total'] == len(NAMES[lane::3]) and 0 <= step['completed'] <= step['total'],
                 'Progress count')
            receipts[tag] = dict(completed=step['completed'], total=step['total'],
                                 at=step['at'], terminal_present=(d/'BLOCK_DONE.json').exists())
        else:
            receipts[tag] = check_lane(d, pin, lane)
    if progress:
        return dict(progress_only=True, lanes=receipts)
    need(sum(v['folds'] for v in receipts.values()) == 59, 'Fold count')
    return dict(attempts=receipts, admission=DIGEST, source=doc['source'], design=doc['design'],
                audit=sha(worker.HERE/'week21_selection_audit.py'), layout=LAYOUT, folds=59,
                candidates_per_path=59*192, starts_per_path=59*192*16,
                max_abs_error=max(v['max_abs_error'] for v in receipts.values()),
                worker_tree_cpu_seconds=sum(v['cpu_seconds'] for v in receipts.values()),
                shared_solver=True, artificial=True, registered_panels=0,
                human_fold=False, release=False, operational_check_only=True)


if __name__ == '__main__':
    need(sys.argv[1:] in ([], ['--progress']), 'Audit mode')
    print(json.dumps(inspect(progress=len(sys.argv) == 2), indent=2))
