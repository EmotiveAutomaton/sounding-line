"""Qualify the bounded TMP6r pilot and its conditional full run on the pinned reader."""
import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week9_prepare_trt1 as trt, week8_prepare_dq as dq
from tools.week8_prepare_tp72 import prior_conversations
from runners.stage14.common import read, freeze, filehash
from runners.drive.cards import week_gear as gear
from runners.drive.sealed import week9_package as package

tool=trt.tool
NODE=package.LIB/'week9_tmp6r.py'
MODULES=[*dq.MODULES,NODE]
FIX='TMP6r-invented-equal-turns'
PILOT='TMP6r-original-five-turns'
FULL='TMP6r-original-hundred-turns'
TABLES=['conversation_affect.csv','conversation_traits.csv','conversation_affect_rotations.csv',
        'conversation_traits_rotations.csv','summary_corr.csv','summary_stat.csv']
PROOF=tool.STATE/'fixtures/TMP6r-equal-turns.json'


def prep_fixture(cfg):
    with TemporaryDirectory(dir=PROOF.parent) as temp:
        scratch=Path(temp)
        shutil.copytree(trt.producer.DELIVERY/'payload',scratch/'data/payload')
        program=package.package(NODE,MODULES,dict(cfg,target=False),1600,fixture=True)
        if sys.platform=='win32':
            key=b'    sys.path.insert(0,str(bundle))'
            if program.count(key)!=1:raise ValueError('Unknown package loader')
            program=program.replace(key,b'    from zipfile import ZipFile\n    with ZipFile(bundle) as z: z.extractall(tmp)\n    sys.path.insert(0,tmp)')
        entry=scratch/'run.py'
        entry.write_bytes(program)
        out=scratch/'out'
        out.mkdir()
        subprocess.run([sys.executable,'-B',str(entry),str(scratch/'data'),str(out)],check=True)
        tool.gate(out)
        expected={}
        for path in out.iterdir():
            with path.open(newline='') as stream:
                rows=list(csv.DictReader(stream))
            if path.name not in TABLES or not rows or any(int(row['n'])!=24 for row in rows):
                raise ValueError('Incorrect constructed release')
            expected[path.name]=len(rows)
        boundary=dq.fixture()
        freeze(PROOF,dict(forms=['fine','coarse','summary'],distinct_people_checked=True,
                          installed_gate_passed=True,expected_rows=expected,people=24,
                          old_form_checks=boundary,rounds=cfg['rounds']))


def prepare(full=False):
    cfg=trt.producer.configuration('fixture',True)|dict(fixture=True,rounds=5)
    pins=[*trt.producer.inputs(),*MODULES,package.SUPPORT,package.RELEASE,Path(package.__file__),
          Path(__file__),gear.AUTHORITY.with_name('TMP6r.md')]
    if not full:
        prep_fixture(cfg)
        tool.admit(FIX,'TMP6r','tp72-fixture',1600,TABLES,package.package(NODE,MODULES,cfg,1600),
                   PROOF,pins,invocation_kind='rehearsal')
    fix_hash=filehash(tool.STATE/'reviews'/(FIX+'.json'))
    cfg['prior'],evidence=prior_conversations()
    cfg['fixture']=False
    pins.extend(evidence)
    if full:
        folder=gear.ROOT/PILOT
        marker=folder/'COMPLETE.json'
        review=tool.STATE/'reviews'/(PILOT+'.json')
        term=read(marker)
        if not term['verified'] or term['review']!=filehash(review) or term['unit']!=PILOT:
            raise ValueError('Original pilot is not verified')
        tables=term['aggregates']
        if not tables or not set(tables)<=set(TABLES):raise ValueError('Unexpected pilot return')
        for name,digest in tables.items():
            table=folder/'gated-return'/name
            if filehash(table)!=digest:raise ValueError('Pilot table changed')
            pins.append(table)
        exit_file=folder/'EXIT.json'
        elapsed=read(exit_file)
        if elapsed['code']!=0 or 2*elapsed['elapsed_seconds']*20>=20000:
            raise ValueError('Full run exceeds pilot-based cost envelope or pilot exit failed')
        pins.extend([marker,review,exit_file])
        cfg['rounds']=100
    unit=FULL if full else PILOT
    digest=tool.admit(unit,'TMP6r','candor-tmp3-tp72',20000,TABLES,package.package(NODE,MODULES,cfg,20000),
                      PROOF,pins,target_fixture=dict(unit=FIX,review=fix_hash,people=24))
    print(unit,digest)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--full',action='store_true')
    prepare(parser.parse_args().full)
