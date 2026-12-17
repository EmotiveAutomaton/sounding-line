"""Amendment IH. Seven support checks under the existing local U10 route.

DESIGN CHECK (LESSONS 2–5). Only input availability, clocks, marginal levels
and specified support counts. No conditional outcome or model is admitted.
"""
from importlib import import_module
from pathlib import Path
import math

from runners.stage14.common import read, filehash
from . import week11_r44_common as common

ORDER = (11, 8, 10, 4, 12, 7, 5)
UNITS = {f'U10-AQ{k}-bind': k for k in ORDER}
SHEET = common.gear.AUTHORITY.with_name('INTERRUPT_2026-12-16_B.md')
SHA = '1ae4be224bfcb0b4f675c20fac5209811e613686a89c3fe08f2132e593658322'


def module(unit):
    key = unit.removesuffix('-retry1').removesuffix('-retry2')
    return import_module(f'{__package__}.week11_ih_{UNITS[key]}')


def design_for(unit, number, label, pins, needs=(), cap=480, peak=2, modules=()):
    if UNITS[unit.split('-retry')[0]] != number:
        raise ValueError(unit)
    files = {Path(__file__): filehash(Path(__file__)), SHEET: SHA}
    for m in modules:
        p = Path(m.__file__)
        files[p] = filehash(p)
    return common.design_for(label, list(needs), {**files, **pins}, cap=cap, peak=peak)


def complete(folder, unit, cells):
    common.summary(folder, unit, decision='binding filed', cells=cells,
                   limit='Only counts, timing, field definitions and one-column distributions are registered.')


def check(unit, folder):
    files = common.check(unit, folder)
    data = read(folder / 'execute_SUMMARY.json')
    if data['decision'] != 'binding filed' or not data['cells']:
        raise ValueError('Not an IH binding')
    def valid(x):
        if isinstance(x, dict):
            return all(k not in {'subject_records','individuals','raw','names','cross_outcomes'}
                       and valid(v) for k,v in x.items())
        if isinstance(x, list):
            return all(valid(v) for v in x)
        return not isinstance(x,float) or math.isfinite(x)
    if not valid(data):
        raise ValueError('Invalid release')
    return files


def fraction(a,b):
    return int(a)/int(b) if b else None
