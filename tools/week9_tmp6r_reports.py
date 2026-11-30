"""Verify TMP6r receipts and file only released conversation tables."""
from pathlib import Path
import csv
import io
import json
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import filehash,read
from tools import r48_reports as reports,week9_queue as queue
from tools.week8_filing import write
from tools.week9_first_block_reports import cell,PUBLIC

SOURCE="CANDOR Tabular from BetterUp Labs, BetterUp, Inc.; Reece et al. (2023), The CANDOR corpus, Science Advances 9, eadf3197. [Tabular release](https://huggingface.co/datasets/betterup/candor-tabular)."


def project(block):
    folder=queue.STATE/f"block-{block}"
    plan=read(folder/"plan.json")
    specs=read(reports.SPECS);locks=read(reports.SEALED)
    for item in plan["units"]:
        if item["card"]!="TMP6r":continue
        unit=item["unit"];key="W9-"+unit
        d=queue.gear.ROOT/unit
        ok=(d/"COMPLETE.json").is_file()
        marker=d/("COMPLETE.json" if ok else "FAILED.json")
        term=read(marker)
        cost=read(d/"COST.json");review=read(ROOT/item["review"])
        assert filehash(ROOT/item["review"])==item["review_sha256"]
        assert filehash(d/"RESERVATION.json")==cost["reservation_sha256"]
        assert read(d/"SUBMITTED.json")["entry"]==review["r48"]["entry_sha256"]
        exit_info=read(d/"EXIT.json")
        native=0 if ok else read(folder/(unit+".exit.json"))["native"]
        receipt=dict(unit=unit,card="TMP6r",terminal=marker.stem,terminal_at=term["at"],terminal_sha256=filehash(marker),
                     review_sha256=item["review_sha256"],cost_sha256=filehash(d/"COST.json"),charged_cpu_seconds=cost["charged_cpu_seconds"],
                     elapsed_seconds=exit_info["elapsed_seconds"],launcher_exit=exit_info["code"],native_exit=native)
        fixture=review["source"]=="tp72-fixture"
        rows=[];sizes=set()
        if ok:
            assert term["verified"] and term["review"]==item["review_sha256"] and exit_info["code"]==0 and term["aggregates"]
            receipt["aggregates"]=term["aggregates"]
            # Keep each released CSV byte-for-byte, including all 200 indexed rotations.
            dest=PUBLIC/unit;dest.mkdir(exist_ok=True)
            for name,digest in term["aggregates"].items():
                p=d/"gated-return"/name
                assert name in review["tables"] and filehash(p)==digest
                shutil.copyfile(p,dest/name)
                with p.open(newline="") as f:
                    for r in csv.DictReader(f):
                        n=int(r["n"]);sizes.add(n)
                        if "rotated_000" in r and "estimate" not in r:continue
                        label=" / ".join(r[k] for k in ("reading","outcome","rater","trait") if k in r) or "pooled"
                        rows.append(cell(label,r.get("value",r.get("estimate")),n,"people",(r["lo"],r["hi"])))
                        for prefix in ("iso","rot"):
                            if prefix+"Lo" in r:rows.append(cell(label+" / "+prefix+" reference",r[prefix+"Median"],n,"people",(r[prefix+"Lo"],r[prefix+"Hi"])))
            assert len(sizes)==1 and min(sizes)>=11 and rows
        else:
            assert term["submitted"] and exit_info["code"]!=0
        record=PUBLIC/(unit+".json");write(record,json.dumps(receipt,indent=2)+"\n")
        buf=io.StringIO(newline="");w=csv.DictWriter(buf,reports.FIELDS,lineterminator="\n");w.writeheader();w.writerows(rows)
        table=reports.OUT/(key+".csv");write(table,buf.getvalue());locks[key]=filehash(table)
        basis=("The invented conversations passed the installed gate." if fixture else "A common speaker roster released a registered comparison.") if ok else {
            12:"The original pilot returned native exit 12. It released no estimate or roster count. The code does not distinguish the failed release test.",
            71:"No previously disclosed roster met all registered eligibility requirements. The bounded retry closes the row.",
            72:"The producer supplied no eligible comparison on the fixed roster. The bounded retry closes the row.",
            73:"No registered release form passed on the fixed roster. The bounded retry closes the row."}[native]
        s=dict(week=9,short="Can the equal-turn conversation reader release its registered table?",question="Can the equal-turn conversation reader release its registered table?",
               source="Invented conversations in the pinned TP72 target image." if fixture else SOURCE,
               sample=f"{min(sizes)} speakers." if ok else "The sealed job released no analytical sample size.",
               method="Five hash-selected turns per speaker in one complete-rating conversation with at least 100 turns for that speaker. Common eligibility across own and partner outcomes. Two matched random-head controls. Fine, coarse and pooled forms use the installed selector.",
               verdict=("rehearsal passed" if fixture else "pilot released") if ok else "withheld",basis=basis,
               prediction="Worry and unpleasant outputs track own bad feeling beyond matched controls. Need tags do not track traits beyond controls.",
               limit="One roster and one release test; a refusal says nothing about the cells. The reader was trained on writing. These spoken turns were transcribed by a machine.",
               record=record.relative_to(ROOT).as_posix(),status="released aggregates" if ok else "withheld",
               withheld="Only the gated form is recorded." if ok else "No scientific estimate was released.")
        if "known-roster" in unit:s["method"]+=" The retry requires every member of a previously disclosed roster to qualify."
        if "hundred-turns" in unit:
            s["method"]=s["method"].replace("Five hash-selected","One hundred hash-selected")
            s["question"]="Do writing-trained scores track speakers' own affect and enjoyment at 100 turns?"
            s["short"]="Do reader scores track speakers' ratings at 100 turns?"
            s["verdict"]="affect table released; trait comparison withheld"
            s["basis"]="The worry score correlated positively with the recorded affect and enjoyment ratings and exceeded both matched reference bands. None of the five unpleasant tags exceeded both bands for affect. The coarse form supplied no trait table, so the trait prediction remains open."
            s["sample"]=f"{min(sizes)} speakers with 100 turns apiece in a qualifying conversation."
            s["withheld"]="The installed selector released the coarse affect form and its 200 indexed rotations. It withheld the trait table."
        s["class"]="S"
        if rows:s["headline"]=rows[0]["quantity"]
        else:s["no_headline"]="No estimate returned"
        specs[key]=s
    for path,obj in [(reports.SPECS,specs),(reports.SEALED,locks)]:write(path,json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
    reports.build();reports.build(check=True)


if __name__=="__main__":
    project(int(sys.argv[1]))
