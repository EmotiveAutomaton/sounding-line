"""Reconcile observed CPU time across interrupted attempts and the verified join."""
from runners.drive.cards import week17_rejoin as op
from runners.drive.cards.week15 import require
from runners.stage14.common import read, filehash


def breakdown(join):
    require(join==op.terminal(op.UNIT) and join!=op.OLD, 'Require authenticated join')
    incident,_ = op.source()
    contributing = {op.OLD:incident['prefix']}
    for unit in op.PARTS:
        d = op.terminal(unit)
        contributing[d] = read(d/'CHECKS.json')['files']
    provenance = {}
    costs = {}
    for d,files in contributing.items():
        costs[d.name] = read(d/'COST.json')['cpu_seconds']
        for f,h in files.items():
            require(f not in provenance and filehash(d/f)==h and read(join/f)['source_sha256']==h,
                    'Missing, changed or duplicate charge source')
            provenance[f] = h
    require(set(provenance)==set(read(join/'CHECKS.json')['files'])==set(map(op.name,op.GRID)),
            'Incomplete cost ledger')
    costs[join.name] = read(join/'COST.json')['cpu_seconds']
    return dict(cpu_seconds=sum(costs.values()),attempt_cpu_seconds=costs,final_total_known=False,
                measurement='Lower bound. The original worker has only a last sample. The five partitions and join have final job receipts.')
