"""Qualify the next DQ invocation after both original pilots have a disposition."""
import csv
from datetime import datetime,timezone
from pathlib import Path

from runners.stage14.common import filehash,freeze,read
from tools import week8_prepare_dq as pilot, week8_dq_invocations as accounting

STUDY=pilot.package.LIB/'week8_dq_continuation.py'
FIXTURE=pilot.package.LIB/'week8_dq_follow_fixture.py'
MODULES=[*pilot.MODULES,STUDY,FIXTURE]
NOTE=pilot.ROOT/'docs/design/stage-15/week8/DQ_CONTINUATIONS.md'
REHEARSAL='TMP5-DQ-successive-parts-invented'
MODES=('history','conversation')


def original(mode):
    return pilot.REG[mode][0]


def next_name(mode,index):
    return pilot.REG[mode][1]+'-DQ-invocation-'+str(index)


def disposition(unit):
    root=pilot.tp.gear.ROOT/unit
    if (root/'COMPLETE.json').is_file():return 'complete'
    if (root/'FAILED.json').is_file() and (pilot.SHARED/(unit+'.native.json')).is_file():return 'failed'
    if (pilot.STATE/'source-dispositions'/(unit+'.json')).is_file():return 'void'
    return None


def plan():
    if not all(disposition(original(mode)) for mode in MODES):return None
    for index in (2,3):
        for mode in MODES:
            if disposition(original(mode))!='complete':continue
            history=[accounting.inspect(original(mode),[0])]
            for prior_index in range(2,index):
                name=next_name(mode,prior_index)
                if disposition(name)!='complete':break
                previous=read(pilot.STATE/'sealed'/name/'REQUESTED.json')
                history.append(accounting.inspect(name,previous['parts']))
            if len(history)!=index-1:continue
            name=next_name(mode,index)
            if disposition(name):continue
            if (pilot.STATE/'reviews'/(name+'.json')).exists():return None
            parts=accounting.proposed(history,pilot.tp.gear.DRAIN)
            if not parts:continue
            if disposition(REHEARSAL) not in (None,'complete'):return None
            if disposition(REHEARSAL) is None:
                if (pilot.STATE/'reviews'/(REHEARSAL+'.json')).exists():return None
                return REHEARSAL,mode,[],history
            return name,mode,parts,history
    return None


def qualify(expected):
    choice=plan()
    if not choice or choice[0]!=expected:raise ValueError('The measured invocation plan changed')
    name,mode,parts,history=choice
    synthetic=name==REHEARSAL
    cap=2400 if synthetic else 20000
    _,card,source,_,_=pilot.REG['history' if synthetic else mode]
    source='tp72-fixture' if synthetic else source
    cfg=pilot.tp.configuration('fixture' if synthetic else mode,True)
    proof=pilot.STATE/'sealed'/name/'REHEARSAL.json'
    work=proof.parent;work.mkdir(parents=True,exist_ok=True)
    gate=read(pilot.HOST)
    if filehash(pilot.GATE)!=gate['installed_gate_sha256']:raise ValueError('Installed gate changed')
    dependencies=[*pilot.tp.inputs(),*MODULES,Path(__file__),Path(accounting.__file__),Path(pilot.__file__),
                  pilot.tp.gear.ADDENDUM,pilot.tp.gear.AUTHORITY,pilot.tp.gear.RULING,Path(pilot.tp.gear.__file__),
                  pilot.NOTE,NOTE,pilot.HOST,pilot.GATE,pilot.ROOT/'tools/week8_sealed.py',pilot.ROOT/'tools/week8_spark.ps1']
    for item in history:
        directory,_,pins=pilot.terminal(item['unit'])
        dependencies.extend([*pins,directory/'EXIT.json'])
    pilot_review=read(pilot.STATE/'reviews'/(original(mode)+'.json'))
    if not synthetic:
        _,result,pins=pilot.terminal(REHEARSAL)
        dependencies.extend(pins)
        remote=read(pilot.STATE/'reviews'/(REHEARSAL+'.json'))
        if (not set(result['aggregates'])&{'conversation_affect.csv','summary_corr.csv'} or
                any(remote['pins'].get(str(p))!=filehash(p) for p in MODULES)):
            raise ValueError('Target rehearsal does not authenticate this entry')
        dependencies.extend(Path(p) for p in pilot_review['pins'])
        if any(filehash(p)!=h for p,h in pilot_review['pins'].items()):raise ValueError('Original pilot source changed')
        cfg.update(parts=parts,previous=[dict(parts=row['completed'],tables=row['tables']) for row in history],
                   cpu_cap=cap)
        if mode=='history':
            cfg['files']=read(pilot.STATE/'TMP2_DJ_BINDING.json')['archives']
            src,t,pins=pilot.terminal(pilot.SOURCE)
            dependencies.extend(pins);counts={}
            for table in t['aggregates']:
                if table not in ('counts.csv','summary.csv'):raise ValueError('Unexpected census release')
                with (src/'gated-return'/table).open(encoding='utf8',newline='') as f:
                    counts[Path(table).stem]=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
            cfg['tmp4_counts']=counts
        else:
            cfg['prior'],pins=pilot.prior_conversations();dependencies.extend(pins)
        tables=pilot_review['tables']
    else:
        tables=['conversation_affect.csv','conversation_affect_rotations.csv','conversation_traits.csv',
                'conversation_traits_rotations.csv','summary_corr.csv','summary_stat.csv']
    freeze(proof,pilot.fixture())
    requested=work/'REQUESTED.json'
    freeze(requested,dict(parts=parts,pilot=history[0]['unit'],elapsed=history[0]['elapsed_seconds'],
                          previous=[r['unit'] for r in history]))
    entry=work/'run.py'
    data=pilot.package.package(STUDY,MODULES,cfg,cap)
    if entry.exists() and entry.read_bytes()!=data:raise ValueError('Existing immutable entry differs')
    if not entry.exists():
        with entry.open('xb') as f:f.write(data)
    dependencies.extend([entry,proof,requested])
    review=dict(unit=name,card=card,source=source,cap=cap,invocation_kind='rehearsal' if synthetic else 'research',
                tables=sorted(tables),fixture_gate_passed=True,r48=dict(entry_sha256=filehash(entry),
                rehearsal=str(proof),ruling=pilot.tp.gear.RULING_SHA256),pins={str(p):filehash(p) for p in dependencies})
    if not synthetic:
        # The dispatcher reads this deadline again immediately before invoking the launcher.
        from datetime import timedelta
        review['latest_start']=(pilot.tp.gear.DRAIN-timedelta(seconds=1.5*len(parts)*history[0]['elapsed_seconds'])).isoformat()
        if datetime.now(timezone.utc)>=datetime.fromisoformat(review['latest_start']):
            raise ValueError('Remaining wall time no longer admits this measured plan')
    freeze(pilot.STATE/'reviews'/(name+'.json'),review)
