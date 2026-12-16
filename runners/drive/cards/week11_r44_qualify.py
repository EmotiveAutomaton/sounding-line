"""Qualify the Round 44 operators and replay their unmodified constructed tables."""
import os
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

from runners.stage14.common import filehash, freeze, now, read
from . import week11_income_gear as gear

WORLDS = ('arrow', 'equal', 'items', 'moderate')
OPS = ('pairs', 'equal', 'held', 'weights')
PREFIX = 'PREFLIGHT_2026-12-15_SL/'


def members():
    names = ['tools44/replay.py', 'tools44/calls_sl.py']
    for name in WORLDS:
        names.extend([f'pf_{name}.py', f'pf_{name}.txt', f'pf_{name}.run2.txt'])
    return names + [f'ops/op_{name}.py' for name in OPS]


def inventory():
    with ZipFile(gear.ROUND44_BUNDLE) as archive, ZipFile(gear.TOPUP_BUNDLE) as prior:
        for name in members():
            if archive.namelist().count(PREFIX + name) != 1:
                raise ValueError('Missing or duplicate registered member: ' + name)
        for world in WORLDS:
            if archive.read(PREFIX + f'pf_{world}.txt') != archive.read(PREFIX + f'pf_{world}.run2.txt'):
                raise ValueError('The two supplied reference tables differ for ' + world)
        for op in ('held', 'weights'):
            suffix = 'ops/op_' + op + '.py'
            old = [n for n in prior.namelist() if n.endswith('/' + suffix) or n == suffix]
            if len(old) != 1 or prior.read(old[0]) != archive.read(PREFIX + suffix):
                raise ValueError('Carried operator differs: ' + op)


def design(unit):
    if unit != 'U10-qualify':
        raise ValueError(unit)
    return dict(source='Round 44 invented worlds', operations=['execute'], cap=60000, peak=0.9,
                inputs=[], expected={})


def fixture():
    inventory()
    return {'operators': len(OPS), 'paired_reference_tables': len(WORLDS),
            'prior_held_weights_identical': True}


def run(unit, directory, mode):
    design(unit)
    inventory()
    target = directory / 'bundle'
    temp = directory / 'scratch'
    temp.mkdir()
    with ZipFile(gear.ROUND44_BUNDLE) as archive:
        for name in members():
            output = target / name
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(archive.read(PREFIX + name))
    environment = dict(os.environ, TMP=str(temp), TEMP=str(temp), PF_PROCS='2',
                       PYTHONIOENCODING='utf-8', PYTHONUNBUFFERED='1')
    for option in ('selftests', 'all', 'calls'):
        log = directory / (option + '.log')
        with log.open('xb') as stream:
            result = subprocess.run([sys.executable, '-B', '-u', *(['tools44/calls_sl.py'] if option == 'calls' else ['tools44/replay.py', '--' + option])], cwd=target, env=environment, stdout=stream,
                                    stderr=subprocess.STDOUT, check=False)
        freeze(directory/(option+'.json'), dict(at=now(), exit=result.returncode, sha256=filehash(log)))
    check(unit, directory)


def check(unit, directory):
    design(unit)
    for phase in ('selftests', 'all', 'calls'):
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
    calls = (directory/'calls.log').read_text(encoding='utf8').splitlines()
    if 'calls ok' not in calls or read(directory/'calls.json')['exit'] != 0:
        raise ValueError('Argument check failed')
    if read(directory/'selftests.json')['exit'] or read(directory/'all.json')['exit'] not in (0, 1):
        raise ValueError('Operator or made world failed. Inspect the individual transcripts.')
    return {p.name: filehash(p) for phase in ('selftests', 'all', 'calls')
            for p in (directory/(phase+'.log'), directory/(phase+'.json'))}
