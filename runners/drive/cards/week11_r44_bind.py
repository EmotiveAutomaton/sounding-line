"""Round 44 source checks. Every binding reads only its reviewed projection."""
from importlib import import_module
from pathlib import Path
from runners.stage14.common import freeze, read, filehash
from . import week11_income_gear as gear

ROUTES = {
    'U10-clock': 'clock', 'U12-clock': 'clock', 'U27-bind': 'clock',
    'U11-bind': 'diary', 'U11-bind-0056': 'diary', 'U21-bind': 'diary',
    'U14b-bind': 'survey', 'U31-bind': 'survey', 'U32-bind': 'panel', 'UBST-bind': 'bst',
}


def route(unit):
    return import_module('.week11_r44_' + ROUTES[unit], __package__)


def design(unit):
    module = route(unit)
    pins = module.pins(unit)
    deps = ['U10-clock'] if unit in ('U12-clock', 'U27-bind') else []
    return dict(inputs=[*pins, Path(module.__file__)], expected=pins, requires=deps,
                source=module.SOURCE, peak=2.5, cap=7200 if unit == 'UBST-bind' else 900,
                operations=['execute'])


def fixture():
    # The runner calls fixture after design. Unit-specific checks run in pins().
    if len(ROUTES) != 10 or any(key.count('-') < 1 for key in ROUTES):
        raise ValueError('Binding registry is incomplete')
    return dict(projections=len(ROUTES), unit_fixture='checked during source qualification')


def run(unit, directory, mode):
    if mode != 'execute':
        raise ValueError(mode)
    if unit in ('U12-clock', 'U27-bind'):
        clock = read(gear.ROOT/'U10-clock/execute_SUMMARY.json')
        if clock['decision'] != 'answered':
            raise ValueError('Sequence held pending agreement of clocks')
    result = route(unit).bind(unit, directory)
    freeze(directory/'execute_SUMMARY.json', dict(unit=unit, **result))


def check(unit, directory):
    path = directory/'execute_SUMMARY.json'
    result = read(path)
    if result['unit'] != unit or not result['decision'] or not result['cells']:
        raise ValueError('Incomplete source binding')
    return {path.name: filehash(path)}
