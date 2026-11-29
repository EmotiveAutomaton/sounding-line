"""Size a cumulative trait run from an observed public pilot and rehearse its exact path."""
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.stage14.common import filehash, freeze, read
from tools import week9_prepare_trt1 as pilot

tool, package, gear = pilot.tool, pilot.package, pilot.gear
NODE = package.LIB / "week9_trt2.py"
MODULES = [*pilot.MODULES, NODE]
CAP = 20000
REHEARSAL = "TRT2-invented-cumulative"


def released(unit, expected_people):
    folder = gear.ROOT / unit
    review = tool.STATE / "reviews" / (unit + ".json")
    marker = folder / "COMPLETE.json"
    term = read(marker)
    table = folder / "gated-return/comparisons.csv"
    exit_file = folder / "EXIT.json"
    if not term["verified"] or term["unit"] != unit or term["review"] != filehash(review):
        raise ValueError("Unverified prior release")
    if term["aggregates"] != {table.name: filehash(table)} or read(exit_file)["code"] != 0:
        raise ValueError("Prior table or exit differs")
    with table.open(newline="") as stream:
        if [(int(r["cell"]), int(r["n"])) for r in csv.DictReader(stream)] != [(i,expected_people) for i in range(1,6)]:
            raise ValueError("Expected five common-roster cells")
    return read(exit_file)["elapsed_seconds"], [review, marker, exit_file, table]


def prepare():
    elapsed, evidence = released(pilot.PILOT, 868)
    _, target_evidence = released(pilot.REHEARSAL, 48)
    upper_cpu_per_round = 2 * elapsed / 5
    rounds = min(100, int((2 * CAP / 3) // upper_cpu_per_round))
    if rounds <= 5 or rounds * upper_cpu_per_round >= 2 * CAP / 3:
        raise ValueError("A larger cumulative part does not fit the registered cost rule")
    name = "TRT2-cumulative-through-" + str(rounds)
    field = pilot.producer.configuration("fixture", True) | dict(fixture=True, rounds=6)
    proof = tool.STATE / "fixtures/TRT2-cumulative.json"
    with TemporaryDirectory(dir=proof.parent) as temp:
        scratch = Path(temp)
        data = scratch / "data"
        shutil.copytree(pilot.producer.DELIVERY / "payload", data / "payload")
        for k in (5, 6):
            cfg = field | dict(target=False, rounds=k)
            script = package.package(NODE, MODULES, cfg, 1600, fixture=True)
            if sys.platform == "win32":
                key = b'    sys.path.insert(0,str(bundle))'
                if script.count(key) != 1:
                    raise ValueError("Unknown package loader")
                script = script.replace(key,b'    from zipfile import ZipFile\n    with ZipFile(bundle) as z: z.extractall(tmp)\n    sys.path.insert(0,tmp)')
            program = scratch / "run.py"
            program.write_bytes(script)
            out = scratch / str(k)
            out.mkdir()
            subprocess.run([sys.executable, "-B", str(program), str(data), str(out)], check=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
            tool.gate(out)
            table = out / "comparisons.csv"
            with table.open(newline="") as f:
                if [(int(r["cell"]), int(r["n"])) for r in csv.DictReader(f)] != [(i,48) for i in range(1,6)]:
                    raise ValueError("Incorrect common invented roster")
            if k == 5 and filehash(table) != read(tool.STATE / "fixtures/TRT1-five-rounds.json")["table_sha256"]:
                raise ValueError("Cumulative loader failed to reproduce the five-round pilot")
        freeze(proof, dict(forms=["fine","coarse","summary"], distinct_people_checked=True, people=48,
                           verified_rounds=[5,6], five_rounds_match_original=True, six_round_sha256=filehash(table),
                           installed_gate_passed=True, planned_rounds=rounds, two_thread_seconds_per_round=upper_cpu_per_round))
    pins = [*pilot.producer.inputs(), *MODULES, package.SUPPORT, package.RELEASE, Path(package.__file__),
            Path(__file__), gear.AUTHORITY.with_name("TRT2.md"), *evidence, *target_evidence]
    rehearsal_review = tool.admit(REHEARSAL, "TRT2", "tp72-fixture", 1600, ["comparisons.csv"],
        package.package(NODE, MODULES, field, 1600), proof, pins, invocation_kind="rehearsal")
    src, term, sources = pilot.prior.terminal(pilot.prior.SOURCE)
    census = {}
    for key in term["aggregates"]:
        if key not in ("counts.csv", "summary.csv"):
            raise ValueError("Unexpected historical release")
        with (src / "gated-return" / key).open(newline="") as f:
            census[key[:-4]] = [{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
    binding = pilot.prior.STATE / "TMP2_DJ_BINDING.json"
    cfg = field | dict(fixture=False, rounds=rounds, historical_counts=census, files=read(binding)["archives"])
    digest = tool.admit(name, "TRT2", "pandora-tmp2-tp72", CAP, ["comparisons.csv"],
        package.package(NODE, MODULES, cfg, CAP), proof, [*pins,*sources,binding],
        target_fixture=dict(unit=REHEARSAL, review=rehearsal_review, people=48))
    print(name, digest, "projected upper CPU seconds", round(rounds * upper_cpu_per_round, 2))


if __name__ == "__main__":
    prepare()
