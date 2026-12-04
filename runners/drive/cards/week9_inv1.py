"""Compare the five registered carry forms with and without the published base.

The trial-zero observation precedes any reward. The independent base control
uses the certain amount recorded separately from the realized outcome.

DESIGN CHECK (2026-12-03). Lessons read: LESSONS §§3–5 on controls and verdicts.
Gates, null/alternative/direction: under the null of a level-only world no carry
improves held-out prediction systematically. Under the alternative set-point
world the distance-weighted form must beat all three competing carries.
Replacing a certain amount with a different outcome must break the control.
Verdict bands per arm, exhaustive: all three intervals above zero meets,
any wholly below zero misses, and every other combination is could not say.
A failed base control precludes the registered reading. The smaller route
is a cost disposition if the full fixed roster cannot fit the allowance.
"""
from pathlib import Path
import numpy as np
from . import week9_phone as phone, week9_r40 as common
from .week9_r40 import check

FORMS = ('b','c','d','e','b_k')
COMPARISONS = ('d_beats_b','c_beats_b','e_beats_b','bk_beats_b','d_beats_c','d_beats_e','e_beats_bk')


def design(unit):
    if unit in ('INV1-first','INV1-four','INV1-bands'):
        from . import week9_inv1_variants as variants
        return variants.design(unit)
    if unit not in ('INV1-forms','INV1-own','INV1-repeat'):
        raise ValueError('Unregistered group-forms unit')
    source=phone.design('SET2','SET2-phone')
    inputs=[*source['inputs'],Path(phone.__file__)]
    if unit=='INV1-forms':
        return common.design('Rutledge verified repeat plays',inputs,source['expected'],60000,12.,['carry_forms'])
    inputs.extend([common.gear.AUTHORITY.with_name('INV1.md'),common.gear.ROOT/'INV0-game'/'execute_SUMMARY.json'])
    return common.design('Rutledge verified repeat plays',inputs,source['expected'],35000,12.,['carry_forms'],
                         requires=['INV0-game','INV1-forms'])


def long_trials(plays, people, attempts):
    y,clock=phone.game.clock(plays)
    n,t,_=plays.shape
    trial=np.arange(t+1)
    g=plays[:,:,6]
    x=plays[:,:,7]
    s=(x-(plays[:,:,3]+plays[:,:,4])/2)*g
    rating=np.full((n,t+1),np.nan)
    rating[np.arange(n)[:,None],clock]=y
    def initial(array,value):
        return np.column_stack([np.full(n,value),array]).ravel()
    return (np.repeat(people,t+1),np.repeat(attempts,t+1),np.tile(trial,n),initial(s,0.),
            initial(x,np.nan),rating.ravel()),initial(g,0.)


def base_check(op, plays, rho):
    expected,_=phone.game.md.rating_history(plays,rho)
    _,clock=phone.game.clock(plays)
    g=plays[:,:,6]; x=plays[:,:,7]; s=(x-(plays[:,:,3]+plays[:,:,4])/2)*g
    deltas=[]
    for col,signal in enumerate((x*(1-g),(x-s)*g)):
        history=op.carry_one(np.pad(signal,((0,0),(1,0))),rho)
        deltas.append(np.abs(np.take_along_axis(history,clock,axis=1)-expected[:,:,col]))
    return dict(max_abs_error=[float(a.max()) for a in deltas],
                mismatched_ratings=[int((a>1e-8).sum()) for a in deltas],
                certain_trial_value_mismatches=int(np.sum((g==0)&(~np.isclose(plays[:,:,2],x)))),
                sampled_plays=len(plays),passed=all(np.all(a<=1e-8) for a in deltas))


def fixture():
    from .week9_inv1_variants import panel_fixture
    plays=np.zeros((2,30,15))
    plays[:,:,9]=np.nan
    plays[:,[0,3,5,8,10,13,15,18,20,23,26,29],9]=50.
    plays[:,::2,6]=1; plays[:,:,2]=2; plays[:,:,7]=2
    withtrial,g=long_trials(plays,np.array([1,1]),np.array([2,4]))
    assert np.isfinite(withtrial[5]).sum()==24 and np.isfinite(withtrial[5][::31]).all()
    assert not g[::31].any() and np.isnan(withtrial[4][::31]).all()
    op=common.bundle.operator('carry_forms')
    assert base_check(op,plays,.7)['passed']
    plays[:,1,2]=8
    assert not base_check(op,plays,.7)['passed']
    sample=np.array([7,9,8,9,7,8,9,8,9])
    assert {label:sample[mask].tolist() for label,_,mask in play_groups(sample)}=={
        '2':[7,7], '3':[8,8,8], '4+':[9,9,9,9]}
    planted=[dict(form='b_k',setting='kappa',plays=n,usable=n>=4) for n in (2,3,4,6,8)]
    assert not clears(planted,'b_k','kappa',2) and clears(planted,'b_k','kappa',4)
    assert not clears(planted,'b','rho',4)
    return dict(panel_fixture(),trial_zero_and_missing_positions=True,independent_base_agrees=True,wrong_certain_value_detected=True,
                whole_player_play_counts=True,unmeasurable_settings_excluded=True)


