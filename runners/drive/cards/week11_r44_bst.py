"""Audit the published BST inputs and replay both Experiment 1 support arms in scratch."""
import csv
from pathlib import Path
import subprocess
import sys
from runners.stage14.common import read, filehash
from .week11_income_gear import REPO

SOURCE = 'Baker, Saxe and Tenenbaum (2009), digitized reference markers and Experiment 1 stimuli'
REF = REPO/'results/bst2009_reference'
RUNNER = REPO/'runners/run_bst_gridworld.py'
SAVED = REPO/'results/bst_gridworld'


def pins(unit):
    files = [RUNNER, REF/'fig3_stimuli_canon.json', REF/'README.md', *REF.glob('SL_BST2009*.csv'),
             SAVED/'exp1_v2_marked.json', SAVED/'exp1_v2_all.json']
    assert len(files) == 8 and '99' in (REF/'README.md').read_text(encoding='utf8') + RUNNER.read_text(encoding='utf8')
    return {p:filehash(p) for p in files}


def bind(unit, directory):
    cells = {}
    for i in (1,2,3):
        path, = REF.glob(f'SL_BST2009_exp{i}_*.csv')
        with path.open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
        cells[f'experiment_{i}'] = dict(rows=len(rows), columns={c:sum(bool(r[c].strip()) for r in rows)
                                        for c in rows[0] if c.startswith(('human','M','H_'))})
    target = directory/'exp1-replay.json'
    with (directory/'exp1.log').open('xb') as log:
        subprocess.run([sys.executable,'-B',str(RUNNER),'--arm','both','--out',str(target.resolve())],
                       check=True,stdout=log,stderr=subprocess.STDOUT,cwd=REPO)
    replay = read(target)
    for arm in ['marked','all']:
        saved = read(SAVED/f'exp1_v2_{arm}.json')
        cells[arm] = dict(same_output=replay['arms'][arm]==saved['arms'][arm],
                          stimuli=replay['n_stimuli'], correlations=replay['arms'][arm]['bestfit_r'])
    # Scope is the research tree and the named reference holdings, not unrelated PDFs.
    candidates = []
    for base in (REF, SAVED, REPO/'docs', REPO.parent/'reference', REPO/'.agent-state/drive-20261209'):
        for p in base.rglob('*'):
            if p.suffix.lower() in ('.pdf','.svg','.png','.json') and any(
                    t in p.name.lower() for t in ('fig6','fig7','fig9','baker','bst2009','inverse_planning')):
                candidates.append(p.name)
    cells['candidate_files'] = sorted(set(candidates))
    return dict(decision='Check candidate figures' if candidates else 'No Experiment 2 or 3 stimulus figures in the checked holdings',
                cells=cells, limit='Experiment 1 fixes its stimulus set, judgment points and at most one subgoal. Scatter plots alone do not recover paths.')
