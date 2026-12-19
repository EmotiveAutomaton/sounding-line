"""Use the frozen D11 model to audit the first recorded-choice result.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null the added session columns
can absorb the original positive slope. Under the alternative its adjusted
interval stays above zero. Failure direction: omitted session length can
increase the slope even when text fit has no effect. Verdict bands per arm,
exhaustive: wholly nonpositive is gone; a crossing or absent applicable made
world is could not say. A kept result also needs a matched world.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import filehash,freeze,read
from . import menus_d11 as original, menus_d11_stats as stats
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

DIRECTORY=audit.ROOT.parent/'drive-wave-20261017-w1'/'D11'
PUBLIC=audit.STAGE/'DRIVE'/'D11.json'
UNIT='TAUD-SL-D11'


def plain_columns(rows,sessions):
    values=[]
    for row in rows:
        s=sessions[row['session']]
        starts={r['session_time'] for r in s['rows']}
        if len(starts)!=1 or s['end_at']<min(starts):raise ValueError('Session clock differs')
        seconds=(s['end_at']-min(starts))/1000
        values.append([np.log1p(seconds),np.log1p(len(s['rows']))])
    a=np.asarray(values,float)
    sd=a.std(axis=0)
    if np.any(sd<=0):raise ValueError('Constant recorded session column')
    return (a-a.mean(axis=0))/sd


def design(u):
    if u=='TAUD-W10-OWN1-all-heldback-b2':
        from . import week11_topup_own1_adjusted
        return week11_topup_own1_adjusted.design(u)
    if u=='TAUD-W9-SET2-phone-recovered-FM':
        from . import week11_topup_set2
        return week11_topup_set2.design(u)
    if u=='TAUD-W9-INV4-0057-all-prompts':
        from . import week11_topup_inv4
        return week11_topup_inv4.design(u)
    if u=='TAUD-W9-BND1-dating':
        from . import week11_topup_bnd1
        return week11_topup_bnd1.design(u)
    if u=='TAUD-S15-W8-ADP1-R48':
        from . import week11_topup_adp1
        return week11_topup_adp1.design(u)
    if u=='TAUD-S15-W8-ACC1-R48':
        from . import week11_topup_acc1_worlds as acceleration
        return acceleration.design(u)
    if u in ('TAUD-S15-W7-LGH3-ICSI-CONTEXT','TAUD-S15-W7-LGH3-ICSI-CONTEXT-repair1'):
        from . import week11_topup_audit_lgh3 as laughter
        return laughter.design(u)
    if u=='TAUD-W9-INV1-own':
        from . import week11_topup_audit_inv1 as game
        return game.design(u)
    if u=='TAUD-S15-W6-PST-0056-MORE-20261121':
        from . import week11_topup_audit_pst as pst
        return pst.design(u)
    if u=='TAUD-S15-W6-WLG1-20261121-repair1':
        from . import week11_topup_audit_wlg1 as wlg1
        return wlg1.design(u)
    if u=='TAUD-S15-W6-KP1-COMPLETE-20261121':
        from . import week11_topup_audit_kp1 as kp1
        return kp1.design(u)
    if u=='TAUD-S15-W7-ATL-DIARIES':
        from . import week11_topup_audit_atlas as atlas
        return atlas.design(u)
    if u in ('TAUD-S15-W6-PRD1-20261121','TAUD-S15-W6-PSD1-20261122'):
        from . import week11_topup_audit_status as status_diaries
        return status_diaries.design(u)
    if u in ('TAUD-S15-W6-LB4-0070-20261120','TAUD-S15-W6-LB4-0076-20261120','TAUD-S15-W6-LB6-0063-20261120'):
        from . import week11_topup_audit_lb46 as diary_slopes
        return diary_slopes.design(u)
    if u in ('TAUD-S15-W6-LB2-0042-20261120','TAUD-S15-W6-LB2-0043-20261120'):
        from . import week11_topup_audit_lb2 as interaction
        return interaction.design(u)
    if u=='TAUD-S15-W6-LB3-0072-20261120':
        from . import week11_topup_audit_lb3 as parent
        return parent.design(u)
    if u in ('TAUD-S15-W6-LB1-0060-20261120','TAUD-S15-W6-LB1-0060-20261120-repair1'):
        from . import week11_topup_audit_lb1 as student
        return student.design(u)
    if u=='TAUD-S15-W6-LD1-0056-20261120':
        from . import week11_topup_audit_ld1 as failure
        return failure.design(u)
    if u in ('TAUD-S15-W6-LD3-0057-20261120','TAUD-S15-W6-LD3-0057-20261120-repair1'):
        from . import week11_topup_audit_ld3 as solitary
        return solitary.design(u)
    if u.startswith('TAUD-SL-ES1'):
        from . import week11_topup_audit_es1 as diary
        return diary.design(u)
    if u=='TAUD-SL-IN13A':
        from . import week11_topup_audit_in13a as profiles
        return profiles.design(u)
    if u in ('TAUD-SL-IN11','TAUD-SL-IN12'):
        from . import week11_topup_audit_ordinal as ordinal
        return ordinal.design(u)
    if u in ('TAUD-SL-IN5','TAUD-SL-TR1','TAUD-SL-TR1-carry'):
        from . import week11_topup_audit_fear_repeat as panel
        return panel.design(u)
    if u in ('TAUD-SL-MD1','TAUD-SL-MD3'):
        from . import week11_topup_audit_phone_game as phone
        return phone.design(u)
    if u in ('TAUD-SL-B2','TAUD-SL-B2-reader1'):
        from . import week11_topup_audit_refusals
        return week11_topup_audit_refusals.design()
    if u=='TAUD-SL-IN1':
        from . import week11_topup_audit_appraisals
        return week11_topup_audit_appraisals.design()
    if u in ('TAUD-SL-SP1','TAUD-SL-SP2'):
        from . import week11_topup_audit_comfort
        return week11_topup_audit_comfort.design(u.rsplit('-',1)[1])
    if u=='TAUD-SL-S4b-rel':
        from . import week11_topup_audit_menu_repeat
        return week11_topup_audit_menu_repeat.design()
    if u=='TAUD-SL-S6':
        from . import week11_topup_audit_conflict
        return week11_topup_audit_conflict.design()
    if u=='TAUD-SL-DR1-context':
        from . import week11_topup_audit_context
        return week11_topup_audit_context.design()
    if u=='TAUD-SL-CA5r':
        from . import week11_topup_audit_tastes
        return week11_topup_audit_tastes.design()
    if u=='TAUD-SL-V2':
        from . import week11_topup_audit_forecasts
        return week11_topup_audit_forecasts.design()
    if u=='TAUD-SL-PMAP-rhythm':
        from . import week11_topup_audit_profiles
        return week11_topup_audit_profiles.design()
    if u=='TAUD-SL-EV1':
        from . import week11_topup_audit_departure
        return week11_topup_audit_departure.design()
    if u=='TAUD-SL-D38':
        from . import week11_topup_audit_corrections
        return week11_topup_audit_corrections.design()
    if u=='TAUD-SL-D33':
        from . import week11_topup_audit_words
        return week11_topup_audit_words.design()
    if u=='TAUD-SL-D17':
        from . import week11_topup_audit_pauses
        return week11_topup_audit_pauses.design()
    if u=='TAUD-SL-D12-accept':
        from . import week11_topup_audit_people
        return week11_topup_audit_people.design(u)
    if u!=UNIT:raise ValueError(u)
    plan=read(DIRECTORY/'PLAN.json');report=read(PUBLIC)['verification']
    expected={DIRECTORY/'COMPLETE.json':report['complete_sha256'],DIRECTORY/'PLAN.json':report['plan_sha256'],
              DIRECTORY/'output/SUMMARY.json':report['summary_sha256']}
    f=read(DIRECTORY/'output/SUMMARY.json')
    expected[DIRECTORY/'output/PROJECTION.json']=f['projection_hash']
    src=Path(__file__)
    sample=plain_columns([{'session':'a'},{'session':'b'}],{'a':{'end_at':3000,'rows':[{'session_time':1000}]},
                       'b':{'end_at':6000,'rows':[{'session_time':1000}]*3}})
    if not np.allclose(sample,[[-1,-1],[1,1]]):raise ValueError('Length/count fixture failed')
    return dict(source='CoAuthor original D11 roster and verified historical design',
                operations=['execute'],peak=3.8,cap=12000,requires=['TAUD-class'],
                inputs=[src,*expected,PUBLIC,Path(original.__file__),Path(stats.__file__),Path(original.d1.__file__)],
                expected=expected)


def run(unit,d,mode):
    if unit=='TAUD-W10-OWN1-all-heldback-b2':
        from . import week11_topup_own1_adjusted
        return week11_topup_own1_adjusted.run(unit,d)
    if unit=='TAUD-W9-SET2-phone-recovered-FM':
        from . import week11_topup_set2
        return week11_topup_set2.run(unit,d)
    if unit=='TAUD-W9-INV4-0057-all-prompts':
        from . import week11_topup_inv4
        return week11_topup_inv4.run(unit,d)
    if unit=='TAUD-W9-BND1-dating':
        from . import week11_topup_bnd1
        return week11_topup_bnd1.run(unit,d)
    if unit=='TAUD-S15-W8-ADP1-R48':
        from . import week11_topup_adp1
        return week11_topup_adp1.run(unit,d)
    if unit=='TAUD-S15-W8-ACC1-R48':
        from . import week11_topup_acc1_worlds as acceleration
        return acceleration.run(unit,d)
    if unit in ('TAUD-S15-W7-LGH3-ICSI-CONTEXT','TAUD-S15-W7-LGH3-ICSI-CONTEXT-repair1'):
        from . import week11_topup_audit_lgh3 as laughter
        return laughter.run(unit,d)
    if unit=='TAUD-W9-INV1-own':
        from . import week11_topup_audit_inv1 as game
        return game.run(unit,d)
    if unit=='TAUD-S15-W6-PST-0056-MORE-20261121':
        from . import week11_topup_audit_pst as pst
        return pst.run(unit,d)
    if unit=='TAUD-S15-W6-WLG1-20261121-repair1':
        from . import week11_topup_audit_wlg1 as wlg1
        return wlg1.run(unit,d)
    if unit=='TAUD-S15-W6-KP1-COMPLETE-20261121':
        from . import week11_topup_audit_kp1 as kp1
        return kp1.run(unit,d)
    if unit=='TAUD-S15-W7-ATL-DIARIES':
        from . import week11_topup_audit_atlas as atlas
        return atlas.run(unit,d)
    if unit in ('TAUD-S15-W6-PRD1-20261121','TAUD-S15-W6-PSD1-20261122'):
        from . import week11_topup_audit_status as status_diaries
        return status_diaries.run(unit,d)
    if unit in ('TAUD-S15-W6-LB4-0070-20261120','TAUD-S15-W6-LB4-0076-20261120','TAUD-S15-W6-LB6-0063-20261120'):
        from . import week11_topup_audit_lb46 as diary_slopes
        return diary_slopes.run(unit,d)
    if unit in ('TAUD-S15-W6-LB2-0042-20261120','TAUD-S15-W6-LB2-0043-20261120'):
        from . import week11_topup_audit_lb2 as interaction
        return interaction.run(unit,d)
    if unit=='TAUD-S15-W6-LB3-0072-20261120':
        from . import week11_topup_audit_lb3 as parent
        return parent.run(unit,d)
    if unit in ('TAUD-S15-W6-LB1-0060-20261120','TAUD-S15-W6-LB1-0060-20261120-repair1'):
        from . import week11_topup_audit_lb1 as student
        return student.run(unit,d)
    if unit=='TAUD-S15-W6-LD1-0056-20261120':
        from . import week11_topup_audit_ld1 as failure
        return failure.run(unit,d)
    if unit in ('TAUD-S15-W6-LD3-0057-20261120','TAUD-S15-W6-LD3-0057-20261120-repair1'):
        from . import week11_topup_audit_ld3 as solitary
        return solitary.run(unit,d)
    if unit.startswith('TAUD-SL-ES1'):
        from . import week11_topup_audit_es1 as diary
        return diary.run(unit,d)
    if unit=='TAUD-SL-IN13A':
        from . import week11_topup_audit_in13a as profiles
        return profiles.run(unit,d)
    if unit in ('TAUD-SL-IN11','TAUD-SL-IN12'):
        from . import week11_topup_audit_ordinal as ordinal
        return ordinal.run(unit,d)
    if unit in ('TAUD-SL-IN5','TAUD-SL-TR1','TAUD-SL-TR1-carry'):
        from . import week11_topup_audit_fear_repeat as panel
        return panel.run(unit,d)
    if unit in ('TAUD-SL-MD1','TAUD-SL-MD3'):
        from . import week11_topup_audit_phone_game as phone
        return phone.run(unit,d)
    if unit in ('TAUD-SL-B2','TAUD-SL-B2-reader1'):
        from . import week11_topup_audit_refusals
        return week11_topup_audit_refusals.run(unit,d)
    if unit=='TAUD-SL-IN1':
        from . import week11_topup_audit_appraisals
        return week11_topup_audit_appraisals.run(unit,d)
    if unit in ('TAUD-SL-SP1','TAUD-SL-SP2'):
        from . import week11_topup_audit_comfort
        return week11_topup_audit_comfort.run(unit,d)
    if unit=='TAUD-SL-S4b-rel':
        from . import week11_topup_audit_menu_repeat
        return week11_topup_audit_menu_repeat.run(unit,d)
    if unit=='TAUD-SL-S6':
        from . import week11_topup_audit_conflict
        return week11_topup_audit_conflict.run(unit,d)
    if unit=='TAUD-SL-DR1-context':
        from . import week11_topup_audit_context
        return week11_topup_audit_context.run(unit,d)
    if unit=='TAUD-SL-CA5r':
        from . import week11_topup_audit_tastes
        return week11_topup_audit_tastes.run(unit,d)
    if unit=='TAUD-SL-V2':
        from . import week11_topup_audit_forecasts
        return week11_topup_audit_forecasts.run(unit,d)
    if unit=='TAUD-SL-PMAP-rhythm':
        from . import week11_topup_audit_profiles
        return week11_topup_audit_profiles.run(unit,d)
    if unit=='TAUD-SL-EV1':
        from . import week11_topup_audit_departure
        return week11_topup_audit_departure.run(unit,d)
    if unit=='TAUD-SL-D38':
        from . import week11_topup_audit_corrections
        return week11_topup_audit_corrections.run(unit,d)
    if unit=='TAUD-SL-D33':
        from . import week11_topup_audit_words
        return week11_topup_audit_words.run(unit,d)
    if unit=='TAUD-SL-D17':
        from . import week11_topup_audit_pauses
        return week11_topup_audit_pauses.run(unit,d)
    if unit=='TAUD-SL-D12-accept':
        from . import week11_topup_audit_people
        return week11_topup_audit_people.run(unit,d,mode)
    selected=read(audit.ROOT/'TAUD-class/execute_SUMMARY.json')['rows']
    first=next(r for r in selected if r['status']=='audit required')
    if unit!=UNIT or first['study']!='SL-D11' or first['form']!='D':raise ValueError('Wrong audit route')
    plan=read(DIRECTORY/'PLAN.json')
    old=read(DIRECTORY/'output/SUMMARY.json');cfg=plan['config']
    if cfg!=old['config']:raise ValueError('Original configuration differs')
    if old['input_hashes']!=original.input_hashes(plan['inputs']):raise ValueError('Original source changed')
    sources=original.source.common.load(plan['inputs'])
    rows=[]
    for name,digest in sorted(old['session_hashes'].items()):
        p=DIRECTORY/'output'/name
        if filehash(p)!=digest:raise ValueError('Historical session changed')
        for r in read(p)['rows']:
            rows.append({k:r[k] for k in ('key','writer','session','own_fit','prompt_fit','history_count','handling')})
    data=original.design(sources,rows,cfg,read(DIRECTORY/'output/PROJECTION.json'))
    if [r['key'] for r in data['rows']]!=old['design']['keys']:raise ValueError('Different original support')
    base=original.fit_one(data,cfg,'primary',start=original.sealed(DIRECTORY/'output/primary-fit.json'))
    if not np.isclose(base['beta'][1],old['primary']['effect'],rtol=0,atol=1e-7):raise ValueError('Baseline replay differs')
    more=plain_columns(data['rows'],sources['sessions'])
    x=np.column_stack((data['x'],more));group=data['group'];n=len(data['writers'])
    fit=stats.fit(x,data['y'],group,data['own'],data['weights'],cfg)
    draws=[]
    for i in range(cfg['bootstrap']):
        rng=np.random.default_rng(cfg['seed']+10000+i)
        copies=np.bincount(rng.integers(n,size=n),minlength=n)
        try:value=stats.fit(x,data['y'],group,data['own'],data['weights'],cfg,copies,fit)['beta'][1]
        except ValueError:value=None
        draws.append(value)
    interval=original.intervals.interval(fit['beta'][1],draws,cfg)
    ci=interval.get('ci95')
    reading='gone' if ci and ci[1]<=0 else 'could not say'
    worlds.summary(d,unit,original=old['primary'],adjusted=interval,people=n,menus=len(x),reading=reading,
                   controls=['original position and menu size','log full-session duration','log total session decisions'],
                   world='No matched source-sized made world for this augmented D11 specification.',
                   limit='Total session duration is known only after a session ends. This is a descriptive comparison.')


def check(unit,d):
    outputs=worlds.check(unit,d)
    if unit=='TAUD-SL-D12-accept':
        verified=read(d/'verify_SUMMARY.json')
        if not verified.get('verified') or verified['summary_sha256']!=outputs['execute_SUMMARY.json']:
            raise ValueError('The paired-half replay has no matching receipt')
        outputs['verify_SUMMARY.json']=filehash(d/'verify_SUMMARY.json')
    return outputs