def source():
    with np.load(phone.game.SRC/'task.npz',allow_pickle=False) as data:
        ix,who,audit=phone.tr1.roster(data)
        plays,attempts=data['plays'][ix],data['counter'][ix]
    ix=phone.consecutive(who,attempts)
    audit['people_with_consecutive_pairs']=len(np.unique(who[ix]))
    return plays,who,attempts,audit


def play_groups(people):
    _, inverse, counts=np.unique(people,return_inverse=True,return_counts=True)
    n=counts[inverse]
    return [('2',2,n==2),('3',3,n==3),('4+',4,n>=4)]


def clears(table,form,setting,minimum):
    cells=[r for r in table if r['form']==form and r['setting']==setting and
           (r['plays']==minimum or (minimum==4 and r['plays']>=minimum))]
    required={4,6,8} if minimum==4 else {minimum}
    return {r['plays'] for r in cells}==required and all(r['usable'] for r in cells)


def personal(unit,directory,plays,people,attempts,counts,*,with_base_only=False):
    checks,outputs=personal_readings(unit,plays,people,attempts,with_base_only=with_base_only)
    common.finish(directory,counts,checks,outputs)


def personal_readings(unit,plays,people,attempts,*,with_base_only=False):
    from runners.stage14.common import read

    op=common.bundle.operator('carry_forms')
    calibration=read(common.gear.ROOT/'INV0-game'/'execute_SUMMARY.json')['readings']['recovery']
    checks=fixture()
    outputs={}
    for label,minimum,mask in play_groups(people):
        if unit=='INV1-repeat' and minimum!=4:
            continue
        n=int(mask.sum())
        b_ok=all(clears(calibration,'b',setting,minimum) for setting in ('dial','rho'))
        k_ok=b_ok and all(clears(calibration,'b_k',setting,minimum) for setting in ('dial','rho','kappa'))
        cohort=dict(people=int(np.unique(people[mask]).size),plays=n,carry_qualified=b_ok,update_qualified=k_ok)
        outputs[label]=cohort
        if not b_ok or not n:
            cohort['held']='Unqualified carry setting or empty roster'
            continue
        group=plays[mask]
        arrays,g=long_trials(group,people[mask],attempts[mask])
        arms=[('with_base','print')] if with_base_only else [('with_base','print'),('without_base',None)]
        for arm,baseline in arms:
            result=op.run(*arrays,forms=('b',),kappa=k_ok,base=baseline,gamble=g,
                          B=2000,seed=40,return_people=False)
            entry=dict(counts=result['counts'])
            cohort[arm]=entry
            if result.get('void'):
                entry['void']=result['void_reason']
                continue
            if baseline:
                baseline_check=base_check(op,group[:min(n,256)],result['base']['g0'])
                checks['published_sums_'+label]=baseline_check
                if not baseline_check['passed']:
                    entry['void']='Independent reward-history check failed'
                    continue
            if unit=='INV1-own':
                entry['comparisons']={form:{name:op.verdict(result,name,form=form)
                    for name in ('own_beats_stranger','own_beats_group')}
                    for form in (('b','b_k') if k_ok else ('b',))}
            else:
                settings=[('b','dial'),('b','rho')]+([('b_k','kappa')] if k_ok else [])
                entry['repeats']={name:dict(measured=result['repeat'][form][name],
                    decision=op.verdict(result,'repeats',setting=name)) for form,name in settings}
    return checks,outputs


def run(unit,directory,mode):
    if unit in ('INV1-first','INV1-four','INV1-bands'):
        from . import week9_inv1_variants as variants
        return variants.run(unit,directory)
    op=common.bundle.operator('carry_forms')
    plays,people,attempts,counts=source()
    if unit in ('INV1-own','INV1-repeat'):
        return personal(unit,directory,plays,people,attempts,counts)
    arrays,g=long_trials(plays,people,attempts)
    counts.update(ratings=int(np.isfinite(arrays[5]).sum()),sheet_players=15463,sheet_plays=59291,
                  sheet_ratings=711492,sheet_people_with_consecutive_pairs=14544)
    checks=fixture(); outputs={}
    for label,base in [('without_base',None),('with_base','print')]:
        r=op.run(*arrays,kappa=True,base=base,gamble=g,B=2000,seed=40,return_people=False)
        if r.get('void'):
            outputs[label]=dict(void=True,reason=r['void_reason'],counts=r['counts']);continue
        decisions={f+'_beats_level':op.verdict(r,'form_beats_level',form=f) for f in FORMS}
        decisions.update({k:op.verdict(r,k) for k in COMPARISONS})
        if base:
            checks['published_sums']=base_check(op,plays[:min(256,len(plays))],r['base']['g0'])
            for k in ('base_beats_level','r_beats_level'):
                decisions[k]=op.verdict(r,k)
        outputs[label]=dict(counts=r['counts'],gain=r['gain'],gain_diff=r['gain_diff'],
                             base=r.get('base'),decisions=decisions)
    d=outputs['with_base'].get('decisions',{})
    votes=[d.get(k,{}).get('verdict') for k in ('d_beats_b','d_beats_c','d_beats_e')]
    outputs['registered_joint']='met' if votes==['met']*3 else ('missed' if 'missed' in votes else 'could not say')
    if not checks.get('published_sums',{}).get('passed'):
        outputs['registered_joint']='control unavailable or failed'
    common.finish(directory,counts,checks,outputs)

