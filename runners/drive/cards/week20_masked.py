"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import pandas as pd
from pathlib import Path
from .week20_controls import *
from .week20_controls import fixture as basics
from .week20_source import entries,pin,gate
from . import week20_distant as instrument
FILES=instrument.FILES+['week20_distant.py','week20_trial_valid.py','../../../docs/design/stage-15/week20/WASH_READOUT.md']
HUMAN=True
PEAK=2
def verify(k):
    need(k in ('c1','urai'),'Source')
    tag='distant-'+k
    rec=completed(tag);d=LOCAL/tag
    need(rec['source']==k and rec['panels']==200 and rec['eligible'],'Calibration')
    rows=[]
    for j,hsh in enumerate(rec['chunks']):
        p=d/'work'/f'{j*10:04}.json'
        need(sha(p)==hsh,'Bad ledger')
        rows.extend(read(p))
    a,b,c,e,f=map(sum,zip(*rows))
    need(len(rows)==200 and max(a,b)<=10 and a+b<=18 and c<=e<=f and e>=185,'Recount')
    return sha(d/'BLOCK_DONE.json')
def authorize():
    return True if read(DESIGN/'BIND_VERIFIED.json')['eligible'] and basics() else False
def review(args):
    k,=args
    evidence=read(DESIGN/('WASH_KEYS.json' if k=='c1' else 'URAI_KEYS.json'))
    if k=='c1':
        v=completed('version-c1')
        need(v['eligible'] and v['whole'] and v['retained']==73200,'C1 treatment')
    need(k in evidence and evidence[k]['verified'] and evidence[k]['sign'] in [-1,1],'Provider evidence')
    need(completed('actual-c1-repair1' if k=='c1'else 'actual-urai')['passes_form'],'Parent')
    code=completed('schema-'+k)['schema']
    need(code['complete_choice']['correct']==[0.,1.] and code['missing_choice_feedback']==([-1.]if k=='c1'else []),'Outcome schema')
    return dict(levels=code,bind=admissible(k),control=verify(k),key=sha(DESIGN/('WASH_KEYS.json' if k=='c1' else 'URAI_KEYS.json')),
                frame=completed('wash01')['checks'][k]['layout'],source=[e['sha256']for e in entries(k)])
def bipolar(v):
    v=v.astype(float)
    found=set(v[np.isfinite(v)])
    need(found in [{0.,1.},{-1.,1.}],'Unbound choice')
    return v if -1. in found else 2.*v-1.
def project(p,k):
    c=k=='c1'
    cols=('subject_id session_id run_id trial_id choice correct rt sr_mapping drug strength stimulus pupil_raw version' if c else
          'subjnr sessionnr blocknr trialnr resp correct rt stim coherence baseline_pupil decision_pupil feedback_pupil').split()
    f=pd.read_csv(p,usecols=cols)[cols]
    def vec(col):return f[col].to_numpy(dtype=float)
    labels=pd.factorize(f[cols[0]])[0]
    blocks=f.groupby(cols[:3],sort=False).ngroup().to_numpy()
    trials=vec(cols[3])
    choice=bipolar(vec(cols[4]))
    correct=vec('correct').copy()
    need(set(correct[np.isfinite(choice)])=={0.,1.},'Unbound feedback')
    if c:need(set(correct[~np.isfinite(choice)])=={-1.},'Unbound missing response')
    correct[~np.isfinite(choice)]=np.nan
    signal=vec('strength'if c else 'coherence')*bipolar(vec('stimulus'if c else 'stim'))
    rt=vec('rt')
    # Fixed transforms in instrument units do not leak held-run moments.
    finite=np.isfinite(choice+signal+rt+correct)&(rt>0)
    rt=np.log(np.where(rt>0,rt,1.))
    key=read(DESIGN/('WASH_KEYS.json' if c else 'URAI_KEYS.json'))[k]
    if c:
        vr=f.version.fillna('').str.strip().str.upper()
        joint=np.array([{'A':0,'B':1,'C':2,'D':3}.get(v,-1) for v in vr])
        need((joint>=0).sum()==73200 and ((joint==-1)|(joint==vec('drug')+2*vec('sr_mapping'))).all(),'Version code')
        finite &= joint>=0
        tonic=bipolar(vec('drug'))*key['sign']
        mapping=bipolar(vec('sr_mapping'))
        phase=np.zeros(len(labels))
        finite &= np.isfinite(vec('pupil_raw'))
    else:
        tonic=np.tanh(vec('baseline_pupil')*key['sign'])
        phase=np.tanh(vec('decision_pupil'))
        finite &= np.isfinite(vec('feedback_pupil'))
        mapping=np.zeros(len(labels))
    finite &= np.isfinite(tonic+mapping+phase)
    return labels,blocks,trials,finite,tonic,signal,rt,mapping,choice,correct,phase
