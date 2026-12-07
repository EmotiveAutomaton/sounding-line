"""Room size and relative standing in the original keyed Columbia sessions.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 2, 3 and 5.
Under the null the session-level slopes need not increase with room size.
Under the alternative a mark predicts a yes more strongly in larger sessions.
Failure direction: numbering careers as if they were ordered would create a
spurious trend. Describe each named category against the rest separately.
Omit the focal rater's entire contribution to the partner consensus.
Verdict bands per arm, exhaustive: size slopes are descriptions. Relative
intelligence can meet the operator's positive rule; all other estimable fits
are descriptive without a calibrated margin. Insufficient support is void.
"""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, read, filehash
from . import week10_bundle as bundle, week8_gat3 as dating

BOOK = "bd8a332159f4eee9e32ab3ab841801863b98e9b75196a40fa64d288d4bfc056e"
UNITS = ("SZ1-size", "SZ1-relative", "SZ1-size-repair1")


def design(unit):
    if unit not in UNITS:
        raise ValueError(unit)
    schema, archive, receipt = dating.source()
    with ZipFile(archive) as z:
        book = z.read(receipt["codebook_member"])
        if sha256(book).hexdigest() != BOOK or any(term not in book.lower() for term in (b"wave:",b"career_c:",b"income:",b"pid:")):
            raise ValueError("The original room, career and income dictionary differs")
    op = bundle.BASE/"ops/op_awards.py"
    pins = {archive:dating.PIN, op:bundle.materialize()[op]}
    failure = [bundle.gear.ROOT/"SZ1-size/FAILED.json"] if unit.endswith("repair1") else []
    return dict(inputs=[schema,*pins,*failure,Path(dating.__file__),Path(bundle.__file__)], expected=pins,
                operations=["execute"],cap=9000,peak=2.5,source="Keyed Columbia dating sessions, original coded fields")


def slope(x,y):
    x=np.asarray(x,dtype=float)
    y=np.asarray(y,dtype=float)
    dx=x-x.mean()
    ss=dx@dx
    return float(dx@(y-y.mean())/ss) if ss>0 else None


def room_sizes(f):
    roster=pd.concat([f[["wave","iid"]],f[["wave","pid"]].rename(columns={"pid":"iid"})]).dropna().drop_duplicates()
    if roster.groupby("iid").wave.nunique().gt(1).any():
        raise ValueError("A participant occurs in more than one wave")
    return roster.groupby("wave").size()


def partner_field(frame,field):
    fields=frame.dropna(subset=["wave","iid"]).groupby(["wave","iid"])[field]
    values=fields.first().where(fields.nunique()==1)
    keys = pd.MultiIndex.from_frame(frame[["wave","pid"]])
    return pd.Series(values.reindex(keys).to_numpy(dtype=float, na_value=np.nan), index=frame.index)


def size_fit(f,sizes,x):
    use=f.assign(mark=x).dropna(subset=["iid","pid","wave","dec","mark"])
    rows=[]
    for room,part in use.groupby("wave"):
        value=slope(part.mark,part.dec)
        if value is not None:
            rows.append((room,sizes[room],value))
    contributing = use.loc[use.wave.isin([r[0] for r in rows])]
    result=dict(people=int(contributing.iid.nunique()), dates=len(contributing), estimable_rooms=len(rows))
    if len(rows)<2 or len({r[1] for r in rows})<2:
        return result | dict(estimate=None,reason="Fewer than two distinct estimable room sizes")
    _,size,values=np.array(rows).T
    rng=np.random.default_rng(41)
    draws=[]
    for ids in rng.integers(len(rows),size=(2000,len(rows))):
        value=slope(size[ids],values[ids])
        if value is not None:
            draws.append(value)
    limits=np.quantile(draws,[.025,.975]).tolist() if draws else [None,None]
    return result | dict(estimate=slope(size,values),lo=limits[0],hi=limits[1],valid_draws=len(draws),
                         sessions=[dict(size=int(n),slope=v) for _,n,v in rows])


