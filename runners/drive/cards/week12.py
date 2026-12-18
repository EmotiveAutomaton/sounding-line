"""Week 12 local route. Preserve the installed CPU, source and clock checks."""
import importlib
from pathlib import Path
from runners.stage14.common import REPO, filehash
from . import week11_r44_common as c

PREFIX = 'U10-W12-'
SHEET = REPO/'docs/design/stage-15/week12/SHEET_2026-12-18.md'
START = ('X23-time','EXPO-bind','HARD-list','X21-bind','CW-bind')
FOLLOW = ('EXPO-cal','EXPO-one','EXPO-any','EXPO-table','EXPO-0056','X21-table','X21-0056')
EXPLORATORY = ('X23-extra-gates','EXPO-extra-days','EXPO-extra-roles','X21-extra-within','EXPO-extra-mix')


def name(u):
    if not u.startswith(PREFIX):
        raise ValueError(u)
    return u[len(PREFIX):].split('-retry')[0]


def module(u):
    key = name(u)
    if key == 'EXPO-extra-mix':
        leaf = 'role_mix'
    elif key in EXPLORATORY:
        leaf = 'gates' if key == 'X23-extra-gates' else 'within'
    elif key in ('X23-time','X23-anchor'):
        leaf = 'stretch'
    elif key == 'X23-map':
        leaf = 'map'
    elif key.startswith('X23-grid-'):
        leaf = 'grid'
    elif key in ('EXPO-bind','X21-bind'):
        leaf = 'diary'
    elif key in FOLLOW:
        leaf = 'fits'
    elif key == 'HARD-list':
        leaf = 'inventory'
    elif key == 'HARD-table':
        leaf = 'hard_table'
    elif key.startswith('HARD-'):
        leaf = 'hard'
    elif key == 'CW-bind':
        leaf = 'cw'
    else:
        raise ValueError(key)
    return importlib.import_module('.week12_'+leaf, __package__)


def plan(label, sources, parents=(), cap=1200, peak=3, extra=()):
    pins = {SHEET:'471396e1d968b73b5f236a6d96ca91d2162c7849f64d236c4138445738848739',
            **sources}
    for path in [Path(__file__), SHEET.with_name('DESIGN.md'),
                 *(SHEET.parent.parent/'week11'/('SHEET_2026-12-'+day+'.md') for day in ('15','16')),
                 *extra]:
        pins[path] = filehash(path)
    return c.design_for(label,list(parents),pins,cap=cap,peak=peak)