def interval(x,k):
    mu=x.mean(0);scale=x.std(0,ddof=1)/np.sqrt(len(x))
    need((scale>1.e-12).all(),'Flat effect')
    ix=rng(k,'student').integers(len(x),size=(2000,len(x)))
    # All empirical parameters are subject-specific. Duplicating a participant
    # repeats exactly the same within-run refit, with no cross-person learning.
    m=x[ix];se=m.std(axis=1,ddof=1)/np.sqrt(len(x))
    need((se>1.e-12).all(),'Empty support')
    z=(m.mean(1)-mu)/se
    high,low=np.quantile(z,[.975,.025],axis=0)
    return np.column_stack([mu,mu-high*scale,mu-low*scale])
def fixture():
    x=rng('bootstrap').normal(size=(24,2))
    a=interval(x,'test');b=interval(2*x+4,'test')
    return bool(np.allclose(a*2+4,b) and np.allclose(bipolar(np.array([0.,1.])),[-1,1]) and instrument.fixture())
def execute(d,rec):
    k,=rec['args']
    p,=[pin(e)for e in entries(k)if e['path'].endswith('/df.csv'if k=='c1'else '/2ifc_data_allsj.csv')]
    z=LOCAL/'wash01/work'/(k+'.npy')
    need(sha(z)==rec['parameters']['frame'],'Frozen order')
    g=np.load(z,allow_pickle=False)
    ids,block,t,u,_,_,_,idx,fold=instrument.segment(g)
    people,b,ordinal,valid,*values=project(p,k)
    need(np.array_equal(ids,people)and np.array_equal(t,ordinal)and np.array_equal(b,block),'ID alignment')
    mask=valid[idx[:,None]-np.arange(9)].all(1)
    idx=idx[mask];fold=fold[mask]
    us=set(ids);m=set(ids[idx])
    need(us==m and history(us,[us],[m]),'Incomplete participants')
    plan=list(instrument.cvplan(ids[idx],fold))
    f=instrument.observed_features(idx,u,*values)
    x=instrument.fit(*f,plan)
    need(len(x)==len(us) and np.isfinite(x).all(),'Fit')
    est=interval(x,'masked-'+k)
    # One pooled table at a time, against all previously released masks.
    candidate=[]
    with gate.support()as (_,second,selector):
        for mu,lo,hi in est:
            line=dict(n=len(m),estimate=float(mu),lower=float(lo),upper=float(hi))
            tab=[(1,'summary',[second.Entry(line,frozenset(m))])]
            allowed=selector.choose(dict(fine=[],coarse=[],summary=tab),us,[us])
            direct,_=second.decide(tab,us,[us])
            need(allowed==direct and allowed['summary']==[line],'Release mismatch')
            candidate.append(line)
    np.save(d/'work/influence.npy',x)
    freeze(d/'CANDIDATE.json',candidate)
    return dict(human_fold=True,release=False,source=k,blocks=len(set(block[idx])),support=len(idx),
        draws=2000,people=len(us),candidate=sha(d/'CANDIDATE.json'),requires='CHECK20',passes_form=True)
