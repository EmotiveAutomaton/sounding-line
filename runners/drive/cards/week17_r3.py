"""Immutable R2 joint review, R3 jobs and cohort-level consolidation. W only.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a shared source or missing repair can inflate evidence.
Under the alternative lost source components can mask a difference. Check every checkpoint, hash, charge and assignment.
The failure direction is false support through leakage or loss of real support
through omission. Preserve all holds, failures, costs and original assignments.
Verdict bands per arm, exhaustive: reject missing or altered support and hold
disagreement. A complete match qualifies for review only. No release here.
"""
from pathlib import Path
from runners.stage14.common import REPO,read,freeze,atomic,filehash,now
from .week15 import require,digest
from . import week17 as w, week17_gate as gate, week17_r3_nulls as nulls
from . import week17_r3_replay as replay, week17_r3_sites as sites, week17_r3_film as film
from tools import week17_r2_audit as prior, week17_r2_rosters as rosters, week17_r3_inputs as base


R2='W17-'+base.R2
R3='W17-'+w.RESERVE[2]
PROTOCOL=w.DESIGN/'R3_BUILD.md'
CHAIN=w.STATE/'r3'
FIVE={'W17-R3-site-'+s:s for s in sites.SITES}
CAL={'W17-R3-'+code+'-'+world:(code,world) for code,labels in nulls.WORLDS.items() for world in labels}
FILMS={'W17-R3-50-items-%02d'%j:j for j in range(10)}
FITS={'W17-R3-repeat-'+k[4:]:k for k in replay.grid()}
FAMILY='W17-R3-PERSON-4-clock'
WRITERS='W17-R3-PERSON-3-writers'
SITE_JOIN='W17-R3-site-transfer'
WORK=[*FIVE,*CAL,*FILMS,FAMILY,WRITERS,*FITS]
ALL=WORK+[SITE_JOIN]
RUNNER=REPO/'tools/week17_r3.py'


def base_files():
    return [PROTOCOL,w.DESIGN/'R3_INPUTS.md',RUNNER,REPO/'tests/test_week17_r3.py',
            REPO/'tools/week17_return.py',*[Path(m.__file__) for m in
            (base,prior,rosters,sites,nulls,replay,film,gate,replay.board)]]


def config(u):
    if u==R2:
        return [w.RESERVE[0]],3,300
    if u in FIVE:
        return [base.R2,'PERSON-3'],5,1500
    if u in CAL:
        return [base.R2,CAL[u][0]],3,900
    if u in FILMS:
        return [base.R2,'DERIVE-2'],5,2600
    if u in FITS:
        op,_=replay.grid()[FITS[u]]
        return [base.R2,'DERIVE-2'],max(4,getattr(op,'MEMORY',6)),getattr(op,'FORECAST',5400)*2
    if u in (FAMILY,WRITERS):
        return [base.R2,'PERSON-4' if u==FAMILY else 'PERSON-3'],6,7200
    require(u in (SITE_JOIN,R3),'Registration')
    return [base.R2],3,300


def r2proof():
    s=rosters.verify()
    require(s['audit']['blocks']==3 and s['audit']['jobs']==10 and
            s['audit']['state']=='ready for joint source review' and
            s['naturalistic']['verified_chunks']==735 and s['naturalistic']['finished']==5,
            'R2 is incomplete')
    return dict(blocks={k:filehash(w.STATE/'blocks'/k/'BLOCK_DONE.json') for k in prior.BLOCKS},
                review=s,terminals={u:filehash(w.RAW/u/'COMPLETE.json')
                    for units,_ in prior.BLOCKS.values() for u in units},release=False)


def joint_inputs():
    root=finished(R2)
    require(w.completed(base.R2)==root,'R2 joint identity')
    spec=read(root/'RESERVATION.json')
    block=w.STATE/'blocks'/spec['block']
    terminal=read(block/'BLOCK_DONE.json')
    plan=read(block/'PLAN.json')
    require(terminal['states']=={R2:'complete'} and terminal['block']==block.name and
            terminal['plan']==filehash(block/'PLAN.json') and plan['items']==[spec['review']] and
            plan['approval']==digest(plan['items']),'Unverified R2 join')
    proof=read(root/'cell-proof.json')
    data=proof['data']
    require(proof['unit']==R2 and proof['checksum']==digest(data) and data['release'] is False and
            data['review']['audit']['jobs']==10 and data['review']['audit']['blocks']==3 and
            data['review']['naturalistic']['verified_chunks']==735 and
            data['blocks']=={k:filehash(w.STATE/'blocks'/k/'BLOCK_DONE.json') for k in prior.BLOCKS} and
            data['terminals']=={u:filehash(w.RAW/u/'COMPLETE.json')
                     for units,_ in prior.BLOCKS.values() for u in units},'Changed R2 proof')
    return [block/'BLOCK_DONE.json',block/'PLAN.json',root/'cell-proof.json',root/'EXECUTE_JOB_USAGE.json']


