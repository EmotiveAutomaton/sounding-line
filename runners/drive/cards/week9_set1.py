"""SET1's single EE retry in an isolated environment with the bundle's numerical libraries."""
import json
import subprocess
from pathlib import Path
from . import week9_bundle as bundle, week9_replay as original
from . import week9_block2_game as replay
from runners.stage14.common import filehash,freeze,read

UNIT='SET1-operator-replay-libraries'
EXT_REFERENCE = 'SET1-slopes-ext-reference'
PLAIN = {
    'SET1-plain-slopes-hundred': ('SET1-extend-slopes', 'ATL4-person-slopes-replay'),
    'SET1-plain-slopes-ext-hundred': ('SET1-extend-slopes-ext', EXT_REFERENCE),
}
STATE=bundle.gear.REPO/'.agent-state/drive-20261129/week9'
PYTHON=STATE/'replay-env/Scripts/python.exe'
WHEELS={'numpy-2.5.3-cp313-cp313-win_amd64.whl':'71cad2b2a7451ab79d8f5e71b453485b6775963d5cf794179144a7463fe6e8ec',
        'scipy-1.18.1-cp313-cp313-win_amd64.whl':'559ed65f60c1af5a03f3912605a1b5114f522c7c32fb23c3376ae8f03219fe28'}


def design(unit):
    if unit == EXT_REFERENCE:
        info = replay.replay_design('SET1', 6000)
        info['inputs'].append(Path(original.__file__))
        return info
    if unit in PLAIN:
        source, parent = PLAIN[unit]
        info = original.design(source)
        info['inputs'].append(Path(original.__file__))
        info['requires'] = [parent]
        return info
    if unit!=UNIT:
        return original.design(unit)
    plan=original.design('SET1-operator-replay')
    wheels={STATE/'replay-wheels'/k:v for k,v in WHEELS.items()}
    failed=bundle.gear.ROOT/'SET1-operator-replay'/'FAILED.json'
    if read(failed)['unit']!='SET1-operator-replay':
        raise ValueError('Retry requires the preserved original attempt')
    # Pin the installed numerical code and binary libraries as well as their wheels.
    site=STATE/'replay-env/Lib/site-packages'
    installed=[p for p in site.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    return plan|dict(inputs=[*plan['inputs'],*wheels,PYTHON,failed,*installed],expected=plan['expected']|wheels)


def fixture():
    command='import numpy,scipy,sys,json; print(json.dumps([sys.version.split()[0],numpy.__version__,scipy.__version__]))'
    versions=json.loads(subprocess.check_output([str(PYTHON),'-I','-B','-c',command],text=True))
    if versions[1:]!=['2.5.3','1.18.1']:
        raise ValueError('EE numerical library versions differ')
    proof = original.fixture()
    for name in ('slopes','slopes_ext'):
        src = (bundle.BASE/('pf_'+name+'.py')).read_text('utf8')
        compile(original.extended(src),name,'exec')
    return dict(versions=versions,constructed_only=True,extension_checks=proof,previous_attempt='SET1-operator-replay')


def run(unit,directory,mode):
    if unit == EXT_REFERENCE:
        return replay.replay('slopes_ext',directory,mode)
    if unit in PLAIN:
        return original.run(PLAIN[unit][0],directory,mode)
    if unit!=UNIT:
        return original.run(unit,directory,mode)
    if mode!='execute':
        raise ValueError('Unexpected retry operation')
    fixture()
    files={}
    for name in original.SET:
        out=directory/('pf_'+name+'.txt')
        log=directory/(name+'.log')
        result=subprocess.run([str(PYTHON),'-B',str(bundle.BASE/'tools39/replay.py'),name,
                              '--bundle',str(bundle.BASE),'--keep',str(out)],capture_output=True,text=True)
        log.write_text(result.stdout+result.stderr,encoding='utf8')
        if result.returncode:
            raise RuntimeError(name+' differs under the registered libraries; the affected operator stays held')
        files.update({out.name:filehash(out),log.name:filehash(log)})
    freeze(directory/'REPLAY.json',dict(worlds=list(original.SET),files=files))


def check(unit, directory):
    result = original.check(unit, directory)
    if unit in PLAIN:
        import csv
        name = original.EXTENSIONS[PLAIN[unit][0]]
        with (directory/('pf_'+name+'.txt')).open(encoding='utf8',newline='') as stream:
            rows = list(csv.DictReader(stream, delimiter='\t'))
        if not rows or any(row['N_REP'] != '100' for row in rows):
            raise ValueError('Incomplete replicate bank')
        days = {int(row['count']) for row in rows if row['source'] == 'DIARY'}
        if not {21,45,90} <= days:
            raise ValueError('Missing commissioned diary count')
    return result
