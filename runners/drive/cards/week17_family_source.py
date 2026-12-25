"""Home only. Bind wave timing, scale labels and role predicates before reading values.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null using post-event traits increases
the risk of reversing time. Under the alternative, mixing past and current exposures
attenuates change. Require temporal support before opening each comparison.
Verdict bands per arm, exhaustive: stop on custody drift or inconsistent keys.
Keep unmatched fields and undated shocks on hold. No fit or release here.
"""
from pathlib import Path
import re
from runners.stage14.common import read,freeze,REPO,filehash,atomic,now
from .week15 import require,digest
from . import week17_bind as bind, week17_gate as gate, week17_family_change as change
from . import week17_call_control as home

w=home.w
sealed=home.graph.sealed
PARENTS=[w.HOLM,'PERSON-bind','PERSON-4-cal']
UNITS=['W17-PERSON-4-wave-schema']
MEMORY,FORECAST=3,120
DOC=w.DESIGN/'FAMILY_SOURCE.md'
DATA='private/midus-m1m2m3-surveys'
JOIN='private/midus-m2-joined'
FIELDS={
    'A':'A1PI_MO A1PI_YR A1PRAGE_2019 A1SF1C A1SF1G A1SF1J',
    'B':'B1PIDATE_MO B1PIDATE_YR B1SAGREE B1SNEURO B1SEXTRA B1SCONS1 B1SOPEN',
    'C':'C1PIDATE_MO C1PIDATE_YR C1PB2A4 C1PB14 C1PB16 C1SG37A C1SG37B C1SG37C C1SG37D'}
SHARED='1SE1OO 1SE1E 1SE1QQ 1SPWBU2 1SPWBE2 1SPWBR2 1SE3 1PB3C 1PB3D 1PB3E 1SC2B 1SC2C 1SC2D'.split()


def expected(phase):
    cols=['M2ID','M2FAMNUM',*FIELDS[phase].split()]
    if phase in 'BC':
        cols.extend(phase+suffix for suffix in SHARED)
    if phase=='B':
        cols.extend('B1PB5 B1PB15 B1SG14 B1SG15 B1SG16'.split())
    return cols


def catalogue():
    src=read(bind.folder(DATA)/'SOURCE.json')['local_files']
    ref=read(bind.folder(JOIN)/'SOURCE.json')['local_files']
    files=[]
    for row in src:
        name=Path(row['path']).name
        if name.endswith('.sav'):
            path=bind.folder(DATA)/name
            require(path.resolve().parent==bind.folder(DATA).resolve() and
                    path.stat().st_size==row['bytes'] and len(row['sha256'])==64,'Wave custody')
            if name.startswith('M2_'):
                require(len([r for r in ref if r['sha256']==row['sha256'] and r['bytes']==row['bytes']])==1,
                        'Joined source differs from survey')
            files.append((path,row['sha256']))
    require(len(files)==len(set(p for p,_ in files))==3,'Three survey waves required')
    return sorted(files)


def inputs(u):
    require(u in UNITS,'Unknown family step')
    return [DOC,Path(bind.__file__),Path(gate.__file__),Path(change.__file__),Path(home.__file__),
            Path(sealed.__file__),home.graph.CUSTODY,Path(home.graph.host.__file__),
            REPO/'tools/week17_observed_slots.py',REPO/'tests/test_week17_family_source.py',
            bind.SEAL/'week6-sm-science/independent_release.py',bind.SEAL/'r48_forms.py',
            *[bind.folder(k)/s for k in (DATA,JOIN) for s in ('SOURCE.json','SCHEMA.json','REPORTING_R48.md')]]


def ready():
    home.home()
    require(gate.audit('PERSON-4')['passed'],'Family controls')
    d=gate.authenticated('PERSON-bind')[0]
    r=[v for v in read(d/'RESULT.json')['rows'] if v['source']=='MIDUS']
    require(len(r)==1 and r[0]['stable_family'] and r[0]['fields']==['M2ID','M2FAMNUM'],'Family binding')
    proof=read(w.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
    for slug in (DATA,JOIN):
        for k in ('SOURCE.json','SCHEMA.json','REPORTING_R48.md'):
            p=(bind.folder(slug)/k).resolve()
            require(proof['pins'][str(p)]==filehash(p),'Changed source')
    require(sum(p.stat().st_size for p,_ in catalogue())*4<=sealed.MAX_READ_BYTES,'Review byte budget')


def projection(names,labels):
    n=set(names)
    require(len(n)==len(names) and {'M2ID','M2FAMNUM'}<=n,'Invalid identifiers')
    waves=[s for s in 'ABC' if sum(k.startswith(s+'1') for k in n)>=3]
    require(len(waves)==1,'Ambiguous wave')
    phase=waves[0]
    allowed=set(expected(phase))
    reg=r'^'+phase+r'1(?:PB(?:1[9]|2[0-9]|3|5|14|15|16|2A4)|SC2[BCD]|S(?:AGREE|NEURO|EXTRA|CONS|OPEN)|P(?:I|IDATE)|SG(?:1[456]|37))'
    keep=sorted(k for k in n if k in allowed or re.match(reg,k))
    return dict(wave=phase,absent=sorted(allowed-n),available=keep,
                dictionary={k:labels.get(k) for k in keep})


def fixture(u):
    require(u in UNITS,'Known wave input')
    base=expected('A')
    r=projection(base+['A1SECRET'],{})
    require(not r['absent'] and 'A1SECRET' not in r['available'],'Column isolation')
    require(projection(base[:-1],{})['absent']==[base[-1]],'Missing item')
    return dict(waves=3,joined=True,release=False)


def survey(d):
    import pyreadstat
    home.home()
    meter=sealed.ReadBudget(bind.BASE,maximum=sealed.MAX_READ_BYTES//2)
    waves={}
    for p,sha in catalogue():
        require(filehash(meter.reserve(p))==sha,'Source changed')
        atomic(d/'WORK.json',dict(at=now(),complete=len(waves),total=3))
        table,meta=pyreadstat.read_sav(str(meter.reserve(p)),metadataonly=True)
        require(len(table)==0,'Data returned by schema operation')
        schema=projection(meta.column_names,meta.column_names_to_labels)
        require(schema['wave'] not in waves and 'ABC'[len(waves)]==schema['wave'],'Duplicate or reordered survey')
        waves[schema['wave']]=schema
    require(set(waves)==set('ABC'),'Absent survey')
    return dict(waves=waves,charged=meter.charged,release=False)


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Family source')
    p=d/'cell-dictionary.json'
    if not replay:
        one=survey(d)
        require(one==survey(d),'Source dictionary replay')
        freeze(p,dict(review=token,data=one,sha=digest(one)))
    item=read(p)
    data=item['data']
    require(item['review']==token and item['sha']==digest(data) and not data['release']
            and set(data['waves'])==set('ABC') and 0<2*data['charged']<=sealed.MAX_READ_BYTES,
            'Dictionary changed')
    return dict(unit=u,sample=3,rows=[dict(passes=2,charged=2*data['charged'],release=False)],
                limit='Schema only on W. Resolve variable meanings, prior releases and event times before any fit.')
