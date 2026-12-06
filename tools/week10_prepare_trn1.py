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


def program(config, cap, local=False):
    operator=bundle.BASE/'ops/op_topics.py'
    return package.package(NODE,MODULES,config,cap,fixture=local,standalone=[operator,operator.with_name('op_trait_need.py')])


def prepare():
    members=bundle.materialize()
    operator=bundle.BASE/'ops/op_topics.py'
    proof=tool.STATE/'fixtures/TRN1-invented-v1.json'
    proof.parent.mkdir(exist_ok=True,parents=True)
    field=prior.producer.configuration('fixture',True) | {'fixture':True}
    with TemporaryDirectory(dir=proof.parent) as tmp:
        scratch=Path(tmp)
        data=scratch/'data'
        shutil.copytree(prior.producer.DELIVERY/'payload',data/'payload')
        script=program(field|{'target':False},2000,True)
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
              people=96,rounds=100,folds=5,topics=32,permutations=200,bootstrap_draws=2000,
              aggregate_diagonal_checked=True,planted_control=True,small_cell_refused=True,installed_gate_passed=True,
              operator_sha256=members[operator],table_sha256=filehash(out/'comparisons.csv')))
    pins=[*prior.producer.inputs(),*MODULES,operator,package.SUPPORT,package.RELEASE,
          Path(package.__file__),Path(__file__),gear.AUTHORITY,gear.BUNDLE,operator.with_name('op_trait_need.py')]
    fixture_hash=tool.admit(FIXTURE,'TRN1','tp72-fixture',2000,['comparisons.csv'],
                            program(field,2000),proof,pins,invocation_kind='rehearsal')
    d,terminal,evidence=prior.prior.terminal(prior.prior.SOURCE)
    census={}
    for name in terminal['aggregates']:
        if name not in ('counts.csv','summary.csv'):
            raise ValueError('Unrecognized released roster census')
        with (d/'gated-return'/name).open(newline='') as f:
            census[name[:-4]]=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
    binding=prior.prior.STATE/'TMP2_DJ_BINDING.json'
    cfg=field|dict(fixture=False,historical_counts=census,files=read(binding)['archives'])
    research_hash=tool.admit(RESEARCH,'TRN1','pandora-tmp2-tp72',20000,['comparisons.csv'],
             program(cfg,20000),proof,[*pins,*evidence,binding],
             target_fixture=dict(unit=FIXTURE,review=fixture_hash,people=96))
    print('TRN1 rehearsal',fixture_hash,'dependent research',research_hash)


if __name__=='__main__':
    prepare()

