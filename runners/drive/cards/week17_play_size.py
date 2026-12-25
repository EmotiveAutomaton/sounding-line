"""Check the distinct carry roster against released interaction groups without estimating responses.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: equal totals can conceal a changed population
for any effect direction. Require person-by-person agreement with both readers.
Verdict bands per arm, exhaustive: fail changed duties, rosters or fingerprints.
Retain a mismatch as a hold. An identical earlier set induces no further split.
"""
from pathlib import Path
import pandas as pd
from runners.stage14.common import REPO, freeze, read, filehash
from . import week17 as w, week17_play_support as play, week16_person_0076 as old
from . import week17_joint_records as auth, week17_play_history as earlier_audit
import csv
from .week15 import digest, require
from tools import r48_reports as rr

UNIT='W17-PLAY-size-audit'
PARENTS=play.PARENTS
PUBLIC=w.PUB.parent/'WEEK16'/'PERSON-0076.json'
TABLE=rr.OUT/'W16-PERSON-0076.csv'


def inputs(u):
    require(u==UNIT, 'Wrong filing diagnostic')
    f,meta=old.sources()
    require(f.resolve()==play.SPEC.path('0076').resolve(),'Source edition mismatch')
    return [*earlier_audit.inputs(earlier_audit.UNIT),Path(earlier_audit.__file__),
            *(w.RAW/earlier_audit.UNIT/q for q in ('COMPLETE.json','cell-support.json','CHECKS.json','COST.json')),Path(play.__file__),Path(old.__file__),Path(old.audit.__file__),
            Path(auth.__file__),meta,PUBLIC,TABLE,old.DESIGN,
            *(w.RAW/play.UNIT/q for q in ('COMPLETE.json','cell-support.json','CHECKS.json','COST.json')),
            w.DESIGN/'PLAY_SIZE.md',REPO/'tools/week17_play_size.py',
            REPO/'tests/test_week17_play_size.py']


def original():
    folder=auth.engineering(earlier_audit.UNIT)
    require(read(folder/'cell-support.json')['data']==dict(carry='distinct',attenuation='identical'),
            'Changed earlier control')
    d=auth.engineering(play.UNIT)
    t=read(d/'COMPLETE.json')
    require(play.assemble(play.UNIT,d,t['review'],True)==read(d/'RESULT.json'),'Support verification')
    data=read(d/'cell-support.json')['data']
    require(data[0]['source']=='0076' and data[0]['joint'] and
            not any(v['carry'] for v in data[1:]),'Revisit exact projected scope')
    prior=read(PUBLIC)
    require(prior['table_sha256']==filehash(TABLE) and
            prior['terminal_sha256']==filehash(old.reg.completed('PERSON-0076')/'COMPLETE.json'),
            'Earlier table identity')
    return play.original()[0]


def witness(groups, target):
    # Only evidence against release is sufficient here. A large prior cell
    # must never be split into a small new nonempty piece by the proposal.
    return any(len(prior)>=11 and any(0<len(q)<11 for q in (prior & target,prior-target))
               for prior in groups)


def size_check(rated, actors):
    groups={k:set(rated.loc[rated[old.SIZE]==k,'id']) for k in old.LABELS}
    labels={'Others '+s:g for (k,s),g in zip(old.LABELS.items(),groups.values(),strict=True)}
    for k,s in old.LABELS.items():
        if k!=1:
            labels['Change from 1 to '+s]=groups[k]&groups[1]
    with TABLE.open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f))
    approved=[]
    for title,population in labels.items():
        if any(r['quantity'].startswith(title+' · ') and r['unit']=='people'
               and int(r['size'])==len(population) for r in rows):
            approved.append(population)
    require(approved,'Unknown historical labels')
    if witness(approved,actors):
        return 'small split'
    strata={}
    for a in set(rated.id):
        strata.setdefault(tuple(a in g for g in approved),set()).add(a)
    return 'small split' if witness(strata.values(),actors) else 'unresolved'


def fixture(u):
    require(u==UNIT,'Unexpected task')
    a=set(range(22))
    require(not witness([a],a) and not witness([a],set(range(11))) and
            witness([a],set(range(12))) and witness([a],set(range(10))), 'Protected difference')
    return dict(checked=True,independent=True)


def assemble(u,d,token,replay=False):
    require(u==UNIT,'Scope')
    expected=original()
    p=d/'cell-support.json'
    if not replay:
        frame=play.main.load('0076')
        _,sets,proof=play.members('0076',frame,play.other.load('0076'))
        require(proof==expected,'Support changed')
        source,_=old.sources()
        earlier=pd.read_csv(source,sep='\t',usecols=old.KEYS+[old.FOCUS,old.SIZE]+old.ITEMS,
                            dtype={'id':str},keep_default_na=False,na_values=['NA'])
        rated,n=old.prepare(earlier)
        require(rated.id.nunique()==174 and len(rated)==11136 and n==173,'Earlier membership')
        result=size_check(rated,set.union(*sets[:3]))
        freeze(p,dict(review=token,prior=filehash(TABLE),data=result,sha=digest(result),release=False))
    check=read(p)
    require(check['review']==token and check['prior']==filehash(TABLE) and not check['release']
            and check['sha']==digest(check['data']) and check['data'] in ('small split','unresolved'),'Bad receipt')
    return dict(unit=UNIT,sample=1,rows=[dict(checked=True,release=False)],
                limit='Earlier interaction membership only. No response estimates or release.')
