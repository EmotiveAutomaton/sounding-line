"""Route Round 43 bindings by source. Only a reviewed module's declared fields are read."""
from importlib import import_module
from pathlib import Path

from runners.stage14.common import filehash, freeze, read

GROUPS = {
    'own1_positions': ('TAUD-W10-OWN1-all-heldback-b2-bind-positions',),
    'lek_game': ('TAUD-W10-LEK1-game-bind-fit',),
    'spd1': ('TAUD-W9-SPD1-keyed-bind-fit',),
    'diary': ('T21-bind','T42-bind','T43-bind','T91-bind','T81-bind-0056','T23-facets-bind'),
    'survey': ('T31-bind','T51-bind','T71-bind'),
    'lattice': ('T23-lattice-bind','T52-list'),
    'crv1_binding': ('TAUD-CRV1-pitch-bind',),
    'gat1': ('TAUD-GAT1-bind-fit',),
    'crv1_timing': ('TAUD-CRV1-timing-bind-fit',),
    'gat3': ('TAUD-S15-W8-GAT3-DN-bind-fit',),
    'acc1_shuffle': ('TAUD-S15-W8-ACC1-R48-bind-shuffles',),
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
    if unit == 'TAUD-W10-LEK1-game-bind-fit':
        return dict(inputs=[*pins, Path(module.__file__)], expected=pins, operations=['execute'],
                    peak=3.5, cap=21000, source=module.SOURCE, requires=['TAUD-class'])
    if unit == 'TAUD-W9-SPD1-keyed-bind-fit':
        return dict(inputs=[*pins, Path(module.__file__)], expected=pins, operations=['execute'],
                    peak=.7, cap=180, source=module.SOURCE, requires=['TAUD-class'])
    if unit == 'TAUD-S15-W8-ACC1-R48-bind-shuffles':
        return dict(inputs=[*pins, Path(module.__file__)], expected=pins, operations=['execute'],
                    peak=2.5, cap=3600, source=module.SOURCE, requires=['TAUD-class'])
    if unit == 'TAUD-S15-W8-GAT3-DN-bind-fit':
        return dict(inputs=[*pins, Path(module.__file__)], expected=pins, operations=['execute'],
                    peak=.7, cap=180, source=module.SOURCE, requires=['TAUD-class'])
    if unit in ('TAUD-GAT1-bind-fit', 'TAUD-CRV1-timing-bind-fit'):
        return dict(inputs=[*pins, Path(module.__file__)], expected=pins, operations=['execute'],
                    peak=.5, cap=180, source=module.SOURCE, requires=['TAUD-class'])
    if unit == 'TAUD-CRV1-pitch-bind':
        return dict(inputs=[*pins, Path(module.__file__)], expected=pins, operations=['execute'],
                    peak=.25, cap=60, source=module.SOURCE, requires=['TAUD-class'])
    return dict(inputs=[*pins, Path(module.__file__)], expected=pins, operations=['execute'],
                peak=1.8 if unit=='T31-bind' else .8, cap=1600,
                source=module.SOURCE, requires=[])


def fixture():
    return {group:route(names[0]).fixture() for group,names in GROUPS.items()}


def run(unit, directory, mode):
    if mode != 'execute':
        raise ValueError(mode)
    data = route(unit).bind(unit.removesuffix('-repair1'),directory)
    kind = 'source binding and registered refit' if unit.endswith('-bind-fit') else 'source binding'
    freeze(directory/'execute_SUMMARY.json', dict(unit=unit, kind=kind, **data))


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
