"""Qualify the Round 43 operators and replay their unmodified constructed tables."""
import os
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

from runners.stage14.common import filehash, freeze, now, read
from . import week11_topup_gear as gear

WORLDS = ('held', 'rank', 'sort', 'weights')
OPS = (*WORLDS, 'model_compare')
PREFIX = 'PREFLIGHT_2026-12-12_SL/'


def members():
    names = ['tools43/replay.py']
    for name in WORLDS:
        names.extend([f'pf_{name}.py', f'pf_{name}.txt', f'pf_{name}.run2.txt'])
    return names + [f'ops/op_{name}.py' for name in OPS]


def inventory():
    with ZipFile(gear.TOPUP_BUNDLE) as archive, ZipFile(gear.BUNDLE) as prior:
        for name in members():
            if archive.namelist().count(PREFIX + name) != 1:
                raise ValueError('Missing or duplicate registered member: ' + name)
        for world in WORLDS:
            if archive.read(PREFIX + f'pf_{world}.txt') != archive.read(PREFIX + f'pf_{world}.run2.txt'):
                raise ValueError('The two supplied reference tables differ for ' + world)
        previous = [n for n in prior.namelist() if n.endswith('/ops/op_model_compare.py') or n == 'ops/op_model_compare.py']
        if len(previous) != 1 or prior.read(previous[0]) != archive.read(PREFIX + 'ops/op_model_compare.py'):
            raise ValueError('The carried operator differs from the registered prior bundle')


def design(unit):
    if unit != 'T20-qualify':
        raise ValueError(unit)
    return dict(source='Round 43 invented worlds', operations=['execute'], cap=60000, peak=0.9,
                inputs=[], expected={})


def fixture():
    inventory()
    return {'operators': len(OPS), 'paired_reference_tables': len(WORLDS),
            'prior_model_compare_identical': True}


def run(unit, directory, mode):
    design(unit)
    inventory()
    target = directory / 'bundle'
    temp = directory / 'scratch'
    temp.mkdir()
    with ZipFile(gear.TOPUP_BUNDLE) as archive:
        for name in members():
            output = target / name
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(archive.read(PREFIX + name))
    environment = dict(os.environ, TMP=str(temp), TEMP=str(temp), PF_PROCS='2',
                       PYTHONIOENCODING='utf-8', PYTHONUNBUFFERED='1')
    for option in ('selftests', 'all'):
        log = directory / (option + '.log')
        with log.open('xb') as stream:
            result = subprocess.run([sys.executable, '-B', '-u', str(target/'tools43/replay.py'),
                                     '--' + option], cwd=target, env=environment, stdout=stream,
                                    stderr=subprocess.STDOUT, check=False)
        freeze(directory/(option+'.json'), dict(at=now(), exit=result.returncode, sha256=filehash(log)))
    check(unit, directory)


def check(unit, directory):
    design(unit)
    for phase in ('selftests', 'all'):
        log = directory/(phase+'.log')
        if read(directory/(phase+'.json'))['sha256'] != filehash(log):
            raise ValueError('Replay transcript changed: '+phase)
    tests = (directory/'selftests.log').read_text(encoding='utf8').splitlines()
    results = (directory/'all.log').read_text(encoding='utf8').splitlines()
    if not all(any(line.startswith(f'op_{op}.py: ') for line in tests) for op in OPS):
        raise ValueError('Incomplete operator selftest transcript')
    if not all(any(re.match(r'pf_' + world + r'(\.txt)?: ', line) for line in results) for world in WORLDS):
        raise ValueError('Incomplete replay transcript')
    if not any(line.startswith('replay of 4 made worlds:') for line in results):
        raise ValueError('Missing final replay summary')
    return {name:filehash(directory/name) for name in ('selftests.log','selftests.json','all.log','all.json')}
