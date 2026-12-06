"""File the completed Round 41 calibration, writing descriptions and gated TRN1 contrasts."""
import csv
from io import StringIO
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.drive.cards import week10_gear as gear
from runners.stage14.common import filehash, read
from tools import r48_reports as reports
from tools.week10_file_open import land, record, save

PUBLIC=gear.ROOT.parent.parent/"WEEK10"
STATE=ROOT/".agent-state/drive-20261205/week10"
BASIS=["Openness and Competence","Neuroticism and Stress","Extraversion and Respect",
       "Agreeableness and Belonging","Conscientiousness and Meaning"]


def register(unit,target,spec,rows,sealed=False,status="released aggregates"):
    key="W10-"+unit
    buf=StringIO()
    writer=csv.DictWriter(buf,fieldnames=reports.FIELDS,lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    path=reports.OUT/(key+".csv")
    path.write_bytes(buf.getvalue().encode("utf8"))
    if sealed:
        locks=read(reports.SEALED)
        if key in locks and locks[key]!=filehash(path):
            raise ValueError("Reviewed aggregate changed")
        locks[key]=filehash(path)
        save(reports.SEALED,locks)
    specs=read(reports.SPECS)
    specs[key]=dict(week=10,record=target.relative_to(ROOT).as_posix(),status=status,short=spec["question"],
                    **{"class":"S" if sealed else "P"},**spec)
    save(reports.SPECS,specs)


def row(label,value,n,lo="",hi="",kind="descriptive",obs="",unit="people"):
    return dict(quantity=label,estimate=value,lower=lo,upper=hi,size=n,unit=unit,observations=obs,reading=kind)


def cal():
    target,s=record("TRN1-cal")
    margin=read(PUBLIC/"TRN1-cal-margin.json")
    assert margin["primary"]==s["margins"]["0.3"] and margin["summary_sha256"]==filehash(gear.ROOT/"TRN1-cal/execute_SUMMARY.json")
    headline="Calibrated margin at reliability 0.3"
    rows=[row(headline,margin["primary"]["contrast"],868,obs=20,unit="invented writers")]
    for c in s["cells"]:
        prefix=f'{c["world"]}, size {c["size"]}, reliability {c["reliability"]}'
        for metric,val in c["metrics"].items():
            rows.append(row(prefix+" / "+metric,val,868,obs=20,unit="invented writers"))
    register("TRN1-cal",target,dict(question="What margin can the diagonal test detect at the study's actual size?",
      prediction="Fix the median pooled contrast at the smallest planted size with at least 16 diagonal recoveries in 20 worlds.",
      source="The pinned Round 41 trait-need simulator.",sample="868 invented writers with 100 texts each per world; 20 worlds in each of 15 cells.",
      method="Use the supplied planted, wrong-way and null scenarios. Select the primary margin at tag reliability 0.3 and file the 0.1 sensitivity separately.",
      verdict="margin fixed",basis="At reliability 0.3 the first qualifying plant was 0.10 (20 of 20); the no-link world met in 0 of 20. At reliability 0.1 the first qualifying tested plant was 0.15, with a median contrast of 0.10361.",
      limit="Invented, well-separated topic clusters can make recovery easier than in real writing. Only 20 worlds contribute to each rate.",
      withheld="All 15 calibration cells are filed, including the atlas cases.",headline=headline),rows)


def writing(unit):
    target,s=record(unit)
    r=s["result"]; counts=r["counts"]; n=counts["n_writers"]
    if r["void"]: raise ValueError("Review void source separately")
    if unit=="BRS1-boundaries":
        headline="Weighted mean within-session pause and topic-shift correlation"
        rows=[row(headline,r["rho"],n,r["lo"],r["hi"],obs=counts["n_used"])]
        details=[("Boundary",r,"pauses_at_shifts")]
        question="Do longer pauses precede larger changes of topic between authored sentences?"
        prediction="Positive pause-shift association with the registered margin 0.03."
        method="Combine within-session rank correlations with weights equal to the number of boundaries minus three. Resample whole writers and shuffle pauses within sessions."
        basis=f'{counts["n_used"]} sessions from {n} contributing writers supported the comparison. The estimated association was positive.'
    else:
        headline="Two-second bursts, excess topic purity"
        rows=[row(headline,r["excess"],n,r["lo"],r["hi"],obs=counts["n_bursts"])]
        details=[]
        for threshold,t in r["thresholds"].items():
            label=threshold+" seconds"
            rows.append(row(label+" / excess purity",t["excess"],t["n_writers_used"],t["lo"],t["hi"],obs=t["n_bursts"]))
            for k in ("purity","ref_purity","n_bursts"):
                rows.append(row(label+" / "+k,t[k],t["n_writers_used"]))
            details.append((label,t,"one_topic_a_burst"))
        question="Are writing bursts more concentrated on a single topic than a sentence-position-matched reference?"
        prediction="Positive excess purity at the registered two-second threshold."
        method="Compare topic purity with the reference stratified by sentence position. Resample whole writers and report one- and five-second thresholds alongside the primary."
        basis="Observed topic purity was slightly lower than the matched reference at all three thresholds."
    for label,t,k in details:
        sh=t["shuffles"][k]
        rows.extend([row(label+" / permutation band centre",(t["band_lo"]+t["band_hi"])/2,n,t["band_lo"],t["band_hi"],kind="control",obs=sh["n"]),
          row(label+" / shuffles meeting criterion",sh["met"],n,kind="control",obs=sh["n"])])
    register(unit,target,dict(question=question,prediction=prediction,source="CoAuthor writing sessions and original event timestamps.",
      sample=f'{n} contributing writers from the verified roster of 61 across 1,399 logs.',method=method,verdict="below support floor, descriptive",
      basis=basis,limit=s["limit"],withheld="Only summary measures are reported. Sentence text and word-level provenance stay in the working area.",headline=headline),rows)


def research():
    folder=gear.ROOT/"TRN1-research-transport1"
    term=read(folder/"COMPLETE.json"); sub=read(folder/"SUBMITTED.json")
    rev=STATE/"reviews/TRN1-research-transport1.json"
    path=folder/"gated-return/comparisons.csv"
    assert term["verified"] and term["review"]==filehash(rev) and term["aggregates"]=={path.name:filehash(path)}
    assert sub["entry"]==read(rev)["r48"]["entry_sha256"] and read(folder/"EXIT.json")["code"]==0
    margin=read(PUBLIC/"TRN1-cal-margin.json")["primary"]["contrast"]
    with path.open(newline="") as f: cells=list(csv.DictReader(f))
    assert [(int(z["cell"]),int(z["n"])) for z in cells]==[(i,868) for i in range(1,6)]
    pooled={k[9:]:v for k,v in cells[0].items() if k.startswith("diagonal_")}
    assert all(all(z["diagonal_"+k]==v for k,v in pooled.items()) for z in cells)
    head="Mean paired-minus-other contrast"
    rows=[]; verdicts=[]
    for label,z in [(head,pooled),*zip(BASIS,cells)]:
        v,lo,hi,bl,bh=map(float,[z[k] for k in ("estimate","lower","upper","rotation_lower","rotation_upper")])
        passed,tries=int(z["shuffle_met"]),int(z["shuffles"])
        assert tries==200 and lo<=hi and bl<=bh
        verdict="void" if passed>0.1*tries else "met" if lo>0 and v>bh else "missed" if hi<margin else "undecided"
        verdicts.append(verdict)
        rows.extend([row(label,v,868,lo,hi,obs=86800),row(label+" / permutation band centre",(bl+bh)/2,868,bl,bh,"control",tries),
                     row(label+" / shuffled passes",passed,868,kind="control",obs=tries)])
        if "split_half" in z:
            rows.extend([row(label+" / split-half agreement",z["split_half"],868),row(label+" / reliability ceiling",z["ceiling"],868)])
    output=PUBLIC/"TRN1-research.json"
    save(output,dict(unit=term["unit"],finished=term["at"],submitted=sub["at"],terminal_sha256=filehash(folder/"COMPLETE.json"),
        review_sha256=filehash(rev),entry_sha256=sub["entry"],gated_table_sha256=filehash(path),image=sub["image"],
        form_released="fine",margin_sha256=filehash(PUBLIC/"TRN1-cal-margin.json"),margin=margin,
        verdicts=dict(zip([head,*BASIS],verdicts)),cpu_seconds_charged=read(folder/"COST.json")["charged_cpu_seconds"]))
    register("TRN1-research",output,dict(question="Do writers' traits align most strongly with their proposed needs in held-out topic profiles?",
       prediction="A positive pooled paired-minus-other contrast above the shuffle band. An upper interval below the calibrated margin is a miss.",
       source="PANDORA (Gjurković et al., 2021), aggregate findings under author-retained terms.",
       sample="868 writers on TOP1's common roster, each contributing 100 comments.",method="Fit 32 topics on other writers in five folds. Compare the proposed trait-need pairing with the mean magnitude of four alternatives; use 2,000 whole-writer resamples and 200 writer permutations.",
       verdict=verdicts[0],basis="The pooled upper bound falls below the prefiled calibrated margin. Individual pair verdicts in registered order: "+", ".join(verdicts[1:])+".",
       limit="Need readings are vector tag projections. They cover one site's writers and 100 comments per writer.",
       withheld="The installed selector released all five contrasts. The separately commissioned full correlation table belongs to TRN2.",headline=head),rows,True)


def wide_fixture():
    from tools.week10_check_trn2 import invented_table
    unit="TRN2-rehearsal"
    d=gear.ROOT/unit
    t=read(d/"COMPLETE.json")
    review=filehash(STATE/"reviews"/(unit+".json"))
    p=d/"gated-return/comparisons.csv"
    if not t["verified"] or t["review"]!=review or t["aggregates"]!={p.name:filehash(p)}:
        raise ValueError("Target rehearsal differs from registered entry")
    with p.open(newline="") as f: data=list(csv.DictReader(f))
    invented_table(data,96)
    target=PUBLIC/(unit+".json")
    save(target,dict(unit=unit,finished=t["at"],review_sha256=review,terminal_sha256=filehash(d/"COMPLETE.json"),
                     gated_table_sha256=filehash(p),cpu_seconds_charged=read(d/"COST.json")["charged_cpu_seconds"]))
    names=["Openness","Neuroticism","Extraversion","Agreeableness","Conscientiousness"]
    needs=["Competence","Stress","Respect","Belonging","Meaning"]
    rows=[]
    for i,r in enumerate(data):
        if i==50: label="Planted topic assignment rank"
        else:
            pair=i%25
            label=("Topic" if i<25 else "Direct")+" / "+names[pair//5]+" and "+needs[pair%5]
        rows.append(row(label,r["estimate"],96,r["lower"],r["upper"]))
        rows.append(row(label+" / permutation band centre",(float(r["rotation_lower"])+float(r["rotation_upper"]))/2,
                        96,r["rotation_lower"],r["rotation_upper"],"control",200))
    register(unit,target,dict(question="Does the second sealed entry recover the planted 51-cell table on its target image?",
           prediction="Both routes recover all five planted pairs and the planted assignment ranks first among 120.",
           sample="96 invented writers, 100 invented comments each.",source="Invented traits, comments represented as vectors, and need marks.",
           method="Cross-fit 32 topics and compare its 25 cells with 25 direct cells. Use the registered whole-writer bootstrap draws for the rank interval and each cell.",
           verdict="target rehearsal passed",basis="The full common-roster table passed the installed gate and both planted-route checks.",
           limit="This establishes target-image execution on invented data only.",withheld="Only the installed gate's aggregates were read.",
           headline="Planted topic assignment rank"),rows,True)


if __name__=="__main__":
    cal()
    wide_fixture()
    research()
    for unit in ("BRS1-boundaries","BRS1-purity"): writing(unit)
    for unit in ("GEN1-direct","GEN1-bands"): land(unit)
    reports.build()
    reports.build(check=True)
