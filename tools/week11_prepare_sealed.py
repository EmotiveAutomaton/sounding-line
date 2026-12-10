"""Build each Round 42 job on a verified fixture before a target-image rehearsal."""
import argparse,csv,os,sys,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from tools import week8_prepare_stressor_studies as prior
from tools import week11_check_sealed as checks,week11_study_package as pack
from runners.drive.cards import week11_bundle as bundle
from runners.stage14.common import freeze,read,filehash
LIB=prior.LIB
STUDY=LIB/'week11_midus.py'
FIXTURE=prior.OLD/'lattice-20261120/spark-family-constructed-v2'
def prepare(card):
    modules=prior.modules()
    pinned=bundle.materialize(); proof_tests=bundle.BASE.parent/'SELFTESTS.json'
    op='thirds' if card=='MNP2' else 'cells'
    operator=bundle.BASE/'ops'/('op_'+op+'.py')
    assert pinned[operator]==filehash(operator) and 'op_'+op+'.py: selftest ok' in read(proof_tests)['lines']
    for name,p in [('r48_forms',LIB/'r48_forms.py'),('op_'+op,operator),('week11_midus',STUDY)]:modules[name]=p.read_text('utf8')
    fixture=read(FIXTURE/'MANIFEST.json')
    assert fixture['constructed_only'] and fixture['private_source_reads']==0
    synthetic=dict(card=card,invented=True,files=fixture['sources'])
    dest=pack.STATE/'fixtures';dest.mkdir(parents=True,exist_ok=True)
    proof=dest/(card+'-805-v1.json')
    def entry(config,cap,local=False):return pack.entry(modules,'week11_midus',config,cap,local)
    with TemporaryDirectory(dir=dest) as tmp:
        root=Path(tmp);out=root/'out';out.mkdir();run=root/'run.py'
        run.write_bytes(entry(dict(synthetic,options={'B':180,'N':12}),2000,True))
        native=prior.OLD/'lattice-20261119/fixture-reader-native'
        env=dict(os.environ,PYTHONPATH=str(native),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
        subprocess.run([sys.executable,'-B',str(run),str(FIXTURE),str(out)],check=True,env=env)
        pack.gate(out)
        with (out/'comparisons.csv').open(newline='') as f:checks.planted(card,list(csv.DictReader(f)))
        for n,src in modules.items():(root/(n+'.py')).write_text(src,encoding='utf8')
        sys.path.insert(0,str(root))
        try:
            from independent_release import Entry
            from r48_forms import choose
            from week6_sealed_support_v1 import SealedFailure
            ids=frozenset(range(805))
            def group(linked=()):return Entry(dict(n=805,estimate=.4,lower=.1,upper=.6),ids,linked)
            def form(*g):return [(1,'comparisons',list(g))]
            small=form(group((frozenset(range(10)),))); valid=form(group());coarse=form(group(),group())
            assert len(choose(dict(fine=small,coarse=coarse,summary=valid),ids,[ids])['comparisons'])==2
            assert len(choose(dict(fine=small,coarse=small,summary=valid),ids,[ids])['comparisons'])==1
            try:choose(dict(fine=small,coarse=small,summary=small),ids,[ids])
            except SealedFailure as exc:assert exc.code==12
            else:raise ValueError('Disclosure floor not enforced')
        finally:sys.path.remove(str(root))
        freeze(proof,dict(forms=['fine','coarse','summary'],distinct_people_checked=True,invented_people=805,
            gate=filehash(pack.GATE),small_linked_group_refused=True,known_answer=True,
            input_fixture_sha256=filehash(FIXTURE/'MANIFEST.json'),operator_sha256=filehash(operator),
            table_sha256=filehash(out/'comparisons.csv')))
    history,sld4,records=prior.historical();current=LIB/'week6-sm-science/source_map.json'
    actual=dict(card=card,invented=False,files={'M2':read(current)['M2']},history=history,sld4=sld4)
    pins=[*records,Path(__file__),Path(checks.__file__),Path(prior.__file__),STUDY,LIB/'r48_forms.py',proof_tests,
          prior.OLDSTATE/'MIB1_primary.entry.py',prior.OLDSTATE/'MIB1_NUMERIC_QUALIFIED.json',Path(prior.design.__file__),LIB/'week7_sld4.py',LIB/'week8_sld6.py',current,FIXTURE/'MANIFEST.json',operator]
    unit=card+'-rehearsal'; digest=pack.admit(unit,card,'sm-family-fixture-v2',2000,['comparisons.csv'],entry(synthetic,2000),proof,pins,invocation_kind='rehearsal')
    research=pack.admit(card+'-research',card,'midus-m2-joined',20000,['comparisons.csv'],entry(actual,20000),proof,pins,target_fixture=dict(unit=unit,review=digest,people=805))
    print(card,'invented layout, expected estimates, all three forms and native gate passed',digest,research)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('card',choices=['MNP2','TRS1']);prepare(ap.parse_args().card)
