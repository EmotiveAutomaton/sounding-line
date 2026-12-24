"""Render completed calibration controls without inspecting a running panel."""
import csv
import io
from tools import r48_reports as rr
from tools.week11_reports import field,save
from tools.week17_reports import proof
from runners.drive.cards import week17 as w
from runners.drive.cards.week15 import require
from runners.stage14.common import REPO,read,filehash

LABELS={
'DERIVE-2':('Which channel estimators can outperform smooth drift without spurious gains?',
'Compare fifteen unwhitened feature operators against full-rank drift and a two-axis model with a common Student noise scale. Hold out whole groups. Hold out both film and annotator in crossed panels. Compare the short and sustained horizons on the same constructed histories.'),
'DERIVE-1':('Can a voice signature add information beyond transcript alone?',
'Fit training-only voice projections using eight centered cues and two interactions. Compare all 36 penalty pairs on inner groups. Use one held-training variance on both arms. Count null gains of at least .005 nats and require a positive lower bound for recovery.'),
'SOCIAL-1':('Are hesitation effects distinguishable from speech rate and transcription?',
'Compare hesitations with matched silence within speakers. Estimate uptake minus status and require the expected direction of pitch restriction. Resample whole conversation groups.'),
'SOCIAL-2':('Can a play effect be separated from pleasure and persistence?',
'Estimate matched carry in three artificial diaries with a negative concurrent interaction. Test spurious carry and spurious attenuation separately before requiring both conditions on planted panels.'),
'SOCIAL-3':('Does compression predict responses beyond excitement or jargon?',
'Control for prior arrival intensity, novelty, excitement and turn length. Count responses only from other participants over four future turns.'),
'SOCIAL-4':('Could fatigue or conversation length imitate a change in care?',
'Compare both partner outcomes within couples and compare early and late distress at matched initial distress and duration.'),
'PERSON-1':('Can aspect effects survive halo adjustment and floor censoring?',
'Clip endpoint proportions before logit conversion, remove a training-only factor and compare two-block prediction on held respondents and original cohort boundaries. Integrate new-person effects over a random intercept with estimated log standard deviation.'),
'PERSON-2':('Can different rating scales create spurious first-call interactions?',
'Simulate reciprocal first meetings with rater and target effects. Subtract partner ratings from beliefs on commensurate scales and test a trait by cue difference.'),
'PERSON-3':('Can selection into communities mimic a stronger trait slope?',
'Compute ambiguity after removing every contribution by the focal writer. Hold writer and room baselines fixed while varying exposure and comment length.'),
'PERSON-4':('Can hazard differences mimic changes after a life shock?',
'Account for the shared baseline measurement error when predicting change. Preserve three waves and resample whole families.'),
'PERSON-5':('Can elapsed time imitate an update after switching contexts?',
'Test stationary habit within separated trial windows. In a second control estimate smooth elapsed-time decay before testing a switch interaction.'),
'PERSON-6':('Can fixed totals imitate an interaction between bargaining partners?',
'Assign random priorities and conserve each item. Control for disagreement in values when testing whether social traits predict joint surplus.'),
'NONFUNG-1':('Can noisy pleasure and arousal imitate domain-specific persistence?',
'Instrument the two noisy axes with replicated indicators, censor at the lower endpoint and combine the two contrasts with paired diary draws.'),
'NONFUNG-2':('Can timing and attrition predict a preceding game placebo?',
'Match points lost within player and control for time, rating gap and session order after selection into another game. Test the preceding observation.'),
'WASH-1':('Can arm assignment and pupil drift imitate an uncertainty reset?',
'Preserve parallel arm sizes, lapse and compressed confidence. In a separate control remove two prior baseline measurements and smooth response time terms. Check arm and pupil effects separately and require agreement for the combined direction.'),
'WASH-2':('Can visit order or repeated dates produce false crossover effects?',
'Move assigned labels within artificial participants while retaining session drift. Shuffle hormone measurements across distinct dates within participant after removing row duplication. The crossover tasks remain separate.')}


