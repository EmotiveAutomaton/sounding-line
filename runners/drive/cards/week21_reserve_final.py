"""W-only W21 reserve order and CHECK21 evidence. No human fold, no release.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null a missing slot can make multiplicity look smaller.
Under the alternative an incorrect mask can conceal a real gain.
The failure direction is false support from stale parents, mixed
calibrations or an omitted rival. Preserve parent dispositions.
Verdict bands per arm, exhaustive:
Require both 30-pack streams, all 200-panel counts, identical masks,
joint atoms of at least 11, fixed family and discrepancies below 1e-8.
Any difference holds the check. No automatic publication or admission.
"""
import json
from pathlib import Path
import numpy as np
from . import week21_run as op, week21_bank as bank, week21_receipts as proof
from . import week21_depth as initial, week21_basis_depth as revised
from . import week21_second as alternate, week21_witness as test
from .week21_run import STAGE, LOCAL, DESIGN, REPO, need, sha, read, atomic, now
HUMAN=False
PEAK=4
FILES=sorted(set(test.FILES+revised.FILES+initial.FILES+[
    'week21_depth.py','week21_basis_depth.py','week21_witness.py','week21_receipts.py',
    '../../../docs/design/stage-15/week21/TIER_READBACK.json']))
SOURCES=(('depth02',initial),('depth03b',revised))
INDEX=DESIGN/'TIER_READBACK.json'
def fixture():
    return bool(test.fixture() and initial.fixture() and revised.fixture() and proof.fixture()
        and max(test.witness(0).values())<1e-8)
def preview():
    locks=read(INDEX)
    for name,digest in locks['inputs'].items():
        path=(REPO/name).resolve()
        need(path.is_relative_to(REPO) and sha(path)==digest,'Source changed')
    for name,lib in SOURCES:
        q=LOCAL.parent/name
        need(sha(q/'PLAN.json')==locks['plans'][name] and not (q/'FAILED.json').exists()
             and not (q/'HOLD.json').exists(),'Reserve plan')
        plan=read(q/'PLAN.json')
        need(len(plan['reviews'])==30 and plan['pins']['files']==op.pins(lib),'Review set')
        for tag,digest in plan['reviews'].items():
            need(sha(LOCAL/tag/'REVIEW.json')==digest,'Plan drift')
    need(locks['held']==['W21-MODEL-FINAL','W21-CONE-BRIDGE','W21-OSCILLATE','W21-CARE-STAKE'],'Positions')
    return True
def review(args):
    need(args==['final'] and preview(),'Registered check')
    result={}
    for name,_ in SOURCES:
        p=LOCAL.parent/name/'DONE.json'
        o=read(p)
        need(o['coverage']==30 and not o['human_fold'] and not o['release'],'Incomplete continuation')
        result[name]=sha(p)
    return dict(terminals=result,rank=sha(INDEX),cases=12,scope='synthetic and verified aggregate only')
