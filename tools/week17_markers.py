"""Review archival task-marker documentation without reading participants or opening WASH tests."""
import math
from pathlib import Path
import re
import time
from runners.stage14.common import now,read,freeze,filehash
from runners.drive.cards.week15 import require
from runners.drive.cards import week17 as w,week17_bind as b

CROSSWALK='32114ce8a14e6b01310421ef67ed4830056e3404a0a596fdc6e6e63cccbdf32e'
REQUEST='DC-20261223-W17-TRIGGERS'


def source():
    d=b.BASE/'_handoffs'/'repo-requests'/REQUEST
    require(filehash(d/'TRIGGERS.json')==CROSSWALK,'Changed documentation')
    doc=read(d/'TRIGGERS.json')
    support=doc['provenance']+[s for rec in doc['tasks'].values() for k in ('retained','external_docs') for s in rec[k]]
    require(len(support)==48 and doc['measured_sequences_checked'] is False,'Review documentation change')
    for row in support:
        p=(b.BASE/row['path']).resolve()
        require(p.is_relative_to((b.BASE/'_handoffs'/'repo-requests').resolve()) and p.is_file() and
                p.stat().st_size==row['bytes'] and filehash(p)==row['sha256'],'Reference document mismatch')
    require({k:v['version'] for k,v in doc['tasks'].items()}==
           {'ds003518':'1.1.0','ds004532':'1.2.0','ds003987':'1.0.0'},'Version mismatch')
    return doc['tasks']


def marker(value,kind):
    # Accepted representations are explicit. No digit stripping in prose.
    text=str(value).strip()
    if kind=='biosemi':
        if re.fullmatch(r'\d+',text) and 65280<=int(text)<=65535:
            return int(text)%256
    elif kind in ('coded','prefixed'):
        pattern=r'S\s*(\d+)' if kind=='prefixed' else r'(\d+)'
        m=re.fullmatch(pattern,text)
        if m:
            return int(m.group(1))
    return None


def latency(events,stimulus,response):
    if response<=stimulus or stimulus<0 or response>=len(events):
        return None
    part=events[stimulus:response+1]
    # Input has already been parsed using the specific task's finite grammar.
    if part[0]['role']!='cue' or part[-1]['role']!='press':
        return None
    if any(v['role']!='mask' for v in part[1:-1]) or len(part)>3:
        return None
    if len(part)==3 and part[0]['key'][2]!='5CCPT':
        return None
    if any(len(e['key'])!=5 or e['key']!=part[0]['key'] or
           e['source_row']!=part[0]['source_row']+j or not math.isfinite(e['onset']) for j,e in enumerate(part)):
        return None
    if any(not a['onset']<b0['onset'] for a,b0 in zip(part,part[1:])):
        return None
    return part[-1]['onset']-part[0]['onset']


def fixture():
    require(marker('S 101','prefixed')==101 and marker('timeout 101','prefixed') is None,'Marker grammar')
    require(marker('65311','biosemi')==31 and marker('31','biosemi') is None,'Raw versus recoded')
    v=[dict(key=('a','1','5CCPT','r','file'),source_row=i,onset=i/4,role=r)
       for i,r in enumerate(('cue','mask','press'))]
    require(latency(v,0,2)==.5,'Verified mask')
    for repair in [dict(role='cue'),dict(role='interruption'),dict(onset=0),dict(onset=.5),dict(onset=-1),
                   dict(onset=math.nan),dict(source_row=5),dict(key=('b','1','5CCPT','r','file'))]:
        require(latency([v[0],dict(v[1],**repair),v[2]],0,2) is None,'Forbidden pairing')
    require(latency(v,0,1) is None and latency(v,1,2) is None,'Partial sequence')
    return dict(synthetic=True,blocked_crossings=8)


if __name__=='__main__':
    checks=fixture()
    tasks=source()
    path=w.STATE/'marker-keys.json'
    data=dict(receipt=CROSSWALK,script=filehash(Path(__file__)),fixture=checks,references=48,
              versions={k:v['version'] for k,v in tasks.items()},participants_checked=False)
    if path.exists():
        require(read(path)==data,'Different marker review')
    else:
        freeze(path,data)
    freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),dict(at=now(),kind='marker metadata inspection',cpu_seconds=time.process_time()))
    print('Documentation and synthetic pair rejection verified. No trial scored.')
