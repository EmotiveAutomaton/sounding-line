"""
DESIGN CHECK (2026-12-16) · Round 44 historical controls.
Lessons read: sections 2–5, L73 and L132. Compare each frozen interval
with the absolute 95th percentile under broken alignment. A stable effect
can clear either boundary. Full inclusion is gone, overlap is inconclusive.
Changing the eligible roster or splitting a response vector can narrow the
reference and favour retention. Check exact support and replay before use.
"""

from importlib import import_module
from pathlib import Path
import numpy as np
from runners.stage14.common import filehash
from .week11_r44_common import design_for, result, summary
from . import week11_r44_reassign as controls

# Exact previous attempts, including repairs. These names are never output labels.
PARENTS = {
    'UNUL-S15-W6-LD3-0057-20261120': 'TAUD-S15-W6-LD3-0057-20261120-repair1',
    'UNUL-S15-W6-LD1-0056-20261120': 'TAUD-S15-W6-LD1-0056-20261120',
    'UNUL-S15-W6-LB1-0060-20261120': 'TAUD-S15-W6-LB1-0060-20261120-repair1',
    'UNUL-S15-W6-LB3-0072-20261120': 'TAUD-S15-W6-LB3-0072-20261120',
    'UNUL-S15-W6-LB2-0042-20261120': 'TAUD-S15-W6-LB2-0042-20261120',
    'UNUL-S15-W6-LB2-0043-20261120': 'TAUD-S15-W6-LB2-0043-20261120',
    'UNUL-S15-W6-LB4-0070-20261120': 'TAUD-S15-W6-LB4-0070-20261120',
    'UNUL-S15-W6-LB4-0076-20261120': 'TAUD-S15-W6-LB4-0076-20261120',
    'UNUL-S15-W6-LB6-0063-20261120': 'TAUD-S15-W6-LB6-0063-20261120',
    'UNUL-S15-W6-KP1-COMPLETE-20261121': 'TAUD-S15-W6-KP1-COMPLETE-20261121',
    'UNUL-S15-W6-PRD1-20261121': 'TAUD-S15-W6-PRD1-20261121',
    'UNUL-S15-W6-WLG1-20261121': 'TAUD-S15-W6-WLG1-20261121-repair1',
    'UNUL-S15-W6-PST-0056-MORE-20261121': 'TAUD-S15-W6-PST-0056-MORE-20261121',
    'UNUL-S15-W6-PSD1-20261122': 'TAUD-S15-W6-PSD1-20261122',
    'UNUL-S15-W7-ATL-DIARIES': 'TAUD-S15-W7-ATL-DIARIES',
    'UNUL-S15-W7-LGH3-ICSI-CONTEXT': 'TAUD-S15-W7-LGH3-ICSI-CONTEXT-repair1',
    'UNUL-CRV1-pitch': 'TAUD-CRV1-pitch-bind',
    'UNUL-GAT1': 'TAUD-GAT1-bind-fit',
    'UNUL-CRV1-timing': 'TAUD-CRV1-timing-bind-fit',
    'UNUL-S15-W8-ACC1-R48': 'TAUD-S15-W8-ACC1-R48',
    'UNUL-S15-W8-ADP1-R48': 'TAUD-S15-W8-ADP1-R48',
    'UNUL-S15-W8-GAT3-DN': 'TAUD-S15-W8-GAT3-DN-bind-fit',
    'UNUL-W9-BND1-dating': 'TAUD-W9-BND1-dating',
    'UNUL-W9-INV4-0057-all-prompts': 'TAUD-W9-INV4-0057-all-prompts',
    'UNUL-W9-SET2-phone-recovered-FM': 'TAUD-W9-SET2-phone-recovered-FM',
    'UNUL-W9-SPD1-keyed': 'TAUD-W9-SPD1-keyed-bind-fit',
    'UNUL-W10-OWN1-all-heldback-b2': 'TAUD-W10-OWN1-all-heldback-b2',
}
DIARY = dict(zip(list(PARENTS)[:9], ('ld3','ld1','lb1','lb3','lb2','lb2','lb46','lb46','lb46'), strict=True))


