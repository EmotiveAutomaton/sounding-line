"""Bind TP157 to the sealed base encoder, qualify the invented run and pin both entries."""
from base64 import b85encode
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import week10_prepare_trn1 as prior
from runners.stage14.common import filehash, freeze, read


def prepare():
    tool, package = prior.tool, prior.package
    atlas = tool.STATE / "atlas41/ATLAS41.json"
    receipt = tool.STATE / "atlas41/ENCODER_BINDING.json"
    binding = read(receipt)
    if filehash(atlas) != binding["atlas_sha256"]:
        raise ValueError("TP157 intake differs")
    field = prior.prior.producer.configuration("fixture", True) | {
        "fixture": True, "atlas": b85encode(zlib.compress(atlas.read_bytes(), 9)).decode("ascii")}
    for name, digest in binding["base_files"].items():
        if field["payload"].get("models/base/" + name) != digest:
            raise ValueError("The sealed reader has a different base encoder")
    members = prior.bundle.materialize()
    operator = prior.bundle.BASE / "ops/op_trait_need.py"
    node = package.LIB / "week10_trn3.py"
    modules = [*prior.MODULES, node]

    def script(config, cap, local=False):
        return prior.program(config, cap, local, node=node, modules=modules)

    proof = tool.STATE / "fixtures/TRN3-invented-atlas-v1.json"
    with TemporaryDirectory(dir=proof.parent) as tmp:
        scratch = Path(tmp)
        data, out = scratch / "data", scratch / "out"
        shutil.copytree(prior.prior.producer.DELIVERY / "payload", data / "payload")
        code = script(field | {"target": False}, 2000, local=True)
        if os.name == "nt":
            key = b"    sys.path.insert(0,str(bundle))"
            if code.count(key) != 1:
                raise ValueError("Unknown Windows fixture loader")
            code = code.replace(key, b"    from zipfile import ZipFile\n    with ZipFile(bundle) as z: z.extractall(tmp)\n    sys.path.insert(0,tmp)")
        entry = scratch / "run.py"
        entry.write_bytes(code)
        out.mkdir()
        subprocess.run([sys.executable, "-B", str(entry), str(data), str(out)], check=True)
        tool.gate(out)
        with (out / "comparisons.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        if ([(int(r["cell"]), int(r["n"])) for r in rows] != [(i, 96) for i in range(1, 6)]
                or float(rows[0]["diagonal_lower"]) <= 0 or int(rows[0]["diagonal_shuffles"]) != 200
                or any(float(r["estimate"]) <= float(r["rotation_upper"]) for r in rows)):
            raise ValueError("The five known-answer atlas comparisons did not pass")
        sys.path[:0] = [str(package.RELEASE.parent), str(package.SUPPORT.parent)]
        from runners.drive.sealed import week9_trt1, r48_forms
        small = frozenset(range(8))
        try:
            week9_trt1.release([dict(cell=1, n=8, estimate=.1, lower=-.1, upper=.2)], small, small, [])
        except r48_forms.SealedFailure as exc:
            if exc.code != 12:
                raise
        else:
            raise ValueError("Selector accepted a small invented cell")
        freeze(proof, dict(forms=["fine", "coarse", "summary"], distinct_people_checked=True,
                           people=96, rounds=100, folds=5, topics=32, permutations=200,
                           bootstrap_draws=2000, planted_control=True, small_cell_refused=True,
                           installed_gate_passed=True, atlas_sha256=filehash(atlas),
                           operator_sha256=members[operator], table_sha256=filehash(out / "comparisons.csv")))
    pins = [*prior.prior.producer.inputs(), *modules, operator, operator.with_name("op_topics.py"),
            package.SUPPORT, package.RELEASE, Path(package.__file__), Path(prior.__file__),
            Path(__file__), atlas, receipt]
    rehearsal = tool.admit("TRN3-rehearsal", "TRN3", "tp72-fixture", 2000, ["comparisons.csv"],
                           script(field, 2000), proof, pins, invocation_kind="rehearsal")
    base, terminal, evidence = prior.prior.prior.terminal(prior.prior.prior.SOURCE)
    census = {}
    for name in terminal["aggregates"]:
        if name not in ("counts.csv", "summary.csv"):
            raise ValueError("Unexpected roster census")
        with (base / "gated-return" / name).open(newline="") as stream:
            census[name[:-4]] = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(stream)]
    source = prior.prior.prior.STATE / "TMP2_DJ_BINDING.json"
    cfg = field | dict(fixture=False, historical_counts=census, files=read(source)["archives"])
    research = tool.admit("TRN3-research", "TRN3", "pandora-tmp2-tp72", 20000,
                          ["comparisons.csv"], script(cfg, 20000), proof, [*pins, *evidence, source],
                          target_fixture=dict(unit="TRN3-rehearsal", review=rehearsal, people=96))
    print("TRN3-rehearsal", rehearsal, "TRN3-research", research)


if __name__ == "__main__":
    prepare()
