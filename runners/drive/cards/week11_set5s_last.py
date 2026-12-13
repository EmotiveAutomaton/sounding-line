"""Resume diary 0057 after the second commit-headroom stop, on the registered seeds."""
from pathlib import Path

from runners.stage14.common import atomic, filehash, read
from . import week11_income_gear as current, week11_set5s_resume as first

UNIT = 'SET5S-0057-resume2'
PREVIOUS = current.ROOT / first.UNIT
REVIEW = 'ce7b55a3e60c39f16e73c288e89a71d84798b83d4a7ac910e286b623f8146e32'
CHECKPOINT = 'fa561a96d2a84514875fec1ff634b57d73b0706f26f7905239f37f57b398a8bc'


def checkpoint():
    path = PREVIOUS / 'SHUFFLE_PROGRESS.json'
    if filehash(path) != CHECKPOINT or filehash(PREVIOUS / 'LOCAL_REVIEW.json') != REVIEW:
        raise ValueError('Prior checkpoint or review changed')
    return first.validated(read(path), REVIEW, 199)


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    checkpoint()
    review = read(PREVIOUS / 'LOCAL_REVIEW.json')
    pins = {Path(k): v for k, v in review['pins'].items()}
    # Both edits only route this continuation. Rebind mutable catalogues via the
    # same source admission and preserve every prior scientific pin.
    info = first.original.shuffle.fits.design('SET5-fits-0057')
    runtime = {current.REPO/'tools/week11_run.py', Path(current.__file__).with_name('week11_gear.py')}
    for path in pins:
        if path.name in ('REGISTRY.json', 'REPORTING_R48_INDEX.json'):
            if path not in info['inputs']:
                raise ValueError('Unexpected source catalogue')
            pins[path] = filehash(path)
        elif path in runtime:
            pins[path] = filehash(path)
    charges = 0.
    for folder in (first.OLD, PREVIOUS):
        reservation = folder / 'RESERVATION.json'
        cost = read(folder / 'COST.json')
        if (read(folder / 'FAILED.json')['reason'] != 'Shared resource floor'
                or cost['reservation_sha256'] != filehash(reservation)
                or cost['charged_cpu_seconds'] != read(folder / 'EXECUTE_JOB_USAGE.json')['cpu_seconds']):
            raise ValueError('Unreconciled interruption')
        charges += cost['charged_cpu_seconds']
        for name in ('RESERVATION.json', 'COST.json', 'FAILED.json', 'RESOURCE_FLOOR.json',
                     'EXECUTE_JOB_USAGE.json', 'LOCAL_REVIEW.json', 'SHUFFLE_PROGRESS.json'):
            path = folder / name
            if pins.setdefault(path, filehash(path)) != filehash(path):
                raise ValueError('Prior receipt changed')
    pins[Path(current.__file__)] = filehash(Path(current.__file__))
    pins[current.INCOME_SHEET] = current.INCOME_SHA256
    return dict(source=review['source'], inputs=list(pins), expected=pins, peak=review['peak'],
                cap=int(current.ROW_LIMITS['SET5S'] - charges), operations=['execute'])


def fixture():
    return first.fixture()


def run(unit, directory, mode):
    if unit != UNIT or mode != 'execute':
        raise ValueError((unit, mode))
    saved = checkpoint()
    atomic(directory/'SHUFFLE_PROGRESS.json', dict(saved, review=filehash(directory/'LOCAL_REVIEW.json')))
    first.original.run(first.original.UNIT, directory, mode)


def check(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    return first.original.check(first.original.UNIT, directory)
