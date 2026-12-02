"""SHP5 on three measured needs. Only aggregate intervals leave the sealed job."""
import csv
import hashlib
from itertools import combinations

import numpy as np
from independent_release import Entry
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure, write_tables
from runners.drive.sealed.r48_forms import choose
import op_shape as op


TRAITS = ('NEOFAC_N', 'NEOFAC_E', 'NEOFAC_O', 'NEOFAC_A', 'NEOFAC_C')
SCORES = (*TRAITS, 'SelfEff_Unadj', 'MeanPurp_Unadj', 'Friendship_Unadj',
          'EmotSupp_Unadj', 'InstruSupp_Unadj', 'Loneliness_Unadj', 'PercReject_Unadj',
          'PercHostil_Unadj', 'Strength_Unadj', 'Endurance_Unadj', 'PSQI_Score', 'LifeSatisf_Unadj')


def project(raw, draws):
    z = raw.copy()
    z[:, [0, 10, 11, 12, 15]] *= -1
    # Competence, Meaning, Belonging, body, general feeling and the five traits.
    groups = [[5], [6], list(range(7, 13)), [13, 14, 15], [16]]
    values = np.column_stack([*(op._zmean(z, g) for g in groups), z[:, :5]])
    weights, _ = op._cluster_counts(np.arange(len(z)), draws, np.random.default_rng(0))
    ranks = op._spearman_stack(values, np.vstack([np.ones(len(z)), weights]))
    estimates = {}
    for i, j in combinations(range(5), 2):
        estimates[100 + 10*i + j] = ranks[:, i, j]
    for i, mapped in enumerate((2, 4, 3)):  # O, C and A
        traits = list(range(5, 10))
        partials = np.column_stack([op._partial_stack(ranks, [i,t,*[s for s in traits if s!=t]]) for t in traits])
        base = 200 + 10*i
        for j in range(5):
            estimates[base+j] = partials[:,j]
        for offset, j, rivals in [(5,mapped,[k for k in range(5) if k!=mapped]),
                                  (6,0,[1,2,3,4]), (7,mapped,[k for k in range(1,5) if k!=mapped])]:
            estimates[base+offset] = partials[:,j] - partials[:,rivals].max(axis=1)
    return {code: op._q(series) for code,series in estimates.items()}


def run(root, out, config):
    path = root/config['file']
    if hashlib.sha256(path.read_bytes()).hexdigest() != config['sha256']:
        raise SealedFailure(14, 'Source receipt differs')
    population, people, rows = set(), set(), []
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if any(reader.fieldnames.count(name)!=1 for name in ('Subject', *SCORES)):
            raise SealedFailure(14, 'Score binding differs')
        for row in reader:
            key = row['Subject'].strip()
            if not key or key in population:
                raise SealedFailure(14, 'Person key does not bind')
            population.add(key)
            tokens = [row[name].strip() for name in SCORES]
            if any(t in config['missing'] for t in tokens):
                continue
            values = [float(t) for t in tokens]
            if not np.isfinite(values).all():
                raise SealedFailure(14, 'Unbound nonfinite value')
            people.add(key)
            rows.append(values)
    if len(people)<11:
        raise SealedFailure(12, 'Insufficient roster')
    roster = frozenset(people)
    def table():
        estimates = project(np.asarray(rows), config['draws'])
        entries = {k: Entry(dict(measure=k, n=len(roster), estimate=q['estimate'],
                                 lower=q['ci_lo'], upper=q['ci_hi']), roster)
                   for k,q in estimates.items() if q is not None}
        def form(keys):
            return [(1,'shape',[entries[k] for k in keys])] if all(k in entries for k in keys) else []
        return choose(dict(fine=form(sorted(estimates)), coarse=form([205,215,225]),
                           summary=form([114])), population, [])
    result = table()
    if table()!=result:
        raise SealedFailure(14, 'Replay differs')
    write_tables(out, result)
