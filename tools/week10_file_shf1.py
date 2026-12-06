"""Render the registered descriptive standing comparisons from verified diary receipts."""
import sys
from tools.week10_file_block6 import record, register, reports, row
from runners.drive.cards.week10_shf1 import spec


def file_unit(unit):
    member, feeling=spec(unit)
    target,result=record(unit)
    counts=result["counts"]
    levels=result["levels"]
    n=counts["n_kept"]
    quantities=[]
    for label,interval,size,obs in (
        ("Within-person slope at the same prompt",levels["within"],levels["people"],levels["prompts"]),
        ("Rank correlation between person means",levels["between"],levels["people"],levels["prompts"]),
        ("Earlier total minus its future mirror",result["total"],n,counts["n_rows"]),
        ("Yesterday minus tomorrow weight",result["lag"],n,counts["n_rows"])):
        if interval.get("est") is not None:
            quantities.append(row(label,interval["est"],size,interval["lo"],interval["hi"],obs=obs))
    quantities.append(row("People with matched temporal windows",n,n,obs=counts["n_rows"],kind="support"))
    controls=result["shuffled"]
    if controls["n"]:
        quantities.append(row("Shuffled comparisons passing",controls["met"],n,obs=controls["n"],kind="control"))
    measure="shame with standing shortfall" if feeling=="int_ashamed" else "pride with standing advantage"
    register(unit,target,dict(question="How does "+measure.split(" with ")[0]+" vary with standing during an interaction?",
        prediction="Describe "+measure+" at the same prompt, over time and between people.",
        source="The openESM "+member+" status diary, using the released interaction ratings.",
        sample="Matched interaction prompts supply the level comparisons. The temporal comparison also requires valid answered-prompt windows.",
        method=result["choices"]+" The temporal fit skips the nearest prompt and uses two-prompt windows. Intervals use 2,000 person resamples; the temporal control requests 200 shuffles.",
        verdict="descriptive",basis="The within-person slope uses changes around each person's mean. The rank correlation compares people's usual ratings. The temporal quantities use the matched prompt windows.",
        limit="Standing and feeling are rated in one sitting about the same interaction. A fall in standing and a feeling that influences later ratings can look alike.",
        withheld="All estimable registered quantities are reported. Unavailable temporal intervals have no estimate.",
        headline=quantities[0]["quantity"]),quantities)


if __name__=="__main__":
    for unit in sys.argv[1:]:
        file_unit(unit)
    reports.build()
    reports.build(check=True)