def continuation(name,lib):
    d=LOCAL.parent/name
    stored=read(d/'DONE.json')
    plan=read(d/'PLAN.json')
    seen=set()
    for tag,pin in plan['reviews'].items():
        path=LOCAL/tag
        need(tag not in seen and sha(path/'REVIEW.json')==pin,'Ticket')
        seen.add(tag)
        need(op.verify(path)[0] is lib and not bank.receipt(tag)['human_fold'],'Ticket implementation')
        need(read(path/'NATIVE.json')['threads']==1 and not read(path/'NATIVE.json')['gpu'],'Resources')
    actual=lib.pooled()
    need(len(seen)==30 and json.loads(json.dumps(actual))==stored['pooled'],'Reserve recount')
    for key in actual:
        p=bank.accept(lib.SOURCES[key][0])
        a=np.array(p['counts'])
        for n in (1000,2000):
            counts=np.asarray(actual[key][n]['counts'])
            need(np.all(counts>=a) and np.all(counts<=n),'Totals')
            ok=(counts[:2].max()<=n*.05 and counts[:2].sum()<=n*.09 and
                min(np.diff(counts[2:]))>=0 and counts[3]>=p['power']*(n//200))
            need(bool(ok)==actual[key][n]['eligible'],'Band')
            a=counts
    return actual

def decisions():
    controls={}
    for name in read(INDEX)['controls']:
        checked=proof.audit_control(name)
        sealed=read(STAGE/(name.removesuffix('-repair1').upper()+'_CHECK.json'))
        need(all(sealed[k]==v for k,v in checked.items()),'Control receipt')
        controls[name]=checked['eligible']
    need(len(controls)==23 and {k for k,v in controls.items() if v}=={'nw-0046','nv-twostep-repair1'},'Changed arm')
    # The fresh acoustic readbacks in Week 20 cannot undo a failed Week 21 transfer gate.
    need(not any(v for k,v in controls.items() if k.startswith('nt-')),'Review the bridge')
    r2=dict(eligible=False,expanded=0,reason='No trained source passed the transfer controls. Incomplete connected frame.')
    model=['tzjgat','bri','sun','c2b']
    audio=['crema','c3b','ravdess','tess']
    need(all(not controls['ns-'+k] for k in model) and all(not controls['nt-'+k] for k in audio),'Revisit grids')
    need(not controls['nw-casino'] and not controls['nw-winczewski'],'Revisit dyads')
    eligible=read(DESIGN/'BIND_VERIFIED.json')
    need(set(eligible['sources'])=={'twostep','hardwick'} and '0046' not in eligible['source_proofs'],'History change')
    grids={'angle':dict(axis=list(range(0,91,5)),holds={**dict.fromkeys(model,'held calibration'),'0041':'no trait key'}),
           'damping':dict(axis=[i/10 for i in range(11)],holds=dict.fromkeys(audio,'held calibration')),
           'weight':dict(axis=[i/10 for i in range(16)],holds={'casino':'held calibration','winczewski':'held calibration','0046':'prior lag chronology unavailable'})}
    need([len(row['axis']) for row in grids.values()]==[19,11,16],'Grid')
    return dict(controls=controls,r2=r2,r3=grids,opened=0)
def confirm():
    reg=read(DESIGN/'REGISTRATION.json')
    current=read(STAGE/'WASH_VERIFIED.json')
    checked=bank.receipt('twostep-check')
    need(current['maximum_difference']==checked['maximum_difference']<1e-8 and checked['agreement'],'Behavioral independence')
    need(current['minimum_atom']==checked['minimum_atom']==189 and checked['draws']==2000,'Two-step disclosure')
    for proofname,tag,n in [('HORIZON_VERIFIED.json','horizon-check',14),('WASH_VERIFIED.json','twostep-check',189)]:
        x=read(STAGE/proofname)
        parent=bank.receipt(tag)
        need(x['maximum_difference']==parent['maximum_difference']<1e-8 and parent['agreement'],'Checked result')
        need(x['common_membership'] and x['minimum_atom']==n,'Common members')
        need(all(sha(LOCAL/key/'BLOCK_DONE.json')==digest for key,digest in x['parents'].items()),'Inputs')
        need(x['table']==sha(REPO/'docs/exchange/r48'/(x['unit']+'.csv')),'Release cells')
        # Both readers separately checked original list equality on W.
        # Reconcile the implied cell algebra without exporting any key.
        u=set(range(n))
        need(alternate.partitions(u,[u],[u,u])==(n,1),'Whole population')
    names=reg['holm']
    need(len(set(names))==reg['m']==5 and names[3]==current['unit'],'Multiplicity family')
    raw=[max(current['refit']['probabilities']) if key==names[3] else 1. for key in names]
    need(raw==current['family_raw'] and test.family(raw).tolist()==alternate.adjust(raw).tolist()==current['family_holm'],'Family check')
    return dict(holm=current['family_holm'],fixed=names,unavailable=4,actual_refits=2000,
        whole_populations=[14,189],independent_pivot_error=current['maximum_difference'])

def execute(d,rec):
    result={}
    for name,lib in SOURCES:
        result[name]=continuation(name,lib)
    atomic(d/'STEP.json',dict(completed=1,expected=4,at=now()))
    result['routes']=decisions()
    atomic(d/'STEP.json',dict(completed=3,expected=4,at=now()))
    result['synthetic']=test.execute(d,rec)
    result['verified']=confirm()
    need(rec['parameters']==review(['final']),'Changed after check')
    return dict(**result,human_fold=False,release=False,products={})
