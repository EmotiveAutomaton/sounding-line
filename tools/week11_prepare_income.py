"""Qualify the two IS27 invocations from public codebooks and an invented SPSS panel."""
import csv
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week8_prepare_sld7 as previous, week11_check_sealed as checks, week11_study_package as pack
from runners.drive.cards import week11_income_gear as gear
from runners.drive.sealed import week9_package as archive
from runners.stage14.common import read, filehash, freeze

def prepare():
    src=Path(read(ROOT/'.agent-state/data_collection_root.json')['root'])
    inbox=src/'_handoffs/repo-requests'
    receipt=inbox/'DC-20261124-02/SLD2_SOURCE.json'
    source=read(receipt)
    if source['slug']!='midus-m1m2m3-surveys' or source['requested_access']!='read-only':
        raise ValueError('Incorrect alias')
    files=[(Path(f['mount_path']).name,f['bytes'],f['sha256']) for f in sorted(source['local_files'],key=lambda f:f['wave'])]
    binding=inbox/'DC-20261205-R41/MIDUS_INCOME_STANDING.json'
    maps=read(binding)['waves']
    books=[]
    for w,expected in [('2',('B1STINC1','B1SE3')),('3',('C1STINC','C1SE3'))]:
        meta=maps[w]
        if (meta['income'],meta['community_ladder'])!=expected:raise ValueError('Wrong fields')
        book=src/meta['codebook']
        if filehash(book)!=meta['codebook_sha256']:raise ValueError('Wrong codebook')
        books.append(book)
    old=previous.parent
    two=old.week7_gear.ROOT/'SLD2-marital-role-20261124'
    five=old.gear.ROOT/'SLD5-loss-comparison'
    p2,p5=(d/'gated-return/purpose.csv' for d in (two,five))
    if filehash(p2)!=read(two/'COMPLETE.json')['aggregate'] or filehash(p5)!=read(five/'COMPLETE.json')['aggregates']['purpose.csv']:
        raise ValueError('Historical release changed')
    real=dict(files=files,known=previous.counts(p2,True),loss_counts=previous.counts(p5,False),draws=2000,shuffles=200)
    example=dict(invented=True,draws=2000,shuffles=200)
    study=archive.LIB/'week11_income_standing.py'
    modules=[*old.MODULES,archive.LIB/'week9_shp1.py',archive.LIB/'r48_forms.py',archive.LIB/'week11_income_fixture.py',study]
    def entry(config,cap,fixture=False):
        return archive.package(study,modules,config,cap,fixture=fixture,drain=gear.DRAIN)
    dest=pack.STATE/'fixtures'
    with TemporaryDirectory(dir=dest) as tmp:
        tmp=Path(tmp);out=tmp/'out';out.mkdir();script=tmp/'run.py'
        script.write_bytes(entry(example,600,True))
        env=dict(os.environ,PYTHONPATH=str(old.NATIVE),OPENBLAS_NUM_THREADS='1')
        subprocess.run([sys.executable,'-B',str(script),str(tmp),str(out)],check=True,env=env)
        pack.gate(out)
        table=out/'comparisons.csv'
        with table.open(newline='') as f:checks.planted('IS27',list(csv.DictReader(f)))
        digest=filehash(table)
    sys.path[:0]=[str(archive.RELEASE.parent),str(archive.SUPPORT.parent)]
    from independent_release import Entry
    from runners.drive.sealed.r48_forms import choose
    from week6_sealed_support_v1 import SealedFailure
    from runners.drive.sealed.week11_income_standing import matched
    import pandas as pd
    fields=[('B1STINC1','B1SE3'),('C1STINC','C1SE3')]
    cases=[pd.DataFrame({a:[0,300000,999998,3000,40000,1,4000],b:[1,10,5,98,-1,0,2.5],'M2FAMNUM':1}) for a,b in fields]
    result=matched(cases)
    assert list(result.index)==[0,1] and list(result.standing2)==[10,1]
    people=frozenset(range(40));tiny=frozenset(range(9))
    def form(g):
        return [(1,'comparisons',[Entry(dict(n=len(g),estimate=.3,lower=.2,upper=.4),g)])]
    for forms in ((tiny,people,tiny),(tiny,tiny,people)):
        assert choose(dict(zip(('fine','coarse','summary'),map(form,forms))),people,[people])['comparisons'][0]['n']==40
    try:choose(dict.fromkeys(('fine','coarse','summary'),form(tiny)),people,[people])
    except SealedFailure as exc:assert exc.code==12
    else:raise ValueError('Unsafe size passed')
    proof=dest/'IS27-original-format-v1.json'
    freeze(proof,dict(forms=['fine','coarse','summary'],distinct_people_checked=True,planted_directions=[1,-1],
                      invented_rosters=[400,160],refusal_tested=True,gate=filehash(pack.GATE),table_sha256=digest))
    pins=[receipt,binding,*books,p2,p5,two/'COMPLETE.json',five/'COMPLETE.json',gear.INCOME_SHEET,
          gear.TOPUP,gear.TOPUP_BUNDLE,Path(gear.__file__),Path(__file__),Path(checks.__file__),
          archive.SUPPORT,archive.RELEASE,Path(archive.__file__),*modules]
    first=pack.admit('IS27-rehearsal','IS27','sm-family-fixture-v2',600,['comparisons.csv'],entry(example,600),proof,pins,invocation_kind='rehearsal')
    second=pack.admit('IS27-research','IS27',source['slug'],2000,['comparisons.csv'],entry(real,2000),proof,pins,
                      target_fixture=dict(unit='IS27-rehearsal',review=first))
    print('Constructed target directions, source keys, release fallbacks and refusal verified.',first,second)

if __name__=='__main__':prepare()
