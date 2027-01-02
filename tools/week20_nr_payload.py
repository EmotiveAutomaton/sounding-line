"""W-side whitelist for the existing owner's post-handoff Spark admission.

Preparation never sends files. Keep the work tree, the C3 allocation and all
workstation receipts out of both package directories.
"""
import hashlib
import json
import sys

from runners.stage14.common import canonical
from tools import week20_nr_handoff as gate

need, split = gate.need, gate.split
BASE, NR = 'geometry-r1', 'geometry-r1-nr'


def bundle(proof):
    need(proof['jobs'] and proof['jobs'] == [k for k in gate.POSSIBLE if k in proof['jobs']]
         and proof['launched'] is proof['human_fold'] is proof['release'] is False,
         'No valid B complement')
    # Never follow a name from a receipt or copy a directory. The real W
    # directory contains ALLOCATION.json and the review of the private jobs.
    paths = {
        BASE: {'TICKET.json': split.nr.WORK/'TICKET.json',
               'week20_depth.py': split.HERE/'week20_depth.py',
               'week20_geometry.py': split.HERE/'week20_geometry.py',
               'week20_spark.py': split.HERE/'week20_spark.py'},
        NR: {'PLAN.json': split.nr.CONTROL/'PLAN.json',
             'week21_acoustic_queue.py': split.RUNNER,
             'week21_shards.py': split.HERE/'week21_shards.py'},
    }
    need(all(p.is_file() and not p.is_symlink() and not p.parent.is_symlink()
             for files in paths.values() for p in files.values()), 'Nonregular payload')
    data = {key:{name:p.read_bytes() for name,p in files.items()} for key,files in paths.items()}
    need(hashes(data) == proof['files'], 'File set or digest changed')
    # Check the serialized ticket against the freshly rederived object. A
    # duplicate JSON key must never hide an additional field.
    ticket = split.proposal()
    need(ticket['jobs'] == proof['jobs'] and split.checked_plan(ticket) == proof['files'][NR]['PLAN.json']
         and set(ticket['prefixes']) == set(proof['jobs']), 'Unapproved jobs')
    plan = split.remote.plan(proof['files'][BASE]['TICKET.json'], split.RUNNER_SHA)
    for contents, obj in ((data[BASE]['TICKET.json'], ticket), (data[NR]['PLAN.json'], plan)):
        need(contents == (canonical(obj) + '\n').encode(), 'Noncanonical bytes')
    return data


def hashes(data):
    return {key:{name:hashlib.sha256(raw).hexdigest() for name,raw in files.items()}
            for key,files in data.items()}


def materialize(root, data):
    """Create once. A check on repeat never overwrites or adopts partial output."""
    if not root.exists():
        root.mkdir()
        for key, files in data.items():
            folder = root/key
            folder.mkdir()
            for name, raw in files.items():
                with (folder/name).open('xb') as stream:
                    stream.write(raw)
    for folder, expected in [(root, data), *((root/key, files) for key,files in data.items())]:
        need(not folder.is_symlink() and not folder.is_junction()
             and set(p.name for p in folder.iterdir()) == set(expected), 'Package scope')
    for key, files in data.items():
        for name, raw in files.items():
            path = root/key/name
            need(not path.is_symlink() and path.is_file() and path.stat().st_nlink == 1
                 and path.read_bytes() == raw, 'Package drift')


def prepare():
    proof = gate.verify()
    data = bundle(proof)
    materialize(gate.OUT/'payload', data)
    return dict(jobs=proof['jobs'], files=hashes(data), transferred=False, launched=False)


if __name__ == '__main__':
    need(sys.argv[1:] == ['prepare'], 'Operation')
    print(json.dumps(prepare(), indent=2))
