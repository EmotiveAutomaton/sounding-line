"""Run a single registered simulator with its source binding and fresh output."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

import numpy as np
from runners.stage14.common import read, filehash, freeze
from . import week11_topup_gear as gear, week11_topup_t20 as t20


def verified_operator(name):
    folder=gear.ROOT/'T20-qualify'
    proof=read(folder/'COMPLETE.json')
    for f,h in proof['results'].items():
        if filehash(folder/f)!=h:raise ValueError('Qualification receipt changed')
    if f'op_{name}.py: selftest ok' not in (folder/'selftests.log').read_text('utf8').splitlines():
        raise ValueError('Operator selftest failed: '+name)
    if any(l.startswith('pf_'+name+': failed') for l in (folder/'all.log').read_text('utf8').splitlines()):
        raise ValueError('Made-world script failed: '+name)
    return folder/'bundle'


def operator(name):
    import importlib.util
    root=verified_operator(name)
    path=root/'ops'/('op_'+name+'.py')
    with ZipFile(gear.TOPUP_BUNDLE) as archive:
        if path.read_bytes()!=archive.read(t20.PREFIX+'ops/'+path.name):raise ValueError('Operator bytes changed')
    spec=importlib.util.spec_from_file_location('op_'+name,path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def provenance(name):
    folder=verified_operator(name)
    return [Path(__file__),Path(t20.__file__),folder/'ops'/('op_'+name+'.py'),folder/('pf_'+name+'.py')]


def run_world(name, directory, settings):
    root=verified_operator(name)
    target=directory/('pf_'+name+'.txt')
    if target.exists():raise FileExistsError(target)
    with ZipFile(gear.TOPUP_BUNDLE) as archive:
        for path in [root/('pf_'+name+'.py'),*(root/'ops').glob('op_*.py')]:
            if path.read_bytes()!=archive.read(t20.PREFIX+path.relative_to(root).as_posix()):
                raise ValueError('Constructed-world source differs')
    env={k:v for k,v in os.environ.items() if not k.startswith('PF_')}
    env.update({k:str(v) for k,v in settings.items()})
    env.update(PF_OUT=str(target),PF_PROCS='2',PYTHONUTF8='1')
    subprocess.run([sys.executable,'-B',str(root/('pf_'+name+'.py'))],cwd=directory,env=env,check=True)
    lines=target.read_text('utf8').splitlines()
    margins={}
    for line in lines:
        if name=='sort' and not line.startswith('# link_dp\t'):continue
        for match in re.finditer(r'(?:^# |\t)(m_[a-z]+)\t([-+.0-9eE]+)(?=\t|$)',line):
            margins[match[1]]=float(match[2])
    expected={'weights':{'m_repeat','m_dial','m_split','m_gain','m_drop'},
              'held':{'m_family','m_lift'},'sort':{'m_lo','m_hi'}}[name]
    if not expected<=margins.keys():raise ValueError('Source-shaped table lacks a margin')
    safe={k:(Path(v).name if k=='PF_COUNTS' else v) for k,v in settings.items()}
    return dict(operator=name,settings=safe,margins=margins,table=target.name,table_sha256=filehash(target),
                planted_lines=[l for l in lines if 'smallest' in l],worlds_per_cell=20)


def json_value(v):
    if isinstance(v,np.ndarray):return json_value(v.tolist())
    if isinstance(v,dict):return {str(k):json_value(val) for k,val in v.items()}
    if isinstance(v,(tuple,list)):return [json_value(x) for x in v]
    if isinstance(v,np.generic):return json_value(v.item())
    if isinstance(v,float) and not np.isfinite(v):return None
    return v


def summary(directory,unit,**data):
    freeze(directory/'execute_SUMMARY.json',json_value(dict(unit=unit,**data)))


def check(unit,d):
    p=d/'execute_SUMMARY.json';data=read(p)
    if data['unit']!=unit:raise ValueError('Unit differs')
    sources={'execute_SUMMARY.json':filehash(p)}
    if 'table' in data:
        name=data['table']
        if Path(name).name!=name or filehash(d/name)!=data['table_sha256']:raise ValueError('Calibration table differs')
        sources[name]=data['table_sha256']
    for name,h in data.get('local_files',{}).items():
        if Path(name).name!=name or filehash(d/name)!=h:raise ValueError('Companion differs')
        sources[name]=h
    return sources
