"""Prepare the single registered TMP6r recovery and its gated successor."""
import csv
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week9_prepare_tmp6r as first
from runners.stage14.common import read,filehash

NODE=first.package.LIB/"week9_tmp6r_known.py"
PILOT="TMP6r-known-roster-five-turns"
FULL="TMP6r-known-roster-hundred-turns"
PROOF=first.tool.STATE/"fixtures/TMP6r-known-roster.json"
MODULES=[*first.MODULES,NODE]


def prepare(full):
    native=first.tool.STATE/"block-5"/(first.PILOT+".exit.json")
    if read(native)["native"]!=12:raise ValueError("Original pilot did not reach the registered retry")
    cfg=first.trt.producer.configuration("fixture",True)|dict(fixture=True,rounds=5)
    # Exercise the new receiver using the existing constructed harness, including its withheld case.
    first.NODE,first.MODULES,first.PROOF=NODE,MODULES,PROOF
    if not full:first.prep_fixture(cfg)
    prior=first.tool.STATE/"reviews"/(first.FIX+".json")
    target=dict(unit=first.FIX,review=filehash(prior),people=24)
    if read(PROOF)["expected_rows"]!=read(Path(read(prior)["r48"]["rehearsal"]))["expected_rows"]:
        raise ValueError("Changed target forms or constructed counts")
    cfg["prior"],receipts=first.prior_conversations()
    cfg["fixture"]=False
    pins=[native,*first.trt.producer.inputs(),*MODULES,first.package.SUPPORT,first.package.RELEASE,
          Path(first.package.__file__),Path(first.__file__),Path(__file__),*receipts,first.gear.AUTHORITY.with_name("TMP6r.md")]
    if full:
        folder=first.gear.ROOT/PILOT
        review=first.tool.STATE/"reviews"/(PILOT+".json")
        term=read(folder/"COMPLETE.json")
        elapsed=read(folder/"EXIT.json")
        if not term["verified"] or term["unit"]!=PILOT or term["review"]!=filehash(review) or elapsed["code"]!=0:
            raise ValueError("Retry did not release a verified pilot")
        if not term["aggregates"] or not set(term["aggregates"])<=set(first.TABLES):
            raise ValueError("Unregistered pilot form")
        for name,digest in term["aggregates"].items():
            table=folder/"gated-return"/name
            if filehash(table)!=digest:raise ValueError("Pilot return differs")
            pins.append(table)
        if 40*elapsed["elapsed_seconds"]>=20000*2/3:
            raise ValueError("Projected hundred rounds exceed the cost envelope")
        cfg["rounds"]=100
        pins.extend([review,folder/"COMPLETE.json",folder/"EXIT.json"])
    unit=FULL if full else PILOT
    print(unit,first.tool.admit(unit,"TMP6r","candor-tmp3-tp72",20000,first.TABLES,
          first.package.package(NODE,MODULES,cfg,20000),PROOF,pins,target_fixture=target))


if __name__=="__main__":
    prepare(sys.argv[1:]==["--full"])
