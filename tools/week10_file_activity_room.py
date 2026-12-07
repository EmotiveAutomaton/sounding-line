"""File the two registered sensitivity comparisons and the Columbia room checks."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.drive.cards import week10_gear as gear
from runners.stage14.common import filehash,read
from tools.week10_file_block6 import PUBLIC,STATE,record,register,row,save
from tools.week10_file_tus1 import SOURCE,LIMIT,panel_rows
from tools import r48_reports as reports


def writing():
    unit="SEN2-BRS1-three-words"
    target,q=record(unit)
    r=q["result"]; c=r["counts"]; n=c["n_writers"]
    headline="Pause before a sentence and size of topic change"
    rows=[row(headline,r["rho"],n,r["lo"],r["hi"],obs=c["n_used"]),
          row("Session-shuffle reference band midpoint",(r["band_lo"]+r["band_hi"])/2,n,r["band_lo"],r["band_hi"],kind="control"),
          row("Shuffles meeting criterion",r["shuffles"]["pauses_at_shifts"]["met"],r["shuffles"]["pauses_at_shifts"]["n"],unit="shuffled copies",kind="control")]
    register(unit,target,dict(question="Does the pause association persist when three-word sentences qualify?",
         prediction="Longer pauses precede larger shifts in topic. The registered correlation margin is 0.03.",
         source="CoAuthor event logs and the same sentence encoder as the original boundary analysis.",
         sample=f"{n} contributing writers, {c['n_used']} usable sessions from the original roster of 1,399 logs.",
         method="Lower the minimum sentence length from five words to three on both sides of the boundary. Keep the authorship rule, within-session rank correlations, whole-writer resampling and within-session pause shuffles.",
         verdict="below support floor, descriptive",basis=f"The mean correlation was {r['rho']:.4f}. Its interval excludes zero and includes the 0.03 margin. A total of {c['n_short']} sessions had too few boundaries for the correlation.",
         limit="The sheet requires 100 contributors for a verdict. Planning the next sentence can also explain a longer pause. Only surviving, timed words enter.",
         withheld="Only aggregate timing and topic-change measures are reported.",headline=headline),rows)


def activity():
    unit="SEN2-TUS1-any-company"
    target,q=record(unit);fits=q["results"];r=fits["joint"]["fit"]; counts=r["counts"]
    rows=[];notes=[]
    for arm in ("joint","half0","half1"):
        part,note=panel_rows(arm,fits[arm])
        rows.extend(item for item in part if not (item["quantity"].endswith("/ ratio") and fits[arm]["fit"]["corners"]["ratio_void"]))
        notes.append(note)
    rows.append(row("Mean of two half interactions",fits["mean_half_interaction"],counts["n_people"],obs=counts["n_rows"]))
    register(unit,target,dict(question="Does company add more meaning in higher-scoring activities when all companions count alike?",
        prediction="Require both a positive interaction and a smaller company lift in low-scoring activities. The interaction margin is 0.016.",
        source=SOURCE,sample=f"{counts['n_people']:,} people and {counts['n_rows']:,} episodes in the joint fit. Company was missing or conflicting in {q['company_missing']} episodes.",
        method="Compare any company with being alone. Learn activity and company scores on other respondents, fit within respondent, and use 2,000 respondent resamples and 200 shuffles. File both halves beside the joint fit.",
        verdict=fits["joint"]["readings"]["product"]["verdict"],basis=" ".join(notes),
        limit=LIMIT,withheld="The numerical table contains the joint and half-sample fits. Undefined ratios are omitted.",
        headline="joint / activity by company interaction"),rows)


def relative():
    unit="SZ1-relative";target,q=record(unit)
    r=q["result"];n=q["raters"];d=r["counts"]["n_rows"]
    headline="Held-out skill gain from intelligence relative to room"
    rows=[row(headline,r["relative_minus_raw"],n,r["rmr_lo"],r["rmr_hi"],obs=d),
          row("Held-out skill gain from within-room rank",r["rank_minus_raw"],n,r["rkr_lo"],r["rkr_hi"],obs=d)]
    for k in ("skill_centred","skill_raw","skill_rank01"):rows.append(row(k,r[k],n,obs=d))
    for k,v in r["shuffles"].items():rows.append(row(k+" in shuffled copies",v["met"],v["n"],kind="control",unit="shuffled copies"))
    decision=q["decision"]["verdict"]
    register(unit,target,dict(question="Does intelligence relative to the room predict a yes better than the raw consensus rating?",
        prediction="A positive held-out gain for room-centred intelligence over the uncentred rating.",
        source="Original keyed Columbia Speed Dating Experiment, v1. The release codebook binds wave to a dated session and pid to the partner.",
        sample=f"{d:,} decisions by {n} raters in {q['rooms']} sessions, including {r['counts']['n_awards']:,} yes decisions.",
        method="Exclude the focal rater's own ratings from each partner's consensus. Run the registered relative-standing operator with its default linear link, 2,000 session resamples and 200 shuffles.",
        verdict="met" if decision=="met" else "descriptive",basis=f"The gain was {r['relative_minus_raw']:.5f}. The native reading was {decision}. The sheet treats a miss without a source-calibrated margin as descriptive.",
        limit="A session of strangers for one evening is a room. It gives only a limited comparison with a community. Raters appear in multiple decisions.",
        withheld="The table releases aggregate skills, intervals and control counts.",headline=headline),rows)


def failed(unit,signature,reason):
    raw=gear.ROOT/unit;t=read(raw/"FAILED.json");cost=read(raw/"COST.json")
    if t["unit"]!=unit or signature not in (raw/"execute.stderr.log").read_text() or cost["reservation_sha256"]!=filehash(raw/"RESERVATION.json"):
        raise ValueError("Failure or cost differs")
    review=filehash(STATE/"reviews"/(unit+".json"))
    if filehash(raw/"LOCAL_REVIEW.json")!=review:raise ValueError("Review mismatch")
    path=PUBLIC/(unit+".json")
    save(path,dict(unit=unit,finished=t["at"],terminal_sha256=filehash(raw/"FAILED.json"),review_sha256=review,
                   diagnostic_sha256=filehash(raw/"execute.stderr.log"),cpu_seconds=cost["charged_cpu_seconds"],disposition=reason))
    register(unit,path,dict(question="Do standing marks predict more yes decisions in larger rooms?",
        prediction="Describe how the within-room mark slopes vary with room size. The sheet assigns no scientific verdict.",
        source="Original keyed Columbia Speed Dating Experiment, v1.",sample="No fitted room-size comparison was produced.",
        method="Count distinct attendees by session. Compare neighbourhood income, other-rater ambition and each intended career category separately.",
        verdict="engineering failure",basis=reason,limit="This attempt provides no estimate of how room size changes the weight of a mark.",
        withheld="No numerical scientific result was produced.",headline=None,no_headline="No estimate"),[],status="no estimate")


if __name__=="__main__":
    writing()
    activity()
    relative()
    failed("SZ1-size","NAType","The numeric conversion rejected a missing partner field before fitting.")
    failed("SZ1-size-repair1","Column not found: income","The retry selected the relative-study fields and omitted income before fitting. The corrected column selection passed a complete invented-data test.")
    reports.build()
    reports.build(check=True)
