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
    p=reciprocal({'a':{'pair_id':'b'},'b':{'pair_id':'a'}})
    require(len(set(p.values()))==1,'Counterpart is not a common key')
    try:
        reciprocal({'a':{'pair_id':'a'}})
    except ValueError:
        pass
    else:
        raise ValueError('Accepted self-pair')
    return s.fixture(u)


from . import week16_corpus as cc
from collections import Counter


def inputs(u):
    return s.pinned([KEYS[0]],[s.raw(KEYS[0],'*.zip'),s.Path(cc.__file__)])


def reciprocal(meta):
    out={}
    for k,v in meta.items():
        j=v['pair_id']
        require(k!=j and j in meta and meta[j]['pair_id']==k,'Broken reciprocal pair')
        out[k]=min(k,j)
    return out


def bind():
    archive=cc.archive(s.raw(KEYS[0],'*.zip'))
    pairs=reciprocal(next(archive))
    speakers=set()
    support=Counter()
    for x in archive:
        if not x['meta'].get('is_section_header') and x.get('speaker'):
            support[x['conversation_id']]+=1
            speakers.add(x['speaker'])
    both=Counter(pairs[k] for k,n in support.items() if n>=2)
    usable=[v for k,v in pairs.items() if both[v]==2]
    require(len(usable)>0,'No intact pairs')
    rows=[s.count('awry.pair_id',list(pairs.values())),s.count('awry.usable_pairs',usable),
          s.count('awry.speaker',sorted(speakers))]
    return dict(rows=rows,sample=len(pairs),limit='Reciprocal references link the conversations. Only pairs with two eligible comments per conversation qualify.')
