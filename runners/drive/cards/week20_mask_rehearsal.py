"""MY · W-only structural rehearsal on observed support and fabricated values.

DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, a held-side mutation leaves training unchanged. Under the
alternative, a broken grouping or a swapped sequence must be detected.
Crossed leakage can inflate a fit. Collapsing short clips can erase it.
Verdict bands per arm, exhaustive:
Exact group coverage, absolute errors below 1e-8, finite full-grid output
and training invariance are required. Otherwise halt the dependent route
for review. No human features, bank calls, eligibility or scientific score.
"""
import time
import numpy as np
from . import week20_acoustic as voice
from . import week20_geometry as g
from .week20_gate import STAGE, LOCAL, admissible, completed, controls, need, read, sha, tick

FILES = voice.FILES + ['week20_acoustic.py', 'week20_wave_audit.py',
                       '../../../docs/design/stage-15/week20/MASK_REHEARSAL.md',
                       '../../../docs/design/stage-15/week20/WAVE_AUDIT.md',
                       '../../../results/phase_2_4_stage_15/WEEK20/WAVE_INPUT_AUDIT.json']
HUMAN = False
PEAK = 4


def review(args):
    k, = args
    need(k in ('c3', 'c3b', 'ravdess', 'crema'), 'W masks only')
    check = read(STAGE/'WAVE_INPUT_AUDIT.json')
    row = check['sources'][k]
    tag = row['attempt']
    v = completed(tag)
    m = completed('islands-'+k)
    need(check['verified'] and v['verified'] and not v['human_fold'] and not v['labels']
         and v['source'] == m['source'] == k and row['terminal'] == sha(LOCAL/tag/'BLOCK_DONE.json')
         and m['joint_history'] and m['all_speakers'] and not m['human_fold']
         and m['mask'] == sha(LOCAL/('islands-'+k)/'work/support.npz'), 'Independent support')
    return dict(bind=admissible(k), mask=m['mask'], support=row['terminal'])


def segments(x, clips):
    # Unpruned minimization. Score explicit residuals for all contiguous
    # segments, then backtrack in the production traversal order per clip.
    boundary = np.r_[0, np.flatnonzero(clips[1:] != clips[:-1])+1, len(x)]
    result = []
    for i,j in zip(boundary,boundary[1:]):
        z = x[i:j].copy()
        z /= np.sqrt(np.einsum('ij,ij->i',z,z))[:,None]
        best, previous = [-.85], [0]
        for end in range(1,len(z)+1):
            options = []
            for start in range(end):
                t = z[start:end]
                options.append(best[start]+.85+np.sum((t-t.mean(axis=0))**2))
            a = int(np.argmin(options))
            previous.append(a)
            best.append(options[a])
        end = len(z)
        while end:
            a = previous[end]
            result.append(z[a:end].mean(axis=0))
            end = a
    return np.array(result)


def views(x, clips):
    need(np.all(np.diff(clips)>=0), 'Clip order')
    a,b = g.features(x,clips)
    start = np.r_[0, np.flatnonzero(np.diff(clips))+1]
    mean = np.add.reduceat(x,start,axis=0)/np.diff(np.r_[start,len(x)])[:,None]
    picks = [i+np.argmax(np.sum(x[i:j]**2,axis=1)) for i,j in zip(start,np.r_[start[1:],len(x)])]
    need(np.max(abs(a-mean))<1e-8 and np.max(abs(b-x[picks]))<1e-8, 'Clip pooling')
    p = g.pieces(x,clips)
    q = segments(x,clips)
    need(p.shape==q.shape and np.max(abs(p-q))<1e-8, 'Segmentation discrepancy')


def fixture():
    x = np.eye(16)[[0,0,1,1,2,3,4,4]]
    clips = np.array([1,1,1,1,3,4,6,6])
    views(x,clips)
    need(np.array_equal(segments(x,clips),np.eye(16)[[1,0,2,3,4]]), 'Short clips')
    try:
        views(x,clips[::-1])
    except ValueError:
        pass
    else:
        raise ValueError('Failed to detect swapped clips')
    return bool(controls() and g.fixture())


def execute(d,rec):
    k, = rec['args']
    f = LOCAL/('islands-'+k)/'work/support.npz'
    need(sha(f)==rec['parameters']['mask'], 'Mask changed')
    with np.load(f,allow_pickle=False) as r:
        need(set(r.files)=={'group','script','counts'}, 'Unexpected keys')
        c = np.repeat(np.arange(len(r['counts'])),r['counts'])
        a,s = r['group'][c],r['script'][c]
    # No waveform, label file, or human feature matrix is loaded.
    rng = g.stream('W-mask-only-qualification',k)
    z = rng.normal(size=(len(a),3))
    z = np.c_[z,z[:,1]-z[:,0],np.eye(g.SIZES[k][1])[s]]
    x = rng.normal(size=(len(a),16)) + z @ rng.normal(size=(z.shape[1],16))
    parts, mask = voice.crossed(k,x,z,a,s,c)
    need(mask.all(), 'Omitted actor')
    tick(d,'independent variable-length segmentation',0)
    views(x,c)
    for j,(tr,te) in enumerate(parts):
        l,r = g.internal(a[tr],s[tr])
        for train,held in ((tr,te),(np.flatnonzero(tr)[l],np.flatnonzero(tr)[r])):
            need(not set(c[train]) & set(c[held]) and not set(a[train]) & set(a[held]), 'Shared actor')
            if len(set(s[train])|set(s[held]))>1:
                need(not set(s[train]) & set(s[held]), 'Shared script')
            y,v = g.erase(x[train],z[train],x[held],z[held])
            alt,_ = g.erase(x[train],z[train],17-x[held],9+z[held])
            need(np.array_equal(y,alt) and np.isfinite(v).all(), 'Held influence')
            design = np.column_stack((np.ones(len(train) if train.dtype!=bool else int(train.sum())),z[train]))
            need(np.max(abs(design.T @ y))/len(y)<1e-8, 'Residual leakage')
            checks = rng.normal(size=len(v))
            ref = [checks[a[held]==i].mean() for i in sorted(set(a[held]))]
            need(np.max(abs(g.burden(checks,0.,a[held])-ref))<1e-8, 'Unequal speaker weight')
        tick(d,'inner and outer support',j+1)
    # Worst held workload by row count, with earliest split breaking a tie.
    i = max(range(len(parts)),key=lambda j:int(parts[j][1].sum()))
    tr,te = parts[i]
    steps = []
    def progress(j):
        steps.append(j)
        tick(d,'largest held split, constructed inputs',j)
    begin = time.process_time()
    row = g.runfold(k,x,z,a,s,c,tr,te,g.stream('W-mask-only-grid',k),progress)
    elapsed = time.process_time()-begin
    need(steps==list(range(1,25)) and row['method'] in g.METHODS and row['order'] in g.RANKS
         and row['rank'] in (3,4) and np.isfinite(row['loggain']).all() and len(row['loggain'])==te.sum()
         and np.array_equal(row['actors'],np.unique(a[te])) and np.isfinite(row['actor_void']).all()
         and 0<=row['stable']<=row['order'] and 0<=row['corner']<=1.000001
         and 0<=row['corner_tail']<=1 and np.isfinite([row['void'],row['change']]).all(), 'Grid')
    return dict(source=k,human_fold=False,release=False,panels=0,verified=True,
                split_checks=len(parts),nested_checks=len(parts),grid_checks=1,
                methods=len(steps),orders=len(g.RANKS),grid_cpu_seconds=elapsed)
