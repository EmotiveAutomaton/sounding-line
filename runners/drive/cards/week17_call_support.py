"""DERIVE-2 call support audit. No adjustment, fitting or public rows.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null of a pause code, a missing measurement during speech refutes the proposed explanation. Under the alternative, loss during speech can bias gain in either direction. Do not assume silence from an absent value.
Verdict bands per arm, exhaustive: refuse source drift or disagreement. Classify support locally and preserve the original hold in every case. No fit or disclosure.
"""
from pathlib import Path
import numpy as np

from runners.stage14.common import REPO, filehash, freeze, read
from . import week17_call_signal as src
from .week15 import require

w = src.w
PARENTS = src.PARENTS
UNIT = 'W17-DERIVE-2-call4-support'
UNITS = [UNIT]
MEMORY, FORECAST = 6, 180
DOC = w.DESIGN/'CALL_SUPPORT.md'
TEST = REPO/'tests/test_week17_call_support.py'
SUP = REPO/'tools/week17_call_support.py'


def inputs(u):
    require(u == UNIT, 'Support scope')
    d = w.RAW/src.UNITS[0]
    return (src.inputs(src.UNITS[0]) + [Path(src.__file__),DOC,TEST,SUP] +
            [d/f for f in ('cell-forecast.json','COMPLETE.json','COST.json','CHECKS.json',
                           'RESULT.json','RESERVATION.json')])


def original():
    from tools import week17_call_slots as slots
    src.c.home()
    slots.register('call_signal')
    src.clock.review.prior.verify(src)
    d = src.auth.engineering(src.UNITS[0])
    cell = read(d/'cell-forecast.json')['checkpoint']
    require(not cell['release'] and cell['data'].get('hold') == 'Measurement support'
            and cell['data']['binary'] and any(cell['data']['nonfinite'][:3]), 'Unexpected hold')
    return cell


def classify(x):
    """Summarize data validity only. Cross-check column masks by complete row indexing."""
    require(x.ndim == 3 and x.shape[1:] == (21,4) and len(x) and len(x)%2 == 0
            and np.isin(x[:,:,3],[0,1]).all(), 'Support inputs')
    talk = x[:,:,3].astype(bool)
    miss = ~np.isfinite(x[:,:,:3])
    during = (miss & talk[:,:,None]).any((0,1))
    outside = (miss & ~talk[:,:,None]).any((0,1))
    for mask,actual in [(talk,during),(~talk,outside)]:
        check = [not np.isfinite(x[:,:,k][mask]).all() for k in range(3)]
        require(check == actual.tolist(), 'Speech mask mismatch')
    joint = np.all(miss == miss[:,:,:1])
    support = np.isfinite(x[:,:,:3]).all(axis=(1,2))
    return dict(speech=during.tolist(),pause=outside.tolist(),synchronized=bool(joint),
                nan=np.isnan(x[:,:,:3]).any((0,1)).tolist(),
                infinite=np.isinf(x[:,:,:3]).any((0,1)).tolist(),
                history=bool(miss[:,:16].any()),first=bool(miss[:,16].any()),fifth=bool(miss[:,20].any()),
                any_full_pair=bool((support[::2] & support[1::2]).any()))


def fixture(u):
    require(u==UNIT, 'Support unit')
    x = np.zeros((4,21,4))
    x[:,10:,3] = 1
    x[0,0,:3] = np.nan
    a = classify(x)
    require(a['synchronized'] and all(a['pause']) and not any(a['speech'])
            and a['any_full_pair'] and not a['first'], 'Pause case')
    x[3,16,0] = np.inf
    b = classify(x)
    require(not b['synchronized'] and b['speech']==[True,False,False] and
            not b['any_full_pair'] and b['first'] and not b['fifth'], 'Active case')
    return dict(checked=True,release=False)


def inspect():
    parent = read(w.RAW/src.UNITS[0]/'cell-forecast.json')['checkpoint']
    x,charged = src.measure(src.c.layout())
    require(charged == parent['charged'] and
            (~np.isfinite(x)).any((0,1)).tolist()==parent['data']['nonfinite'], 'Parent mismatch')
    return dict(support=classify(x),charged=charged,release=False)


def assemble(u,d,token,replay=False):
    require(u == UNIT, 'Support test')
    path = d/'cell-support.json'
    parent = filehash(w.RAW/src.UNITS[0]/'COMPLETE.json')
    if not replay:
        data = inspect()
        require(data == inspect(), 'Support replay')
        freeze(path,dict(unit=u,review=token,parent=parent,**data))
    r = read(path)
    require(r['review']==token and r['unit']==u and r['parent']==parent and not r['release']
            and 0 < 2*r['charged'] <= src.c.graph.sealed.MAX_READ_BYTES,'Support receipt')
    return dict(unit=u,sample=1,rows=[dict(checked=True,release=False)],
                limit='Private missingness audit only. Preserve the forecast hold.')
