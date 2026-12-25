"""Confirm exact reuse of a released interaction roster without estimating responses.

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
from . import week17_joint_records as auth
from .week15 import digest, require
from tools import r48_reports as rr

UNIT='W17-PLAY-history-audit'
PARENTS=play.PARENTS
PUBLIC=w.PUB.parent/'WEEK16'/'PERSON-0076.json'
TABLE=rr.OUT/'W16-PERSON-0076.csv'


def inputs(u):
    require(u==UNIT, 'Wrong filing diagnostic')
    f,meta=old.sources()
    require(f.resolve()==play.SPEC.path('0076').resolve(),'Source edition mismatch')
    return [*play.inputs(play.UNIT),Path(play.__file__),Path(old.__file__),Path(old.audit.__file__),
            Path(auth.__file__),meta,PUBLIC,TABLE,old.DESIGN,
            *(w.RAW/play.UNIT/q for q in ('COMPLETE.json','cell-support.json','CHECKS.json','COST.json')),
            w.DESIGN/'PLAY_HISTORY.md',REPO/'tools/week17_play_history.py',
            REPO/'tests/test_week17_play_history.py']


def original():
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


def compare(old_set,cur):
    require(len(old_set)>=11 and len(cur)==4 and all(len(v)>=11 for v in cur),'Unexpected roster')
    def test(actors):
        if actors==old_set:
            return 'identical'
        if any(0<len(x)<11 for x in (actors-old_set,old_set-actors,actors & old_set)):
            return 'small difference'
        return 'distinct'
    return dict(carry=test(set.union(*cur[:3])),attenuation=test(cur[3]))


def fixture(u):
    require(u==UNIT,'Unexpected task')
    pop=set(range(33))
    adjacent=set(range(1,34))
    require(compare(pop,[pop]*3+[adjacent])==dict(carry='identical',attenuation='small difference'),
            'Equal totals differ')
    require(compare(pop,[set(range(22))]*4)['carry']=='distinct','Exact boundary')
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
        result=compare(set(rated.id),sets)
        freeze(p,dict(review=token,prior=filehash(TABLE),data=result,sha=digest(result),release=False))
    check=read(p)
    require(check['review']==token and check['prior']==filehash(TABLE) and not check['release']
            and check['sha']==digest(check['data']) and set(check['data'])=={'carry','attenuation'}
            and set(check['data'].values())<={'identical','small difference','distinct'},'Bad receipt')
    return dict(unit=UNIT,sample=2,rows=[dict(checked=True,release=False)],
                limit='Earlier interaction membership only. No response estimates or release.')
