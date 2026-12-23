"""Local Week 16 paired write-through. No private record or per-person table is emitted."""
import csv
import io
from . import r48_reports as rr
from .week11_reports import field,save
from runners.drive.cards import week16 as reg, week16_audit as audit, week16_check16_holm as holm
from runners.drive.cards.week15 import require
from runners.stage14.common import filehash,read,REPO


QUESTIONS={
    'WASH-1':'Are action ratings more responsive than calm across the two stable medication states?',
    'WASH-2a':'Does the progesterone versus testosterone shift differ between the two assigned films?',
    'SPEECH-1':'Does vocal evidence improve on transcript predictions of internal state?',
    'ROOM-1':'Does a room consensus improve predictions beyond private priors and pair history?',
    'PERSON-1':'Do moderated relationships improve prediction of Meaning across both survey samples?',
    'PERSON-2':'Does trait moderation improve prediction beyond baseline and room choice?'}
METHODS={
    'WASH-1':'Require five complete stable OFF and ON reports per patient before lag adjustment.',
    'ROOM-1':'Require independent pre-discussion card selections. Deduplicate final submissions within each role and room.',
    'SPEECH-1':'Reconstruct connected components and the planted recovery screen before any empirical acoustic comparison.',
    'WASH-2a':'Subtract TEST change from PROG change after normalization, then compare affiliation with power. '
               'Apply the archived zpt1 transformation before estimating differential slopes.',
    'PERSON-1':'Use both survey transfer directions with PUR_POMP and M_POMP. Fit the social angle in training. '
               'MeanPurp_Unadj is the home replication endpoint.',
    'PERSON-2':'Compare integrated censored scores on held people, with exposure and trait-level effects shared. '
               'Rotate the added directions 200 times. Keep waves and day boundaries intact.'}
EXTRA={
    'PERSON-1':{'pure_B_minus_A':'Pure moderation minus additive','simple_minus_A':'One-to-one minus full additive',
        'profile_minus_plain':'Fitted rotation minus zero','fixed45_minus_plain':'Fixed 45 degrees minus zero',
        'joint_fixed45':'Moderation gain at 45 degrees','joint_zero':'Moderation gain without rotation',
        'stress_direct':'Joint minus no direct Stress term','BIC_B_minus_A':'BIC difference for B minus A',
        'five_fold':'Gain across five folds','alternate':'Gain on A_POMP and R_POMP'},
    'PERSON-2':{'expo_gain':'Situation selection gain','A_gain':'Baseline level gain',
        'B_minus_A':'Moderation alone minus levels','unrotated':'Gain without rotation',
        'fixed45':'Gain at 45 degrees','rotation95':'Rotation gain at percentile 95',
        'rotations_below':'Rotations strictly below the observed gain'},
    'WASH-2a':{'PROG':'PROG change difference','TEST':'TEST change difference',
        'motive_interaction':'Power film difference in slope for zpt1'}}


def rows(k,record):
    audit.validate(record)
    n=record['sample']
    x=record['statistics']
    counts=record['counts']
    require(n>=11,'No approved aggregate')
    if not x:
        label={'WASH-1':'Patients screened','ROOM-1':'Conversations screened',
               'SPEECH-1':'First-party sides in the inventory','PERSON-2':'Baseline-linked social contributors'}[k]
        if k=='SPEECH-1':
            require(counts['1P-IS.speakers']>=11,'Speech disclosure support')
            return [field(label,n,counts['1P-IS.speakers'],kind='support',obs=n)]
        return [field(label,n,n,kind='support',unit='rooms' if k=='ROOM-1' else 'people')]
    unit='Interaction in standardized changes' if k=='WASH-2a' else 'Paired gain in nats per person'
    out=[field(unit,x['point'],n,x['lo'],x['hi'],'positive'),
         field('Unadjusted paired tail share',(record['tail_count']+1)/2001,n,kind='control')]
    if k=='PERSON-1':
        require(counts['HCP']>=11 and counts['first']+counts['second']==n,'Sealed count')
        out.append(field('HCP pooled replication gain',x['hcp_gain'],counts['HCP'],x['hcp_lo'],x['hcp_hi']))
        if min(counts['first'],counts['second'])>=11:
            out.extend([field('Transfer to first sample',x['to_sample1'],counts['first']),
                        field('Transfer to second sample',x['to_sample2'],counts['second'])])
    for name,label in EXTRA[k].items():
        contributors=n
        if name=='motive_interaction':
            contributors=counts['motive']
            if min(counts['motive_power'],contributors-counts['motive_power'])<11:
                continue
        out.append(field(label,x[name],contributors))
    require(all(int(a['size'])>=11 for a in out),'Disclosure floor')
    return out


def save_projection(u,rec,spec,projection,scope,extra):
    key='W16-'+u
    path=rr.OUT/(key+'.csv')
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(projection)
    encoded=buf.getvalue().encode('utf8')
    if path.exists():
        require(path.read_bytes()==encoded,'Cannot change a prior release')
    else:
        path.write_bytes(encoded)
    if spec['class']=='S':
        locks=read(rr.SEALED)
        require(locks.get(key,filehash(path))==filehash(path),'Sealed projection drift')
        locks[key]=filehash(path)
        rr.rows_for(key,spec,locks)
        save(rr.SEALED,locks)
    p=reg.PUB/(u+'.json')
    save(p,dict(scope=scope,**{k:v for k,v in rec.items() if k!='data'},**extra,
              aggregate=projection,table_sha256=filehash(path)))
    specs=read(rr.SPECS)
    specs[key]=dict(spec,record=p.relative_to(REPO).as_posix(),headline=projection[0]['quantity'])
    save(rr.SPECS,specs)


