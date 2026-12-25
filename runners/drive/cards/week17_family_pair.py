"""PERSON-4 instrument eligibility on W. The response gate precedes any outcome read.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, treating undated transitions
as earlier shocks biases moderation in the positive direction. Under the alternative, replacing
respondent events with partner events biases the interaction toward zero.
Verdict bands per arm, exhaustive: reject drift. If either interval can be
timed, require the upstream source review and a separate estimation audit.
Otherwise report unavailable timing, never a negative or zero estimate.
"""
from pathlib import Path
import re
from runners.stage14.common import REPO,read,filehash,freeze
from .week15 import require,digest
from . import week17_family_event as event
src=event.src
w=src.w
PARENTS=src.PARENTS
MEMORY,FORECAST=3,120
UNITS=['W17-PERSON-4']
DOC=w.DESIGN/'FAMILY_TIMING.md'
ROUTE=w.RAW/event.UNITS[0]
HAND=src.bind.BASE/'private/_handoffs/DC-20261225-W17-PERSON-4'
PUBLIC=src.bind.BASE/'_handoffs/repo-requests/DC-20261225-W17-PERSON-4/RETURN.md'


def inputs(u):
    require(u in UNITS,'Family scope')
    return [*event.inputs(event.UNITS[0]),Path(event.__file__),DOC,w.DESIGN/'FAMILY_CHANGE.md',
            REPO/'tests/test_week17_family_pair.py',REPO/'tools/week17_comparison_slots.py',
            *[ROUTE/x for x in ('COMPLETE.json','COST.json','cell-routes.json','CHECKS.json')],
            PUBLIC,HAND/'RETURN.md',HAND/'ROLE_WINDOWS.json']


def ready():
    event.ready()
    receipt=read(ROUTE/'COMPLETE.json')
    chk=read(ROUTE/'CHECKS.json')
    require(receipt['unit']==event.UNITS[0] and receipt['verified'] and
            filehash(ROUTE/'CHECKS.json')==receipt['checks_sha256'] and chk['replayed'] and
            chk['files']['cell-routes.json']==filehash(ROUTE/'cell-routes.json') and
            filehash(ROUTE/'COST.json')==receipt['cost_sha256'],'Role proof')
    refs=re.findall(r'\* ([^ ]+) \(SHA-256 ([a-f0-9]{64})\)',PUBLIC.read_text('utf8'))
    require(len(refs)==3,'Documentation')
    for p,h in refs:
        f=(src.bind.BASE/p).resolve()
        require(f.is_relative_to(src.bind.BASE.resolve()) and f.stat().st_size<1000000
                and filehash(f)==h,'Unverified timing source')
    roles=read(HAND/'ROLE_WINDOWS.json')
    require(roles['rule']=='W17-PERSON-4 uses strict interior assessment dates and independent evidence of stability.'
        and len(roles['books'])==3,'Timing boundaries')


def classify(headers):
    """Locate administrative dates. Questionnaire items about other dates cannot qualify."""
    fields={}
    for k,title in headers.items():
        s=(title or '').lower()
        if re.search(r'weight|interview|reinterview|recruit|stratif|refielding',s):
            continue
        questionnaire=re.search(r'\bsaq\b|self.administered|questionnaire|questionaire',s)
        clock=re.search(r'\bmonth\b|\byear\b|\bdate\b|\bday\b|\breceived\b|\breturned\b',s)
        if (questionnaire and clock) or re.search(r'RCVD|SAQ.*(DT|YR|MO|DATE)|DATE.*SAQ|MAILDATE|(?:^|_)RECD',k.upper()):
            fields[k]=s
    return fields


def possible(months):
    return [lo+hi for lo,hi in ('AB','BC') if months[lo] and months[hi]]


def inspect():
    import pyreadstat
    src.home.home()
    meter=src.sealed.ReadBudget(src.bind.BASE,maximum=src.sealed.MAX_READ_BYTES//2)
    fields={}
    for letter,(path,sha) in zip('ABC',src.catalogue(),strict=True):
        require(filehash(meter.reserve(path))==sha,'Changed inventory')
        frame,meta=pyreadstat.read_sav(str(meter.reserve(path)),metadataonly=True)
        require(len(frame)==0,'Metadata only')
        fields[letter]=classify(meta.column_names_to_labels)
    require('MO_RCVD' in fields['A'] and 'month' in fields['A']['MO_RCVD'],'Return month check')
    require(not fields['B'] and not fields['C'],'Potentially usable questionnaire calendar. Review before disposition.')
    require(not possible(fields),'Potential timing support')
    return dict(checked=['AB','BC'],directory=digest(fields),screened=['loss','retirement','widowhood'],
                reason='Unverified assessment order',release=False,charged=meter.charged)


def fixture(u):
    require(u in UNITS,'Source')
    named=classify({'PHONE':'Month of interview','STAMP':'Month self-administered questionnaire returned'})
    require(list(named)==['STAMP'] and possible(dict(A=named,B={},C=named))==[]
            and possible(dict(A=named,B=named,C={}))==['AB'],'Date detection')
    return dict(waves=3,strict=True,no_responses=True)


def assemble(u,d,token,replay=False):
    src.home.home()
    p=d/'cell-timing.json'
    if not replay:
        ready()
        a=inspect()
        require(a==inspect(),'Independent scan mismatch')
        freeze(p,dict(unit=u,review=token,sha=digest(a),data=a))
    check=read(p)
    a=check['data']
    require(check['unit']==u and check['review']==token and check['sha']==digest(a)
            and not a['release'] and 0<2*a['charged']<=src.sealed.MAX_READ_BYTES,'Audit proof')
    return dict(unit=u,status='held',sample=3,rows=[dict(scope='source timing',release=False,
         assessed_intervals=2,passes=2,charged=2*a['charged'])],
         limit='No eligible assessment clock for either interval. No outcome, participant count or effect. '
               'A new timing release would require source requalification, family draws and prior disclosure checks.')
