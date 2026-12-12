"""December 7 LAT1 continuation using the three concordant Contreras items."""
from pathlib import Path
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_lat_0028 as original

NEEDS = ("others", "manage_well")
UNIT = "LAT1-0028-released-codes"


def design(unit):
    if unit != UNIT + "-repair1":
        raise ValueError(unit)
    spec = original.design(original.UNIT)
    spec["inputs"].append(Path(original.__file__))
    spec.update(source="Contreras 1.0.0, concordant original codes, next-day descriptions", peak=1, cap=4000)
    return spec


def fixture():
    return {**original.fixture(), **original.reviewed.diary.fixture(), "included_items": [*NEEDS, "sad"]}


def run(unit, directory, mode):
    table, entry, _, _ = original.binding()
    data = pd.read_csv(table, sep="\t", usecols=["id","day","beep",*NEEDS,"sad"],
                       dtype={"id":"string"}, keep_default_na=False, na_values=["NA",""])
    data = data.dropna(subset=["id","day"]).copy()
    data["ordinal"] = pd.to_numeric(data.day,errors="raise")
    if data.id.nunique() != entry["ordered_people"]:
        raise ValueError("Original shared prompt keys changed")
    ambiguous = data.duplicated(["id","day","beep"],keep=False)
    excluded = int(ambiguous.sum())
    data = data.loc[~ambiguous].copy()
    codes = {}
    for field in (*NEEDS,"sad"):
        values = pd.to_numeric(data[field],errors="raise")
        if not values.dropna().between(0,9).all():
            raise ValueError("Stored value outside published numeric limits")
        codes[field] = sorted(values.dropna().unique().tolist())
        data[field] = -values if field in NEEDS else values
    op = original.reviewed.diary.bundle.operator("pid")
    result = {}
    for need in NEEDS:
        days, observed = original.reviewed.diary.pair_days(data,need,"sad")
        people = pd.factorize(days.id,sort=True)[0]
        fit = op.run(people, days.ordinal.to_numpy(int), days[need].to_numpy(float),
                     days.sad.to_numpy(float), target="next", window=7, skip=0,
                     B=2000, n_shuffle=200, seed=41, m=.003)
        result[need] = dict(shared_prompts=observed, fit=fit)
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit, observed_codes=codes,
           released_coding="Nine response points; reported limits 0–9; exact anchors unspecified; harmonized NA.",
           ambiguous_prompt_rows_excluded=excluded, people=int(data.id.nunique()), panels=result))


def check(unit,directory):
    path = directory/"execute_SUMMARY.json"
    r = read(path)
    if set(r["panels"]) != set(NEEDS) or r["people"] != 23:
        raise ValueError("Incomplete registered descriptions")
    return {path.name:filehash(path)}
