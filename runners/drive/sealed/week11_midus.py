"""R48 aggregate entries for the existing 805-person SLD3 roster.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5.
Under the null, a monotone scale change preserves tau and tied cells do not have
a reliable lead. Under the alternative a planted high-third association, or a
planted trait-purpose lead, survives person resampling. Failure direction:
overlapping small groups could expose personal data. Each statistic registers
its actual contributing sets for the unchanged selector. Verdict bands per arm,
exhaustive: a passing interval and margin is met, a whole interval below the
margin is missed, the remaining intervals are undecided, failed controls void.
The operator's own rules govern equivalence and the ceiling-sensitive reading.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from independent_release import Entry
from r48_forms import choose
from week6_sealed_support_v1 import SealedFailure,write_tables
SCALES=('B1SPWBU2','B1SPWBE2','B1SCTRL','B1SGENER')
TRAITS=('B1SAGREE','B1SNEURO','B1SEXTRA','B1SCONS1','B1SOPEN')
LIMITS=((7,49),(7,49),(1,7),(6,24))
CODES={'void':0,'missed':1,'undecided':2,'met':3}
def invented():
    rng=np.random.default_rng(42); n=805
    x=rng.random((n,5));a,b=rng.random((2,n))
    y=np.clip(.30+.55*a*b+rng.normal(size=n)*.065,0,1)
    x[:,3]=np.clip(y+rng.normal(size=n)*.026,0,1)
    return [dict(M2ID=i+1,**dict(zip(TRAITS,1+3*v)),**dict(zip(SCALES,[7+42*y[i],7+42*a[i],1+6*a[i],6+18*b[i]]))) for i,v in enumerate(x)]
def interval(iv):
    if not iv or any(iv.get(k) is None or not np.isfinite(iv[k]) for k in ('est','lo','hi')):return None
    return dict(estimate=float(iv['est']),lower=float(iv['lo']),upper=float(iv['hi']))
def population(rows,roster,columns,limits):
    rr={}
    for r in rows:
        k=r['M2ID']
        if k not in roster:continue
        if k in rr: raise SealedFailure(22,'Repeated panel key')
        rr[k]=[r[f] for f in columns]
    if set(rr)!=set(roster):raise SealedFailure(12,'Roster incomplete')
    ids=np.asarray(sorted(roster)); x=np.asarray([rr[i] for i in ids],float)
    for j,(lo,hi) in enumerate(limits):
        v=x[:,j];v[(~np.isfinite(v))|(v<lo)|(v>hi)]=np.nan
    return ids,x
def form(rows):
    if not rows or any(r is None for r in rows):return []
    return [(1,'comparisons',rows)]
def thirds(rows,roster,universe,known,B=2000,N=200):
    import op_thirds as op
    ids,v=population(rows,roster,(SCALES[0],SCALES[1],SCALES[3]),(LIMITS[0],LIMITS[1],LIMITS[3]))
    good=np.isfinite(v).all(1);ids=ids[good];y,a,b=v[good].T
    if len(ids)<90:raise SealedFailure(12,'Insufficient independent support')
    fit=op.run(y,a,b,B=B,n_shuffle=N,min_cell=11,y_max=49,seed=42)
    if not fit:raise SealedFailure(12,'No fit')
    rng=np.random.default_rng([42,1]);ta=op._thirds(a,rng.random(len(a)));tb=op._thirds(b,rng.random(len(b)))
    parts=[frozenset(ids[ta==i]) for i in range(3)]
    cell=[[frozenset(ids[(ta==i)&(tb==j)]) for j in range(3)] for i in range(3)]
    # Readings and shuffle counts occur on the contrast row alone. A -1 is
    # structural (not a judgment or a participant count).
    kinds=op.KINDS; regs={k:(.15 if k=='sum_like' else .10) for k in kinds}
    def ent(code,iv,members,linked=(),details=()):
        z=interval(iv)
        if not z:return None
        f=dict(cell=code,n=len(members),**z)
        for k in kinds:
            f[k]=-1;f[k+'_passes']=-1;f[k+'_draws']=-1
            if k in details:
                nk,nd=op._shuffle_count(fit,k,regs[k]);r=op.verdict(fit,k,regs[k])
                f[k]=CODES[r['verdict']];f[k+'_passes']=nk;f[k+'_draws']=nd
        return Entry(f,frozenset(members),tuple(linked))
    fine=[]
    for i in range(3):
        for j in range(3):
            c=fit['cells'][i][j]
            if len(cell[i][j])!=c['n']:raise SealedFailure(14,'Third membership mismatch')
            fine.append(ent(1+3*i+j,c['mean'],cell[i][j]))
    for h,key in enumerate(('raw','rn')):
        for i in range(3):
            fine.append(ent(10+h*3+i,fit['lift'][i][key],cell[i][0]|cell[i][2],(cell[i][0],cell[i][2])))
    taus=[ent(16+i,fit['tau'][i],parts[i]) for i in range(3)]
    contrast=ent(19,fit['tau_contrast'],parts[0]|parts[2],(parts[0],parts[2]),kinds[:3])
    edges=(cell[0][0],cell[0][2],cell[2][0],cell[2][2])
    raw=ent(20,fit['lift_contrast']['raw'],frozenset.union(*edges),edges,kinds[3:])
    return choose(dict(fine=form(fine+taus+[contrast,raw]),coarse=form(taus+[contrast]),summary=form([contrast])),universe,known)
def cells(rows,roster,universe,known,B=2000,N=200):
    import op_cells as op
    ids,v=population(rows,roster,TRAITS+SCALES,((1,4),)*5+LIMITS)
    t,m=v[:,:5].copy(),v[:,5:];t[:,1]=-t[:,1]
    pairs=[(3,0,'col'),(3,0,1,1,1)]
    f=op.run(t,m,pairs=pairs,B=B,n_perm=N,n_shuffle=N,seed=42)
    if not f or f.get('void'):raise SealedFailure(12,'No supported cells')
    tbl=f['table'];allrows=[];groups={}
    def ent(code,iv,p,linked=()):
        z=interval(iv)
        if z is None:return None
        fields=dict(cell=code,n=len(p),**z,reading=-1,passes=-1,shuffles=-1,
                    pair_est=0.,pair_lo=0.,pair_hi=0.,pair_reading=-1,pair_passes=-1)
        return Entry(fields,p,tuple(linked))
    for i in range(5):
        for j in range(4):
            g=frozenset(ids[np.isfinite(t[:,i])&np.isfinite(m[:,j])]);groups[i,j]=g
            if len(g)!=tbl['n'][i][j]:raise SealedFailure(14,'Cell count mismatch')
            allrows.append(ent(1+i*4+j,{k:tbl[l][i][j] for k,l in [('est','rho'),('lo','lo'),('hi','hi')]},g))
    g0=[groups[i,0] for i in range(5)];g1=[groups[3,0],groups[3,1]]
    e=ent(21,f['pairs'][0]['raw'],frozenset.union(*(g0+g1)),g0+g1)
    other=interval(f['pairs'][1]['raw'])
    if e is None or other is None:raise SealedFailure(12,'No summary')
    a=op.verdict(f,'col',.05,pair=0);b=op.verdict(f,'larger',.05,pair=1)
    e.fields.update(reading=CODES[a['verdict']],passes=a.get('shuffle_met',-1),shuffles=N,pair_est=other['estimate'],pair_lo=other['lower'],pair_hi=other['upper'],pair_reading=CODES[b['verdict']],pair_passes=b.get('shuffle_met',-1))
    co=[r for k,r in enumerate(allrows) if k%4==0 or k//4==3]
    return choose(dict(fine=form(allrows+[e]),coarse=form(co+[e]),summary=form([e])),universe,known)

def run(mount,out,config):
    from joined_source import read_roles, take_snapshot
    from week7_mib1 import reconstruct, trait_rosters
    from week7_sld4 import substitute
    import mi_source_contract_v1 as contract
    from week8_stressor_contract import TRAITS

    calc={"MNP2":thirds,"TRS1":cells}[config["card"]]
    options=config.get("options",{})
    files = config["files"]
    with TemporaryDirectory() as scratch:
        wave,paths = take_snapshot(Path(mount),Path(scratch),files,
                                   sum(v["bytes"] for v in files["M2"].values()))
        if wave != "M2":
            raise SealedFailure(11,"Unexpected wave")
        if config["invented"]:
            rows = invented()
            roster = frozenset(r["M2ID"] for r in rows)
            # Only synthetic records enter this fit. Both SPSS files on /data
            # were checked by take_snapshot against the constructed manifest.
            universe,known = roster,[roster]
        else:
            _,sets,groups = reconstruct(paths,config["history"],False)
            if any(len(sets[k]) != v for k,v in config["history"].items()):
                raise SealedFailure(14,"Prior release count differs")
            roster = sets["sld3/1"]
            if len(roster)!=805 or any(sets[k]!=roster for k in sets if k.startswith("sld3/") and len(sets[k])==805):
                raise SealedFailure(12,"Prior 805-person roster is ambiguous")
            fields = contract.fields("M2")
            survey = list(dict.fromkeys(["M2ID","M2FAMNUM",*TRAITS.values(),*SCALES]))
            selection = dict(survey=survey, diary=["M2ID",fields["study_day"],*fields["negative"],
                                     *[s["occurrence"] for s in fields["stressors"]]])
            source = read_roles(paths,selection)
            universe,known = groups["diary"],[groups["survey"],*sets.values()]
            for trait,counts in config["sld4"].items():
                prior = trait_rosters(substitute(source,trait))
                for key,n in counts.items():
                    if len(prior[key])!=n:
                        raise SealedFailure(14,"Prior trait release differs")
                    known.append(prior[key])
            rows = source["survey"]
        first = calc(rows,roster,universe,known,**options)
        replay = invented() if config["invented"] else read_roles(paths,selection)["survey"]
        if first != calc(replay,roster,universe,known,**options):
            raise SealedFailure(14,"Deterministic replay mismatch")
        write_tables(out,first)
