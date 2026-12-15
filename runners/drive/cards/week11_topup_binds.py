"""Route Round 43 bindings by source. Only a reviewed module's declared fields are read."""
from importlib import import_module
from pathlib import Path

from runners.stage14.common import filehash, freeze, read

GROUPS = {
    'own1_positions': ('TAUD-W10-OWN1-all-heldback-b2-bind-positions',),
    'diary': ('T21-bind','T42-bind','T43-bind','T91-bind','T81-bind-0056','T23-facets-bind'),
    'survey': ('T31-bind','T51-bind','T71-bind'),
    'lattice': ('T23-lattice-bind','T52-list'),
}


def route(unit):
    unit = unit.removesuffix('-repair1')
    group, = [g for g, names in GROUPS.items() if unit in names]
    return import_module('.week11_topup_' + group, __package__)


def design(unit):
    module = route(unit)
    pins = module.pins(unit.removesuffix('-repair1'))
    if unit == 'TAUD-W10-OWN1-all-heldback-b2-bind-positions':
        return dict(inputs=[*pins, Path(module.__file__)], expected=pins, operations=['execute'],
                    peak=3.5, cap=7000, source=module.SOURCE, requires=['TAUD-class'])
    return dict(inputs=[*pins, Path(module.__file__)], expected=pins, operations=['execute'],
                peak=1.8 if unit=='T31-bind' else .8, cap=1600,
                source=module.SOURCE, requires=[])


def fixture():
    return {group:route(names[0]).fixture() for group,names in GROUPS.items()}


def run(unit, directory, mode):
    if mode != 'execute':
        raise ValueError(mode)
    data = route(unit).bind(unit.removesuffix('-repair1'),directory)
    freeze(directory/'execute_SUMMARY.json', dict(unit=unit, kind='source binding', **data))


def check(unit, directory):
    p = directory/'execute_SUMMARY.json'
    out = read(p)
    if out['unit']!=unit or not out.get('decision') or not out.get('cells'):
        raise ValueError('Missing binding or source disposition')
    files = {'execute_SUMMARY.json': filehash(p)}
    for name, digest in out.get('local_files', {}).items():
        if Path(name).name != name or filehash(directory/name) != digest:
            raise ValueError('Binding companion changed')
        files[name] = digest
    return files
