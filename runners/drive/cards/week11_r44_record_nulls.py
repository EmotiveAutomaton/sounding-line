"""
DESIGN CHECK (2026-12-16) · Round 44 historical controls.
Lessons read: sections 2–5, L73 and L132. Compare each frozen interval
with the absolute 95th percentile under broken alignment. A stable effect
can clear either boundary. Full inclusion is gone, overlap is inconclusive.
Changing the eligible roster or splitting a response vector can narrow the
reference and favour retention. Check exact support and replay before use.
"""

from pathlib import Path
from importlib import import_module
import numpy as np
from .week11_r44_history import finish


def module(u):
    group='speech' if u.startswith('UNUL-CRV1-') else 'date'
    return import_module('.week11_r44_'+group+'_nulls',__package__)


def design(u,parent,verdict):
    m=module(u)
    ref=m.design(u,parent,verdict)
    ref['inputs']=list(ref['inputs'])+[Path(m.__file__)]
    return ref


def cell(name,p,ci,draws,n,obs,verdict,unit='people'):
    draws=np.asarray(draws,dtype=float)
    if draws.shape!=(200,) or not np.isfinite([p,*ci]).all() or ci[0]>ci[1]:
        raise ValueError('Invalid historical comparison')
    valid=int(np.isfinite(draws).sum())
    margin=float(np.quantile(abs(draws),.95)) if valid==200 else None
    return dict(name=name,estimate=p,interval=ci,people=int(n),unit=unit,observations=int(obs),
                margin=margin,median=float(np.median(draws)) if valid==200 else None,defined=valid,
                reading=verdict(*ci,margin) if valid==200 else 'could not say')


def run(u,parent,d,verdict):
    cells,source,method,limit=module(u).sample(u,parent,d,verdict)
    finish(d,u,cells,source,method+' Margins use the 95th percentile of 200 absolute refits.',limit)
