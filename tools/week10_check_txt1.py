"""Check the independent topic and tag plants on the invented writer panel."""
import math


def planted(rows):
    if [(int(r["cell"]),int(r["n"])) for r in rows] != [(i,200) for i in range(1,11)]:
        raise ValueError("Expected ten invented comparisons on one roster")
    for r in rows:
        lo,hi,band_lo,band_hi = (float(r[k]) for k in ("lower","upper","rotation_lower","rotation_upper"))
        if not all(map(math.isfinite,(lo,hi,band_lo,band_hi))) or not (lo<=hi and band_lo<=band_hi):
            raise ValueError("Invalid invented interval")
        if lo<=max(0,band_hi) or int(r["shuffles"])!=200 or not 0<=int(r["shuffle_met"])<=20:
            raise ValueError("Independent signal or its shuffled negative control failed")
