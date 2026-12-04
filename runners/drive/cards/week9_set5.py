"""Ratings-only admission for the Neubauer Study 2 person-day panel."""
import numpy as np
from . import week9_ratings as source, week9_local as local
from . import week9_set5_fits as fits
from . import week9_set5_nulls as nulls


def design(unit):
    if unit in nulls.UNITS:
        return nulls.design(unit)
    if unit.startswith('SET5-fits-'):
        return fits.design(unit)
    if unit!="SET5-ewhvs-ratings-admission":
        raise ValueError("Unknown SET5 source unit")
    files,pins=source.inputs(source.DIARY,["data study 2.dat","data dictionary.docx","01_descriptive statistics.R"])
    return local.design("SET5","Neubauer et al. Study 2, CC BY 4.0",files,pins,1500,.7)


def fixture():
    return dict(source.fixture(), **fits.fixture(), **nulls.fixture())


def run(unit,directory,mode):
    if unit in nulls.UNITS:
        return nulls.run(unit,directory)
    if unit.startswith('SET5-fits-'):
        return fits.run(unit,directory,mode)
    f,counts=source.neubauer()
    if counts["people"]!=1102 or not 1<=counts["days_per_person_max"]<=10:
        raise ValueError("Study 2 roster differs from packet")
    baseline=[k for k in f if k.startswith("pn_")]
    inconsistent=int((f.groupby("id")[baseline].nunique()>1).any(axis=1).sum())
    if inconsistent:
        raise ValueError("Perceived-need ratings change within a baseline person")
    xy=f[["pa1","pa2"]]-f.groupby("id")[["pa1","pa2"]].transform("mean")
    r=float(xy.corr().iloc[0,1])
    if not np.isfinite(r) or r<=0:
        raise ValueError("Within-person positive-affect control failed")
    local.summary(directory,mode,counts,{"within_person_positive_affect_correlation":r,
                  "inconsistent_baseline_people":inconsistent},{"binding":"ratings and person-days only"})


def check(unit,directory):
    return fits.common.check(unit,directory) if unit in nulls.UNITS else local.checked(unit,directory)
