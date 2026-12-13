"""Resume the same 200 deterministic diary permutations after the memory-floor stop."""
from pathlib import Path
from runners.stage14.common import atomic, filehash, read
from . import week11_set5s as original, week11_topup_gear as current

UNIT = 'SET5S-0057-resume1'
OLD = current.ROOT / original.UNIT
CHECKPOINT = 'ad48839dde6fe305e44d9ed0be54e9f0a5f2efd329b94b57342b12b275ad3703'
OLD_REVIEW = 'faaad482bea5d8e5d6e626a6c9110d0585ba1340ff5fa3579189a0ede1d3dcdb'


def validated(checkpoint, review, count):
    votes = checkpoint['tallies']
    if (checkpoint['review'] != review or checkpoint['target'] != 200
            or checkpoint['completed_shuffles'] != count or not votes
            or any(sum(group.values()) != count or
                   any(type(v) is not int or v < 0 for v in group.values()) for group in votes.values())):
        raise ValueError('Invalid shuffle checkpoint or review')
    return checkpoint


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    review = read(OLD/'LOCAL_REVIEW.json')
    cost = read(OLD/'COST.json')
    if (read(OLD/'FAILED.json')['reason'] != 'Shared resource floor'
            or cost['reservation_sha256'] != filehash(OLD/'RESERVATION.json')
            or cost['charged_cpu_seconds'] != read(OLD/'EXECUTE_JOB_USAGE.json')['cpu_seconds']):
        raise ValueError('Original resource stop and charge did not reconcile')
    validated(read(OLD/'SHUFFLE_PROGRESS.json'), OLD_REVIEW, 182)
    # Rebind the two live catalogues through the original source/terms checks.
    # The diary, metadata, codebook and all scientific operator hashes stay pinned.
    info = original.shuffle.fits.design('SET5-fits-0057')
    pins = {Path(k):v for k,v in review['pins'].items()}
    for path in list(pins):
        if path.name in ('REGISTRY.json','REPORTING_R48_INDEX.json'):
            if path not in info['inputs']:
                raise ValueError('Unexpected catalogue path')
            pins[path] = filehash(path)
        elif path in (current.REPO/'tools/week11_run.py',Path(original.__file__).with_name('week11_gear.py')):
            pins[path] = filehash(path)
    pins.update({OLD/'SHUFFLE_PROGRESS.json':CHECKPOINT, OLD/'LOCAL_REVIEW.json':OLD_REVIEW,
                 current.TOPUP:current.TOPUP_SHA256})
    for name in ('COST.json','FAILED.json','EXECUTE_JOB_USAGE.json','RESERVATION.json'):
        pins[OLD/name] = filehash(OLD/name)
    pins[Path(current.__file__)] = filehash(Path(current.__file__))
    cap = int(current.ROW_LIMITS['SET5S'] - cost['charged_cpu_seconds'])
    return dict(source=review['source'], inputs=list(pins), expected=pins, peak=review['peak'],
                cap=cap, operations=['execute'])


def fixture():
    sample = dict(review='fixture',target=200,completed_shuffles=3,tallies={'example':{'a':2,'b':1}})
    validated(sample,'fixture',3)
    for bad in (dict(sample,review='other'),dict(sample,completed_shuffles=2),
                dict(sample,tallies={'example':{'a':4,'b':-1}})):
        try:
            validated(bad,'fixture',3)
        except ValueError:
            continue
        raise AssertionError('Invalid continuation accepted')
    return dict(original.fixture(), checkpoint_binding_and_tallies=True)


def run(unit, directory, mode):
    if unit != UNIT or mode != 'execute':
        raise ValueError((unit,mode))
    p = OLD/'SHUFFLE_PROGRESS.json'
    if filehash(p)!=CHECKPOINT or filehash(OLD/'LOCAL_REVIEW.json')!=OLD_REVIEW:
        raise ValueError('Original checkpoint changed')
    cp = validated(read(p),OLD_REVIEW,182)
    # Preserve the original bytes. Only the new attempt's copy gets its new review.
    atomic(directory/'SHUFFLE_PROGRESS.json',dict(cp,review=filehash(directory/'LOCAL_REVIEW.json')))
    original.run(original.UNIT,directory,mode)


def check(unit,directory):
    if unit != UNIT:
        raise ValueError(unit)
    return original.check(original.UNIT,directory)
