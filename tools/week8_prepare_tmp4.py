"""Rehearse DP on invented data, pin its qualified entry and admit only that entry."""
import csv
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.week8_prepare_tmp2_counts import fixture, SHELL
from tools.week8_sealed import STATE, HOST, GATE
from runners.drive.cards import week8_gear as gear
from runners.drive.sealed import week8_package as bundle
from runners.stage14.common import filehash, freeze, read

UNIT = 'TMP4-DP-counts-originals'
CAP = 20000
STUDY = bundle.LIB/'week8_tmp4.py'
MODULES = [STUDY, bundle.LIB/'week8_dp_source.py', bundle.LIB/'week8_tmp2_source.py', SHELL, bundle.LIB/'r48_forms.py']


def fixture_faults():
    sys.path.insert(0,str(bundle.RELEASE.parent))
    sys.path.insert(0,str(bundle.SUPPORT.parent))
    from runners.drive.sealed import week8_dp_source as dp
    g = {k:set() for k in dp.MEASURES}
    def row(key, *scores):
        return [key,*map(str,scores)]
    data = [row('a',20,30,40,50,60),row('a',21,30,40,50,60),row('b',50,50,50,50,50),
            row('b',52,50,50,50,50),row('c','text',1000,40,50,60),row('d','NA',1,1,1,1)]
    assert dp.profile_table(data,g)=={'a':[20,30,40,50,60]}
    assert g['duplicate_profiles']=={'a','b'} and g['range']==g['nonnumeric']=={'c'}
    assert dp.clock('1600000000.125')==('seconds',1600000000.125)
    assert dp.clock('1600000000125')==('milliseconds',1600000000.125)
    assert dp.clock('2020-09-13T12:26:40Z')==('date',1600000000)
    assert dp.clock('unbound')==('unreadable',None)
    try: dp.profile_table([row('z',0,0,0,0,0)],g)
    except dp.SealedFailure as e: assert e.code==24
    else: raise AssertionError('Bad scale admitted')


def prepare():
    os.environ['OPENBLAS_NUM_THREADS']='2'
    fixture_faults()
    prior=read(STATE/'reviews/TMP2-DJ-archive-counts-DN.json')
    mapping=STATE/'TMP2_DJ_BINDING.json'
    binding=read(mapping)
    if filehash(mapping)!=prior['receipt_sha256'] or binding['mount']!='pandora-tmp2':
        raise ValueError('Reviewed original source binding differs')
    if filehash(GATE)!=read(HOST)['installed_gate_sha256']:
        raise ValueError('Installed disclosure gate differs')
    work=STATE/'fixtures'
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as temp:
        temp=Path(temp)
        for flaw,code in [(None,0),('range',0),('key',22)]:
            folder=temp/(flaw or 'valid')
            folder.mkdir()
            mount=folder/'source'; out=folder/'out';out.mkdir()
            files=fixture(mount,flaw)
            runner=folder/'run.py'
            runner.write_bytes(bundle.package(STUDY,MODULES,dict(files=files,real_image=False),CAP,fixture=True))
            if subprocess.run([sys.executable,'-B',str(runner),str(mount),str(out)]).returncode!=code:
                raise ValueError('Incorrect constructed exit '+str(flaw))
            if code:
                assert not list(out.iterdir())
                continue
            msg=subprocess.check_output([sys.executable,'-I','-B',str(GATE),str(out)],text=True)
            assert msg.strip()=='gate passed'
            with (out/'counts.csv').open() as f:
                counts={int(r['measure']):int(r['count']) for r in csv.DictReader(f)}
            assert counts[1]==120 and counts[10]==(72 if flaw is None else 71)
            assert counts[11]==(36 if flaw is None else 35)
    d=STATE/'sealed'/UNIT;d.mkdir(parents=True,exist_ok=True)
    target=d/'run.py'
    data=bundle.package(STUDY,MODULES,dict(files=binding['archives'],real_image=True),CAP)
    if target.exists() and target.read_bytes()!=data: raise ValueError('Entry changed after freeze')
    if not target.exists(): target.write_bytes(data)
    proof=d/'REHEARSAL.json'
    if not proof.exists():
        freeze(proof,dict(forms=['fine','coarse','summary'],distinct_people_checked=True,
               fixtures=['duplicate agreement','conflict','missing','range','scale','seconds','milliseconds','ISO',
                         'invalid time','duplicate header or absent key refusal','eligible history count','installed gate']))
    refs=[*MODULES, gear.ADDENDUM, gear.AUTHORITY, gear.RULING, ROOT/'docs/design/stage-15/week8/TMP4.md',
          Path(__file__), ROOT/'tools/week8_prepare_tmp2_counts.py', Path(bundle.__file__), bundle.SUPPORT,bundle.RELEASE,
          Path(gear.__file__), mapping, HOST,GATE,proof,target,ROOT/'tools/week8_spark.ps1',ROOT/'tools/week8_sealed.py']
    for p,h in prior['pins'].items():
        path=Path(p)
        if path.name in ('SOURCE_RECEIPT.json','SCHEMA.json','REPORTING_R48.md'):
            if filehash(path)!=h:raise ValueError('Source terms or schema differ')
            refs.append(path)
    review=STATE/'reviews'/(UNIT+'.json')
    spec=dict(unit=UNIT,card='TMP4',source=binding['mount'],cap=CAP,invocation_kind='research',
              tables=['counts.csv','summary.csv'],fixture_gate_passed=True,
              r48=dict(entry_sha256=filehash(target),rehearsal=str(proof),ruling=gear.RULING_SHA256),
              pins={str(p):filehash(p) for p in refs})
    if review.exists(): assert read(review)==spec
    else: freeze(review,spec)
    print('TMP4 verified and ready',filehash(target))


if __name__=='__main__':
    prepare()