def input_fields(unit):
    if unit == "SZ1-relative":
        marks = ["intel"]
    elif unit in ("SZ1-size", "SZ1-size-repair1"):
        marks = ["amb", "income", "career_c"]
    else:
        raise ValueError(unit)
    return ["wave", "iid", "pid", "dec", *marks]


def fixture():
    f=pd.DataFrame(dict(wave=[1,1,1,1,2,2],iid=[1,2,2,1,4,5],pid=[2,1,3,3,5,4],
                        career_c=[1,2,2,1,1,2], amb=[1,3,8,2,7,10],intel=[3,5,4,7,3,7],attr=np.nan))
    assert input_fields("SZ1-size-repair1")==input_fields("SZ1-size")
    assert set(input_fields("SZ1-size-repair1"))=={"wave","iid","pid","dec","amb","income","career_c"}
    assert input_fields("SZ1-relative")==["wave","iid","pid","dec","intel"]
    assert room_sizes(f).tolist()==[3,2]
    assert partner_field(f,"career_c").iloc[:2].tolist()==[2,1]
    f["income"] = pd.array([100,None,None,100,None,100],dtype="Int64")
    found = partner_field(f,"income")
    assert pd.isna(found.iloc[0]) and found.iloc[1]==100 and pd.isna(found.iloc[2])
    assert dating.consensus(f).c_amb.iloc[3]==8
    assert slope([2,4,6],[1,2,3])==.5 and slope([1,1],[2,3]) is None
    return dict(original_wave_room=True,count_distinct_attendees=True,career_nominal=True,exclude_own_vote=True)


def run(unit,directory,mode):
    if mode!="execute" or unit not in UNITS:
        raise ValueError((unit,mode))
    _,archive,rec=dating.source()
    selected = input_fields(unit)
    with ZipFile(archive) as z,z.open(rec["csv_member"]) as stream:
        f=pd.read_csv(stream,usecols=selected,encoding="latin1",dtype="string")
    if "income" in f:
        f["income"]=f.income.str.replace(",","",regex=False)
    f=f.apply(pd.to_numeric,errors="coerce")
    sizes=room_sizes(f)
    if f.wave.isna().any():
        raise ValueError("Unbound session")
    f["dec"]=f.dec.where(f.dec.isin([0,1]))
    for k in dating.RATINGS:
        if k not in f:
            f[k]=np.nan
    eligible=f.dropna(subset=["iid","pid"]).copy()
    consensus=dating.consensus(eligible)
    if unit=="SZ1-relative":
        use=consensus.dropna(subset=["c_intel","dec"])
        op=bundle.operator("awards")
        result=op.relative(use.dec.to_numpy(),use.c_intel.to_numpy(),use.wave.to_numpy(),B=2000,n_shuffle=200,seed=41)
        q=dict(result=result,decision=op.verdict(result,"relative_beats_raw"),raters=int(use.iid.nunique()))
    else:
        income=partner_field(f,"income")/10000.
        career=partner_field(f,"career_c").where(lambda x:x.isin(range(1,18)))
        marks={"partner income per 10000 dollars":income,"other-rater ambition per rating point":consensus.c_amb}
        for code in range(1,18):
            marks[f"partner intended career {code} versus other fields"]=career.eq(code).astype(float).where(career.notna())
        q=dict(panels={k:size_fit(f,sizes,x) for k,x in marks.items()})
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,dictionary_sha256=BOOK,rooms=len(sizes),
          distinct_attendees=int(sizes.sum()),room_sizes=sorted(int(v) for v in sizes),**q))


def check(unit,directory):
    p=directory/"execute_SUMMARY.json"
    v=read(p)
    if v["unit"]!=unit or v["dictionary_sha256"]!=BOOK or v["rooms"]!=len(v["room_sizes"]):
        raise ValueError("Room binding differs")
    if unit=="SZ1-relative" and v["result"]["shuffles"]["relative_beats_raw"]["n"]!=200:
        raise ValueError("Relative-score shuffle control incomplete")
    if unit.startswith("SZ1-size") and len(v["panels"])!=19:
        raise ValueError("Missing mark descriptions")
    return {p.name:filehash(p)}
