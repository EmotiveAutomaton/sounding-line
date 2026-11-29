"""EE replays and SET1's constructed extension. All descendants are metered."""
import ast
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import week9_bundle as bundle
from runners.stage14.common import filehash, freeze, read

SET = ('slopes', 'settings', 'slopes_ext', 'settings_ext')
REPLAYS = {'SET1-operator-replay': SET, 'BND1-band-replay': ('band',),
           'FAD1-tworates-replay': ('tworates',)}
EXTENSIONS = {'SET1-extend-' + name.replace('_', '-'): name for name in SET}


def design(unit):
    if unit not in REPLAYS and unit not in EXTENSIONS:
        raise ValueError('Unknown made-world unit')
    row = unit.split('-')[0]
    pins = bundle.materialize()
    cap = {'SET1': 24000, 'BND1': 6000, 'FAD1': 6000}[row]
    if unit in EXTENSIONS:
        cap = 120000
    return dict(source='Curator R39 preflight, constructed only', peak=0.8, cap=cap,
                operations=['execute'], inputs=[*pins, Path(__file__), Path(bundle.__file__),
                    bundle.gear.AUTHORITY.with_name(row + '.md')], expected=pins)


def extended(source):
    """Change only the registered numeric constants, outside comments/docstrings."""
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    saw_reps = saw_days = False
    for node in tree.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            continue
        name = node.targets[0].id
        line = lines[node.lineno - 1]
        if name in ('N_REP', 'N_REP_SMALL', 'N_REP_LONG'):
            lines[node.lineno - 1] = re.sub(r'(=\s*)\d+', r'\g<1>100', line, count=1)
            saw_reps = True
        if name in ('DAYS', 'DIARY_DAYS'):
            original = ast.literal_eval(node.value)
            counts = sorted(set(original) | {21, 45, 90})
            lines[node.lineno - 1] = line[:node.value.col_offset] + repr(type(original)(counts)) + line[node.value.end_col_offset:]
            saw_days = True
    if not saw_reps or not saw_days:
        raise ValueError('Extension did not bind both registered constants')
    return ''.join(lines)


def fixture():
    src = 'N_REP = 12\nDIARY_DAYS = (7, 14, 30)\n'
    result = extended(src)
    if 'N_REP = 100' not in result or '(7, 14, 21, 30, 45, 90)' not in result:
        raise ValueError('Constructed extension did not preserve/add the registered counts')
    return {'constructed_only': True, 'cases': ['replicate count', 'original and new day counts']}


def run(unit, directory, mode):
    if mode != 'execute':
        raise ValueError(mode)
    if unit in EXTENSIONS:
        name = EXTENSIONS[unit]
        work = directory / 'extension'
        shutil.copytree(bundle.BASE, work)
        script = work / ('pf_' + name + '.py')
        script.write_text(extended(script.read_text('utf8')), encoding='utf8')
        table = work / ('pf_' + name + '.txt')
        table.unlink()  # private copy of the reference table; require fresh output
        subprocess.run([sys.executable, '-B', str(script)], cwd=work, check=True)
        if not table.stat().st_size:
            raise ValueError('Empty extension table')
        dest = directory / table.name
        shutil.copyfile(table, dest)
        freeze(directory / 'REPLAY.json', {'extension': name, 'files': {dest.name: filehash(dest)}})
        return
    files = {}
    for name in REPLAYS[unit]:
        table = directory / ('pf_' + name + '.txt')
        command = [sys.executable, '-B', str(bundle.BASE / 'tools39/replay.py'), name,
                   '--bundle', str(bundle.BASE), '--keep', str(table)]
        result = subprocess.run(command, capture_output=True, text=True)
        evidence = directory / (name + '.log')
        evidence.write_text(result.stdout + result.stderr, encoding='utf8')
        if result.returncode:
            raise RuntimeError(f'{name} replay exit {result.returncode}. See {evidence.name}')
        files[table.name] = filehash(table)
        files[evidence.name] = filehash(evidence)
    freeze(directory / 'REPLAY.json', dict(worlds=list(REPLAYS[unit]), files=files))


def check(unit, directory):
    result = read(directory / 'REPLAY.json')
    if not result['files'] or any(filehash(directory / name) != digest for name, digest in result['files'].items()):
        raise ValueError('Replay evidence changed')
    return {'REPLAY.json': filehash(directory / 'REPLAY.json'), **result['files']}
