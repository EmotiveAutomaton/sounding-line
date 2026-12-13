"""Re-score saved personal and population forecasts with session covariates.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, the saved advantage disappears
when both forecasts account for session length, decision position and count.
Under the alternative, the personal forecast still has lower held-out loss.
Failure direction: fitting
the adjustments on a tested writer can give prediction skill a higher value.
Verdict bands per arm, exhaustive: a nonpositive upper bound is gone. With
no source-sized matched world any other interval is inconclusive.
"""
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp, softmax

from runners.stage14.common import read
from runners.drive import v2, statistics
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

PUBLIC=audit.STAGE/'DRIVE/V2.json'
D38=audit.ROOT.parent/'drive-wave-20261017-w1/D38-canonical'


def adjust(probs,covars,y,test):
    train=~test
    sd=covars[train].std(axis=0)
    x=(covars-covars[train].mean(axis=0))/np.where(sd>0,sd,1.)
    # Preserve structural zero probabilities in the frozen forecast.
    with np.errstate(divide='ignore'):offset=np.log(probs)
    if not np.isfinite(offset[train][np.arange(train.sum()),y[train]]).all():
        raise ValueError('A realized training action has zero frozen probability')
    classes=probs.shape[1]
    def objective(coefs):
        w=coefs.reshape(x.shape[1],classes)
        logits=x[train]@w+offset[train]
        loss=(logsumexp(logits,axis=1)-logits[np.arange(train.sum()),y[train]]).sum()+.5*np.sum(w*w)
        residual=softmax(logits,axis=1)-np.eye(classes)[y[train]]
        return loss,(x[train].T@residual+w).ravel()
    opt=minimize(objective,np.zeros(x.shape[1]*classes),jac=True,method='L-BFGS-B')
    if not opt.success:raise ValueError('Conditional forecast adjustment did not converge')
    return softmax(x[test]@opt.x.reshape(x.shape[1],classes)+offset[test],axis=1)


def design():
    terminal=v2.ROOT/'COMPLETE.json'; survey=v2.PHASE/'PREDICTIONS.json'
    donor=read(D38/'PLAN.json'); sessions=Path(donor['inputs']['sessions'])
    pins={terminal:read(PUBLIC)['terminal_sha256'],v2.ROOT/'SUMMARY.json':read(terminal)['outputs']['SUMMARY.json'],
          survey:read(v2.PHASE/'COMPLETE.json')['outputs'][survey.name],sessions:donor['pins'][str(sessions)]}
    prob=np.tile([.25,.75],(12,1)); tests=np.arange(12)>=8
    check=adjust(prob,np.ones((12,3)),np.arange(12)%2,tests)
    if not np.allclose(check,prob[tests]):raise ValueError('Constant controls changed the frozen predictions')
    return dict(source='Phase 0 frozen personal and population forecasts and keyed CoAuthor session clocks',
                operations=['execute'],cap=900,peak=1.1,requires=['TAUD-class','TAUD-SL-PMAP-rhythm'],
                inputs=[Path(__file__),Path(v2.__file__),Path(statistics.__file__),PUBLIC,D38/'PLAN.json',*pins],expected=pins)


def run(unit,directory):
    records=read(v2.PHASE/'PREDICTIONS.json')
    y=np.array([v2.ACTIONS.index(r['truth']) for r in records]); group=np.array([r['writer'] for r in records])
    features={}
    for session in read(read(D38/'PLAN.json')['inputs']['sessions']):
        rows=session['rows']
        if not rows:continue
        length=(session['end_at']-rows[0]['session_time'])/1000
        if length<0:raise ValueError('Session clock goes backwards')
        for i,r in enumerate(sorted(rows,key=lambda x:x['decision_index'])):
            if r['key'] in features:raise ValueError('Duplicate decision key')
            features[r['key']]=(length,(i+1)/len(rows),len(rows))
    x=np.array([features[r['key']] for r in records]);x[:,[0,2]]=np.log1p(x[:,[0,2]])
    folds=np.array([int.from_bytes(sha256(('V2-control-'+v).encode()).digest()[:8],'big')%5 for v in group])
    raw={};controlled={}
    for label in ('B-pop','B-writer'):
        p=np.array([r['probabilities'][label] for r in records]);pred=np.empty_like(p)
        for i in range(5):
            test=folds==i
            if not test.any():raise ValueError('Empty held-out writer fold')
            pred[test]=adjust(p,x,y,test)
        raw[label]=statistics.half_brier(p,y);controlled[label]=statistics.half_brier(pred,y)
    original=read(v2.ROOT/'SUMMARY.json')['curve']['phase0/B-writer']['gain_over_reference']
    if not np.isclose(np.mean(raw['B-pop']-raw['B-writer']),original['estimate'],atol=1e-12,rtol=0):
        raise ValueError('Saved personal versus population forecast score differs')
    new=statistics.cluster_interval(controlled['B-pop']-controlled['B-writer'],group)
    worlds.summary(directory,unit,people=new['clusters'],decisions=len(y),
        original=dict(effect=original['estimate'],ci95=original['interval95']),
        adjusted=dict(effect=new['estimate'],ci95=new['interval95']),
        reading='gone' if new['interval95'][1]<=0 else 'could not say',
        world='The two forecasts use the same covariates and held-out writers. No matched null world was verified.',
        limit='Full session length and count are known only after the last decision. The adjusted comparison is retrospective.')
