"""Qualify the local known-answer check, the target rehearsal, and its dependent TRN1 run."""
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.drive.cards import week10_bundle as bundle
from runners.stage14.common import filehash, freeze, read
from tools import week9_prepare_trt1 as prior

from tools import week10_study_package as tool
from runners.drive.sealed import week10_package as package
from runners.drive.cards import week10_gear as gear
NODE=package.LIB/'week10_trn1.py'
MODULES=[*prior.MODULES,NODE]
FIXTURE='TRN1-rehearsal-transport1'
RESEARCH='TRN1-research-transport1'


def program(config, cap, local=False, *, node=NODE, modules=MODULES):
    operator=bundle.BASE/'ops/op_topics.py'
    standalone=[operator,operator.with_name('op_trait_need.py')]
    if node.stem=='week10_txt1':
        standalone.append(operator.with_name('op_topics_extra.py'))
    return package.package(node,modules,config,cap,fixture=local,standalone=standalone)


def prepare(card="TRN1", *, retry_tags=False):
    if card not in ("TRN1","TRN2","TXT1"):
        raise ValueError("Unexpected entry")
    if retry_tags and card != "TXT1":
        raise ValueError("The named-tag retry is registered for TXT1 only")
    wide = card=="TRN2"
    node = package.LIB/"week10_trn2.py" if wide else NODE
    modules = [*MODULES,node] if wide else MODULES
    fixture_unit = "TRN2-rehearsal" if wide else FIXTURE
    real_unit = "TRN2-research" if wide else RESEARCH
    joint = card=="TXT1"
    if joint:
        node=package.LIB/"week10_txt1.py"
        modules=[*MODULES,node]
        fixture_unit,real_unit="TXT1-rehearsal","TXT1-research"
        if retry_tags:
            failed = gear.ROOT/real_unit
            assert read(failed/"FAILED.json")["submitted"] and read(failed/"EXIT.json")["code"] == 4
            assert read(tool.STATE/"block-17/TXT1-research.exit.json")["native"] == 22
            real_unit = "TXT1-research-tags1"
        from tools.week10_file_open import ROOT as repo
        from runners.drive.cards import week10_txt_cal
        caldir=gear.ROOT/"TXT1-cal"
        verified=week10_txt_cal.check("TXT1-cal",caldir)
        record=read(repo/"results/phase_2_4_stage_15/WEEK10/TXT1-cal.json")
        assert record["terminal_sha256"]==filehash(caldir/"COMPLETE.json")
        assert read(caldir/"COMPLETE.json")["results"]==verified
        assert record["summary"]==read(caldir/"execute_SUMMARY.json")
    def packaged(config,cap,local=False):
        return program(config,cap,local,node=node,modules=modules)
    if wide:
        parent=gear.ROOT/RESEARCH
        term=read(parent/"COMPLETE.json")
        assert term["verified"] and term["aggregates"]["comparisons.csv"]==filehash(parent/"gated-return/comparisons.csv")

    members=bundle.materialize()
    operator=bundle.BASE/'ops/op_topics.py'
    proof_name = "TXT1-invented-tags1" if retry_tags else f"{card}-invented-v1"
    proof=tool.STATE/'fixtures'/(proof_name+".json")
    proof.parent.mkdir(exist_ok=True,parents=True)
    field=prior.producer.configuration('fixture',True) | {'fixture':True}
    with TemporaryDirectory(dir=proof.parent) as tmp:
        scratch=Path(tmp)
        data=scratch/'data'
        shutil.copytree(prior.producer.DELIVERY/'payload',data/'payload')
        script=packaged(field|{'target':False},2000,True)
        if sys.platform=='win32':
            key=b'    sys.path.insert(0,str(bundle))'
            if script.count(key)!=1:
                raise ValueError('Unknown fixture loader')
            script=script.replace(key,b'    from zipfile import ZipFile\n    with ZipFile(bundle) as z: z.extractall(tmp)\n    sys.path.insert(0,tmp)')
        check=scratch/'run.py'
        check.write_bytes(script)
        out=scratch/'out'
        out.mkdir()
        subprocess.run([sys.executable,'-B',str(check),str(data),str(out)],check=True,
                       env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OMP_NUM_THREADS':'2',
                            'OPENBLAS_NUM_THREADS':'2','MKL_NUM_THREADS':'2','CUDA_VISIBLE_DEVICES':''})
        tool.gate(out)
        with (out/'comparisons.csv').open(newline='') as stream:
            rows=list(csv.DictReader(stream))
        if joint:
            from tools.week10_check_txt1 import planted
            planted(rows)
        elif wide:
            from tools.week10_check_trn2 import invented_table
            invented_table(rows,96)
        else:
            if [(int(r['cell']),int(r['n'])) for r in rows]!=[(i,96) for i in range(1,6)]:
                raise ValueError('Constructed five-cell writer count differs')
            if float(rows[0]['diagonal_lower'])<=0 or int(rows[0]['diagonal_shuffles'])!=200:
                raise ValueError('Planted diagonal was not recovered')
            if any(float(r['estimate'])<=float(r['rotation_upper']) for r in rows):
                raise ValueError('Planted trait/topic links failed the constructed shuffle control')
        sys.path[:0]=[str(package.RELEASE.parent),str(package.SUPPORT.parent)]
        from runners.drive.sealed import week9_trt1 as pilot
        from runners.drive.sealed.r48_forms import SealedFailure
        small=frozenset(range(8))
        try:
            pilot.release([dict(cell=1,n=8,estimate=.1,lower=-.1,upper=.2)],small,small,[])
        except SealedFailure as exc:
            if exc.code!=12:
                raise
        else:
            raise ValueError('The existing selector accepted a small constructed cell')
        freeze(proof,dict(forms=['fine','coarse','summary'],distinct_people_checked=True,
              people=200 if joint else 96,rounds=100,folds=5,topics=32,permutations=200,bootstrap_draws=2000,
              **({"joint_summary_checked":True} if joint else {"aggregate_diagonal_checked":True}),planted_control=True,small_cell_refused=True,installed_gate_passed=True,
              operator_sha256=members[operator],table_sha256=filehash(out/'comparisons.csv')))
    pins=[*prior.producer.inputs(),*modules,operator,package.SUPPORT,package.RELEASE,
          Path(package.__file__),Path(__file__),gear.AUTHORITY,gear.BUNDLE,operator.with_name('op_trait_need.py')]
    if wide:
        pins.append(ROOT/'tools/week10_check_trn2.py')
    if joint:
        pins.extend([operator.with_name("op_topics_extra.py"),ROOT/"tools/week10_check_txt1.py",
                     repo/"results/phase_2_4_stage_15/WEEK10/TXT1-cal.json",caldir/"COMPLETE.json"])
    if retry_tags:
        # The original target rehearsal exercised the same fit and release forms.
        # The repaired projection check also executes before any source read.
        fixture_hash=filehash(tool.STATE/'reviews'/(fixture_unit+'.json'))
        original_proof=read(tool.STATE/'fixtures'/'TXT1-invented-v1.json')
        if read(proof)['table_sha256'] != original_proof['table_sha256']:
            raise ValueError("Repaired invented comparison table differs")
    else:
        fixture_hash=tool.admit(fixture_unit,card,'tp72-fixture',2000,['comparisons.csv'],
                                packaged(field,2000),proof,pins,invocation_kind='rehearsal')
    d,terminal,evidence=prior.prior.terminal(prior.prior.SOURCE)
    census={}
    for name in terminal['aggregates']:
        if name not in ('counts.csv','summary.csv'):
            raise ValueError('Unrecognized released roster census')
        with (d/'gated-return'/name).open(newline='') as f:
            census[name[:-4]]=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
    binding=prior.prior.STATE/'TMP2_DJ_BINDING.json'
    cfg=field|dict(fixture=False,historical_counts=census,files=read(binding)['archives'])
    research_hash=tool.admit(real_unit,card,'pandora-tmp2-tp72',20000,['comparisons.csv'],
             packaged(cfg,20000),proof,[*pins,*evidence,binding],
             target_fixture=dict(unit=fixture_unit,review=fixture_hash,people=200 if joint else 96))
    print(card,'rehearsal',fixture_hash,'dependent research',research_hash)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('card', nargs='?', default='TRN1')
    parser.add_argument('--retry-tags', action='store_true')
    options=parser.parse_args()
    prepare(options.card,retry_tags=options.retry_tags)

