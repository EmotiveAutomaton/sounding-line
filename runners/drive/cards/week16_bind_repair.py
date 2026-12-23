"""Week 16 REPAIR source qualification. Never compare outcomes in this stage.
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

KEYS=SOURCES['REPAIR'].split()


def assemble(u,d,token,replay=False):
    return s.bundle(d,token,replay,bind)


def fixture(u):
    require(s.count('awry.speaker',sorted({'a','b'}))['groups']==2,'Distinct speakers')
    require(not safe('__MACOSX/c/._utterances.jsonl') and safe('c/utterances.jsonl'),'Resource forks')
    return s.fixture(u)


from collections import Counter, defaultdict
from . import week16_corpus as cc


def files():
    return [s.raw(KEYS[0],'*.zip'),s.raw(KEYS[1],'*.zip'),s.raw(KEYS[2],'data/FullData/full_dialog.csv'),
            s.raw(KEYS[2],'data/FullData/full_info.csv')]


def inputs(u):
    return s.pinned(KEYS,files()+[s.Path(cc.__file__)])


def bind():
    awry,change,dialog,info=files()
    a=cc.archive(awry)
    pairs={k:v['pair_id'] for k,v in next(a).items() if v.get('pair_id') is not None}
    pair_size=Counter(pairs.values())
    turns=defaultdict(list)
    people=set()
    for x in a:
        room=x['conversation_id']
        if room in pairs and pair_size[pairs[room]]==2 and not x['meta'].get('is_section_header'):
            people.add(x['speaker'])
            turns[room].append(pairs[room])
    supported=Counter(v[0] for v in turns.values() if len(v)>=2)
    rows=[s.count('awry.pair_id',[v for seq in turns.values() for v in seq if supported[v]==2]),
          s.count('awry.speaker',sorted(people))]
    m=cc.archive(change)
    roots=next(m)
    users=set()
    available=defaultdict(list)
    for x in m:
        if x.get('user') and x.get('root') in roots:
            users.add(x['user'])
            available['root'].append(x['root'])
            for field in ['success','pair_ids']:
                if x['meta'].get(field) is not None:
                    available[field].append(x['root'])
    rows.extend(s.count('change.'+k,v) for k,v in available.items())
    rows.append(s.count('change.user',sorted(users)))
    turns=pd.read_csv(dialog,usecols=['B2','B4','Turn','Unit'],dtype=str)
    keep='B2 B4 B6 B7 care.x fairness.x loyalty.x authority.x purity.x'.split()
    persons=pd.read_csv(info,usecols=keep,dtype=str)
    unique=persons.dropna(subset=['B2','B4']).drop_duplicates(['B2','B4'],keep=False)
    joined=turns.merge(unique[['B2','B4']],on=['B2','B4'],how='left',validate='m:1',indicator=True)
    rows+=s.table('persuasion',persons,'B2',keep[1:])
    rows.append(s.count('persuasion.turns',turns.B2))
    rows.append(s.count('persuasion.joined',joined.B2,joined._merge=='both'))
    return dict(sample=len(roots),rows=rows,
        limit='Conversation pairs, original threads and dialogues are different clusters. An available field does not establish that an edit repaired a decision.')
