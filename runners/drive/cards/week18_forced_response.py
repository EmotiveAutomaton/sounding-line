"""Authenticate the corrected 3fjez source without reading test responses.
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction: under the null, split identities inflate precision.
Under the alternative, switching target definitions can reverse the estimate.
The failure direction is false support from repeated responses or a reversed switch.
Reject changed files in either world and hold unmatched contributors.
Verdict bands per arm, exhaustive: missing provenance or failed support holds
that branch. Failed control bars scoring. Success still needs independent replay.

This audit binds the numbered files to importer positions. It computes no score.
"""
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import csv
import re
import sys
import time
from runners.drive.cards import week18_promotion_queue as shared

w=shared.w
need=w.require
MOD='runners.drive.cards.week18_forced_response'
D=w.STORE/'forced-response'
OUT=D/'attempt01'
ROOT='open/hardwick-forced-rt-2019/'
RETURN='_handoffs/repo-requests/DC-20261221-R45/HARDWICK_2019_RETURN/MANIFEST.json'
NOTE=w.b.D/'MODEL-3_OSF_3FJEZ.md'
PINS={
    'SOURCE.json':'47a3db82e191f03d9c2cedcb96be956b7a3b0cfaa3fc6c613d50c6be7d8357f0',
    'SCHEMA.json':'bac63116a207db5abd1e0e617464491146511e95b41b40b541c4c1b02b07fd15',
    'READY.json':'8a1bed8057934976cdc1efbec78566df0cd098a9fefc777ddd658effb09a8791',
    'FILE_MAP.json':'54b00a0c5f5dac4a52b913d744da38c5c25e6f568cca764f4759699169740fd5',
    'CLOCK_CHECKS.json':'7b5f2587b4c855aed98f160ee5859f1ac9958240656f277d5e49fef58fd4df03',
    'REPORTING_R48.md':'026d25b4f79445e1674ced8934f30c63bec35967caddb4d56e4c3f50449ec3f1',
    'MIT.txt':'e67a6b76946b3d332720a6dc49ac4fa0d27e07d58cd3f5223144628d915abbf8',
    'MANIFEST.json':'0869411ac0379e7f50ffc063aa925bd733bebf73b42ef305f6fe920607f858a1',
}
ORIGIN='b644b79dd536d1be09ed25854f316c239fdddcc49167af61a7b28d3ef12781b3'
IMPORTERS=['78bf68b08350bb426b59c6825772f996b98610ea1164833066808218436455e9',
           '28fd8087129c115cc024bcb64cefc869c69a4b538ec0f9bdc133d98adc65e707']
EX=('Experiment1','Experiment2')
HEADER=('source_file Subject Session Stamp Trial DesOnset RecOnset Stimulus TargetButton '
        'ResponseNum ResponseButton RT Correct Tally').split()


def route(path,ex):
    match=re.fullmatch(r'/Experiment([12])/([157])([0-9]{2})/([0-9]{3})\.dat',path)
    need(match is not None,'Unexpected provider path')
    experiment,arm,person,session=map(int,match.groups())
    need(ex==EX[experiment-1] and (arm==7)==(experiment==2),'Wrong cohort')
    need(1<=session<={1:4,5:8,7:26}[arm],'Session range')
    return person,arm,session


def verify_routes(routes,ex,groups):
    counts=Counter((person,arm) for person,arm,_ in routes.values())
    ids={person for person,_ in counts}
    expected={1:4,5:8} if ex==EX[0] else {7:26}
    need(len(ids)==groups and counts=={(i,a):n for i in ids for a,n in expected.items()}
         and len(routes)==len(set(routes.values())),'Incomplete or duplicated importer routing')


def source():
    root=w.b.root()
    def path(k):
        return w.b.under(root,ROOT+k)
    for name,h in PINS.items():
        need(w.b.sha(path(name))==h,'Metadata digest '+name)
    origin=w.b.under(root,RETURN)
    need(w.b.sha(origin)==ORIGIN,'Original roster')
    manifest=w.read(origin)
    def ref(r):
        f=w.b.under(root,r['path'])
        need(f.stat().st_size==r['bytes'] and w.b.sha(f)==r['sha256'],'Intake pointer')
        return w.read(f)
    inventory=ref(manifest['provider_inventory'])
    providers={r['id']:r for r in inventory['files']}
    need(len(providers)==len(inventory['files']),'Duplicate provider ID')
    docs=ref(manifest['statically_checked_methods'])
    importers=sorted(w.b.sha(w.b.under(root,item['path'])) for item in docs['files']
                     if 'ImportData' in item['path'])
    need(importers==sorted(IMPORTERS),'Importer changes')
    routes={ex:{} for ex in EX}
    for row in w.read(path('FILE_MAP.json')):
        i=row['source_file']
        need(1<=i<=len(manifest['files']),'Ordinal')
        original=manifest['files'][i-1]
        provider=providers[original['id']]
        ex=row['experiment']
        need(original['experiment']==ex and original['numbered'] and
             original['version']==provider['version']==1 and
             all(row[k]==original[k]==provider[k] for k in ('bytes','sha256')),'File map')
        need(all(i not in z for z in routes.values()),'Repeated ordinal')
        routes[ex][i]=route(provider['path'],ex)
    files={}
    local=w.read(path('SOURCE.json'))['local_files']
    schema=w.read(path('SCHEMA.json'))['schema']
    for ex,n in zip(EX,(22,14)):
        verify_routes(routes[ex],ex,n)
        table,=[r for r in local if r['path']==ROOT+'raw/'+ex+'.tsv']
        need(w.b.under(root,table['path']).stat().st_size==table['bytes'] and
             schema[ex]==HEADER,'Projection')
        files[ex]=table
    return routes,files,w.read(path('CLOCK_CHECKS.json'))