def finished(u):
    root=base.accepted(w.RAW,u)
    term=read(root/'COMPLETE.json')
    check=read(root/'CHECKS.json')
    require(term['verified'] and term['unit']==u and check['replayed'] and
            filehash(root/'RESULT.json')==term['result_sha256'] and
            filehash(root/'CHECKS.json')==term['checks_sha256'] and
            check['files']=={'cell-proof.json':filehash(root/'cell-proof.json')},
            'R3 part incomplete')
    spec=read(root/'RESERVATION.json')['review']
    require(spec['hash']==term['review']==filehash(w.STATE/'reviews'/spec['review']) and
            read(root/'cell-proof.json')['token']==term['review'] and
            spec['attempt']==root.name and spec['unit']==u,'R3 identity')
    prior.verify_charge(root,term)
    return root


def evidence(u):
    if u==R2:
        return [w.STATE/'blocks'/k/n for k in prior.BLOCKS for n in ('PLAN.json','BLOCK_DONE.json')]+[
            w.RAW/v/f for units,_ in prior.BLOCKS.values() for v in units
            for f in ('COMPLETE.json','RESULT.json','COST.json','CHECKS.json')]
    if u in FIVE:
        k=sites.first.UNITS[sites.SITES.index(FIVE[u])]
        return [*sites.first.inputs(k),Path(sites.first.__file__),
                sites.auth.engineering(k)/'cell-language.json']
    if u in CAL:
        return nulls.inputs(CAL[u][0])
    if u in FILMS:
        return film.inputs()
    if u==WRITERS:
        return [Path(replay.writers.__file__),*replay.writers.inputs('W17-PERSON-3')]
    if u==FAMILY:
        return [Path(replay.calendar.__file__),*replay.calendar.inputs('W17-PERSON-4')]
    if u in FITS:
        v=FITS[u]
        op,name=replay.grid()[v]
        d=replay.parent(v)
        rev=read(d/'RESERVATION.json')['review']
        return [d/name,d/'COMPLETE.json',d/'CHECKS.json',w.STATE/'reviews'/rev['review'],
                Path(op.__file__),Path(replay.ridge.__file__),*op.inputs(v)]
    require(u in (SITE_JOIN,R3),'Unexpected join')
    return [finished(k)/n for k in (FIVE if u==SITE_JOIN else ALL) for n in
            ('COMPLETE.json','CHECKS.json','cell-proof.json')]


def inputs(u):
    return base_files()+evidence(u)+([] if u==R2 else joint_inputs())


def fixture(u):
    config(u)
    if u in FILMS:
        film.fixture()
    if u in FITS or u==WRITERS:
        replay.fixture()
    return dict(held_at_source=True,calibrations=len(CAL),sites=len(FIVE),
                film_assignments=film.DRAWS*14,solver_parts=len(FITS))


def calculate(u,d,token):
    def tick(stage,n):
        atomic(d/'WORK.json',dict(stage=stage,at=now(),completed=n))
    tick('input verification',0)
    if u==R2:
        return r2proof()
    joint_inputs()
    if u in FIVE:
        return sites.measure(FIVE[u],d,tick)
    if u in CAL:
        return nulls.reconstruct(*CAL[u],tick)
    if u in FILMS:
        return film.run(FILMS[u],tick)
    if u==FAMILY:
        return replay.timing()
    if u in FITS or u==WRITERS:
        return replay.companion(FITS.get(u,'W17-PERSON-3'),d,token)
    if u==SITE_JOIN:
        return sites.transfer({site:read(finished(k)/'cell-proof.json')['data'] for k,site in FIVE.items()})
    require(u==R3,'Study identity')
    refs={k:finished(k) for k in ALL}
    items=[key for k in FILMS for key in read(refs[k]/'cell-proof.json')['data']['items']]
    require(len(items)==50 and tuple(sorted(items))==tuple(sorted(film.columns())),'Film inventory')
    require(set(nulls.WORLDS)|{'PERSON-3','PERSON-4','DERIVE-2'}==set(base.REPLAYS),'Replay roster')
    return dict(parts={k:filehash(f/'COMPLETE.json') for k,f in refs.items()},
                studies=list(base.REPLAYS),items=len(items),sites=len(FIVE),release=False)


def assemble(u,d,token,replay=False):
    f=d/'cell-proof.json'
    if not replay:
        data=calculate(u,d,token)
        freeze(f,dict(unit=u,token=token,data=data,checksum=digest(data)))
    row=read(f)
    require(row['unit']==u and row['token']==token and not row['data']['release']
            and row['checksum']==digest(row['data']),'Checkpoint')
    if replay and u in (R2,SITE_JOIN,R3):
        require(row['data']==calculate(u,d,token),'Join changed')
    return dict(unit=u,sample=10 if u==R2 else len(ALL) if u==R3 else 1,
                rows=[dict(checked=True,release=False)],
                limit='Workstation review only. No release, independent replication claim or new test position.')
