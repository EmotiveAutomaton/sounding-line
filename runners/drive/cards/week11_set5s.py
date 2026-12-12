"""Week 11 admission for the released within-person shuffle on diary 0057.

DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null the shuffle preserves personal levels and same-prompt associations while severing timing with measured predictors. Under the alternative a timing-dependent result changes across copies. Failure direction: mixing people or missing-data patterns can create a false loss of repeatability. Verdict bands per arm, exhaustive: keep every original met, missed, undecided or unavailable decision and count its recurrence across 200 copies. This comparison sets no new scientific verdict.
"""
from pathlib import Path

from runners.stage14.common import filehash, read
from . import week9_set5_nulls as shuffle


UNIT = 'SET5S-0057'
PARENT = shuffle.fits.common.gear.ROOT/'SET5-fits-0057'
REFERENCE = shuffle.fits.common.gear.ROOT/'SET5-NUL10-diary-0056'


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    # The original permutation implementation was used on 0056. The empirical
    # roster, support checks, reported decisions and source pins are from 0057.
    original = read(PARENT/'COMPLETE.json')
    reference = read(REFERENCE/'COMPLETE.json')
    deps = {}
    for directory, terminal in [(PARENT,original), (REFERENCE,reference)]:
        review = directory/'LOCAL_REVIEW.json'
        if not terminal['verified'] or filehash(review) != terminal['review_sha256']:
            raise ValueError('Unverified Week 9 predecessor')
        deps[review] = terminal['review_sha256']
        deps[directory/'COMPLETE.json'] = filehash(directory/'COMPLETE.json')
    for name,digest in original['results'].items():
        deps[PARENT/name] = digest
    info = shuffle.fits.design('SET5-fits-0057')
    prior = read(REFERENCE/'LOCAL_REVIEW.json')['pins']
    parent_pins = read(PARENT/'LOCAL_REVIEW.json')['pins']
    for module in [shuffle, shuffle.fits, shuffle.fits.common, shuffle.fits.local, shuffle.fits.common.bundle]:
        path = Path(module.__file__)
        deps[path] = prior[str(path)]
    for path,digest in info['expected'].items():
        if parent_pins.get(str(path)) != digest:
            raise ValueError('0057 data or operator differs from its original admission')
    pins = {**info['expected'], **deps}
    return dict(inputs=list(dict.fromkeys([*info['inputs'], *pins])), expected=pins,
                operations=['execute'], peak=4.5, cap=300000,
                source='OpenESM diary 0057 and its completed SET5 fit. Amendment GY releases the Week 9 shuffle in a spare slot.')


def fixture():
    return {**shuffle.fixture(), **shuffle.fits.fixture()}


def run(unit, directory, mode):
    if unit != UNIT or mode != 'execute':
        raise ValueError((unit,mode))
    # This child has its own registry. The released unit supplies only the
    # diary argument to the original, pinned Week 9 shuffle function.
    if shuffle.UNITS.setdefault(UNIT,'0057') != '0057':
        raise ValueError('Unexpected shuffle registration')
    shuffle.run(unit,directory)


def check(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    outputs = shuffle.fits.common.check(unit,directory)
    result = read(directory/'execute_SUMMARY.json')
    count = result['counts']['draws']
    comparisons = result['readings']['comparisons']
    if result['counts']['diary'] != '0057' or count not in (0,200) or (count == 0) != (not comparisons):
        raise ValueError('Unexpected 0057 comparison roster or incomplete shuffle')
    if count:
        checkpoint = read(directory/'SHUFFLE_PROGRESS.json')
        if (checkpoint['completed_shuffles'] != count or checkpoint['review'] != filehash(directory/'LOCAL_REVIEW.json')
                or set(checkpoint['tallies']) != set(comparisons)):
            raise ValueError('Final shuffle checkpoint does not match its review')
        for key, item in comparisons.items():
            votes = item['by_verdict']
            if (sum(votes.values()) != count or votes != checkpoint['tallies'][key]
                    or votes.get(item['parent'],0) != item['same_as_parent']):
                raise ValueError('Incomplete decision counts')
        outputs['SHUFFLE_PROGRESS.json'] = filehash(directory/'SHUFFLE_PROGRESS.json')
    return outputs