def report(k):
    rec,data=proof(k)
    unit=k.removesuffix('-cal')
    q,method=LABELS[unit]
    decision=data['decision']
    rows=[]
    if unit=='PERSON-1':
        from runners.drive.cards import week17_gate
        from tools.week17_shape_report import parent_counts,audit
        independent=week17_gate.audit(unit)
        counts=parent_counts(w.completed(k),data,rec['review'])
        misses=audit(counts,decision['checks'])
        require(independent['passed']==decision['passed']==(not any(misses.values())),
                'PERSON recount mismatch')
        for arm in ('transfer','diary','joint'):
            rows.append(field(arm+' · 0.22 SD recoveries',counts[arm][3],200,
                              kind='control',unit='panels'))
    if unit=='DERIVE-2':
        methods=decision['methods']
        require(len(methods)==90 and len(data['rows'])==60,'Incomplete method bank')
        for name,details in sorted(methods.items()):
            c0,c1=details['null_calls']
            require((details['status']=='DISQUALIFIED_ON_NULL')==(max(c0,c1)>10),'Temporal null decision')
            for label,count in [('smooth',c0),('two axes',c1)]:
                rows.append(field(name+' '+label+' false calls',count,200,kind='control',unit='panels'))
    for world in data['rows']:
        n=world['panels']
        require(n==200,'Incomplete bank')
        label=world['world']+' · '+('null' if not world['dose'] else 'plant '+str(world['dose']))
        rows.append(field(label+' · calls',world['calls'],n,kind='control',unit='panels'))
        rows.append(field(label+' · first panel CPU seconds',world['timing'],1,kind='control',unit='panel'))
        for key,v in world['diagnostics'].items():
            rows.append(field(label+' · mean '+key.replace('_',' '),v['mean'],n,kind='control',unit='panels'))
    key='W17-'+k
    dest=w.PUB/(k+'.json')
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    body=buf.getvalue().encode('utf8')
    p=rr.OUT/(key+'.csv')
    require(not p.exists() or p.read_bytes()==body,'Changed projection')
    p.write_bytes(body)
    save(dest,dict(scope='synthetic',**rec,decision=decision,worlds=data['rows'],table_sha256=filehash(p)))
    verdict='calibration passed' if decision['passed'] else 'calibration failed'
    basis=('All registered gates passed. The study remains subject to source and independent checks.' if decision['passed']
            else 'At least one control missed its registered gate. Keep the affected comparison closed. This is a test of the method.')
    prediction='At most ten calls per 200 null panels.'
    if unit in ('DERIVE-1','WASH-1','SOCIAL-1','SOCIAL-2'):
        prediction+=' At most eighteen across both nulls.'
    if unit=='PERSON-1':
        prediction=('Allow at most 12 false calls per 200 domain-only panels, 10 per 200 halo panels '
                    'and 20 across both. Require at least 165 recoveries per 200 panels at 0.22 SD '
                    'on both transfer and diary. The implementation also checks the joint series.')
        method+=(' Each panel has 706 synthetic survey respondents and 1,645 synthetic diarists '
                 'with 61,957 prompts. Require at least 0.005 nats and a positive lower bound '
                 'from 2,000 whole-person draws. The joint control equally weights survey '
                 'cross-validation and diary. Transfer is checked separately.')
        if all(v==['recovery'] for v in misses.values()):
            basis=(f"At 0.22 SD the method recovered {counts['transfer'][3]} of 200 planted splits "
                   f"on transfer, {counts['diary'][3]} on diary and {counts['joint'][3]} on the joint check. "
                   'All three passed the false-call limits and dose ordering, but missed recovery. '
                   'Independent recounts agree. Keep the protected human comparison closed and retain its Holm position.')
    if any(j['dose'] for j in data['rows']):
        prediction+=' Recovery must be nondecreasing with dose.'
    prediction+=dict({'DERIVE-1':' Require 150 at .25 and 185 at .45.','SOCIAL-1':' Require 160 at .18.',
        'SOCIAL-2':' Require 160 at .12.','SOCIAL-3':' Require 165 at .20.','NONFUNG-1':' Require 165 at .16.'}).get(unit,'')
    if unit=='DERIVE-2':
        prediction='Each method and horizon must give at most ten false gains of 0.005 nats per 200 panels under each rival. Compare low and high doses for each rank and retain the short minus sustained difference.'
        if rec.get('final_total_known') is False:
            method+=(' A workstation restart preserved 10,090 panels. Five workers completed the remaining '
                     '1,910 with the original seeds. All 12,000 passed replay. The recorded CPU time is a '
                     'lower bound because the first attempt has only its last sample.')
        verdict='calibration control'
        disqualified=sum(r['status']=='DISQUALIFIED_ON_NULL' for r in methods.values())
        basis=(str(disqualified)+' of 90 method and horizon combinations exceeded a null limit. Exclude each failing combination from the corresponding comparison. Recovery and localization remain separate diagnostics.')
    spec=dict(week=17,question=q,short=q,record=dest.relative_to(REPO).as_posix(),
        prediction=prediction,source='Constructed data under the registered worlds. No human outcome enters the test.',
        sample='Each row names a control or dose. Calls count panels that meet the detection rule.',
        method=method,verdict=verdict,basis=basis,limit=data['limit'],headline=rows[0]['quantity'],
        status='Simulation only',withheld='No individual observations, group identifiers or private estimates are released.',**{'class':'P'})
    specs=read(rr.SPECS)
    require(key not in specs or specs[key]==spec,'Changed report')
    specs[key]=spec
    save(rr.SPECS,specs)
    print(key,'report verified from',len(data['rows']),'worlds')


if __name__=='__main__':
    from tools import week17_index
    for k in w.CALS:
        name='W17-'+k
        if k.removesuffix('-cal') in LABELS and any(
                p.parent.name==name or p.parent.name.removeprefix(name+'-repair').isdigit()
                for p in w.RAW.glob(name+'*/COMPLETE.json')):
            report(k)
    rr.build()
    rr.build(check=True)
    week17_index.build()