def integer(v):
    x=Decimal(v)
    need(x.is_finite() and x==int(x),'Noninteger code')
    return int(x)


def band(rt):
    return -1 if not rt.is_finite() or rt<Decimal('.3') else int(rt<=Decimal('.6'))


def ensure_identity(mapping,people):
    need(len(mapping)==people and all(len(ids)==1 for ids in mapping.values()) and
         len(set.union(*mapping.values()))==people,'Importer/code disagreement')


def fixture():
    a,b=EX
    z={i:route(f'/Experiment1/1{3:02d}/{i:03d}.dat',a) for i in range(1,5)}
    z.update({i+6:route(f'/Experiment1/503/{i:03d}.dat',a) for i in range(1,9)})
    verify_routes(z,a,1)
    need(route('/Experiment2/704/026.dat',b)==(4,7,26) and integer('2.0e+0')==2,'Importer')
    need([band(Decimal(v)) for v in ('.299','.3','.600','.601','NaN')]==[-1,1,1,0,-1],'Timing')
    ensure_identity({2:{3},3:{2}},2)
    for attempt in (lambda:route('/Experiment2/703/001.dat',a),
                    lambda:route('/Experiment2/702/027.dat',b),
                    lambda:verify_routes({**z,1:z[2]},a,1),
                    lambda:verify_routes({**z,1:(2,1,1)},a,1),
                    lambda:ensure_identity({2:{3},3:{3}},2),
                    lambda:integer('1.1')):
        try:
            attempt()
        except RuntimeError:
            continue
        raise RuntimeError('Fixture accepted bad topology')
    return dict(pair=True,duplicate=True,ordinal=True,identity=True,timing=True,rejected=6)


def specs():
    routes,files,_=source()
    return dict(code=w.filehash(Path(__file__)),note=w.filehash(NOTE),source=PINS,
                core=w.filehash(w.STORE/'REVIEW.json'),shared=shared.pins(),
                dispatcher=w.filehash(Path(shared.__file__)),origin=ORIGIN,importers=IMPORTERS,
                fixture=fixture(),files=files,counts={k:len(v) for k,v in routes.items()},
                threads=1,gpu=False,deadline=None,ceiling=None,stop_ladder=None,release=False)


def audit(ex,path,routes,clock):
    # Select structural columns only. Stream per-file clocks even across tied stamps.
    cols=[HEADER.index(k) for k in ('source_file','Subject','Session','Stamp','Trial',
                                    'Stimulus','TargetButton','ResponseNum','RT')]
    last={}
    counts=Counter()
    people=set()
    mapping=defaultdict(set)
    train=defaultdict(set)
    test=Counter()
    ordinals=defaultdict(set)
    zero=defaultdict(int)
    for_e2=ex==EX[1]
    with path.open('r',encoding='utf-8-sig',newline='') as f:
        stream=csv.reader(f,delimiter='\t')
        need(next(stream)==HEADER,'Header')
        for row in stream:
            need(len(row)==len(HEADER),'Fields')
            file,code,session,stamp,trial,stim,target,num,rt=(row[k] for k in cols)
            i,s,t,r=map(integer,(file,code,trial,num))
            person,_,visit=routes[i]
            people.add(s)
            stamp=Decimal(stamp)
            need(stamp.is_finite(),'Timestamp')
            if i in last:
                pt,ps=last[i]
                need(t>=pt and stamp>=ps,'Reversal')
                counts['ties']+=int(stamp==ps)
                counts['gaps']+=int(t>pt+1)
            last[i]=t,stamp
            counts['rows']+=1
            if counts['rows']%25000==0:
                w.atomic(OUT/'WORK.json',dict(experiment=ex,rows=counts['rows'],at=w.now()))
            if (i,t) not in ordinals:
                counts['trials']+=1
            need(r not in ordinals[i,t] or not for_e2,'Repeated response ordinal')
            ordinals[i,t].add(r)
            if not for_e2:
                continue
            need(integer(session)==visit,'Session mismatch')
            mapping[person].add(s)
            if r!=0:
                continue
            zero[i,t]+=1
            key=(person,integer(stim))
            if visit<=24:
                train[key].add(integer(target))
            else:
                test[key,integer(target),band(Decimal(rt))]+=1
    flags=clock['order_flags']
    need(set(last)==set(routes) and counts['ties']==flags['Stamp']['ties'] and
         counts['gaps']==flags['Trial']['gaps'] and counts['rows']-counts['trials']==flags['Trial']['ties']
         and len(people)==clock['literal_subject_codes'],'Clock receipt')
    need((counts['rows'],counts['trials'])==((353771,301048) if for_e2 else (157600,139303)),'Shape')
    if for_e2:
        ensure_identity(mapping,14)
        need(len(zero)==counts['trials'] and set(zero.values())=={1},'First response')
        need(all(len(x)==1 for x in train.values()) and all(k in train for k,_,_ in test),
             'Inconsistent or missing original stimulus mapping')
        covered=Counter()
        for (k,target,fast),n in test.items():
            if fast>=0:
                covered[k[0],target not in train[k],fast]+=n
        need(len(covered)==14*4,'Missing paired timing cells')
    return dict(files=len(last),importer_groups=clock['importer_key_count'],
                literal_codes=len(people),schedule_verified=for_e2,**counts)


