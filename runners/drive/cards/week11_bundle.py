"""Use the curator's exact Week 11 bundle on this host. No source data are read."""
import hashlib
import importlib
from pathlib import Path, PurePosixPath
import sys
from zipfile import ZipFile

from . import week11_gear as gear
from runners.stage14.common import filehash

BASE = gear.REPO / '.agent-state/drive-20261209/week11/bundle'


def materialize():
    if filehash(gear.BUNDLE) != gear.BUNDLE_SHA256:
        raise ValueError('Week 11 bundle pin differs')
    pins = {}
    with ZipFile(gear.BUNDLE) as archive:
        for member in archive.infolist():
            if member.is_dir():
                continue
            name = PurePosixPath(member.filename)
            if name.parts[0] != gear.BUNDLE.stem or '..' in name.parts:
                raise ValueError('Unexpected bundle member')
            dest = BASE.joinpath(*name.parts[1:])
            if not dest.resolve().is_relative_to(BASE.resolve()):
                raise ValueError('Bundle member escapes extraction root')
            payload = archive.read(member)
            digest = hashlib.sha256(payload).hexdigest()
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open('xb') as out:
                    out.write(payload)
            if dest in pins or filehash(dest) != digest:
                raise ValueError('Duplicate or changed operator bundle member')
            pins[dest] = digest
    actual = {p for p in BASE.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    if actual != set(pins):
        raise ValueError('Unregistered file in operator bundle')
    return pins


def operator(name):
    # The imports use the bundle's original sibling-module layout.
    for path in [BASE, BASE / 'ops']:
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))
    target = BASE / 'ops' / ('op_' + name + '.py')
    if not name.isidentifier() or target not in materialize():
        raise ValueError('Unregistered operator')
    mod = importlib.import_module('op_' + name)
    if Path(mod.__file__).resolve() != BASE / 'ops' / ('op_' + name + '.py'):
        raise ValueError('Unexpected operator import')
    return mod
