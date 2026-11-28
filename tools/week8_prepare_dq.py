"""Build the two part-zero SPARK pilots and their constructed-data rehearsal."""
import argparse
import csv
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.drive.cards import week8_tmp3 as tp
from runners.drive.sealed import week8_package as package
from runners.stage14.common import filehash,read,freeze
from tools.week8_prepare_tp72 import prior_conversations
from tools.week8_prepare_tmp4 import UNIT as SOURCE
from tools.week8_sealed import STATE,GATE,HOST
from tools.week8_spark_queue import SHARED

REG={
 'fixture':('TMP5-DQ-both-readers-invented','TMP5','tp72-fixture',1600,'rehearsal'),
 'history':('TMP5-DQ-original-part-0','TMP5','pandora-tmp2-tp72',20000,'research'),
 'conversation':('TMP6-DQ-original-part-0','TMP6','candor-tmp3-tp72',20000,'research')}
STUDY=package.LIB/'week8_dq_reader.py'
MODULES=[*tp.MODULES,STUDY,*[package.LIB/(v+'.py') for v in ('week8_dq','week8_dq_release','week8_dp_source','week8_tmp4')]]
NOTE=ROOT/'docs/design/stage-15/week8/DQ_PART_ZERO.md'


def fixture():
    # A local boundary check needs only invented numerical tables. The full
    # frozen producer runs on the target architecture in a counted rehearsal.
    sys.path[:0]=[str(package.RELEASE.parent),str(package.SUPPORT.parent)]
    import numpy as np
    from runners.drive.sealed import week8_dq_release as report
    from runners.drive.cards.week6_sealed_support_v1 import SealedFailure
    fields=['reading','outcome','n','value','lo','hi','rotLo','rotMedian','rotHi']
    contract={'conversation_affect.csv':[fields,[['lo','hi']],{'reading':['worry','second'],'outcome':['affect']}],
              'conversation_traits.csv':[fields,[['lo','hi']],{'reading':['worry'],'outcome':['affect']}]}
    universe=frozenset(map(str,range(24)))
    people=sorted(universe)
    with tempfile.TemporaryDirectory(dir=STATE/'fixtures') as tmp:
        d=Path(tmp)
        def example(trait,affect,known,second=None):
            seen=SimpleNamespace(trained={},controls={})
            for name,owners in zip(reversed(contract),(trait,affect)):
                key=(name,('worry','affect'))
                seen.trained[key]=(owners,)
                seen.controls[key]=np.array([np.zeros(200),np.arange(200)/400])
                with (d/name).open('w',newline='') as f:
                    w=csv.writer(f);w.writerow(fields);w.writerow(['worry','affect',len(owners),.2,.1,.3,-.2,0,.2])
                    if name=='conversation_affect.csv' and second is not None:
                        other=(name,('second','affect'))
                        seen.trained[other]=(second,)
                        seen.controls[other]=seen.controls[key]
                        w.writerow(['second','affect',len(second),.2,.1,.3,-.2,0,.2])
            return report.select(d,contract,seen,universe,known,[0])
        fine=example(people,people,[])
        assert b'fine' in fine['conversation_affect.csv'] and b'rotated_199' in fine['conversation_affect_rotations.csv']
        coarse=example(people[:-1],people,[])
        assert set(coarse)=={'conversation_affect.csv','conversation_affect_rotations.csv'} and b'coarse' in coarse['conversation_affect.csv']
        summary=example(people,people,[],second=people[:-1])
        assert set(summary)=={'summary_corr.csv'}
        last=list(csv.DictReader(summary['summary_corr.csv'].decode('utf8').splitlines()))[0]
        assert last['form']=='summary' and int(last['n'])==24 and float(last['rotated_199'])==199/400
        try:example(people[:4],people[:4],[])
        except SealedFailure as exc:assert exc.code==12
        else:raise RuntimeError('Small numerical cell admitted')
    return dict(forms=['fine','coarse','summary'],distinct_people_checked=True,rotation_order=True,
                card='TMP5/TMP6',constructed_only=True)


def terminal(unit):
    d=tp.gear.ROOT/unit
    output=d/'COMPLETE.json'
    if not output.is_file():raise ValueError('Missing verified completion: '+unit)
    t=read(output)
    meta=d/'SUBMITTED.json'
    review=STATE/'reviews'/(unit+'.json')
    q=read(review)
    if (not t['verified'] or t['unit']!=unit or t['review']!=filehash(review) or
        read(meta)['entry']!=q['r48']['entry_sha256'] or read(meta)['source']!=q['source']):
        raise ValueError('Original sealed submission no longer binds: '+unit)
    pins=[output,meta,review]
    for name,h in t['aggregates'].items():
        p=d/'gated-return'/name
        if filehash(p)!=h:raise ValueError('Changed gated return')
        pins.append(p)
    return d,t,pins


