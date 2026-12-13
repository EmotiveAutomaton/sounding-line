"""Week 11 line 2.7. Only the R48-selected group table leaves this entry."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from independent_release import Entry, decide
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure, write_tables
from runners.drive.sealed import week8_sld5 as loss, week9_shp1 as historical
from runners.drive.sealed.r48_forms import choose

FIELDS = (('B1STINC1','B1SE3'), ('C1STINC','C1SE3'))


def rank_codes(values):
    return np.unique(values, return_inverse=True)[1]


def weighted_rho(x, y, weights):
    def ranks(codes):
        mass = np.bincount(codes, weights=weights)
        return (mass.cumsum() - mass / 2)[codes]
    rx, ry = ranks(x), ranks(y)
    rx -= np.average(rx, weights=weights)
    ry -= np.average(ry, weights=weights)
    denom = np.sqrt(np.dot(weights,rx*rx)*np.dot(weights,ry*ry))
    return np.dot(weights,rx*ry)/denom if denom else np.nan


def estimates(data, seed, draws, shuffles):
    if len(data)<11:
        return []
    x = [rank_codes(data['income'+str(w)]) for w in (2,3)]
    y = [rank_codes(data['standing'+str(w)]) for w in (2,3)]
    _, family = np.unique(data.family,return_inverse=True)
    counts = np.bincount(family)
    if len(counts)<2:
        return []
    order = np.argsort(family,kind='stable')
    grouped = np.split(order,counts.cumsum()[:-1])
    bysize = [np.stack([grouped[i] for i in np.flatnonzero(counts==k)]) for k in np.unique(counts)]
    ones = np.ones(len(data))
    rng = np.random.default_rng(seed)
    def pair(weights, perm=None):
        z = [weighted_rho(a if perm is None else a[perm],b,weights) for a,b in zip(x,y)]
        return [*z,np.mean(z)]
    obs = np.array(pair(ones))
    bank = np.array([pair(np.bincount(rng.integers(len(counts),size=len(counts)),minlength=len(counts))[family]) for _ in range(draws)])
    null = []
    for _ in range(shuffles):
        perm = np.arange(len(data))
        for groups in bysize:
            perm[groups] = groups[rng.permutation(len(groups))]
        null.append(pair(ones,perm))
    null = np.asarray(null)
    results = []
    for i, point in enumerate(obs):
        if not (np.isfinite(point) and np.isfinite(bank[:,i]).all() and np.isfinite(null[:,i]).all()):
            results.append(None)
            continue
        lo,hi = np.quantile(bank[:,i],[.025,.975])
        results.append(dict(estimate=float(point),lower=float(lo),upper=float(hi),
                            shuffle=float(np.mean(null[:,i]>=point))))
    return results


def matched(waves):
    parts=[]
    for w,(df,(income,ladder)) in enumerate(zip(waves,FIELDS,strict=True),2):
        if df.index.has_duplicates or df.index.hasnans:
            raise SealedFailure(14,'Invalid wave key')
        valid=df[income].between(0,300000) & df[ladder].isin(range(1,11))
        part=df.loc[valid,[income,ladder,'M2FAMNUM']].copy()
        part.columns=['income'+str(w),'standing'+str(w),'family'+str(w)]
        part['standing'+str(w)]=11-part['standing'+str(w)]
        parts.append(part)
    panel=parts[0].join(parts[1],how='inner').sort_index()
    fam=panel[['family2','family3']].where(lambda d:d>0)
    conflict=fam.notna().all(axis=1)&fam.family2.ne(fam.family3)
    if conflict.any():
        raise SealedFailure(14,'Nonmatching family key')
    combined=fam.family2.fillna(fam.family3)
    panel['family']=combined.where(combined.notna(),-1-np.arange(len(panel)))
    return panel


def calculate(panel, loss_roster, known, universe, draws, shuffles):
    rows=[]
    for roster, sub in enumerate((panel,panel.loc[panel.index.isin(loss_roster)]),1):
        people=frozenset(sub.index)
        values=estimates(sub,27043+roster,draws,shuffles)
        rowset=[Entry(dict(roster=roster,wave=w,n=len(people),**val),people) if val else None
                for w,val in zip((2,3,0),values)]
        rows.append(rowset)
    def table(entries):
        if not entries or any(e is None for e in entries):
            return []
        return [(1,'comparisons',entries)]
    fine=table(rows[0][:2]+rows[1][:2]) if all(len(r)==3 for r in rows) else []
    coarse=[]
    for r in rows:
        if len(r)!=3:continue
        cand=table(r[:2])
        if cand and len(decide(cand,universe,known)[0].get('comparisons',[]))==2:
            coarse=cand
            break
    summary=table(rows[0][2:]) if rows[0] else []
    return choose(dict(fine=fine,coarse=coarse,summary=summary),universe,known)


def actual(root,config):
    import pyreadstat
    frames=loss.load(root,config['files'])
    # The prior selector alone uses baseline age to authenticate its protected groups.
    protected=historical.disclosed(frames,config)
    source=loss.old.scored(frames,False)
    death,divorce=loss.old.loss_flags(*frames[:2])
    source[1]['role_loss']=(death|divorce).reindex(source[1].person).to_numpy(int)
    loss_roster=frozenset(loss.old.projected(source,loss.ITEMS).index)
    if len(loss_roster)!=config['known']['1-1'] or loss_roster not in protected:
        raise SealedFailure(14,'Prior primary roster differs')
    waves=[]
    for i,cols in enumerate(FIELDS,1):
        fields=['M2ID','M2FAMNUM',*cols]
        df,_=pyreadstat.read_sav(str(root/config['files'][i][0]),usecols=fields,user_missing=False)
        if set(df)!=set(fields) or set(df.M2ID)!=set(frames[i].index):
            raise SealedFailure(14,'Survey edition or fields differ')
        waves.append(df.set_index('M2ID'))
    universe=frozenset().union(*(frozenset(f.index) for f in frames))
    return calculate(matched(waves),loss_roster,protected,universe,config['draws'],config['shuffles'])


def run(root,out,config):
    if config.get('invented'):
        from runners.drive.sealed.week11_income_fixture import make
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            config=make(root,config)
            result=actual(root,config)
            if actual(root,config)!=result:
                raise SealedFailure(14,'Invented replay differs')
    else:
        result=actual(root,config)
        if actual(root,config)!=result:
            raise SealedFailure(14,'Source replay differs')
    write_tables(out,result)
