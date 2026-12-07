"""Record the within-building thermal estimates, support exclusions and shuffle voids."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.week10_file_block6 import record,register,row,reports
from runners.drive.cards.week10_thm1 import GROUPS,HINGES


def file_unit(unit):
    path,q=record(unit)
    r=q["result"];c=r["counts"];used=c["n_used"]
    rows=[]
    for k in ("kappa_ratio_within","kappa_within","kappa_within_median","kappa_within_wmean"):
        value=r.get(k)
        if isinstance(value,dict) and value.get("est") is not None:
            rows.append(row(k,value["est"],used,value.get("lo"),value.get("hi"),unit="buildings"))
    for k in ("n_obs","n_buildings","n_left_slope","n_left_range","n_left_far","n_left_fit","n_left_near_slope","n_used"):
        if k in c:
            rows.append(row(k,c[k],q["source_buildings"],unit="source buildings",kind="support"))
    headline="kappa_ratio_within" if not r["void"] else "n_used"
    if r["void"]:
        verdict="void"
        basis=f"Only {used} buildings contributed a usable bend. The operator requires 30."
    else:
        for k in ("steeper_far","duller_far"):
            sh=r["shuffles"][k]
            rows.append(row(k+" shuffled passes",sh["met"],sh["n"],unit="shuffled copies",kind="control"))
        rows.append(row("Void shuffled fits",r["shuffles"]["n_void"],c["n_shuffle"],unit="shuffled copies",kind="control"))
        basis="; ".join(k.replace("_"," ")+" "+v["verdict"] for k,v in q["decisions"].items())+"."
        basis+=f" {r['shuffles']['n_void']} of {c['n_shuffle']} shuffled fits lacked sufficient buildings. The made-world calibration bears on sensitivity."
        verdict=" / ".join(dict.fromkeys(v["verdict"] for v in q["decisions"].values()))
    register(unit,path,dict(question=f"Does thermal sensation change slope beyond {q['hinge']:g} degrees from neutral ({q['group']})?",
        prediction="A far-to-near slope ratio above one indicates steepening. A ratio below one indicates dulling. The registered equivalence interval runs from 1/1.2 to 1.2.",
        source="Földváry Ličina et al., ASHRAE Global Thermal Comfort Database II (2018), version 2.1.0. CC BY 4.0. The SP3 projection contains operative temperatures and sensation votes.",
        sample=f"{q['source_votes']:,} responses across {q['source_buildings']} buildings before operator eligibility. The retained fields establish building counts only. {used} buildings contributed a bend.",
        method="Fit the ordered vote within each building on either side of its estimated neutral temperature. Pool the added far slope relative to the near slope. Bootstrap buildings and shuffle within buildings. The operator rounds fractional sensation votes to the nearest category.",
        verdict=verdict,basis=basis,limit="Different people can contribute the near and far votes. Occupants who stay in an uncomfortable building may differ from those who leave. The handoff's flat and steep simulations showed a small upward ratio bias.",
        withheld="Aggregate rates, intervals and support counts are reported. Building-level fits stay in the job.",
        headline=headline),rows)


if __name__=="__main__":
    for unit in (*GROUPS,*HINGES):
        file_unit(unit)
    reports.build()
    reports.build(check=True)
