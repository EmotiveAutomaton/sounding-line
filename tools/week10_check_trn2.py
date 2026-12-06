"""Known answers for the registered 96-writer planted TRN2 target rehearsal."""
import math


def invented_table(rows, people):
    if len(rows)!=51 or [(int(r["cell"]),int(r["n"])) for r in rows]!=[(i,people) for i in range(1,52)]:
        raise ValueError("TRN2 failed the complete known-answer roster")
    for r in rows:
        if not all(math.isfinite(float(r[k])) for k in ("estimate","lower","upper","rotation_lower","rotation_upper")):
            raise ValueError("Nonfinite comparison")
        if float(r["lower"])>float(r["upper"]):
            raise ValueError("Reversed interval")
    if float(rows[-1]["estimate"]) != 1 or float(rows[-1]["lower"])<1 or float(rows[-1]["upper"])>120:
        raise ValueError("Planted rank or its interval failed")
    for start in (0,25):
        for index in (0,6,12,18,24):
            row=rows[start+index]
            if float(row["estimate"])<=float(row["rotation_upper"]):
                raise ValueError("Planted diagonal fails its shuffle band")
