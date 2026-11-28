"""Equal-window joins on the reproduced held-out LGH6 roster. Only aggregates leave the worker."""
from bisect import bisect_left, bisect_right
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from . import week8_lgh6 as prior
from runners.stage14.common import read, freeze, filehash, atomic, now

CORPORA = {'LGH8-ICSI-equal-windows':'ICSI', 'LGH8-AMI-equal-windows':'AMI'}
REVIEWED_REPAIRS = {'LGH8-ICSI-equal-windows-numeric1': ('ICSI', 10000),
                    'LGH8-AMI-equal-windows-numeric1': ('AMI', 15000)}
CORPORA.update({unit: corpus for unit, (corpus, _) in REVIEWED_REPAIRS.items()})


def design(unit):
    original=prior.design('LGH6-'+CORPORA[unit]+'-prejoin-DN')
    original['inputs'] += [Path(prior.__file__), prior.gear.ADDENDUM]
    original['cap']=REVIEWED_REPAIRS[unit][1] if unit in REVIEWED_REPAIRS else 15000
    return original


def windows(marks, width, recording_end):
    order=sorted((m['start'],m['speaker']) for m in marks)
    times=[v[0] for v in order]
    for m in marks:
        start,end,speaker=m['start'],m['end'],m['speaker']
        edge=start+width
        if end-start+1e-9<width or edge+1.5>recording_end:
            yield None
            continue
        if any(p!=speaker for _,p in order[bisect_left(times,start):bisect_right(times,edge)]):
            yield None
            continue
        joined=any(p!=speaker for _,p in order[bisect_right(times,edge):bisect_right(times,edge+1.5)])
        previous=sum(p!=speaker for _,p in order[bisect_left(times,start-60):bisect_left(times,start-3)])
        yield (previous,int(joined))


def fit(labels, rooms, data, draws=2000, shuffles=200):
    """Columns are voicing, duration, relative level, prior laughs and the join indicator."""
    _,p=np.unique(labels,return_inverse=True)
    _,m=np.unique(rooms,return_inverse=True)
    z=np.asarray(data,float)
    if len(p)<6 or len(set(m))<2 or len(set(p))<2:
        return []
    M,P=m.max()+1,p.max()+1
    counts=np.zeros((M,P))
    np.add.at(counts,(m,p),1.)
    totals=np.zeros((M,P,5))
    np.add.at(totals,(m,p),z)
    meeting_sums=totals.sum(axis=1)
    sizes=counts.sum(axis=1)
    gram=np.stack([z[m==k].T@z[m==k] for k in range(M)])
    inc=sparse.csr_matrix(counts)
    def slopes(w):
        sizes_p=w@counts
        use=sizes_p>0
        g=np.tensordot(w,gram,axes=1)
        t=np.tensordot(w,totals,axes=1)[use]
        within=g-t.T@(t/sizes_p[use,None])
        h=w/sizes
        c=inc[:,use]
        d=sparse.diags(sizes_p[use]+1e-6)-c.T@c.multiply(h[:,None])
        t2=t-np.asarray(c.T@(h[:,None]*meeting_sums))
        both=g-meeting_sums.T@(h[:,None]*meeting_sums)-t2.T@spsolve(d.tocsc(),t2)
        def first(mat,k):
            x=mat[:k,:k]
            return np.linalg.solve(x,mat[:k,-1])[0] if np.linalg.matrix_rank(x,tol=1e-10)==k else np.nan
        return [first(within,2),first(within,4),first(both,4)]
    rng=np.random.default_rng(2026112808)
    point=np.asarray(slopes(np.ones(M)))
    boot=np.array([slopes(rng.multinomial(M,np.full(M,1/M))) for _ in range(draws)])
    # Orthogonalize voicing once against each model's controls. With fixed
    # predictors, dotting that residual with each shuffled outcome refits its slope.
    keys=np.ones(len(p))
    speaker=sparse.csr_matrix((keys,(np.arange(len(p)),p)),shape=(len(p),P))
    meeting=sparse.csr_matrix((keys,(np.arange(len(m)),m)),shape=(len(m),M))
    models=[(speaker,z[:,1:2]),(speaker,z[:,1:4]),(sparse.hstack((speaker,meeting)),z[:,1:4])]
    weights=[]
    for effects,controls in models:
        X=sparse.hstack((effects,sparse.csr_matrix(controls)),format='csr')
        beta=sparse.linalg.lsmr(X,z[:,0],atol=1e-11,btol=1e-11,maxiter=5000)[0]
        residual=z[:,0]-X@beta
        denom=residual@residual
        weights.append(residual/denom if denom>1e-10 else np.zeros_like(residual))
    sort=np.argsort(p,kind='stable')
    groups=np.split(sort,np.flatnonzero(np.diff(p[sort]))+1)
    null=[]
    for _ in range(shuffles):
        y=z[:,-1].copy()
        for idx in groups:y[idx]=rng.permutation(y[idx])
        null.append([float(w@y) for w in weights])
    rows=[]
    for k,v in enumerate(point):
        if not np.isfinite(v) or not np.isfinite(boot[:,k]).all(): continue
        if not np.isclose(weights[k]@z[:,-1],v,rtol=1e-4,atol=1e-5):
            raise ValueError('Null operator differs from observed point fit')
        lo,hi=np.quantile(boot[:,k],[.025,.975])
        rows.append(dict(model=k+1,estimate=float(v),lower=float(lo),upper=float(hi),
                         shuffle_points=[r[k] for r in null]))
    return rows