def file_pairs(success,verified,terms,*,write=True):
    issued={}
    final={}
    if reg.HOLM in success:
        r=verified(reg.HOLM)
        require(r['data']==holm.run(),'Changed Holm family')
        final={s['unit']:s for s in r['data']['rows']}
    for k,bank in zip(holm.FAMILY,holm.BANKS):
        checker='CHECK16-'+k
        if k not in success or checker not in success:
            continue
        a,b=verified(k),verified(checker)
        if not audit.parity(a['data'],b['data']):
            issued[k]='Quarantined for a discrepancy. No estimate released.'
            continue
        screen=verified(bank)
        clock_held=(k=='PERSON-2' and a['data']['support']=='scored'
                    and a['data']['counts'].get('scheduled_keys',0)==0)
        approved=screen['data']['qualified'] and not clock_held
        status='Matched independent replay. '
        if k in final:
            status+='Holm-adjusted tail share '+format(final[k]['adjusted'],'.6g')+'. '
            verdict=final[k]['word']
        elif not approved or a['data']['support']!='scored':
            verdict='could not say'
            status+='The ineligible test retains a place at one. '
        else:
            verdict='paired estimate'
            status+='The six-test adjustment awaits the other pairs. '
        issued[k]=status.strip() if k not in final else status+verdict.capitalize()+'.'
        if clock_held:
            issued[k]='Matched independent replay of consecutive answers. No scheduled lag can be verified. The test stays at one.'
        if not write:
            continue
        for u,rec,other in [(k,a,b),(checker,b,a)]:
            source=k.split('-')[0]
            hold='No confirmatory conclusion follows from a failed screen. ' if not approved else ''
            if clock_held:
                hold=('The scheduled lag has no usable prompt numbers. The answered-prompt contrast '
                      'is descriptive only and cannot earn a confirmatory decision. ')
            paired=rows(k,rec['data'])
            meta=dict(week=16,question=QUESTIONS[k],short=QUESTIONS[k],
                source=terms[source+'-bind']+' [Registered comparison](../../design/stage-15/week16/WAVE2.md).',
                sample='Only paired quantities and eligible contributor counts appear.',
                prediction='The added term must beat the stated comparison with a positive lower bound and clear all controls.',
                method=('Independent implementation. ' if u==checker else '')+METHODS[k]+
                    f' [Null and recovery counts](W16-{bank}.md). Intervals, where present, use 2,000 paired draws.',
                verdict=verdict,basis=hold+status+'Pursuit '+('OPENED' if verdict=='met' else 'STALLED')+
                    '. Warrant '+('CONDITIONAL' if verdict=='met' else 'DESCRIPTIVE ONLY')+
                    '. Exposure follows the registration. A lead concerns prediction only. Art and ToMpathy cannot infer a cause.',
                limit=rec['data']['limit'],status='Aggregate release',
                withheld='No private record, fitted vector, identifier or small subgroup is released.')
            if k=='PERSON-2':
                meta['source']=('Ryvkina et al., [EMOTIONS Study 2](https://osf.io/6kzx3/), '
                                'openESM diary 0057 under CC BY 4.0. '
                                '[Registered comparison](../../design/stage-15/week16/WAVE2.md).')
                meta['prediction']=('For the scheduled lag, moderation must add at least 0.005 nats per '
                    'held-out person beyond baseline levels and exposure. The lower 95% bound must exceed '
                    'zero. The gain must beat at least 190 of 200 rotations and their 95th percentile. '
                    'Calibration and the six-test Holm adjustment must both pass.')
            if clock_held:
                meta['method']+=' [Answered-prompt timing and exclusions](../../design/stage-15/week16/PERSON_2_CLOCK.md).'
                meta['sample']='Consecutive recorded answers within day for the lag only. No scheduled pairs are verifiable.'
            meta['class']='S' if k=='PERSON-1' else 'P'
            scope='replay' if u==checker else 'support' if not rec['data']['statistics'] else 'contrast'
            save_projection(u,rec,meta,paired,scope,dict(partner=other['terminal_sha256'],
                            calibration=screen['terminal_sha256'],parity=True))
    if final and write:
        require(all(r['parity'] for r in final.values()),'Resolve quarantined leads before issuing Holm')
        rec=verified(reg.HOLM)
        projection=[field(k+' adjusted tail share',final[k]['adjusted'],6,kind='control',unit='tests') for k in holm.FAMILY]
        spec=dict(week=16,question='Which paired comparisons survive the six-test adjustment?',
            short='Which comparisons survive the family adjustment?',source='Joint check on six registered comparisons.',
            sample='Six positions, including all ineligible tests.',prediction='Only eligible tests may pass.',
            method='Order the inclusive plus-one tail shares, multiply by tests remaining and take the running maximum.',
            verdict='control',basis='Pursuit OPENED. Warrant DESCRIPTIVE ONLY. Separate recurrences from causal readings.',
            limit='Adjusted tail shares do not validate an unsupported measure.',status='Aggregate release',
            withheld='No subject-level information is included.')
        spec['class']='P'
        save_projection(reg.HOLM,rec,spec,projection,'replay',{})
    return issued
