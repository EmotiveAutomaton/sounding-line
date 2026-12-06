"""Simulate the registered topics-plus-tags contrasts at the real roster size.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5.
Under the null the added block has no independent information. Under the alternative
the planted block improves out-of-fold prediction. Failure direction: a lower
bound above zero on shuffled data can falsely support an added contribution.
Verdict bands per arm, exhaustive: take the smallest planted size meeting the
four-in-five recovery threshold on the registered 32-topic fit, or leave its
margin undetermined. File the full sensitivity table including 16 topics.
"""
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle

SCRIPT="pf_topics_extra.py"
ORIGINAL="SHAPES = [(868, 40, [16, 32]), (1152, 6, [16, 32]), (1104, 1, [8, 16, 32]), (2379, 3, [16, 32])]"
SHAPE="SHAPES = [(868, 100, [16, 32])]"
FILES=(SCRIPT,"ops/op_topics.py","ops/op_topics_extra.py")


def adapt(text):
    if text.count(ORIGINAL)!=1:
        raise ValueError("Original shape binding changed")
    return text.replace(ORIGINAL,SHAPE)


def design(unit):
    if unit!="TXT1-cal":
        raise ValueError(unit)
    members=bundle.materialize()
    pins={bundle.BASE/k:members[bundle.BASE/k] for k in FILES}
    return dict(inputs=[*pins,Path(bundle.__file__)],expected=pins,operations=["execute"],
                source="Invented topic and tag worlds at 868 writers by 100 comments",cap=40000,peak=2.5)


def margins(rows):
    result={}
    for kind,world,passed,metric in (("extra_adds","TAGS","ea_met","med_bmt"),
                                      ("topics_add","TOPICS","ta_met","med_bme")):
        candidates=[r for r in rows if int(r["k"])==32 and r["source"]==world and float(r[passed])>=.8]
        first=min(candidates,key=lambda r:float(r["size"])) if candidates else None
        result[kind]=dict(size=float(first["size"]),gain=float(first[metric])) if first else None
    return result


def fixture():
    code=(bundle.BASE/SCRIPT).read_text("utf8")
    assert adapt(code).replace(SHAPE,ORIGINAL)==code
    rows=[dict(k=32,source="TAGS",ea_met=.8333,size=.3,med_bmt=.24),
          dict(k=32,source="TAGS",ea_met=.6667,size=.2,med_bmt=.12)]
    assert margins(rows)==dict(extra_adds=dict(size=.3,gain=.24),topics_add=None)
    compile(adapt(code),SCRIPT,"exec")
    return dict(recovery_boundary=True,shape_only_change=True,missing_margin=True)


def run(unit,directory,mode):
    if mode!="execute":
        raise ValueError(mode)
    folder=directory/"calibration"
    (folder/"ops").mkdir(parents=True,exist_ok=True)
    script=folder/SCRIPT
    script.write_bytes(adapt((bundle.BASE/SCRIPT).read_text("utf8")).encode())
    for name in FILES[1:]:
        shutil.copyfile(bundle.BASE/name,folder/name)
    table=folder/"simulations.tsv"
    with (folder/"runtime.log").open("wb") as log:
        subprocess.run([sys.executable,"-B",str(script)],cwd=folder,check=True,stdout=log,stderr=log,
                       env={**os.environ,"PF_OUT":str(table),"PF_NREP":"6"})
    with table.open(encoding="utf8") as stream:
        rows=list(csv.DictReader((line for line in stream if not line.startswith("#")),delimiter="\t"))
    expected={(k,s,size) for k in (16,32) for s in ("TOPICS","TAGS","BOTH","SAME","SHARE","NONE")
              for size in ([0.] if s=="NONE" else [0.,.1,.2,.3] if s=="SHARE" else [.1,.2,.3])}
    if {(int(r["k"]),r["source"],float(r["size"])) for r in rows}!=expected or len(rows)!=len(expected):
        raise ValueError("Incomplete calibration table")
    if any((int(r["W"]),int(r["T"]),int(r["N_REP"]))!=(868,100,6) for r in rows):
        raise ValueError("Unexpected calibration shape")
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,source_sha256=filehash(bundle.BASE/SCRIPT),
           adapted_sha256=filehash(script),table_sha256=filehash(table),cells=rows,margins=margins(rows)))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json";v=read(path)
    if v["unit"]!=unit or margins(v["cells"])!=v["margins"] or filehash(directory/"calibration/simulations.tsv")!=v["table_sha256"]:
        raise ValueError("Calibration receipt differs")
    return {path.name:filehash(path)}
