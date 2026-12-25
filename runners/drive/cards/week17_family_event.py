"""W17-PERSON-4 time, respondent and codebook checks inside W.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, role confusion can increase
false exposure. Under the alternative, undated shocks attenuate differences.
Verdict bands per arm, exhaustive: stop on drift. Hold missing or ambiguous
codes and dates. No outcomes, human cells or fitted quantities.
"""
from pathlib import Path
import re
from runners.stage14.common import REPO, filehash, freeze, read, atomic, now
from .week15 import require, digest
from . import week17_family_source as src

w=src.w
PARENTS=list(src.PARENTS)
MEMORY,FORECAST=3,120
UNITS=['W17-PERSON-4-event-routes']
DOC=w.DESIGN/'FAMILY_EVENT.md'
BASE=w.RAW/src.UNITS[0]
WIDOW={'A':(('20AMO','20AYR'),('23MO','23YR')),
       'B':(('23M','23Y'),('29M','29Y')),
       'C':(('23M','23Y'),('29M','29Y'))}


def inputs(u):
    require(u in UNITS,'Unexpected projection')
    return [*src.inputs(src.UNITS[0]),Path(src.__file__),DOC,
            REPO/'tools/week17_comparison_slots.py',REPO/'tests/test_week17_family_event.py',
            *[BASE/name for name in ('COMPLETE.json','CHECKS.json','cell-dictionary.json')]]


def ready():
    src.ready()
    done=read(BASE/'COMPLETE.json')
    checks=read(BASE/'CHECKS.json')
    c=read(BASE/'cell-dictionary.json')
    require(done['verified'] and done['unit']==src.UNITS[0] and
            done['checks_sha256']==filehash(BASE/'CHECKS.json') and
            checks['files']['cell-dictionary.json']==filehash(BASE/'cell-dictionary.json') and
            c['sha']==digest(c['data']) and not c['data']['release'],'First dictionary')


def clock(year,month):
    if not all(isinstance(v,(int,float)) and float(v).is_integer() for v in (year,month)):
        return None
    return 12*int(year)+int(month)-1 if 1900<=year<=2026 and 1<=month<=12 else None


def single_event(lo,hi,dates):
    require(lo is not None and hi is not None and lo<hi,'Unordered survey bounds')
    seen=set()
    for year,month in dates:
        if year is None and month is None:
            continue
        t=clock(year,month)
        if t is None or t>=hi or t==lo:
            return None
        if lo<t<hi:
            seen.add(t)
    return next(iter(seen)) if len(seen)==1 else None


def role(label):
    text=(label or '').lower()
    if re.search(r'spous|partner|husband|wife|child|parent|mother|father|sibling|relative|family member',text):
        return None
    if re.search(r'unemploy|laid off|layoff|fired|retire[d m]|job loss|lost (your |a )?job|company closed|plant clos|work force reduction',text):
        return 'employment'
    if re.search(r'interview|questionnaire|saq|self.administered',text) and re.search(r'date|month|year|completed',text):
        return 'survey'
    if re.search(r'marital status|times married|month married|year married',text):
        return 'marriage'


def table(phase,meta):
    labels=meta.column_names_to_labels
    columns=meta.column_names
    wave=src.projection(columns,labels)
    require(phase==wave['wave'],'Wave changed')
    names={k:role(labels.get(k)) for k in columns if k.startswith(phase+'1')}
    keep={k:v for k,v in names.items() if v}
    for a,b in WIDOW[phase]:
        for suffix,token in [(a,'month'),(b,'year')]:
            key=phase+'1PB'+suffix
            title=(labels.get(key) or '').lower()
            require(token in title and 'spouse died' in title,'Marriage endpoint drift')
            keep[key]='widowhood'
    for key in src.expected(phase)+[phase+'1'+k for k in ('SAGREE','SCONS','SEXTRA','SNEURO','SOPEN','SE1OO','SE1E','SE1QQ','SPWBU2','SPWBE2','SPWBR2','SE3')]:
        if key in columns and key.startswith(phase+'1'):
            keep.setdefault(key,'instrument')
    return {k:dict(role=val,label=labels.get(k),codes={str(a):str(b) for a,b in
                 meta.variable_value_labels.get(k,{}).items() if len(meta.variable_value_labels.get(k,{}))<=48})
            for k,val in sorted(keep.items())}


def scan(d):
    import pyreadstat
    src.home.home()
    meter=src.sealed.ReadBudget(src.bind.BASE,maximum=src.sealed.MAX_READ_BYTES//2)
    out={}
    for wave,(path,h) in zip('ABC',src.catalogue(),strict=True):
        atomic(d/'WORK.json',dict(at=now(),completed=len(out),total=3))
        require(filehash(meter.reserve(path))==h,'Survey digest changed')
        frame,meta=pyreadstat.read_sav(str(meter.reserve(path)),metadataonly=True)
        require(frame.empty,'Metadata only')
        out[wave]=table(wave,meta)
    return dict(waves=out,bytes=meter.charged,release=False)


def fixture(u):
    require(u in UNITS and role('Spouse/partner employment - Fired') is None and
            role('Lost job')=='employment','Respondent role')
    lo=clock(2001,1)
    hi=clock(2010,8)
    require(single_event(lo,hi,[(2008,3)]*2)==clock(2008,3)
            and single_event(lo,hi,[(2009,8),(2008,3)]) is None,'Calendar fixture')
    return dict(months=True,role=True,release=False)


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Wrong step')
    p=d/'cell-routes.json'
    if not replay:
        a=scan(d)
        require(a==scan(d),'Coding replay')
        freeze(p,dict(review=token,data=a,sha=digest(a)))
    record=read(p)
    a=record['data']
    require(record['review']==token and record['sha']==digest(a) and not a['release']
            and set(a['waves'])==set('ABC') and 0<2*a['bytes']<=src.sealed.MAX_READ_BYTES,'Projection changed')
    return dict(unit=u,sample=3,rows=[dict(passes=2,charged=2*a['bytes'],release=False)],
                limit='Dictionary audit only. Confirm event membership and all release checks before opening outcomes.')
