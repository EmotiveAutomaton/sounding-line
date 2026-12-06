"""MNP1: two product fits on the published wave-two diary roster.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5. Under the null
a curved sum can mimic a positive interaction. Under the alternative the positive
interaction survives curvature and ranks. Failure direction: a lower interval
above zero in the plain fit alone can give a false positive. Verdict bands per
arm, exhaustive: apply the operator's met, missed, undecided and void rules.
A coarser release can describe a gain or show a miss but cannot establish a pass.
"""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import op_product
from independent_release import Entry
from r48_forms import choose
from week6_sealed_support_v1 import SealedFailure, write_tables

SCALES = ("B1SPWBU2", "B1SPWBE2", "B1SCTRL", "B1SGENER")
BOUNDS = ((7,49), (7,49), (1,7), (6,24))
MEASURES = ("interaction", "interaction_curved", "interaction_rank", "gain", "ratio", "lift_low")


def scores(rows, roster):
    members = {}
    for row in rows:
        key = row["M2ID"]
        if key in roster:
            if key in members:
                raise SealedFailure(22, "Repeated survey participant")
            members[key] = [row[k] for k in SCALES]
    if set(members) != set(roster):
        raise SealedFailure(12, "Roster has no matching survey row")
    people = np.array(sorted(roster))
    values = np.array([members[i] for i in people], dtype=float)
    for i,(lo,hi) in enumerate(BOUNDS):
        col = values[:,i]
        valid = np.isfinite(col) & (col >= lo) & (col <= hi)
        if not valid.any():
            raise SealedFailure(12, "Scale cannot be filled")
        col[~valid] = np.median(col[valid])
        if col.std() == 0:
            raise SealedFailure(12, "No variation in scale")
    values[:,0] /= values[:,0].std()
    return people, values


def invented():
    rng = np.random.default_rng(41)
    a,b = rng.uniform(.05, .95, (2,805))
    y = .14 + .72*a*b + rng.normal(0,.025,len(a))
    vals = np.column_stack([7+42*y,7+42*a,1+6*a,6+18*b])
    return [dict(M2ID=i+1, **dict(zip(SCALES, v))) for i,v in enumerate(vals)]


def corners(people, v, w):
    def category(x):
        x = (x-x.mean())/x.std()
        lo,hi = np.quantile(x,[1/3,2/3])
        return np.where(x<=lo, 0, np.where(x>hi, 1, -1))
    a,b = category(v), category(w)
    return [frozenset(people[(a==i)&(b==j)]) for i in range(2) for j in range(2)]


def calculate(rows, roster, universe, known, draws=2000, shuffles=200):
    ids, values = scores(rows,roster)
    entries = []
    fits = []
    for col in (1,2):
        fit = op_product.run(values[:,0],values[:,col],values[:,3],within=False,
                             m=.138,B=draws,n_shuffle=shuffles,seed=41)
        if fit.get("void") or fit["counts"]["n_people"] != len(roster):
            raise SealedFailure(12,"Product fit lacks whole roster")
        fits.append((fit,corners(ids,values[:,col],values[:,3])))
    for cell,key in enumerate(MEASURES,1):
        fields = dict(cell=cell,n=len(roster))
        linked = []
        for prefix,(fit,groups) in zip(("", "control_"),fits):
            interval = (fit if cell<=4 else fit["corners"]).get(key)
            if not interval or any(interval.get(k) is None for k in ("est","lo","hi")):
                break
            for k,column in [("est","estimate"),("lo","lower"),("hi","upper")]:
                fields[prefix+column] = interval[k]
            kind = "product" if cell<=4 else ("not_sum_alone" if cell==5 else "low_a_still_high")
            fields[prefix+"shuffle_met"] = fit["shuffles"][kind]["met"]
            fields[prefix+"shuffles"] = fit["shuffles"][kind]["n"]
            if cell==5:
                if fit["corners"]["ratio_void"]:
                    break
                linked.extend(groups)
            if cell==6:
                linked.extend(groups[:2])
        else:
            entries.append(Entry(fields,roster,tuple(linked)))
    rows_by_id = {entry.fields["cell"]:entry for entry in entries}
    def form(keys):
        if not all(i in rows_by_id for i in keys):
            return []
        return [(1,"comparisons",[rows_by_id[i] for i in keys])]
    return choose(dict(fine=form(range(1,7)),coarse=form((1,2)),summary=form((1,))),universe,known)


def run(mount,out,config):
    from joined_source import read_roles, take_snapshot
    from week7_mib1 import reconstruct, trait_rosters
    from week7_sld4 import substitute
    import mi_source_contract_v1 as contract
    from week8_stressor_contract import TRAITS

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
        first = calculate(rows,roster,universe,known)
        replay = invented() if config["invented"] else read_roles(paths,selection)["survey"]
        if first != calculate(replay,roster,universe,known):
            raise SealedFailure(14,"Deterministic replay mismatch")
        write_tables(out,first)