def family(u):
    i = list(PARENTS).index(u)
    name = 'diary' if i < 9 else 'panel' if i < 15 else 'meeting' if i == 15 else (
        'record' if i in (16,17,18,21,22,25) else 'bank')
    return import_module('.week11_r44_'+name+'_nulls', __package__)


def logical(u):
    return u.removesuffix('-repair1').removesuffix('-stream')


def design(u, verdict):
    actual=u
    u=logical(u)
    parent = PARENTS[u]
    mod = family(u)
    if u in DIARY:
        operator = import_module('.week11_topup_audit_'+DIARY[u], __package__)
        ref = operator.design(parent)
        # A zero bank must include a zero interval and retain a negative plant.
        for v, word in ((0., 'gone'), (-1., 'kept')):
            prior = dict(estimate=v, interval=[v,v], people=11, occasions=22)
            assert controls.measured('plant', prior, v, np.zeros(200), 11, 22, verdict)['reading'] == word
    else:
        ref = mod.design(u, parent, verdict)
    pins = {Path(p):filehash(Path(p)) for p in [*ref['inputs'], __file__, mod.__file__, controls.__file__]}
    pins.update(ref.get('expected', {}))
    if actual.endswith('-repair1'):
        from .week11_r44_common import ROOT
        from runners.stage14.common import read
        failed=ROOT/u
        for name in ('RESERVATION.json','FAILED.json','COST.json'):
            pins[failed/name]=filehash(failed/name)
        cost=read(failed/'COST.json')
        if cost['reservation_sha256']!=pins[failed/'RESERVATION.json']:
            raise ValueError('Failed attempt has no matching reservation')
        ref['cap']=min(ref['cap'],int(7200-cost['charged_cpu_seconds']))
    return design_for(ref['source'], [parent], pins, cap=min(7200,ref['cap']), peak=ref['peak'])


def finish(d, u, cells, source, method, limit, copies=200, **more):
    if not cells:
        raise ValueError('No historical estimates')
    words = {c['reading'] for c in cells}
    decision = next(iter(words)) if len(words)==1 else 'could not say'
    summary(d, u, decision=decision, historical_reference=source, method=method,
            cells=cells, copies=copies, limit=limit, **more)


def run(u, d, verdict):
    actual=u
    u=logical(actual)
    parent = PARENTS[u]
    mod = family(u)
    if u not in DIARY:
        return mod.run(actual, parent, d, verdict)
    panels, bank = mod.draw(parent, d)
    previous = result(parent)['panels']
    cells = []
    for p, old, draws in zip(panels, previous, bank.T, strict=True):
        if (p['panel'],p['contrast']) != (old['panel'],old['contrast']) or p['interval']!=old['interval']:
            raise ValueError('Historical contrast or interval changed')
        if (p['people'],p['occasions'])!=(old['people'],old['occasions']) or not np.isclose(
                p['estimate'],old['estimate'],rtol=0,atol=1e-9):
            raise ValueError('Historical point or support changed')
        defined=int(np.isfinite(draws).sum())
        if p['interval'] is None or defined!=200:
            cells.append(dict(name=p['contrast'],people=p['people'],observations=p['occasions'],
                              estimate=p['estimate'],interval=p['interval'] or [None,None],defined=defined,
                              margin=float(np.quantile(np.abs(draws),.95)) if defined==200 else None,
                              median=float(np.median(draws)) if defined==200 else None, reading='could not say'))
        else:
            cells.append(controls.measured(p['contrast'], old, p['estimate'], draws,
                                          p['people'], p['occasions'], verdict))
    finish(d, actual, cells, 'OpenESM diary '+panels[0]['panel']+'. Original Week 6 '+u.split('-')[3]+' panels.',
           'Replayed the frozen estimates and eligible counts. Reassigned paired responses across occasions '
           'within each person, keeping the original missingness restrictions. Refit every contrast 200 times '
           'with seed zero and took the 95th percentile of its absolute values.',
           'Shared prompts may affect both ratings. A missing original interval or fewer than 200 defined refits leaves that contrast inconclusive.')
