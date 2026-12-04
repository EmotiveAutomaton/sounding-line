"""Bound rating fields for the six additional long diaries in SET8.

DESIGN CHECK (2026-12-03). Lessons read: LESSONS sections 2–5 on original
codes, measurement support, dependence and the metered queue.
Gates, null/alternative/direction: under the null a person need not preserve
her rank across day halves. Under the alternative planted personal slopes
repeat positively. Independent replay and the parent planted-slope control
guard the direction. A refusal such as 99 included as a high rating could
create spurious stability under either hypothesis. The fixture excludes it.
Verdict bands per arm, exhaustive: a supported count is descriptive, no
variation or insufficient people gives no estimate, an undefined correction
omits that draw, and a failed control or mismatched replay holds the run.
"""
from pathlib import Path

import pandas as pd

from . import week9_atl4 as atlas, week9_local as local
from runners.stage14.common import read


# Source-dictionary ranges for substantive responses, inclusive. A score of
# 99 in 0066 means refused. The two scores in 0015 are released means.
BINDINGS = {
    "0004": ({"anxious": (1, 5), "calm": (1, 5)}, {"social_number": (1, 6)}),
    "0015": ({"pa": (1, 7), "na": (1, 7)}, {"learning_goal_achievement": (0, 4)}),
    "0033": ({"angry": (0, 100), "down": (0, 100)}, {"avoid_people": (0, 100)}),
    "0037": ({"happy": (0, 100), "down": (0, 100)}, {"pos_social": (0, 100)}),
    "0040": ({"stressed": (1, 5)}, {"social_level": (1, 5)}),
    "0066": ({"happy": (1, 5), "angry": (1, 5)}, {"urine_leak": (1, 5), "stool_leak": (1, 5)}),
}
PREFIX = "SET8-long-"


def selection(unit):
    member, feeling = unit.removeprefix(PREFIX).split("-")
    feelings, predictors = BINDINGS[member]
    if not unit.startswith(PREFIX) or feeling not in feelings:
        raise ValueError("Unregistered long-diary unit")
    return member, feeling, {feeling: feelings[feeling], **predictors}


def source(unit):
    member, feeling, fields = selection(unit)
    slug = "openesm-" + member
    root = atlas.week8_adm2.data_root()
    registry = root / "_registry/REGISTRY.json"
    rights = root / "_registry/REPORTING_R48_INDEX.json"
    entry, = [r for r in read(registry)["sources"] if r["slug"] == slug]
    terms, = [r for r in read(rights)["sources"] if r["slug"] == slug]
    folder = (root / "open" / slug).resolve()
    if entry["status"] != "held" or entry["path"] != "open/" + slug or terms["r48_class"] != "P":
        raise ValueError("Source edition or reporting class changed")
    info = (root / entry["source"]).resolve()
    card = (root / terms["card"]).resolve()
    original, = [r for r in read(info)["local_files"] if r["path"].lower().endswith("_ts.tsv")]
    table = (root / original["path"]).resolve()
    for p in (info, card, table):
        p.relative_to(folder)
    inventory = atlas.OLD / "execute_INVENTORY.json"
    receipt = atlas.OLD / "COMPLETE.json"
    inv = read(inventory)[member]
    if inv["clock"] != "day" or inv["median_days_per_observed_person"] < 30 or original["sha256"] != inv["table_sha256"]:
        raise ValueError("ADM3 original or long-day roster differs")
    if not fields.keys() <= {r["field"] for r in inv["fields"]}:
        raise ValueError("Missing ADM3 field")
    metadata = folder / "DOCUMENTED_METADATA.json"
    pins = {table: inv["table_sha256"], metadata: inv["dictionary_sha256"],
            inventory: read(receipt)["results"][inventory.name], card: terms["card_sha256"]}
    return table, pins, [info, registry, rights, receipt, atlas.CATALOG, Path(atlas.__file__),
                         Path(atlas.week8_adm2.__file__), Path(__file__)]


def design(unit):
    member, _, _ = selection(unit)
    _, pins, inputs = source(unit)
    from . import week9_set8
    return local.design("SET8", f"openESM {member}, class P, long-diary binding",
                        [*pins, *inputs, Path(week9_set8.__file__)], pins, 18000, 1.8, [atlas.REPLAY])


def numeric(series, bounds):
    v = pd.to_numeric(series, errors="coerce")
    return v.where(v.between(*bounds))


def fixture():
    v = numeric(pd.Series(["1", "5", "99", "", "0"]), (1, 5))
    assert list(v.dropna()) == [1, 5] and v.isna().sum() == 3
    assert numeric(pd.Series(["2.5"]), (1, 7)).iloc[0] == 2.5
    assert len(BINDINGS) == 6
    return {"refusal_and_blank_excluded": True, "released_mean_preserved": True}


def run(unit, directory, mode):
    from . import week9_set8
    member, y, bounds = selection(unit)
    table, _, _ = source(unit)
    frame = pd.read_csv(table, sep="\t", usecols=["id", "day", *bounds], dtype="string")
    frame = frame.loc[frame.id.notna() & frame.id.str.strip().ne("")].copy()
    frame["day"] = numeric(frame.day, (0, 9999))
    frame = frame.loc[frame.day.notna() & frame.day.eq(frame.day.round())].copy()
    for field, limits in bounds.items():
        frame[field] = numeric(frame[field], limits)
    max_days = int(frame.groupby("id").day.nunique().max()) if len(frame) else 0
    counts = [k for k in week9_set8.COUNTS if k <= max_days]
    if not counts:
        raise ValueError("No registered day count available")
    valid_y = frame[y].dropna()
    floor = float(valid_y.eq(bounds[y][0]).mean()) if len(valid_y) else None
    cell = {"floor_share": floor, "plain_description_only": floor is None or atlas.cutoff(floor)}
    pairs = {}
    for x in BINDINGS[member][1]:
        paired = frame[["id", "day", y, x]].dropna()
        days = paired.groupby(["id", "day"], as_index=False, sort=True)[[y, x]].mean()
        pairs[x] = {}
        for k in counts:
            roster = days.groupby("id")[x].transform("size") >= k
            if days.loc[roster, x].nunique() < 2:
                cnt = dict(k=k, total_people_with_pair=days.id.nunique(), people_with_k=days.loc[roster,"id"].nunique(),
                           valid_days=len(days), complete_prompts=len(paired))
                reading = dict(full_diary_floor=floor, plain_description_only=cell["plain_description_only"],
                               void_reason="Insufficient observed predictor variation for this day count", draws=[])
            else:
                cnt, reading = week9_set8.sample_count(member, y, x, k, days, len(paired), bounds[x], cell)
            pairs[x][str(k)] = dict(counts=cnt, readings=reading)
    info = read(atlas.week8_adm2.data_root() / "open" / ("openesm-" + member) / "SOURCE.json")
    credit = f"{info['title']}, {info['licence']['name']}. {info['licence']['url']}. Fields and recall periods are documented in the SET8 design."
    local.summary(directory, mode, dict(predictors=len(pairs), day_counts=len(counts)),
                  week9_set8.fixture(), dict(member=member, feeling=y, pairs=pairs, source_credit=credit))
