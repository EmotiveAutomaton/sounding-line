"""Split signs on the two leads with estimable contrasts.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null sign stability is not assured.
Under the alternative a stable advantage should have the same sign in both halves.
The failure direction of sharing test units is inflated agreement.
Verdict bands per arm, exhaustive: stop on broken pins, withhold cells
below eleven contributors, otherwise descriptions only.
"""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from .week15 import require, report, rng, result, completed, DESIGN
from . import week15_bind as b

import hashlib
from . import week15_mediate as med,week15_stack as stack

def inputs(u):
    module=med if u.startswith('PARETO') else stack
    return {**module.inputs(u),Path(module.__file__):None,Path(__file__).with_name('week10_hlf2.py'):None,DESIGN/'HALVES.md':None}

def half(x):
    return hashlib.sha256(str(int(x)).encode("ascii")).digest()[0] % 2

def fixture(u):
    import os
    require(os.environ['CUDA_VISIBLE_DEVICES']=='' and os.environ['OMP_NUM_THREADS']=='1','Profile')
    require(all(half(j)==hashlib.sha256(str(j).encode('ascii')).digest()[0]%2 for j in range(50)),'Changed split')
    (med if u.startswith('PARETO') else stack).fixture(u)
    return dict(hlf2=True,original=True)

def run(u,d):
    side=int(u.endswith('-B'))
    if u.startswith('PARETO'):
        data=med.pa.records()
        keep=np.array([half(r['dialogue_id'])==side for r in data])
        x,y,folds,p,ok,base,pay=med.layout()
        ok=ok[keep]
        n=int(ok.sum())
        require(n>=11,'Support')
        z=med.predict(x[-1][np.repeat(keep,2)],y[np.repeat(keep,2)],folds[keep])
        own=p[keep][ok]
        proposed=pay[keep][np.arange(sum(keep)),med.propose(z,base)][ok]
        delta=(proposed-own).sum(1).mean()
        label='agreed dialogues'
        sample=med.pa.SAMPLE
        method='Hash the dialogue ID. Refit within this half with the original target-key folds. Use the pre-offer proposed sum less agreement.'
        limit='Repeat negotiators can appear across dialogue halves. The original control failed. Splitting cannot restore eligibility.'
    else:
        k=result(b.S)['k']
        all_rows=stack.profiles(k,5 if k==4 else 3)
        # Canonical integer ranks allow the historical integer hash on site-scoped strings.
        stable={v:i for i,v in enumerate(sorted({(v[1],v[0]) for v in all_rows}))}
        selected=[v for v in all_rows if half(stable[v[1],v[0]])==side]
        n=len(selected)
        require(n>=11 and len(stable)==len(all_rows),'Support')
        s,f,a,y=stack.aggregate(selected)
        delta=stack.score(stack.counts(a),y,s,f)
        label='site editors'
        sample=b.SITES
        method='Hash the zero-based sorted rank of the site and editor token. Match within editor as before. Refit the prompted minus routine gain using only editors from this half.'
        limit='A split reduces precision. This sign does not change the full-sample decision.'
    return report('What sign does the registered difference have in half '+u[-1]+'?',sample,
        'Use parity of the first SHA-256 byte on the decimal integer, as in Week 10. '+method,
        [['Support',n,label],['Sign',int(np.sign(delta)),'signed direction']],limit)
