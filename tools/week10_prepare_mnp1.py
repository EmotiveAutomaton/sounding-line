"""Qualify the MNP1 target rehearsal and its dependent original-source entry."""
import csv
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from tools import week8_prepare_stressor_studies as prior
from tools import week10_check_mnp1 as checks, week10_study_package as pack
from runners.drive.cards import week10_bundle as bundle
from runners.stage14.common import freeze, read, filehash

LIB = prior.LIB
STUDY = LIB/"week10_mnp1.py"
FIXTURE = prior.OLD/"lattice-20261120/spark-family-constructed-v2"


def prepare():
    modules = prior.modules()
    operator = bundle.BASE/"ops/op_product.py"
    assert bundle.materialize()[operator] == filehash(operator)
    for name,path in [("r48_forms",LIB/"r48_forms.py"),("op_product",operator),("week10_mnp1",STUDY)]:
        modules[name] = path.read_text("utf8")
    fixture = read(FIXTURE/"MANIFEST.json")
    assert fixture["constructed_only"] and fixture["private_source_reads"]==0
    synthetic = dict(invented=True, files=fixture["sources"])
    def entry(config,cap,local=False):
        return pack.entry(modules,"week10_mnp1",config,cap,local)
    dest = pack.STATE/"fixtures"
    proof = dest/"MNP1-805-product-v1.json"
    with TemporaryDirectory(dir=dest) as tmp:
        scratch = Path(tmp)
        out = scratch/"out"
        out.mkdir()
        script = scratch/"run.py"
        script.write_bytes(entry(synthetic,2000,True))
        native = prior.OLD/"lattice-20261119/fixture-reader-native"
        subprocess.run([sys.executable,"-B",str(script),str(FIXTURE),str(out)],check=True,
                       env=dict(os.environ,PYTHONPATH=str(native)))
        pack.gate(out)
        with (out/"comparisons.csv").open(newline="") as f:
            checks.planted(list(csv.DictReader(f)))
        # Exercise each registered fallback and the actual installed selector.
        for name,src in modules.items():
            (scratch/(name+".py")).write_text(src,encoding="utf8")
        sys.path.insert(0,str(scratch))
        try:
            from independent_release import Entry
            from r48_forms import choose
            from week6_sealed_support_v1 import SealedFailure
            roster = frozenset(range(805))
            def item(n=805,linked=()):
                return Entry(dict(n=n,estimate=.2,lower=.1,upper=.3),frozenset(range(n)),linked)
            valid = [(1,"comparisons",[item()])]
            grouped = [(1,"comparisons",[item(),item()])]
            small = [(1,"comparisons",[item(linked=(frozenset(range(10)),))])]
            assert len(choose(dict(fine=small,coarse=grouped,summary=valid),roster,[roster])["comparisons"])==2
            assert len(choose(dict(fine=small,coarse=small,summary=valid),roster,[roster])["comparisons"])==1
            try:
                choose(dict(fine=small,coarse=small,summary=small),roster,[roster])
            except SealedFailure as exc:
                assert exc.code==12
            else:
                raise ValueError("Small linked corner was admitted")
            from week10_mnp1 import scores
            test = [dict(M2ID=i,B1SPWBU2=9+i,B1SPWBE2=20+i,B1SCTRL=i,B1SGENER=6+i) for i in range(1,5)]
            test[0]["B1SPWBE2"]=99
            _,mat=scores(test,frozenset(range(1,5)))
            assert mat[0,1]==23
        finally:
            sys.path.remove(str(scratch))
        freeze(proof,dict(forms=["fine","coarse","summary"],distinct_people_checked=True,
              invented_people=805,native_gate_passed=True,two_planted_products=True,
              median_sentinel_test=True,small_linked_group_refused=True,
              table_sha256=filehash(out/"comparisons.csv"),operator_sha256=filehash(operator)))
    history,sld4,records = prior.historical()
    current = LIB/"week6-sm-science/source_map.json"
    config = dict(invented=False,files={"M2":read(current)["M2"]}, history=history,sld4=sld4)
    pins = [*records,Path(__file__),Path(checks.__file__),Path(prior.__file__),STUDY,LIB/"r48_forms.py",
            prior.OLDSTATE/"MIB1_primary.entry.py",prior.OLDSTATE/"MIB1_NUMERIC_QUALIFIED.json",
            Path(prior.design.__file__),LIB/"week7_sld4.py",LIB/"week8_sld6.py",current,
            FIXTURE/"MANIFEST.json",operator]
    digest = pack.admit("MNP1-rehearsal","MNP1","sm-family-fixture-v2",2000,["comparisons.csv"],
                        entry(synthetic,2000),proof,pins,invocation_kind="rehearsal")
    original = pack.admit("MNP1-research","MNP1","midus-m2-joined",20000,["comparisons.csv"],
                          entry(config,20000),proof,pins,
                          target_fixture=dict(unit="MNP1-rehearsal",review=digest,people=805))
    print("MNP1 qualified", digest, original)


if __name__=="__main__":
    prepare()
