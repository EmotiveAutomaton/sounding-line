"""Original ratings-only projections for the three newly commissioned open sources."""
from hashlib import sha256
from pathlib import Path
import numpy as np
import pandas as pd
from . import week9_local as local
from runners.stage14.common import filehash, read

ROOT_NOTE = local.bundle.gear.REPO / ".agent-state/data_collection_root.json"
WORRY = "real-world-worry-waves"
NEED = "foundational-need-support"
DIARY = "neubauer-need-diary-ewhvs"
WAVES = ("worry","anger","disgust","fear","anxiety","sadness","happiness","relaxation","desire")
MOODS = ("depressed","unhappy","worried","angry","frustrated","happy","joyful","pleased","enjoyment")
EPISODE = [f"{need}{direction}{i}" for need in "rac" for direction in "fs" for i in range(1,4)]


def folder(slug):
    return Path(read(ROOT_NOTE)["root"]) / "open" / slug


def inputs(slug, patterns):
    base = folder(slug)
    manifest = base / "MANIFEST.json"
    index = {Path(r["path"]).name:r for r in read(manifest)["files"]}
    pins = {}
    for pattern in patterns:
        path, = (base/"raw").glob(pattern)
        row = index[path.name]
        if path.stat().st_size != row["bytes"] or filehash(path) != row["sha256"]:
            raise ValueError("Original deposit mismatch: "+path.name)
        pins[path] = row["sha256"]
    docs = [manifest,base/"SOURCE.json",base/"SCHEMA.json",base/"REPORTING_R48.md",base/"CARD.md",ROOT_NOTE,Path(__file__)]
    return [*docs,*pins],pins


def numeric(frame,cols,lo,hi):
    values = frame[list(cols)].apply(pd.to_numeric,errors="coerce")
    return values.where((values>=lo)&(values<=hi))


def worry():
    file = folder(WORRY)/"raw/real_world_worry_waves_dataset.csv"
    cols = [f"{name}_wave{i}" for i in (1,2,3) for name in WAVES]
    f = pd.read_csv(file,usecols=["prolific_id",*cols],dtype={"prolific_id":"string"})
    key = f.pop("prolific_id").str.strip()
    valid = key.notna() & key.ne("")
    ids = key[valid].map(lambda s:sha256(("Sounding Line R39|"+s).encode()).digest())
    if ids.duplicated().any():
        raise ValueError("Platform keys do not identify unique three-wave records")
    f = numeric(f.loc[valid],cols,1,9)
    f.index = ids
    return f,dict(source_rows=len(key),people=len(f),missing_key=int((~valid).sum()),
                  missing=f.isna().sum().to_dict(),range=[1,9])


def episodes():
    blocks = []
    for study,condition in [("1c","regfoc"),("2b","nscond")]:
        path, = (folder(NEED)/"raw").glob("Study "+study+" - *.dat")
        cols = [*EPISODE,*MOODS]
        f = pd.read_csv(path,sep="\t",usecols=[condition,*cols],encoding="utf-8-sig")
        values = numeric(f,cols,1,7)
        values["study"] = study
        values[condition] = pd.to_numeric(f[condition],errors="coerce")
        blocks.append(values)
    f = pd.concat(blocks,ignore_index=True)
    return f,dict(people=len(f),occasions=len(f),study_sizes=f.study.value_counts().to_dict(),
                  missing=f[[*EPISODE,*MOODS]].isna().sum().to_dict(),unit="one released episode per participant")


def neubauer():
    source = folder(DIARY)
    sc = read(source/"SCHEMA.json")
    needs = [k for cols in sc["daily_need_items"].values() for k in cols]
    base = [k[:-3] for k in needs]
    perceived = ["pn_"+k for k in base]
    aff = sc["affect_columns"]
    frame = pd.read_csv(source/"raw/data study 2.dat",sep="\t",usecols=["id","day",*needs,*perceived,*aff])
    if frame[["id","day"]].isna().any().any() or frame.duplicated(["id","day"]).any():
        raise ValueError("Study 2 person-day binding failed")
    for cols,hi in [(needs,7),(perceived,7),(aff,5)]:
        frame[cols] = numeric(frame,cols,1,hi)
    return frame,dict(people=frame.id.nunique(),occasions=len(frame),days_per_person_max=int(frame.groupby("id").size().max()),
                      missing=frame[[*needs,*perceived,*aff]].isna().sum().to_dict())


def fixture():
    f = pd.DataFrame({"v":[1,7,99,np.nan]})
    assert numeric(f,["v"],1,7).v.notna().tolist()==[True,True,False,False]
    return dict(construct="out-of-range, valid endpoints and missing",text_columns_read=0)
