"""File verified TXT1 aggregate rows from the installed selector."""
import csv
import math
import sys

from runners.drive.cards import week10_bundle
from tools.week10_check_txt1 import planted
from tools.week10_file_block6 import PUBLIC, STATE, filehash, gear, read, register, reports, row, save

TRAITS = ("Openness", "Neuroticism", "Extraversion", "Agreeableness", "Conscientiousness")


def file_failed():
    unit="TXT1-research"
    folder=gear.ROOT/unit
    review=STATE/"reviews"/(unit+".json")
    failed,sub,cost=[read(folder/n) for n in ("FAILED.json","SUBMITTED.json","COST.json")]
    native=read(STATE/"block-17"/(unit+".exit.json"))["native"]
    assert failed["submitted"] and sub["source"]=="pandora-tmp2-tp72"
    assert sub["entry"]==read(review)["r48"]["entry_sha256"]
    assert native==22 and read(folder/"EXIT.json")["code"]==4
    assert cost["reservation_sha256"]==filehash(folder/"RESERVATION.json")
    assert not (folder/"COMPLETE.json").exists() and not list((folder/"gated-return").glob("*"))
    target=PUBLIC/(unit+".json")
    save(target,dict(unit=unit,finished=failed["at"],terminal_sha256=filehash(folder/"FAILED.json"),
                     entry_sha256=sub["entry"],review_sha256=filehash(review),native_exit=native,
                     launcher_exit=4,cpu_seconds_charged=cost["charged_cpu_seconds"],released_tables=[]))
    register(unit,target,dict(question="Do topics and tags together predict traits better than either alone?",
        prediction="Each added feature block improves held-out writer prediction.",
        source="PANDORA, Gjurković et al. (2021).",sample="Analytical sample size unavailable.",
        method="The registered entry compares topic shares and nineteen trained tags on held-out writers.",
        verdict="could not say",basis="The launcher returned 4 and the native job returned 22. The pinned reader includes extra channels; the submitted adapter required exactly nineteen output names.",
        limit="This attempt provides no estimate of the gain from adding tags or topics.",
        withheld="The gate released no table. A repaired attempt has its own record.",
        no_headline="No estimate or interval was released."),[],sealed=True,status="no release")


def file_unit(unit):
    if unit=="TXT1-research" and (gear.ROOT/unit/"FAILED.json").is_file():
        return file_failed()
    if unit not in ("TXT1-rehearsal","TXT1-research","TXT1-research-tags1"):
        raise ValueError(unit)
    fixture = unit.endswith("rehearsal")
    n = 200 if fixture else 868
    folder = gear.ROOT/unit
    review = STATE/"reviews"/(unit+".json")
    terminal, sub, cost = (read(folder/name) for name in ("COMPLETE.json","SUBMITTED.json","COST.json"))
    raw = folder/"gated-return/comparisons.csv"
    assert terminal["unit"]==unit and terminal["verified"] and terminal["review"]==filehash(review)
    assert terminal["aggregates"]=={raw.name:filehash(raw)} and read(folder/"EXIT.json")["code"]==0
    assert sub["entry"]==read(review)["r48"]["entry_sha256"]
    assert sub["source"]==("tp72-fixture" if fixture else "pandora-tmp2-tp72")
    assert cost["reservation_sha256"]==filehash(folder/"RESERVATION.json")
    with raw.open(newline="") as stream:
        cells=list(csv.DictReader(stream))
    if fixture:
        planted(cells)
    ids=tuple(int(c["cell"]) for c in cells)
    forms={tuple(range(1,11)):"fine",(1,2):"coarse",(0,):"summary"}
    form=forms[ids]
    op=week10_bundle.operator("topics_extra")
    margins=read(PUBLIC/"TXT1-cal.json")["summary"]["margins"]
    rows, readings=[], []
    for c in cells:
        assert int(c["n"])==n
        i=int(c["cell"])
        estimate,lo,hi=(float(c[k]) for k in ("estimate","lower","upper"))
        assert all(map(math.isfinite,[estimate,lo,hi])) and lo<=hi
        if i==0:
            rows.append(row("Mean gain from adding tags across five traits",estimate,n,lo,hi,unit="people"))
            continue
        trait=TRAITS[(i-1)//2]
        kind="topics_add" if i%2 else "extra_adds"
        label=trait+" / "+("adding topics to tags" if i%2 else "adding tags to topics")
        a,b=(float(c[k]) for k in ("rotation_lower","rotation_upper"))
        count,total=(int(c[k]) for k in ("shuffle_met","shuffles"))
        assert math.isfinite(a) and math.isfinite(b) and a<=b and 0<=count<=total==200
        panel={op.KIND_DIFF[kind]:dict(est=estimate,lo=lo,hi=hi,band_hi=b),
               "shuffles":{kind:dict(met=count,n=total)}}
        result=dict(score_names=[trait],combined={trait:panel})
        v=op.verdict(result,kind,trait,margins[kind]["gain"])["verdict"]
        readings.append(label+" "+v)
        rows.extend([row(label,estimate,n,lo,hi,obs=100*n,unit="people"),
                     row(label+" / permutation band centre",(a+b)/2,n,a,b,kind="control",obs=200,unit="people"),
                     row(label+" / shuffled passes",count,n,kind="control",obs=total,unit="people")])
    target=PUBLIC/(unit+".json")
    save(target,dict(unit=unit,finished=terminal["at"],submitted=sub["at"],image=sub["image"],
         terminal_sha256=filehash(folder/"COMPLETE.json"),review_sha256=filehash(review),
         entry_sha256=sub["entry"],gated_table_sha256=filehash(raw),form_released=form,
         cells=len(cells),people=n,cpu_seconds_charged=cost["charged_cpu_seconds"]))
    register(unit,target,dict(question="Do topics and tags together predict traits better than either alone?",
        prediction="Each added feature block should improve held-out writer prediction beyond its permutation band.",
        source=("Invented writers on the reviewed Spark image." if fixture else
                "PANDORA, Gjurković et al. (2021), under the retained aggregate-reporting terms."),
        sample=f"{n} "+("invented" if fixture else "previously released TOP1")+" writers, with 100 comments each.",
        method="Fit 32 topics on training writers. Compare topic shares, 19 trained tag means and both together on held-out writers. Gains are differences in held-out Spearman rank correlation. Each interval uses 2,000 whole-writer draws. The band uses 200 permutations of trait labels. A separate 200 shuffles test the added block. The calibration fixed gain margins of 0.2297 for topics and 0.2554 for tags.",
        verdict="planted signals recovered" if fixture else ("missed" if readings and all(v.endswith(" missed") for v in readings) else ("see each trait comparison" if readings else "descriptive pooled gain")),
        basis=(". ".join(readings)+"." if readings else "The selector returned the pooled mean gain with its joint whole-writer interval."),
        limit=("The two independent signals were deliberately planted." if fixture else
               "Traits have mixed source units in the release. Topic and tag scores come from the same writing on one site."),
        withheld={"fine":"All ten registered trait comparisons were released.",
                  "coarse":"Only the two registered comparisons for Openness were released.",
                  "summary":"Only the mean gain from adding tags was released."}[form],headline=rows[0]["quantity"]),rows,sealed=True)


if __name__=="__main__":
    for unit in sys.argv[1:]:
        file_unit(unit)
    reports.build()
    reports.build(check=True)
