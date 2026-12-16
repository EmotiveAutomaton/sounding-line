"""Round 44 local operations. Use the exact operators in the replayed bundle."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from runners.stage14.common import read, filehash
from . import week11_income_gear as gear, week11_topup_worlds as worlds

ROOT=gear.ROOT
BUNDLE=ROOT/'U10-qualify/bundle'
summary,check=worlds.summary,worlds.check


def result(unit):
    return read(ROOT/unit/'execute_SUMMARY.json')


def bundle_file(name):
    f=BUNDLE/name
    with ZipFile(gear.ROUND44_BUNDLE) as z:
        member,=[m for m in z.namelist() if m==name or m.endswith('/'+name)]
        if z.read(member)!=f.read_bytes():
            raise ValueError('Working copy differs from registered operator')
    return f


def op(name):
    f=bundle_file('ops/op_'+name+'.py')
    spec=spec_from_file_location('r44_'+name,f)
    module=module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def design_for(label,requires,extra=(),cap=7200,peak=2.5):
    pins={p:filehash(p) for p in (Path(__file__),Path(worlds.__file__))}
    if isinstance(extra,dict):
        pins.update(extra)
    else:
        pins.update({p:filehash(p) for p in extra})
    return dict(source=label,requires=requires,inputs=list(pins),expected=pins,
                cap=cap,peak=peak,operations=['execute'])


def interval(signal,draws):
    lo,hi=np.quantile(draws,[.025,.975])
    return dict(est=signal,lo=lo,hi=hi)
