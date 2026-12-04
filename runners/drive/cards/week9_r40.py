"""Round 40 card inputs and the single-pass checks of amendment FP."""
from pathlib import Path

from runners.stage14.common import filehash, freeze, read
from . import week9_addendum_bundle as bundle, week9_local as local

gear = bundle.gear
SELFTESTS = bundle.BASE.parent / 'r40/SELFTESTS.json'


def design(source, inputs, expected, cap, peak, operators=(), requires=(), single=True):
    members = bundle.materialize()
    authority = {gear.ADDENDUM: gear.ADDENDUM_SHA256,
                 gear.SECOND_BUNDLE: gear.SECOND_BUNDLE_SHA256}
    tests = read(SELFTESTS)
    for op in operators:
        record = tests[op]
        if record['code'] != 0 or 'selftest ok' not in record['stdout'] or record['sha256'] != members[bundle.BASE/'ops'/('op_'+op+'.py')]:
            raise ValueError('Round 40 operator selftest unavailable: '+op)
    pins = {**members, **authority, **expected}
    return dict(source=source, cap=cap, peak=peak, requires=list(requires),
                operations=['execute'] if single else ['execute','verify'], expected=pins,
                inputs=list(dict.fromkeys([*inputs,*pins,SELFTESTS,Path(__file__),Path(bundle.__file__),Path(local.__file__)])))


def finish(directory, counts, control, readings, extra=()):
    local.summary(directory, 'execute', counts, control, readings)
    paths = ['execute_SUMMARY.json', *extra]
    freeze(directory/'REPLAY.json', dict(check='FP single original-operator run and constructed fixture',
           files={name:filehash(directory/name) for name in paths}))


def check(unit, directory):
    record = read(directory/'REPLAY.json')
    for name, digest in record['files'].items():
        if Path(name).name != name or filehash(directory/name) != digest:
            raise ValueError('Output pin differs')
    result = read(directory/'execute_SUMMARY.json')
    if not result['counts'] or not result['control']:
        raise ValueError('Missing support or method check')
    return {**record['files'], 'REPLAY.json':filehash(directory/'REPLAY.json')}