def check(key):
    w.check_stop()
    w.require(w.pins()==w.read(w.STORE/'REVIEW.json')['pins'],'Parent drift')
    w.require(w.filehash(D/'REVIEW.json')==key and specs()==w.read(D/'REVIEW.json'),'Review drift')


def child(key):
    rec=w.read(OUT/'START.json')
    w.require(rec['review']==key and w.is_same_live_process(rec['native']) and
              any(f.name==rec['slot'] and w.read(f)['native']==rec['native'] and
                  w.read(f).get('attempt_root')==str(OUT) for f in w.q.R.lease_paths()),'Lease')
    w.q.apply_profile()
    w.freeze(OUT/'PROFILE.json',dict(native=w.native_identity(),at=w.now(),threads=1,gpu=False))
    check(key)
    routes,files,clocks=source()
    tables={ex:w.b.under(w.b.root(),files[ex]['path']) for ex in EX}
    def validate():
        for ex,path in tables.items():
            need(w.b.sha(path)==files[ex]['sha256'],'Projection digest')
    validate()
    structure={ex:audit(ex,tables[ex],routes[ex],clocks[ex]) for ex in EX}
    validate()
    check(key)
    w.freeze(OUT/'STRUCTURE.json',dict(at=w.now(),review=key,shape=structure,
             experiment1_structural_only=True,release=False,human_fold=False))


def serve(key):
    check(key)
    me=w.native_identity()
    slot=None
    w.freeze(D/'LAUNCH.json',dict(at=w.now(),native=me,review=key))
    try:
        while not slot:
            w.check_stop()
            phase='waiting for core receipts'
            if shared.BATCH.exists():
                need(set(w.read(shared.BATCH)['state'])==set(w.b.ORDER),'Core inventory')
                phase='waiting for shared slot'
                if not w.prior():
                    check(key)
                    slot=w.claim(OUT,'MODEL-3-3fjez',key)
            else:
                need(not (w.STORE/'FAILED.json').exists() and
                     w.is_same_live_process(w.read(w.STORE/'LAUNCH.json')['native']),'Core absent')
            if not slot:
                w.atomic(D/'STATUS.json',dict(native=me,at=w.now(),phase=phase))
                time.sleep(30)
        with w.q.K.measured_child(OUT,'execute',[sys.executable,'-B','-m',MOD,'child',key]) as c:
            while c.poll() is None:
                w.check_stop()
                s=w.q.old.resource_snapshot()
                w.require(s['ram_available_GiB']>=4 and s['commit_headroom_GiB']>=6 and
                          s['disk_free_GiB']>=20,'Resource floor')
                w.atomic(D/'STATUS.json',dict(native=me,at=w.now(),phase='audit',cpu=w.q.K.job_cpu(c)))
                time.sleep(2)
            w.require(c.poll()==0,'Stream audit failed')
        t=w.read(OUT/'EXECUTE_JOB_USAGE.json')
        w.require(t['exit_code']==0 and t['cpu_seconds']>0 and
                  w.read(OUT/'STRUCTURE.json')['review']==key,'Receipt')
        w.freeze(D/'EXIT.json',dict(at=w.now(),review=key,usage=w.filehash(OUT/'EXECUTE_JOB_USAGE.json'),
                 structure=w.filehash(OUT/'STRUCTURE.json'),release=False))
        w.atomic(D/'STATUS.json',dict(native=me,at=w.now(),phase='structural audit'))
    except Exception as exc:
        w.freeze(D/'FAILED.json',dict(at=w.now(),reason=type(exc).__name__))
        raise
    finally:
        if slot:
            w.q.old.release_slot(*slot)


if __name__=='__main__':
    if sys.argv[1:]==['review']:
        w.check_stop()
        w.require(w.q.width()==5,'Workstation Gear 2')
        record=specs()
        D.mkdir(exist_ok=True)
        w.freeze(D/'REVIEW.json',record)
        print(w.filehash(D/'REVIEW.json'))
    elif len(sys.argv)==3 and sys.argv[1]=='serve':
        serve(sys.argv[2])
    elif len(sys.argv)==3 and sys.argv[1]=='child':
        child(sys.argv[2])
    else:
        raise SystemExit(2)
