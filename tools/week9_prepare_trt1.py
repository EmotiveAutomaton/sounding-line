"""Rehearse the five-round receiver on invented original-format histories and pin both Spark jobs."""
import csv
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.drive.cards import week8_tmp3 as producer, week_gear as gear
from runners.drive.sealed import week9_package as package
from runners.stage14.common import filehash,freeze,read
from tools import week8_prepare_dq as prior,week9_study_package as tool

REHEARSAL='TRT1-invented-five-rounds'
PILOT='TRT1-original-five-rounds'
NODE=package.LIB/'week9_trt1.py'
MODULES=[*producer.MODULES,package.LIB/'week8_dp_source.py',package.LIB/'week8_tmp4.py',NODE]


def local_fixture(config):
    # The invented fixture uses this machine's tokenizer and the unmodified
    # producer weights. The subsequent target run uses the delivered native binary.
    proof=tool.STATE/'fixtures'/'TRT1-five-rounds.json'
    proof.parent.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=proof.parent) as temp:
        scratch=Path(temp)
        check=scratch/'run.py'
        data=scratch/'data'
        data.mkdir()
        import shutil
        shutil.copytree(producer.DELIVERY/'payload',data/'payload')
        local=package.package(NODE,MODULES,dict(config,target=False),1600,fixture=True)
        if sys.platform=='win32':
            key=b'    sys.path.insert(0,str(bundle))'
            if local.count(key)!=1:
                raise ValueError('Unknown local package loader')
            local=local.replace(key,b'    from zipfile import ZipFile\n    with ZipFile(bundle) as z: z.extractall(tmp)\n    sys.path.insert(0,tmp)')
        check.write_bytes(local)
        out=scratch/'out'
        out.mkdir()
        subprocess.run([sys.executable,'-B',str(check),str(data),str(out)],check=True,
                       env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
        tool.gate(out)
        with (out/'comparisons.csv').open(newline='') as stream:
            rows=list(csv.DictReader(stream))
        if [(int(r['cell']),int(r['n'])) for r in rows]!=[(i,48) for i in range(1,6)]:
            raise ValueError('The five comparisons must use the same 48 invented writers')
        sys.path[:0]=[str(package.RELEASE.parent),str(package.SUPPORT.parent)]
        from runners.drive.sealed import week9_trt1 as study
        from runners.drive.sealed.r48_forms import SealedFailure
        import numpy as np
        from scipy.stats import spearmanr
        x=np.array([1,1,2,3,6]); y=np.array([6,3,9,2,2]); w=np.array([[2,0,3,1,2]])
        expected=spearmanr(np.repeat(x,w[0]),np.repeat(y,w[0])).statistic
        if not np.isclose(study.rho(x,y,w)[0],expected):
            raise ValueError('Tied ranks differ from explicit resampling of whole writers')
        small=frozenset(range(8))
        try:
            study.release([dict(cell=1,n=8,estimate=.1,lower=-.1,upper=.2)],small,small,[])
        except SealedFailure as exc:
            if exc.code!=12:raise
        else:
            raise ValueError('An unsafe invented group passed')
        freeze(proof,dict(forms=['fine','coarse','summary'],distinct_people_checked=True,
            invented_writers=48,rounds=5,cells=5,rotations=200,bootstrap_draws=2000,installed_gate_passed=True,
            tests=['original archive layout','unchanged producer heads','matched five-round roster',
                   'weighted tied ranks','small population refused'],table_sha256=filehash(out/'comparisons.csv')))
    return proof


def prepare():
    config=producer.configuration('fixture',True)|{'fixture':True}
    proof=local_fixture(config)
    pins=[*producer.inputs(),*MODULES,package.SUPPORT,package.RELEASE,Path(package.__file__),
          Path(__file__),gear.AUTHORITY.with_name('TRT1.md')]
    fixture_hash=tool.admit(REHEARSAL,'TRT1','tp72-fixture',1600,['comparisons.csv'],
        package.package(NODE,MODULES,config,1600),proof,pins,invocation_kind='rehearsal')
    folder,term,sources=prior.terminal(prior.SOURCE)
    census={}
    for name in term['aggregates']:
        if name not in ('counts.csv','summary.csv'):
            raise ValueError('Unexpected prior census table')
        with (folder/'gated-return'/name).open(newline='') as stream:
            census[name[:-4]]=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(stream)]
    binding=prior.STATE/'TMP2_DJ_BINDING.json'
    real=config|dict(fixture=False,files=read(binding)['archives'],historical_counts=census)
    pilot_hash=tool.admit(PILOT,'TRT1','pandora-tmp2-tp72',20000,['comparisons.csv'],
        package.package(NODE,MODULES,real,20000),proof,[*pins,*sources,binding],
        target_fixture=dict(unit=REHEARSAL,review=fixture_hash,people=48))
    print(REHEARSAL,fixture_hash,PILOT,pilot_hash)


if __name__=='__main__':
    prepare()
