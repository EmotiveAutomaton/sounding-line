"""Known-answer checks for the whole-roster MNP1 planted target rehearsal."""
import math


def planted(rows):
    if [(int(r["cell"]),int(r["n"])) for r in rows] != [(k,805) for k in range(1,7)]:
        raise ValueError("Incomplete planted panel")
    for r in rows:
        for prefix in ("", "control_"):
            values = [float(r[prefix+k]) for k in ("estimate","lower","upper")]
            if not all(map(math.isfinite,values)) or values[1]>values[2]:
                raise ValueError("Invalid planted interval")
            if int(r[prefix+"shuffles"])!=200:
                raise ValueError("Incomplete planted shuffle control")
    for prefix in ("", "control_"):
        for r in rows[:3]:
            if float(r[prefix+"lower"])<=0 or int(r[prefix+"shuffle_met"])>20:
                raise ValueError("Planted product not recovered")
        if float(rows[4][prefix+"upper"])>=1:
            raise ValueError("Pure sum not distinguished")
