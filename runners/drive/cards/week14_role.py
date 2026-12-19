"""Paired role association with a reverse order contrast."""
from pathlib import Path
import numpy as np
from .week14 import report,require,DESIGN
from . import week14_diary as parent
ih=parent.ih
def inputs(u):return {**parent.inputs(u),Path(parent.__file__):None,DESIGN/'DEPTH.md':None}

def fixture(u):
    ih.clock.fixture()
    return dict(same_day=True)

def run(u,d):
    cols=['int_angry','status_criticised','status_respected','comfort']
    f=ih.sequence('0057',ih.KINDS+cols)
    f['created']=f.created_esm.map(ih.clock.clock.seconds)
    f['role']=f[ih.KINDS].bfill(axis=1).iloc[:,0]
    p=ih.paired(f,['created','answered','role',*cols])
    ih.check_prior(p)
    use=p.dropna()
    use=use[use.b_created>use.a_answered]
    same=use.a_role.eq(use.b_role).to_numpy(float)
    gap=np.log1p((use.b_created-use.a_answered).to_numpy()/60)
    rows=[['Complete nonoverlapping pairs',len(use),'pairs'],['Contributors',int(use.id.nunique()),'people'],['Excluded from adjacency',len(p)-len(use),'pairs']]
    for a,b,tag in [('a_','b_','Forward'),('b_','a_','Reverse')]:
        anger,crit,respect,comfort=[use[a+k].to_numpy(float) for k in cols]
        y,current,z,w=[use[b+k].to_numpy(float) for k in cols]
        ok=(anger>3.5)&(crit>3.5)
        design=np.column_stack([np.ones(len(y)),anger,crit,respect,comfort,current,z,w,gap,same,z*same,w*same])
        for sub,label in [(np.ones(len(y),bool),'all'),(ok,'elevated')]:
            rows.append([tag+' '+label+' pairs',int(sub.sum()),'pairs'])
            if min(sum(sub&(same==j)) for j in (0,1))<11 or np.linalg.matrix_rank(design[sub])<design.shape[1]:continue
            co=np.linalg.lstsq(design[sub],y[sub],rcond=None)[0]
            for term,beta in zip(('respect','comfort'),co[-2:]):rows.append([tag+' '+label+' '+term+' slope difference',float(beta),'anger units per rating step'])
    return report('Does the later respect association differ when the same partner role recurs?', 'OpenESM 0057. Same-day adjacent interaction reports with complete role and rating pairs.',
        'OLS of anger on prior and current appraisals, previous anger, log gap, same role and interactions with respect and comfort. Report later same-role minus different-role slopes and a reversed-time comparison. Elevated requires both prior anger and criticism above 3.5.',rows,
        'Concurrent report associations only. The same category need not mean the same person. Uncertainty, selection, regression to the mean and measurement spillover remain open.')