def prepare(mode,admit=False):
    unit,card,alias,cap,kind=REG[mode]
    work=STATE/'sealed'/unit;work.mkdir(exist_ok=True,parents=True)
    cfg=tp.configuration(mode,True);cfg['parts']=[0]
    proof=work/'REHEARSAL.json'
    inputs=[*tp.inputs(),*MODULES,NOTE,Path(__file__),tp.gear.ADDENDUM,tp.gear.AUTHORITY,tp.gear.RULING,
            Path(tp.gear.__file__),Path(package.__file__),ROOT/'tools/week8_prepare_tp72.py',
            ROOT/'tools/week8_sealed.py',ROOT/'tools/week8_spark.ps1']
    if mode=='history':
        binding=STATE/'TMP2_DJ_BINDING.json';inputs.append(binding)
        cfg['files']=read(binding)['archives']
        if not (tp.gear.ROOT/SOURCE/'COMPLETE.json').exists():
            print('History adapter built; final entry configuration awaits TMP4 released counts.')
            return
        d,t,proofs=terminal(SOURCE);inputs.extend(proofs)
        counts={}
        for name in t['aggregates']:
            if name not in ('counts.csv','summary.csv'):raise ValueError('Unexpected census table')
            with (d/'gated-return'/name).open(newline='') as f:
                counts[name[:-4]]=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
        cfg['tmp4_counts']=counts
    if mode=='conversation':
        cfg['prior'],pins=prior_conversations();inputs.extend(pins)
    script=work/'run.py'
    data=package.package(STUDY,MODULES,cfg,cap)
    if script.exists() and script.read_bytes()!=data:raise ValueError('Prior prepared bytes differ')
    if not script.exists():script.write_bytes(data)
    if not admit:
        print('Prepared',unit,filehash(script));return
    if filehash(GATE)!=read(HOST)['installed_gate_sha256']:raise ValueError('Installed gate differs')
    boundary=fixture()
    if kind=='research':
        d,t,pins=terminal(REG['fixture'][0]);inputs.extend(pins)
        test=STATE/'reviews'/(REG['fixture'][0]+'.json')
        prior=read(test)['pins']
        if any(prior.get(str(p))!=filehash(p) for p in MODULES):
            raise ValueError('Receiver changed since target rehearsal')
        if not any(x in t['aggregates'] for x in ('conversation_affect.csv','summary_corr.csv')):
            raise ValueError('Target fixture returned no registered comparison')
        if mode=='conversation':
            first=REG['history'][0]
            if (tp.gear.ROOT/first/'COMPLETE.json').is_file():
                inputs.extend(terminal(first)[2])
            else:
                native=SHARED/(first+'.native.json')
                failure=tp.gear.ROOT/first/'FAILED.json'
                if not native.is_file() or not failure.is_file() or not read(failure).get('submitted'):
                    raise ValueError('TMP5 part zero has no native disposition yet')
                inputs.extend([native,failure])
    if not proof.exists():freeze(proof,boundary)
    if read(proof)!=boundary:raise ValueError('Constructed proof differs')
    names={'conversation_affect','conversation_traits'}
    if mode=='history':
        from runners.drive.sealed.week8_tp72_receiver import HISTORY
        names={Path(v).stem for v in HISTORY}|{'reliability'}
    rotations=names & {'traits','channels','conversation_affect','conversation_traits','stability'}
    tables=sorted({v+'.csv' for v in names}|{v+'_rotations.csv' for v in rotations}|{'summary_corr.csv','summary_stat.csv'})
    inputs.extend([script,proof,HOST,GATE])
    review=dict(unit=unit,card=card,source=alias,cap=cap,invocation_kind=kind,tables=tables,fixture_gate_passed=True,
                r48=dict(entry_sha256=filehash(script),rehearsal=str(proof),ruling=tp.gear.RULING_SHA256),
                pins={str(p):filehash(p) for p in inputs})
    path=STATE/'reviews'/(unit+'.json')
    if path.exists():
        if read(path)!=review:raise ValueError('Prior review differs')
    else:freeze(path,review)
    print('Qualified',unit,filehash(path))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=REG)
    parser.add_argument('--admit',action='store_true')
    args=parser.parse_args()
    prepare(args.mode,args.admit)
