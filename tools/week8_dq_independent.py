"""Review TMP6 after an authenticated TMP4 failure has voided TMP5's entry.

The conversation pilot uses its original prepared bytes and successful target
fixture, with the same mounted files, source projection, release gate and cap.
"""
from pathlib import Path

from tools import week8_prepare_dq as dq
from runners.stage14.common import read,filehash,freeze


def evidence():
    root=dq.tp.gear.ROOT/dq.SOURCE
    failed=root/'FAILED.json'
    submitted=root/'SUBMITTED.json'
    logged=dq.SHARED/(dq.SOURCE+'.native.json')
    void=dq.STATE/'source-dispositions'/(dq.REG['history'][0]+'.json')
    if not all(p.is_file() for p in (failed,submitted,logged,void)):return None
    disposition=read(void)
    original=read(submitted)
    log=read(logged)
    if (not read(failed).get('submitted') or not log['native'] or disposition['unit']!=dq.REG['history'][0]
            or disposition['status']!='void' or disposition.get('terminal_sha256')!=filehash(failed)
            or disposition.get('native_sha256')!=filehash(logged)
            or 'job='+original['entry'][:16]+' ' not in log['receipt']):
        raise ValueError('TMP4 native failure or TMP5 disposition does not bind')
    return [failed,submitted,logged,void]


def qualify():
    dependency=evidence()
    if not dependency:raise ValueError('Awaiting the filed TMP5 source dependency')
    unit,card,alias,cap,kind=dq.REG['conversation']
    dq.prepare('conversation')
    _,result,fixturepins=dq.terminal(dq.REG['fixture'][0])
    if not {'conversation_affect.csv','summary_corr.csv'}&set(result['aggregates']):
        raise ValueError('Target fixture returned no registered comparison')
    prior=read(dq.STATE/'reviews'/(dq.REG['fixture'][0]+'.json'))['pins']
    if any(prior.get(str(p))!=filehash(p) for p in dq.MODULES):raise ValueError('Rehearsed modules differ')
    if filehash(dq.GATE)!=read(dq.HOST)['installed_gate_sha256']:raise ValueError('Gate differs')
    work=dq.STATE/'sealed'/unit
    script=work/'run.py'
    proof=work/'REHEARSAL.json'
    freeze(proof,dq.fixture())
    _,sourcepins=dq.prior_conversations()
    inputs=[*dq.tp.inputs(),*dq.MODULES,*sourcepins,*dependency,*fixturepins,script,proof,dq.HOST,dq.GATE,dq.NOTE,
            Path(__file__),Path(dq.__file__),Path(dq.tp.gear.__file__),Path(dq.package.__file__),
            dq.tp.gear.ADDENDUM,dq.tp.gear.AUTHORITY,dq.tp.gear.RULING,
            *[dq.ROOT/'tools'/p for p in ('week8_prepare_tp72.py','week8_sealed.py','week8_spark.ps1')]]
    tables=['conversation_affect.csv','conversation_affect_rotations.csv','conversation_traits.csv',
            'conversation_traits_rotations.csv','summary_corr.csv','summary_stat.csv']
    review=dict(unit=unit,card=card,source=alias,cap=cap,invocation_kind=kind,tables=sorted(tables),
                fixture_gate_passed=True,r48=dict(entry_sha256=filehash(script),rehearsal=str(proof),
                ruling=dq.tp.gear.RULING_SHA256),pins={str(p):filehash(p) for p in inputs})
    freeze(dq.STATE/'reviews'/(unit+'.json'),review)
