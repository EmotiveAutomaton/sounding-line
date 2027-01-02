"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_source import *
from .week20_run import verify, STAGE
import numpy as np
BIND='clock01 clock02 codes02 codes03 coarse01 diary01 factor01 items-c2 items-c2b items-sun key02 model-h1 month01 ratings01 time02 timer01 voice03 voice04 wash01'.split()
INVALID={'voice01':'WAV frames','voice02':'WAV frames','model02':'CombinedPOMP.csv','model03':'Summary must be one pooled estimate'}
PROOF=['../../../docs/design/stage-15/week20/'+name for name in ['BIND_AUDIT.md','BIND_VERIFIED.json']]
DEF=BASE+['week20_gate.py']+PROOF
HOLDS={'0023':'Earlier study W10-LAT1-0023 and no multi-emotion frame',
       '0021':'Five personality states only',
       '0011':'No within-day clock','0027':'No within-day clock','0058':'Unverified time unit',
       'ds002011':'Unlinked choices and feedback','vzs63':'Only figure percentages',
       'ds003987':'Unsafe joint contribution frame and missing omission rule'}
def snapshot():
    pins={};cpu=0.
    for name in BIND+list(INVALID):
        d=LOCAL/name
        lib,rec=verify(d)
        need(rec['human_fold'] is False and rec['fixture'],'No outcomes')
        if name in INVALID:
            p=d/'FAILED.json'
            need(read(p)['review']==sha(d/'REVIEW.json') and INVALID[name] in (d/'execute.stderr.log').read_text(errors='replace'),'Failure record')
            need(not (d/'BLOCK_DONE.json').exists(),'Conflicting status')
        else:
            need(completed(name)['human_fold'] is False,'Opened fold')
            p=d/'BLOCK_DONE.json'
        usage=read(d/'EXECUTE_JOB_USAGE.json')
        need(usage['includes_all_descendants_and_exited_processes'] and (usage['exit_code']==0)==(name not in INVALID),'Costs')
        pins[name]=sha(p)
        cpu+=usage['cpu_seconds']
    for tag,name,key in [('model-h1','masks.npz','mask'),('coarse01','pairs.npy','mask'),('clock02','layout.npz','layout')]:
        r=completed(tag)
        need(sha(LOCAL/tag/'work'/name)==r.get('checks',r)[key],'Layout')
    need(completed('codes03')['upper_form_valid'] is False and completed('factor01')['failed']==0 and completed('factor01')['eligible'],'Survey and trigger')
    need(completed('month01')['sha256']=='68738b1c448f051dc8d42db645d5b01749988a3bc1c24981adfe44ea92060dc7','Month')
    chess=completed('coarse01','FORM.json')
    need(chess['eligible'] and chess['counts']==[1734,1929117] and len(chess['checked'])==3,'Coarse')
    cases=completed('clock02')
    need(cases['mismatches']==92 and cases['max_distance']==16 and cases['max_delta']==66 and cases['changes']==510,'Timing')
    # The maximal difference is below one bin, never classify an edge
    # sample as simultaneous. Remove the adjacent pair of bins on each edge.
    people={'c3':11,'c3b':20,'ravdess':24,'a2':357,'crema':91,'case':30,'daunay':49,
            'c1':19,'urai':27,'c2b':259,'sun':706,'c2':1044,'dices':172,'multipico':506}
    whole={}
    for k,n in people.items():
        u=set(range(n));old=[]
        if k in ('c1','urai','crema','ravdess'):old=[u]
        if k=='sun':old=[u,set(range(205)),set(range(205,n))]
        if k=='a2':old=[u,set(range(178)),set(range(178,n))]
        whole[k]=history(u,old,[u])
    need(all(whole.values()) and controls(),'Frames')
    return dict(terminals=pins,preflight=sha(DESIGN/'GPT_PREFLIGHT_REVIEW.md'),audit=sha(DESIGN/'BIND_AUDIT.md'),
             forms=sha(DESIGN/'FORMS.json'),implementation=sha(Path(__file__)),
             registration=sha(DESIGN/'REGISTRATION.json'),sources=sha(DESIGN/'SOURCE_PINS.json'),
             holds=HOLDS,nominal_checks=whole,usage=cpu,eligible=True,
             authority='synthetic controls only, conditioned on separate route fixture',
             human_allowed=False,release=False)
def bind():
    proof=snapshot()
    freeze(DESIGN/'BIND_VERIFIED.json',proof)
    return proof['usage']
def admissible(k):
    p=DESIGN/'BIND_VERIFIED.json'
    v=read(p)
    need(k in R['sources'] and k not in HOLDS and v['eligible'] and not v['human_allowed'] and
         sha(Path(__file__))==v['implementation'] and sha(DESIGN/'BIND_AUDIT.md')==v['audit'] and
         sha(DESIGN/'FORMS.json')==v['forms'] and sha(DESIGN/'REGISTRATION.json')==v['registration']
         and sha(DESIGN/'SOURCE_PINS.json')==v['sources'] and sha(DESIGN/'GPT_PREFLIGHT_REVIEW.md')==v['preflight'],'Route')
    return sha(p)
