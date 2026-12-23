"""Check recovery before decoding responses or allowing an acoustic claim.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
import pandas as pd
from . import week16 as reg, week16_audit as audit, week16_bind_speech as bind, week16_support as support
from .week15 import require
from runners.stage14.common import read


def inputs(u):
    files=[*bind.files()[:2],*[support.manifest(key)[0] for key in bind.KEYS[1:3]]]
    return [Path(bind.__file__),Path(support.__file__),*audit.registered('SPEECH-bind',files)]


def recovery(panel):
    lines=panel['rows']
    require(len(lines)==7 and all(x['panels']==200 for x in lines),'Bank integrity')
    counts=[x['calls'] for x in lines if x['limit'] is None]
    nulls=[x['calls'] for x in lines if x['limit'] is not None]
    return len(nulls)==4 and max(nulls)<=10 and len(counts)==3 and counts==sorted(counts) and counts[-1]>=160


def fixture(u):
    r={'rows':[dict(calls=v,panels=200,limit=10 if j<4 else None)
        for j,v in enumerate([10,0,1,1,10,90,160])]}
    require(recovery(r),'Missed sensitivity boundary')
    r['rows'][-1]['calls']=159
    require(not recovery(r),'Ignored detector failure')
    return dict(sensitivity=160)


def study():
    rec=read(reg.completed('SPEECH-cal')/'RESULT.json')
    require(recovery(rec)==rec['qualified'] and not rec['qualified'],'Re-evaluate speech detector route')
    files,ipc=bind.files()[:2]
    allkeys=pd.read_csv(files,usecols=['file_id'],dtype=str).file_id
    require(allkeys.is_unique,'Side identifiers')
    clusters=bind.components(allkeys)
    modes=bind.members(bind.KEYS[1])
    valid=set(allkeys)&modes['vad']&modes['transcript']&bind.members(bind.KEYS[2])['audio']
    prompts=pd.read_csv(ipc,usecols=['prompt_hash','ipc_a','ipc_b'],dtype=str)
    counts={}
    for party in ('1P-IS','3P-IS'):
        part=valid&modes[party]
        counts[party]=len(part)
        counts[party+'.speakers']=len({bind.parse(k)[2] for k in part})
        counts[party+'.groups']=len({clusters[k] for k in part})
        for col in ('ipc_a','ipc_b'):
            keys=set(prompts.loc[prompts[col].notna(),'prompt_hash'].str.zfill(8))
            counts[party+'.'+col]=sum(bind.parse(k)[1] in keys for k in part)
    return audit.record(counts['1P-IS'],counts,
        'The planted channel recovery screen failed before any human acoustic advantage was estimated.',
        screen_held=True)


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,study)
