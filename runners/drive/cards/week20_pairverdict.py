"""Paired DICES instrument inventory after both complete implementations.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, item and shared context variation can inflate recurrence.
A null count above ten or planted recovery below 170 at .25 holds the arm.
Under the alternative, sparse assignment or a reversed key can erase a planted
recurrence. Shared items must not count twice. A rival plant can mimic selectivity.
Verdict bands per arm, exhaustive:
A missing or invalid world or failed replay holds the measurement. Excess
null calls, nonmonotone recovery or insufficient power block qualification.
Cross-response withholds specificity even with detection. A clean bank is
synthetic instrument evidence only. Never authorize a human fold or release.
"""
import numpy as np
from . import week20_pairs as model
from . import week20_paircheck as replay
from . import week20_run as runner
from .week20_source import need,sha,LOCAL,completed,read

FILES = replay.FILES + ['week20_paircheck.py']
HUMAN = False
PEAK = 1


def stage(phase):
    need(phase in ('screen','depth'),'Depth')
    tickets = {}
    for batch in (['screen'] if phase=='screen' else ['screen','depth']):
        for i in range(5):
            args = [batch,str(i)]
            tag = 'paircheck-'+batch+'-'+str(i)
            rec = read(LOCAL/tag/'REVIEW.json')
            result = completed(tag)
            parent = 'pairs-'+batch+'-'+str(i)
            need(result['verified'] and result['max_gap']<1.e-8 and not result['human_fold']
                 and not result['release'] and result['parent']==parent
                 and result['terminal']==sha(LOCAL/parent/'BLOCK_DONE.json')
                 and rec['parameters']=={k:result[k] for k in ('parent','terminal','modes','ids')}
                 and rec['module']=='paircheck' and rec['args']==args
                 and rec['pins']==runner.pins(replay) and result['registration']==model.SEAL,
                 'Unverified replay')
            modes,ids,prefix = model.plan(args)
            initial = completed(parent)
            need(modes==initial['modes']==result['modes'] and result['ids']==ids
                 and initial['registration']==model.SEAL and initial['prefix']==prefix
                 and initial['panels']==len(ids)==len(initial['files']), 'Unpaired prefix')
            tickets[tag]=sha(LOCAL/tag/'BLOCK_DONE.json')
    return tickets


def review(args):
    phase, = args
    return dict(registration=model.SEAL,phase=phase,terminals=stage(phase))


def evaluate(x):
    n = len(x)
    out = model.counts(x)
    vote = x[:,:,3]
    need(np.isfinite(x).all() and np.all((vote==-1)==(x[:,:,1]==0.))
         and (x[:,:,1]>=0.).all() and ((x[:,:,2]>0.)&(x[:,:,2]<=1.)).all(),'Numerical record')
    recon = (x[:,:,0] > 1.96*x[:,:,1]) & (x[:,:,2]<=.05)
    need(np.array_equal(recon,vote==1),'Call mismatch')
    hits = [sum(u) for u in zip(*recon.tolist())]
    good = bool(np.all(vote>=0) and hits[0]<=n//20 and hits[1]<=n//20
                and sum(hits[:2])<=n*9//100 and hits[2]<=hits[3]<=hits[4] and hits[3]>=n*85//100)
    spec = good and max(hits[5:])<=n//20 and sum(hits[5:])<=n*9//100
    need(out['calls']==hits and out['detection']==good and out['specificity']==spec,'Gate mismatch')
    return out


def fixture():
    for n in (200,1000,2000):
        x = np.zeros((n,7,4))
        x[:,:,1] = 1.
        x[:,:,2] = .05
        for j,k in enumerate([10,8,130,170,198,8,10]):
            x[:k*(n//200),j,0] = 2.
            x[:k*(n//200),j,3] = 1.
        need(evaluate(x)['specificity'],'Exact boundary')
        x[0,3,0] = 1.96
        x[0,3,3] = 0.
        need(not evaluate(x)['detection'],'Low power')
    return True


def execute(d,rec):
    phase = rec['parameters']['phase']
    modes = model.plan([phase,'0'])[0]
    audits = {}
    max_gap = 0.
    for tag in sorted(rec['parameters']['terminals']):
        check = completed(tag)
        max_gap = max(max_gap,check['max_gap'])
        parent = check['parent']
        hashes = completed(parent)['files']
        for i in check['ids']:
            need(i not in audits,'Double count')
            values = replay.load(parent,i,check['modes'],hashes)
            audits[i] = dict(zip(check['modes'],values))
    depth = 200 if phase=='screen' else 2000
    need(sorted(audits)==list(range(depth)),'Incomplete inventory')
    gates = {}
    for n in ([200] if phase=='screen' else [200,1000,2000]):
        gates[str(n)] = {model.MODES[j]:evaluate(np.array([audits[i][j] for i in range(n)]))
                         for j in (range(3) if n==200 else modes)}
    if phase=='depth':
        need(gates['200']==completed('pairs-verified-screen')['gates']['200'],'Changed prefix')
    return dict(registration=model.SEAL,phase=phase,panels=depth,verified=True,gates=gates,
                max_gap=max_gap,release=False,human_fold=False)
