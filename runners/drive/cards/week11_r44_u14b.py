"""Simulation only. Calibrate one noisy interest proxy at the observed date counts."""
from pathlib import Path
from . import week11_r44_u11 as arrow
from .week11_r44_common import check,design_for,bundle_file,result,summary


def design(unit):
    if unit!='U14b-cal':
        raise ValueError('Simulation only')
    return design_for('Published sign-up coverage counts and the registered single-proxy simulator',
                      ['U14b-bind'],[Path(arrow.__file__),bundle_file('pf_arrow.py'),bundle_file('ops/op_pairs.py')],
                      cap=18000,peak=2.5)


def fixture():
    a=result('U14b-bind')
    assert a['decision']=='fields bound' and a['cells']['raters']==551
    assert a['cells']['dates']==[5,10,16,20,22] and len(a['cells']['interests'])==17
    assert arrow.fixture()['void_preserved']
    return dict(quantiles_match=True,simulation_only=True)


def run(unit,directory,mode):
    fixture()
    a=result('U14b-bind')['cells']
    params=dict(P=a['raters'],QUART=','.join(map(str,a['dates'][:4])),NMAX=a['dates'][4],
                TRAIT=1,SHAPES='open',MREL=.5)
    settings=arrow.world(directory,unit,params)
    settings['limit']='Proxy reliability of one half is assumed. No measured preference or choice contrast enters the simulation.'
    summary(directory,unit,raters=a['raters'],dates=a['dates'],**settings)