def membership(full, meta, old, expected):
    # Channel extraction uses None for undefined features. LGH6 casts these
    # to NaN before applying its complete-case mask and seeded roster split.
    features = np.asarray(full, dtype=float)
    return prior.prior_membership(features, meta, old, expected)


def fixture():
    mk=lambda a,b,p: dict(start=a,end=b,speaker=p)
    assert list(windows([mk(0,.6,'a'),mk(.5,.6,'b')],.5,5))[0] is None
    assert list(windows([mk(0,.6,'a'),mk(.51,.8,'b')],.5,5))[0]==(0,1)
    assert list(windows([mk(0,.6,'a')],.5,1))[0] is None
    rng=np.random.default_rng(381)
    p=np.tile(np.arange(8),50);m=np.repeat(np.arange(10),40)
    x=rng.normal(size=(len(p),4)); y=.5*x[:,0]+.3*x[:,1]+p*.1
    rows=fit(p,m,np.column_stack((x,y)),30,12)
    assert len(rows)==3 and all(abs(r['estimate']-.5)<1e-5 for r in rows)
    features = [[1.] * len(prior.prev.FEATURES) for _ in range(9)]
    features[1][0] = None
    features[5][1] = np.nan
    metadata = [dict(speaker=i) for i in range(9)]
    complete = np.array([0, 2, 3, 4, 6, 7, 8])
    expected = dict(counts={'complete_six_measures': len(complete)}, aggregate_files={},
                    disposition='held-out roster disclosure')
    with TemporaryDirectory() as tmp:
        tested, _, _ = membership(features, metadata, Path(tmp), expected)
    _, heldout = np.array_split(np.random.default_rng(2026112205).permutation(complete), 2)
    assert np.array_equal(tested, heldout)
    return dict(tie_excluded=True,truncated_followup_excluded=True,known_slope=.5,
                missing_features_reproduce_prior_roster=True)


def run(unit,d,mode):
    orig='LGH6-'+CORPORA[unit]+'-prejoin-DN'
    corpus,info,archive,old,total,_=prior.inputs(orig)
    root=Path(read(prior.ROOT/'.agent-state/data_collection_root.json')['root'])
    inventory=info['inventory' if corpus=='ICSI' else 'files']
    expected=read(old.parent/(old.name+'_SUMMARY.json'))
    full=[]; meta=[]; rows={.3:[],.5:[]}
    for k,(meeting,files,marks,speech,ref) in enumerate(prior.meetings(corpus,archive,inventory),1):
        original={};local={w:[] for w in rows};lengths=[]
        # Window follow-up is checked against the shortest recording after decoding all channels.
        win={w:list(windows(marks,w,float('inf'))) for w in rows}
        for person,key in files.items():
            pin=inventory[key]
            if corpus=='ICSI':
                wave,hz=prior.icsi.decode_sphere(root/'open/icsi-close-talk/raw'/key,pin,prior.HIST/'icsi-decoder/sph2pipe.exe')
            else:
                wave,hz=prior.read_headset(root/'open'/pin['edition']/'raw'/key,pin)
            lengths.append(len(wave)/hz)
            idx=[i for i,m in enumerate(marks) if m['speaker']==person]
            if not idx:continue
            energy=0.;N=0
            for span in prior.icsi.union(ref.get(person,[])):
                a=prior.icsi.samples(wave,hz,span);energy+=a@a;N+=len(a)
            baseline=np.sqrt(energy/N) if N else 0.
            fs=prior.icsi.channel_features(wave,hz,ref.get(person,[]),[marks[i] for i in idx])
            for i,f in zip(idx,fs,strict=True):
                if f is None:continue
                original[i]=[f[key] for key in prior.prev.FEATURES]
                for w in rows:
                    if win[w][i] is None:continue
                    m=marks[i];start=m['start']
                    z=prior.op.prefix(prior.icsi.samples(wave,hz,(start,start+w)),hz,baseline)
                    if z:
                        previous,joined=win[w][i]
                        local[w].append((i,person,meeting,z[0],m['end']-start,z[1],previous,joined))
        facts=prior.prev.heldout_facts(meeting,speech,marks,0.,min(lengths),{})
        seq={}
        for i in sorted(original):
            seq[i]=len(full);full.append(original[i]);meta.append(facts[i])
        for w,items in local.items():
            rows[w].extend((seq[i],*r) for i,*r in items if marks[i]['start']+w+1.5<=min(lengths))
        atomic(d/(mode+'_COVERAGE.json'),dict(meetings=k,expected=total,at=now()))
    if k!=total:raise ValueError('Meeting roster differs')
    test,_,_=membership(full,meta,old,expected)
    held=set(test);result={}
    for width,items in rows.items():
        keep=[r for r in items if r[0] in held]
        from collections import Counter
        n=Counter(r[1] for r in keep)
        keep=[r for r in keep if n[r[1]]>=2]
        result[str(width)]=dict(laughs=len(keep),speakers=len({r[1] for r in keep}),
            meetings=len({r[2] for r in keep}),models=fit([r[1] for r in keep],[r[2] for r in keep],[r[3:] for r in keep]))
    freeze(d/(mode+'_SUMMARY.json'),dict(corpus=corpus,windows=result))


def check(unit,d):
    return prior.check(unit,d)
