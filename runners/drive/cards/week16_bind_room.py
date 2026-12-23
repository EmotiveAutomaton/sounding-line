"""Week 16 ROOM source qualification. Never compare outcomes in this stage.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from . import week16_support as s
from .week16_inventory import SOURCES, safe, locate
from .week15 import require
import numpy as np
import pandas as pd

KEYS=SOURCES['ROOM'].split()


def assemble(u,d,token,replay=False):
    return s.bundle(d,token,replay,bind)


def fixture(u):
    records=[dict(conversation_id='r',speaker=x,timestamp=None,meta=dict(message_type='SUBMIT',original_text='a')) for x in 'aabc']
    e=coverage(records)
    require(e[1]['observations']==3 and e[-1]['groups']==1 and not e[4]['groups'],'Unique role support')
    return s.fixture(u)


from . import week16_corpus as cc
from collections import defaultdict, Counter
import zipfile,json


def files():
    return [s.raw(KEYS[0],'*.zip'),s.raw(KEYS[2],'*.zip')]+[
        s.REPO/'corpora/store/external/week5_laughter'/(key+'.zip') for key in ['AMI','ICSI-core','ICSI-plus']]


def inputs(u):
    return s.pinned(KEYS,files()+[s.Path(cc.__file__)])


def coverage(rooms):
    actors=defaultdict(set)
    submitted=defaultdict(set)
    initials=set()
    dated=[]
    messages=[]
    for r in rooms:
        k=r['conversation_id']
        m=r['meta']
        if m['message_type']=='INITIAL':
            initials.add(k)
            continue
        if r['timestamp'] is not None:
            dated.append(k)
        if r['speaker'] is None:
            continue
        actors[k].add(r['speaker'])
        if m['message_type']=='SUBMIT' and isinstance(m.get('original_text'),str):
            submitted[k].add(r['speaker'])
        if m['message_type']=='MESSAGE':
            messages.append(k)
    eligible={k for k,a in actors.items() if 3<=len(a)<=5}
    return [s.count('deli.'+key,ids) for key,ids in [
        ('members_3_to_5',[k for k in eligible for _ in actors[k]]),
        ('SUBMIT',[k for k in eligible for _ in submitted[k]]),('INITIAL',sorted(initials)),
        ('MESSAGE',messages),('timestamp',dated),
        ('all_submit',[k for k in eligible if submitted[k]==actors[k]])]]


def bind():
    deli,gap,*meetings=files()
    a=cc.archive(deli)
    conv=next(a)
    rows=[s.count('deli.conversation_id',sorted(conv))]
    rows+=coverage(a)
    # A conversation-level state is potentially post-treatment. It cannot identify priors.
    private=any('initial_solution' in str(c.get('meta',{}).keys()) for c in conv.values())
    require(not private,'New solo information warrants a reviewed reader')
    rows.append(s.count('deli.private_solo',[]))
    g=cc.archive(gap)
    rooms=next(g)
    rows.append(s.count('gap.conversation_id',sorted(rooms)))
    rows.append(s.count('gap.Decision',[x['conversation_id'] for x in g if x['meta'].get('Decision') is not None]))
    src=s.read(locate(KEYS[1])/'SOURCE.json')
    ledger={x['repository_path']:x['sha256'] for x in src['repository_files']}
    for p in meetings:
        require(s.filehash(p)==ledger[p.relative_to(s.REPO).as_posix()],'Meeting pin')
        with zipfile.ZipFile(p) as z:
            rows.append(s.count('meetings.'+p.stem,[s.Path(x).name.split('.')[0]
                        for x in z.namelist() if safe(x) and x.endswith('.xml')]))
    return dict(sample=len(conv),rows=rows,solo_documented=False,
        limit='The conversation tracker can include later submissions and public mentions. It cannot stand for each member’s pre-discussion selection. Speaker aliases recur across rooms.')
