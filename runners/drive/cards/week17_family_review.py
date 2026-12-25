"""Conservative handling of the audited voice omission at family review.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a duplicate source can exaggerate
support. Under the alternative a missing clock can hide a contribution. Count
whole source families and inspect coverage before considering any estimate.
Verdict bands per arm, exhaustive: stop on drift or disagreement. A demonstrated
support failure supplies no estimate. Otherwise require the registered paired
measurement, controls and six-position review before interpretation.
"""
from pathlib import Path
from runners.stage14.common import REPO, read, filehash, freeze
from .week15 import require, digest
from . import week17 as w, week17_gate as gate
from . import week17_check_holm as original
from .week17_check_holm import adjudicate

def fixture(u):
    require(u=='W17-'+w.HOLM, 'Correction only')
    return original.fixture(u)

def inputs(u):
    from . import week17_joint_records as proof
    folder=proof.engineering('W17-VOICE-fit-audit')
    return gate.protocol()+[Path(gate.__file__),Path(proof.__file__),Path(original.__file__),w.REPO/"tools/week17_wave.py",proof.DOC,
            proof.TEST,w.DESIGN/'VOICE_FIT_AUDIT.md',w.REPO/'tools/week17_pairs.py',
            *[folder/name for name in ['COMPLETE.json','CHECKS.json','RESULT.json','cell-fit.json']]]


def voice_disposition(original, diagnostic):
    """Fail closed unless the omission case reproduced on BOTH full protected fits."""
    a,b=original
    require(diagnostic['parents']==digest(original) and
            diagnostic['sha']==digest(diagnostic['trace']), 'Different voice audit')
    trace=diagnostic['trace']
    require(len(trace)==5 and len({r['fold'] for r in trace})==5 and
            sum(r['test_sides'] for r in trace)==a['sides']==b['sides'] and
            all(r['test_sides']>0 and r['identical'] is True and r['added']==0 and
                r['base']==r['dual_base'] for r in trace), 'Voice omission unconfirmed')
    for rec,role in zip(original,('primary','independent')):
        require(rec['lead']=='DERIVE-1' and rec['solver']==role and rec['status']=='estimated'
                and rec['tail']==2000 and rec['estimate']==rec['lower']==rec['upper']==0
                and rec['draws']==[0.0]*2000, 'Unexpected interval or estimate')
    for name in ('fold_hash','membership','groups','people','requirements','kind'):
        require(a[name]==b[name], 'Voice support mismatch')
    # This is an eligibility record for the correction only. Keep both originals
    # unchanged. Never pass a degenerate interval to the estimate reader.
    return tuple(dict(lead=r['lead'], solver=r['solver'], status='unsupported',
                      people=r['people'], groups=r['groups'], membership=r['membership'],
                      fold_hash=r['fold_hash'], requirements=False, kind=r['kind'])
                 for r in original)


def verified_pairs():
    from . import week17_joint_records as proof
    controls=gate.barrier()
    pairs={}
    for k in w.LEADS:
        a,b=[read(gate.authenticated(c)[0]/'RESULT.json')['primary'] for c in (k,'CHECK17-'+k)]
        require(controls[k]['passed'] or a['status']=='held','Uncalibrated study')
        pairs[k]=a,b
        if k=='DERIVE-1' and a['status']=='estimated' and a['upper']==a['lower']:
            path=proof.engineering('W17-VOICE-fit-audit')
            fit=read(path/'cell-fit.json')
            require(fit['token']==read(path/'COMPLETE.json')['review'],'Unbound fit')
            pairs[k]=voice_disposition((a,b),fit)
    return pairs


def assemble(u,d,token,replay=False):
    pairs=verified_pairs()
    rows=adjudicate(pairs)
    result=dict(unit=u,sample=6,rows=rows,limit='Only independently matched protected leads can supply a reading. An unsupported or held position uses a tail of one. The degenerate voice interval remains withheld.')
    check=dict(token=token,pairs=digest(pairs),result=digest(result))
    path=d/'cell-stepdown.json'
    if not replay:
        freeze(path,check)
    require(read(path)==check,'Holm receipt')
    return result
