"""Load the reviewed Round 40 operators from their own immutable extraction."""
import hashlib
import importlib.util
import os
from pathlib import Path, PurePosixPath
from tempfile import NamedTemporaryFile
from zipfile import ZipFile

from runners.stage14.common import filehash
from . import week9_gear as gear

BASE = gear.REPO / '.agent-state/drive-20261129/week9/bundle-r40'
OPERATORS = ('carry_forms', 'diary_forms', 'two_items', 'overnight', 'topics', 'friends')


def materialize():
    if filehash(gear.SECOND_BUNDLE) != gear.SECOND_BUNDLE_SHA256:
        raise ValueError('Round 40 bundle differs from the reviewed source')
    pins = {}
    with ZipFile(gear.SECOND_BUNDLE) as archive:
        for member in archive.infolist():
            name = PurePosixPath(member.filename)
            if not name.parts or name.parts[0] != gear.SECOND_BUNDLE.stem or '..' in name.parts:
                raise ValueError('Unexpected Round 40 archive path')
            if member.is_dir():
                continue
            path = BASE.joinpath(*name.parts[1:])
            if not path.resolve().is_relative_to(BASE.resolve()) or path in pins:
                raise ValueError('Duplicate or invalid Round 40 member')
            payload = archive.read(member)
            pins[path] = hashlib.sha256(payload).hexdigest()
            if not path.exists():
                path.parent.mkdir(exist_ok=True, parents=True)
                # Publish a complete member atomically. Concurrent reviews can see it.
                with NamedTemporaryFile(dir=BASE.parent, delete=False) as tmp:
                    tmp.write(payload)
                try:
                    try:
                        os.rename(tmp.name, path)
                    except FileExistsError:
                        pass
                finally:
                    Path(tmp.name).unlink(missing_ok=True)
            if filehash(path) != pins[path]:
                raise ValueError('Changed extracted file: ' + path.name)
    if {p for p in BASE.rglob('*') if p.is_file()} != pins.keys():
        raise ValueError('Unexpected file in the Round 40 extraction')
    return pins


def operator(name):
    if name not in OPERATORS:
        raise ValueError('Unknown Round 40 operator')
    path = BASE / 'ops' / ('op_' + name + '.py')
    spec = importlib.util.spec_from_file_location('r40_op_' + name, path)
    module = importlib.util.module_from_spec(spec)
    # Loading source directly avoids writing bytecode into the pinned extraction.
    exec(compile(path.read_bytes(), str(path), 'exec'), module.__dict__)
    return module

