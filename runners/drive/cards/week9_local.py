"""Week 9 scientific units. Pin inputs and compare independent aggregate passes."""
from pathlib import Path
import numpy as np

from . import week9_bundle as bundle
from runners.stage14.common import filehash, freeze, read


def design(card, source, inputs, expected, cap, peak, requires=()):
    ops = bundle.materialize()
    return dict(source=source, cap=cap, peak=peak, operations=['execute', 'verify'],
                requires=list(requires), expected={**ops, **expected},
                inputs=list(dict.fromkeys([*inputs, *ops, Path(__file__), Path(bundle.__file__),
                                           bundle.gear.AUTHORITY.with_name(card + '.md')])))


def checked(unit, directory):
    first = directory/'execute_SUMMARY.json'
    second = directory/'verify_SUMMARY.json'
    value = read(first)
    if not value.get('counts') or not value.get('control') or first.read_bytes() != second.read_bytes():
        raise ValueError('Source counts, positive control or independent replay failed')
    return {p.name: filehash(p) for p in (first,second)}


def summary(directory, mode, counts, control, readings):
    def simple(v):
        if isinstance(v, dict):
            return {str(k): simple(x) for k,x in v.items()}
        if isinstance(v, (list,tuple,np.ndarray)):
            return [simple(x) for x in v]
        if isinstance(v, np.generic):
            v = v.item()
        if isinstance(v, float) and not np.isfinite(v):
            return None
        return v
    freeze(directory/(mode+'_SUMMARY.json'),simple(dict(counts=counts, control=control, readings=readings)))


def slopes(y, X, people, half, scores):
    op = bundle.operator('person_slopes')
    full = op.run(y, X, people, half, B=2000, seed=39)
    # The fitted per-person vectors and identifiers stay in process.
    return dict(counts=full['counts'], pool=full['pool'], repeat=full['repeat'], heldout=full['heldout'],
                decisions={key:op.verdict(full,what,kind,bar=bar) for key,what,kind,bar in scores})
