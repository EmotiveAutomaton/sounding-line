"""Materialize Round 44 R48 rows from verified receipts, never live scores."""
from datetime import datetime
from pathlib import Path
import sys
import math
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week11_reports as r, r48_reports as rr
from runners.stage14.common import read,filehash

DESIGN={
'U10-qualify':('Do the reference tables reproduce?','Four selftests, four byte comparisons and the example calls.','Constructed checks establish reproducibility only.'),
'U10-clock':('Which clock orders the reports?','Compared literal numbers and answer times with and without a first-partner requirement. No interaction carried a usable prompt number. The answered clock reproduced the prior unrestricted count and governs sequences.','Answers date reports, not the underlying events.'),
'U11-bind':('Which traits and outcomes bind in diary 0057?','Scored complete items and checked the three earlier facets. Shares run from level one to six. A floor above half defines a pile.','Coverage differs by trait. Simultaneous ratings may share a mood.'),
'U11-bind-0056':('Which ratings support the second Neuroticism comparison?','Reversed the keyed items and scored all sixteen adjectives on complete responses. Shares run from level one to six.','The two diaries use different trait forms.'),
'U12-clock':('When does criticism precede another interaction with the same partner kind?','Found the next same-kind interaction after criticism above one. The three gap quartiles compare medians of distinct days in the two halves.','A category need not identify one partner.'),
'U21-bind':('Which partner roles support within-person comparisons?','Counted first-listed rank groups by setting, people in both groups and minimum answer shares.','Partner role is a proxy for rank.'),
'U27-bind':('Can same-day pairs separate current standing from change?','Counted adjacent answers within person and day. Computed within-person correlations at successive reports.','Reports can be hours apart. A single rating is noisy.'),
'U14b-bind':('Are activity interests recorded at sign-up?','Counted raters with each interest, changes across dates and distinct keyed dates. In order, the five counts give the minimum, three quartiles and maximum.',''),
'U31-bind':('Which episodes support comparisons inside one person?','Joined by year, case and activity, reducing companions to one episode. Company codes are 20, 21, 24, 25, 51, 53 and 54. Alone requires only 18 or 19. Skilled prefixes are 05, 06, 0203, 0204, 0205, 0207 and 0208. Television is 120303. Body prefixes are 11, 1301, 010301 and 0804. Correlations subtract person means on complete pairs.',''),
'U32-bind':('Does a public file cover the measures together?','Counted concurrent GSS coverage and checked the ESS dictionary and RALS schema. No complete public roster was verified. The branch closes at binding and the archive has the request.',''),
'UBST-bind':('Can the first experiment replay and the others begin?','Compared two Experiment 1 reruns to the saved outputs. Counted digitized reference rows. The archive has the request for the missing Experiment 2 and 3 figures.',''),
'U12-build':('Does the exposure and repair operator run in all five worlds?','One pilot per world and rate, with distinct-day halves and people resampled intact. In the patch, half the roster faces twice the criticism frequency and 1.5 times the severity from a random day. Pilot counts cannot open either arm.',''),
'U13-build':('Can we compare cross-half feature links?','Oriented departures by the common sign. Crossed odd and even halves both ways and counted within-need and across-need pairs.',''),
'U27-build':('Can the change operator match diary support?','Constructed pairs at each observed repeat and floor. One level-only pilot checks the interface before the full calibration.','')}
SOURCES={'U10-qualify':'Supplied Round 44 preflight and examples.','U14b-bind':'Columbia Speed Dating Experiment.',
         'U31-bind':'BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021.',
         'UBST-bind':'Baker, Saxe and Tenenbaum (2009), held printed columns and Experiment 1 reconstruction.',
         'U32-bind':'Held public GSS, ESS dictionary and RALS metadata.'}


def quantities(a,path='',n='',kind='people'):
    if isinstance(a,dict):
        fit_counts=a.get('counts',{})
        if isinstance(fit_counts,dict) and isinstance(fit_counts.get('people'),int):
            n,kind=fit_counts['people'],'people'
        for label,den in [('people','people'),('raters','raters'),('respondents','people'),('worlds','worlds'),('stimuli','stimuli')]:
            if isinstance(a.get(label),int):
                n,kind=a[label],den
                break
        iv=all(k in a and a[k] is not None for k in ['est','lo','hi'])
        if iv:
            yield r.field(path,a['est'],n,a['lo'],a['hi'],unit=kind)
        for key,v in a.items():
            if key in ('candidate_files','settings','codes','pilot_shape','local_files') or iv and key in ('est','lo','hi'):
                continue
            yield from quantities(v,(path+' / '+key).strip(' /'),n,kind)
    elif isinstance(a,list):
        for j,v in enumerate(a):
            yield from quantities(v,path+' / '+str(j+1),n,kind)
    elif isinstance(a,(float,int)) and math.isfinite(a):
        yield r.field(path,int(a) if isinstance(a,bool) else a,n,unit=kind)


def reassignment_report(u, a):
    key = u.removeprefix('UNUL-SL-')
    source = 'Troiano et al., Crowd-enVENT. Qualified numeric ratings on elicited emotion reports.'
    if key == 'IN11':
        question = 'Does the suddenness and remedy crossover clear the chance margin?'
        method = ('Reassigned intensity and ordinal duration together between writers with identical prompt rosters. '
                  'Refitted both outcomes with event duration, unpleasantness and response style held fixed.')
    elif key == 'IN12':
        question = 'Does instability predict negative feeling intensity beyond the chance margin?'
        method = ('Reassigned one two-item instability score per writer. Retained all reports together and '
                  'held prompt, confidence and response style fixed.')
    elif key == 'IN13A':
        question = 'Which held-out emotion and appraisal contrasts clear their individual chance margins?'
        method = ('Kept the original writer split, scales and signs. Exchanged whole rating and response-style '
                  'profiles across writers with equal report counts. Refit the 273 held-out contrasts separately.')
    else:
        source = 'OpenESM interaction diary '+key[-4:]+'. Each person has at least ten complete occasions per fit.'
        question = 'Do the recorded interaction and feeling links clear their within-person chance margins?'
        method = ('Preserved each original regression panel. Reassigned entire feeling vectors across occasions '
                  'within each person and refitted the standardized slopes and their registered differences.')
    method += ' Each margin is the 95th percentile of 200 absolute refits with seed zero.'
    rows = []
    if a['copies'] != 200 or not a['cells']:
        raise ValueError('Missing full reassignment sample')
    for c in a['cells']:
        label = c['name']+' / '
        rows.append(r.field(label+c['reading'], c['estimate'], c['people'], *c['interval'], obs=c['observations']))
        rows.append(r.field(label+'absolute chance margin', c['margin'], a['copies'], kind='control', unit='deals'))
        rows.append(r.field(label+'signed null median', c['median'], a['copies'], kind='control', unit='deals'))
    return source, question, method, rows


def release(u):
    if u.startswith(('U28-AQ2-', 'U31-AQ3-')):
        from tools import week11_interrupt
        return week11_interrupt.release(u.split('-',1)[1])
    attempt=u
    if u=='U11-replay-repair1' or (u.startswith('UNUL-') and u.endswith('-repair1')):
        u=u.removesuffix('-repair1')
    if u.endswith('-stream') and u.startswith('UNUL-'):
        u=u.removesuffix('-stream')
    d,rec=r.proof(u,attempt)
    t=read(d/'COMPLETE.json')
    h=filehash(r.STATE/'reviews'/(attempt+'.json'))
    if t['unit']!=attempt or t['review_sha256']!=h or filehash(d/'LOCAL_REVIEW.json')!=h:
        raise ValueError('Review mismatch '+u)
    if attempt.endswith('-stream'):
        earlier=r.STATE/'reviews'/(u+'.json')
        rec['superseded_review_sha256']=filehash(earlier)
        if u=='UNUL-W10-OWN1-all-heldback-b2':
            prior,first=r.proof(u)
            before,after=read(earlier),read(d/'LOCAL_REVIEW.json')
            adapter=ROOT/'runners/drive/cards/week11_r44_visitor_nulls.py'
            if (str(adapter) in before['pins'] or after['pins'].get(str(adapter))!=filehash(adapter)
                    or not before['pins'].items()<=after['pins'].items()
                    or filehash(prior/'LOCAL_REVIEW.json')!=filehash(earlier)
                    or read(prior/'COMPLETE.json')['review_sha256']!=filehash(earlier)
                    or first['cost_cpu_seconds']+after['cap']>before['cap']):
                raise ValueError('Visitor replay review differs')
            original=read(prior/'execute_SUMMARY.json')
            replay=read(d/'execute_SUMMARY.json')
            if (original['unit']!=u or replay['unit']!=attempt or
                    any(original[k]!=replay[k] for k in ('cells','copies','decision','method','limit','historical_reference'))):
                raise ValueError('Visitor replay differs from first pass')
            rec['prior_pass']=first
            rec['adapter_sha256']=filehash(adapter)
        elif (r.RAW/u/'RESERVATION.json').exists():
            raise ValueError('Unexpected prior launch')
    elif u!=attempt:
        failed=r.RAW/u
        cost=read(failed/'COST.json')
        if (read(failed/'FAILED.json')['unit']!=u or cost['reservation_sha256']!=filehash(failed/'RESERVATION.json')
                or cost['charged_cpu_seconds']+rec['cost_cpu_seconds']>7200):
            raise ValueError('Retry settlement mismatch')
        rec['prior_attempt']=dict(unit=u,failed_sha256=filehash(failed/'FAILED.json'),cpu_seconds=cost['charged_cpu_seconds'])
    rec.update(review_sha256=h,started=read(d/'RESERVATION.json')['at'])
    rec['wall_minutes']=(datetime.fromisoformat(rec['completed'])-datetime.fromisoformat(rec['started'])).total_seconds()/60
    source=SOURCES.get(u,'OpenESM Wave 1, interaction diaries 0057 and 0056 as identified by the unit.')
    word='source check'
    prediction='Check support and reproducibility before any dependent comparison.'
    if u=='U10-qualify':
        transcript={k:(d/(k+'.log')).read_text().splitlines() for k in ['selftests','all','calls']}
        if any(read(d/(k+'.json'))['exit'] for k in transcript) or '4 tables identical' not in transcript['all'][-1]:
            raise ValueError('Preflight requires review')
        a=dict(transcript=transcript,decision='The reference tables reproduced exactly')
        rows=[r.field('Identical replay tables',4,4,unit='tables'),r.field('Selftests passed',4,4,unit='operators'),r.field('Example suite passed',1,1,unit='suites')]
    else:
        a=read(d/'execute_SUMMARY.json')
        rows=list(quantities(a))
    rec['aggregate']=a
    basis=a['decision'].rstrip('.')+'.'
    if u in DESIGN:
        question,method,limit=DESIGN[u]
        if u=='U10-qualify':
            word='reproduced'
            method+='\n\n'+'\n\n'.join('~~~text\n'+'\n'.join(lines)+'\n~~~' for lines in transcript.values())
        if u.endswith('-build'):
            word='constructed check'
        if u=='U13-build':
            for key,z in a['cells'].items():
                method+=' '+key+' repeat order is '+', '.join(z['features'])+'.'
        if u=='U32-bind':
            method+=' GSS groups are '+'. '.join(k+' = '+', '.join(cols) for k,cols in a['cells']['GSS']['candidates'].items())+'. ESS dictionary matches include '+', '.join(a['cells']['ESS']['dictionary_fields'])+'.'
        if u=='U10-clock':
            rows.sort(key=lambda row:row['quantity']!='numbered_rows')
            basis='Use the answered clock. Missing numbers explain the discrepancy.'
    elif u.startswith('UNUL-') and 'historical_reference' in a:
        source,method,word,limit=a['historical_reference'],a['method'],a['decision'],a['limit']
        question='Does the original interval clear its source-sized chance margin?'
        prediction='An interval wholly beyond either boundary is kept. Full inclusion is gone. Overlap is inconclusive.'
        basis='Applied the two boundaries separately to each contrast. Mixed readings leave the unit inconclusive.'
        rows=[]
        for cell in a['cells']:
            label=cell['name']+' / '
            rows.append(r.field(label+cell['reading'],cell['estimate'],cell['people'],*cell['interval'],
                                obs=cell.get('observations'),unit=cell.get('unit','people')))
            if cell.get('margin') is not None:
                count=cell.get('copies',a['copies'])
                unit='worlds' if count==20 else 'deals'
                rows.append(r.field(label+'absolute chance margin',cell['margin'],count,kind='control',unit=unit))
                if cell.get('median') is not None:
                    rows.append(r.field(label+'signed null median',cell['median'],count,kind='control',unit=unit))
            if 'defined' in cell:
                trials=cell.get('copies',a['copies'])
                rows.append(r.field(label+'defined refits',cell['defined'],trials,kind='control',
                                    unit='worlds' if trials==20 else 'deals'))
        if 'reason' in a:
            basis=a['reason']
        if attempt.endswith('-repair1'):
            basis+=' A previous attempt stopped during validation. Its CPU charge is included in the ledger.'
        if 'prior_pass' in rec:
            method+=' The first review omitted the visitor adapter hash. The repeated run included it and reproduced every control and contrast. Both passes count as one check.'
        if u=='UNUL-W9-SET2-phone-recovered-FM':
            question='Does fitting each returning player’s response to surprise improve prediction of withheld mood ratings?'
            prediction=('A personal response should reduce prediction error beyond a shared response. '
                        'The original interval must lie above the simulated margin to support that prediction.')
            rows.sort(key=lambda row:row['quantity'].split(' / ',1)[0]!='repeat_surprise')
            method+=(' Both fits include a personal baseline. A positive gain means less prediction error '
                     'when the response to surprise can vary by player. Each panel uses the same 20 '
                     'simulated populations for all three models.')
            basis=('The repeat-player interval includes both gains and losses beyond the simulated margin. '
                   'The subset with at least four plays cleared its margin. The main comparison remains inconclusive.')
            limit+=' The subset overlaps the main sample. This comparison cannot tell us whether playing more helped.'
        if not rows:
            rows=[r.field('Eligible historical contrasts',0,1,kind='control',unit='checks')]
    elif u in ('UNUL-SL-IN11','UNUL-SL-IN12','UNUL-SL-IN13A') or u.startswith('UNUL-SL-ES1'):
        source,question,method,rows=reassignment_report(u,a)
        word=a['decision']
        prediction='Kept requires the original interval to clear either boundary. Gone requires full inclusion. Overlap is inconclusive.'
        basis='Compared each original interval with both signed boundaries.'
        if len(a['cells'])>1:
            basis+=' Each contrast has its own reading. Mixed readings leave the unit inconclusive.'
        limit=a['limit']
    elif u in ('UNUL-SL-SP1','UNUL-SL-SP2'):
        z=a['cells']
        question=('Can whole respondents be exchanged for the original neutral-temperature comparison?' if u.endswith('SP1')
                  else 'Can whole respondents be exchanged for the original temperature sensitivity comparison?')
        source='Földváry Ličina et al. (2018), ASHRAE Global Thermal Comfort Database II v2.1, CC BY 4.0.'
        prediction='Test the historical interval against a chance margin only when the original measurement roster can be reassigned.'
        method=('Rebuilt the original building statistic. Excluded missing respondent codes and codes '
                'spanning buildings. Required 30 reports and varying temperatures per building. '
                'Donors must share a building and report count. Each profile moves together in record order.')
        target=z['target_rows']
        rows=[r.field('Historical estimate',z['estimate'],z['buildings'],*z['interval'],unit='buildings',obs=z['rows'])]
        for name,k in [('Target measurements','target_rows'),('Missing respondent code','missing_id'),
                       ('Code spans buildings','ambiguous_id'),('Measurements retained','restricted_rows')]:
            rows.append(r.field(name,z[k],target,unit='measurements'))
        rows.append(r.field('Respondents with an exchangeable profile',z['movable'],z['people'],unit='respondents'))
        if z['copies']:
            method+=' The restricted sample permits 200 respondent deals with seed zero. Its margin is the 95th percentile of absolute estimates.'
            rows.append(r.field('Restricted estimate',z['subset_estimate'],z['restricted_buildings'],unit='buildings',obs=z['restricted_rows']))
            rows.append(r.field('Restricted chance margin',z['subset_margin'],z['restricted_buildings'],unit='buildings',obs=z['copies']))
        else:
            method+=' The eligible buildings cannot identify the contrast even before reassignment.'
        word=a['decision']
        basis='The full sample lacks unambiguous respondent keys. No source-sized margin is available.'
        limit=a['limit']
    elif u.startswith('UNUL-'):
        source='CoAuthor, original '+u[5:]+' study roster.'
        question='Does the original interval clear the chance margin?'
        prediction='Kept requires an interval beyond the absolute null margin. Gone requires full inclusion. Overlap is inconclusive.'
        method=('Refitted the duration-adjusted log-odds slope with own-fit reassigned across decision records in both fixed and random slopes.' if u.endswith('11') else 'Reassigned complete second halves across writers and recomputed the correlation.')+' Used seed zero and 200 copies. The margin is the 95th percentile of absolute estimates.'
        z=a['cells']
        if u=='UNUL-SL-D17':
            method='Reproduced the slowest pause component intraclass correlation and reassigned session weights across writers while preserving session counts. Compared the interval with the 95th percentile of 200 absolute null values, seed zero.'
        if u=='UNUL-SL-D33':
            method='Reproduced the adjusted pause slope. Reassigned personal surprise within each writer on 200 copies, preserving the remaining word and session controls. Compared the original interval with the 95th percentile of the absolute refitted slopes, seed zero.'
        if u=='UNUL-SL-D38':
            method='Reproduced the adjusted later-minus-earlier gradient. Shuffled phase labels across whole sessions within each writer, preserving phase counts, original event weights and controls. Used the 95th percentile of 200 absolute refits, seed zero.'
        if u=='UNUL-SL-EV1':
            method='Reproduced the position-adjusted pause slope. Reassigned the centred departure column within each writing session, keeping every writer and session together. Used the 95th percentile of 200 absolute refits, seed zero.'
        if u=='UNUL-SL-PMAP-rhythm':
            method='Reproduced the difference in writer identification accuracy between rhythm and lean profiles. Each of 200 draws reassigned whole second halves across writers, with the same permutation for both profiles. The margin is the 95th percentile of absolute differences, seed zero.'
        if u=='UNUL-SL-V2':
            method='Reproduced the original gain in half-Brier loss across '+str(z['records'])+' decisions. Reassigned the observed action across records, keeping the two predictions for each record together. Used the 95th percentile of 200 absolute gains, seed zero.'
        if u=='UNUL-SL-CA5r':
            source='Jester numeric ratings and frozen lexical topic weights on the original split-half roster.'
            method='Reproduced the mean correlation between paired topic profiles. Reassigned whole second halves across raters, preserving relationships among topics. Used the 95th percentile of 200 absolute mean correlations, seed zero.'
        if u=='UNUL-SL-DR1-context':
            method='Rebuilt the three independent galleries. Reassigned whole second halves across writers within their original roles using identical matches for writing style and prompt context. Used the 95th percentile of 200 absolute accuracy differences, seed zero.'
        if u=='UNUL-SL-S4b-rel':
            method='Reproduced the correlation of exclusive pointer shares across whole-session halves. Dealt second halves across writers and used the 95th percentile of 200 absolute correlations, seed zero.'
        if u=='UNUL-SL-S6':
            method='Reproduced the original personal surprise coefficient on '+str(z['words'])+' word onsets. Reassigned personal surprise within each writer while preserving donor surprise, crowd conflict and the other controls. Used the 95th percentile of 200 absolute refits, seed zero.'
        if u=='UNUL-SL-B2':
            question='Does the matched choice difference exceed chance across browser fingerprints?'
            source='Awad et al. (2018), Moral Machine, original all-session choices, CC BY. Counts are browser fingerprints.'
            method=('Matched the original four scenario measures within fingerprint by visit size and position. '
                    'Reproduced the matched interval with seed 20261106. Dealt individual choices across '
                    'matched slots in each column, preserving every column total and each fingerprint’s '
                    'exposure. Used the 95th percentile of 200 absolute contrasts, seed zero. '
                    'The result pools fingerprints without demographic comparisons.')
        rows=[r.field('Historical estimate',z['estimate'],z['people'],*z['interval']),r.field('Absolute chance margin',z['margin'],z['people'],obs=z['copies']),r.field('Signed null median',z['median'],z['people'],obs=z['copies'])]
        if u=='UNUL-SL-B2':
            rows=[r.field('Historical estimate',z['estimate'],z['people'],*z['interval'],unit='fingerprints'),
                  r.field('Absolute chance margin',z['margin'],z['people'],obs=z['copies'],unit='fingerprints'),
                  r.field('Signed null median',z['median'],z['people'],obs=z['copies'],unit='fingerprints')]
        word=a['decision']
        basis='The original interval was compared with both signed boundaries.'
        if u in ('UNUL-SL-IN5','UNUL-SL-TR1','UNUL-SL-TR1-carry'):
            rows[0]['observations']=z['observations']
            if u=='UNUL-SL-IN5':
                source='Troiano et al., Crowd-enVENT. Numeric appraisal ratings from fear reports.'
                question='Does unresolved threat predict fear intensity beyond the chance margin?'
                method=('Reproduced the standardized slope controlling for unpleasantness, confidence and response style. '
                        'Exchanged whole intensity profiles between writers with equal numbers of reports.')
            else:
                source='Rutledge et al., phone-game release, CC0. Dryad doi:10.5061/dryad.prr4xgxkk. Observations count eligible pairs.'
                if u.endswith('-carry'):
                    question='Does prior luck predict the next opening rating beyond the chance margin?'
                    method=('Reproduced the slope of the next opening rating on previous luck. Reassigned later '
                            'plays within each player while preserving the eligible pairs and earlier plays.')
                else:
                    question='Does response sensitivity recur across plays beyond the chance margin?'
                    method=('Reproduced the noise-corrected sensitivity correlation on adjacent plays. Reassigned complete '
                            'later-play profiles across players with equal pair counts, keeping sampling errors attached.')
            method+=' The chance margin is the 95th percentile of 200 absolute refits with seed zero.'
        if u=='UNUL-SL-IN1':
            source='Crowd-enVENT. Numeric appraisal and intensity ratings from the four original prompts.'
            question='Does the link between trigger fit and intensity clear the chance margin?'
            method=('Reproduced the pooled standardized slope with prompt, unpleasantness, confidence and '
                    'response style held fixed. Reassigned whole intensity profiles across writers with '
                    'identical prompt rosters. Compared the original interval with the 95th percentile '
                    'of 200 absolute refitted slopes, seed zero.')
            rows[0]['observations']=z['reports']
            rows.extend([r.field('Writers with an exchangeable profile',z['movable'],z['people']),
                         r.field('Distinct prompt rosters',z['strata'],z['people'])])
        if u=='UNUL-SL-MD1':
            question='Does the held-out gain from accumulated reward clear the zero-dose margin?'
            source='Rutledge et al., CC0 phone-game release, Dryad doi:10.5061/dryad.prr4xgxkk. One first play per person.'
            method=('Reproduced the original gain and zero-dose check. Removed the accumulated reward '
                    'term from the fitted response. Gave each person’s full residual history one random '
                    'sign per world. Reselected decay from the training ratings and scored the final two '
                    'ratings in 20 worlds, seed zero. Used the 95th percentile of absolute gains.')
        limit=a['limit']
    elif u.startswith(('U11-cal-','U31-cal-','U21-cal-','U14b-cal')):
        question='What steepening can '+u[8:]+' detect in a constructed diary?'
        method='Used measured report counts, rating shares, coverage and the two eligible comparison slopes closest to zero. The margin is the largest null 95th percentile. Recovery requires sixteen of twenty worlds.'
        word='void' if a['decision']=='void' else 'calibrated'
        if word=='void':
            weak=next(iter(a['cells'].values()))['weak']
            basis='The unmoderated screen did not supply a strong comparison set. Weak target features were '+(', '.join(weak) or 'none')+'. No world was timed or substituted.'
        if word!='void':
            rec['table_lines']=(d/a['table']).read_text().splitlines()
            method+='\n\n<details><summary>Worlds and measured margin</summary>\n\n~~~text\n'+'\n'.join(rec['table_lines'])+'\n~~~\n\n</details>'
            basis='The source-shaped table '+('does not establish a recoverable size.' if a['smallest'] is None else 'provides a recoverable size and margin.')
        limit=a['limit']
        if u.startswith('U31-'):
            question='What separate contribution is detectable for '+u[8:]+'?'
            source=SOURCES['U31-bind']
            method='The equal-happiness simulation used three episodes per person, the complete-case count and the smaller share for paired kinds. The table gives the null margin and smallest recoverable contribution with a better episode.\n\n'+method[method.index('<details>'):]
        if u.startswith('U21-'):
            question='What difference in reactions to criticism could the '+u[8:]+' comparison detect?'
            method='Used the observed interaction counts, role shares and unmoderated slopes in twenty constructed diaries per cell. Fit B supplies the margin and smallest difference recovered in at least sixteen diaries.\n\n'+method[method.index('<details>'):]
        if u=='U14b-cal':
            question='What steepening could a noisy interest proxy detect at the observed date counts?'
            source='Constructed data at the shape of the Columbia Speed Dating sign-up roster.'
            method='Simulated one noisy trait proxy at reliability 0.5 using the 551-rater date distribution and the open response shape.\n\n'+method[method.index('<details>'):]
    elif u in ('U21-replay','U11-replay'):
        work=u.startswith('U21-')
        question='Do the work-role coefficients agree across the two ordinal fits?' if work else 'Do the anxiety coefficients agree across the two ordinal fits?'
        source='OpenESM Wave 1, diary 0057.'
        prediction='Compare interval membership in each direction. The points need not coincide.'
        method='Fit ConditionalLogit to five threshold indicators stacked within '+('person, feeling and cut point.' if work else 'person and cut point.')+' Combined score vectors by person for 95% sandwich intervals. Compared each estimate against the interval from the other model. The counts refer to people who contributed a varying response.'
        word='descriptive'
        basis='Reported both directions for each of '+str(len(a['cells']))+' shared coefficients.'
        limit=a['limit']
    elif u=='U11-facets-Conscientiousness':
        question='How does the success contrast vary across the three Conscientiousness facets?'
        source='OpenESM Wave 1, diary 0057 and the three previously checked T23 facet scores.'
        prediction='Describe the facets separately and compare Productiveness with Organization in a joint fit.'
        method=('Used the six-level pleasure rating and the seven predictors of U11-C. Screened baseline '
                'slopes at five standard errors. For each facet, compared proportional steepening on success '
                'with the eligible comparison slopes. Used 200 whole-person deals with seed zero. '
                'The joint model includes both sets of feature products and computes Productiveness minus '
                'Organization using the covariance of the joint fit.')
        word='descriptive'
        basis='No reliability calibration was available for a two-item facet. Each fit requires a supported target and comparison.'
        limit=a['limit']
    elif u.startswith('U11-facets-'):
        domain=u.removeprefix('U11-facets-')
        question='How do the interaction patterns vary across the three facets of '+domain+'?'
        source='OpenESM 0057, EMOTIONS Study 2 Wave 1. The codebook on pages 6 and 7 gives the item meanings and reverse flags.'
        prediction='Describe each two-item score separately. Only the Extraversion comparison also fits two facets together.'
        method=('Averaged the two keyed baseline answers when both were present. Standardized the scores '
                'across people with interactions. Screened feature slopes at five standard errors before '
                'including the facet. Used within-person ordered comparisons with person-level uncertainty. ')
        method+={
            'Extraversion':'Compared respect with the other eligible predictors of success. The joint fit estimates Assertiveness minus Sociability including their covariance.',
            'Agreeableness':'Compared comfort with other eligible predictors of six-level pleasure.',
            'Neuroticism':'Compared criticism, sidelining and being ignored with the other eligible features for anxiety and for nine negative feelings together. The latter fit keeps a separate stratum per person and feeling.',
            'Openness':'Compared each eligible feature with the other eligible features for success and six-level pleasure separately.'
        }[domain]
        method+=' Used '+('50' if domain=='Openness' else '200')+' whole-person deals for each separate fit, seed zero.'
        word='descriptive'
        basis='The comparison requires eligible slopes. The two-item scores have no calibrated decision rule.'
        limit=a['limit']
    elif u=='U11-levels':
        question='How much do personal response patterns add to trait forecasts from average ratings?'
        source='OpenESM Wave 1, diary 0057. Participants with a saved T21 fit and the relevant trait score.'
        prediction='Measure the change in held-out variance explained for each trait.'
        method=('Compared ten-fold ridge forecasts for the same people using 15 outcome means and six feature '
                'means, then adding the average dial and six split components over both halves. Used '
                'training-fold standardization, a unit penalty and an unpenalized intercept. Refit both '
                'models in 200 whole-person draws with each person assigned to a fixed fold. Seed zero.')
        word='descriptive'
        basis='Gain is the second held-out share of variance explained less the first.'
        limit=a['limit']
    elif u in ('U11-halves','U11-band'):
        halves=u=='U11-halves'
        question=('How stable are the five trait contrasts across odd and even study days?' if halves else
                  'Do the two pleasure contrasts change when the slider scale changes?')
        prediction='Compare the two estimates descriptively without choosing a preferred fit.'
        source='OpenESM Wave 1, diary 0057.'
        method=('Split by original study day, preserving gaps. Refit all five contrasts on each half. '
                'For the nine negative feelings, kept each person and feeling in a separate stratum. '
                if halves else 'Refit the comfort and success contrasts on the raw slider and ten bands. '
                'Bands start at zero in steps of ten, with 100 in the last band. The success comparison '
                'includes the success rating among the features. ')
        method+=('Screened baseline slopes at five standard errors within each fit. Compared proportional '
                 'slope changes against the other eligible features, with ordered and linear estimates '
                 'and 200 whole-person deals using seed zero.')
        word='descriptive'
        basis='Only contrasts with all target slopes and a comparison passing the screen receive a fit.'
        limit=a['limit']
    elif u.startswith('U11-table-'):
        question='Which interaction features have steeper slopes across trait scores?'
        prediction='Descriptive table only.'
        source='OpenESM Wave 1, diary '+('0056' if '-0056-' in u else '0057')+'.'
        method='For '+u.split('table-')[1].removeprefix('0056-').replace('-','_')+', screened each feature at five standard errors. Compared each qualifying proportional slope change with the mean of the others. The ordered and linear fits keep reports within person. Used 50 whole-person deals, seed zero.'
        word='descriptive'
        basis='Contrasts require at least two eligible slopes. An omitted comparison has no estimate.'
        limit=a['limit']
    elif u.startswith('U11-'):
        question='Is the target proportionally steeper in '+u[4:]+'?'
        prediction='The target steepens more than eligible comparisons after accounting for a common shift.'
        method='Screened slopes at five standard errors before moderation. Compared proportional steepening against other strong arrows, keeping people intact for the deal band. The stacked form groups by person and feeling.'
        word={'undecided':'could not say'}.get(a['decision'],a['decision'])
        basis='The table gives the screen and eligible slopes.'+(' A miss excludes the reported calibrated size.' if word=='missed' else '')
        if word=='void':
            basis='The base slope screen or calibration did not qualify this contrast. Weak target features were '+(', '.join(next(iter(a['cells'].values()))['weak']) or 'none')+'.'
        else:
            ref=next(iter(a['cells'].values()))
            own=ref['fit']['ratio_contrast']['own']
            rows.insert(0,r.field('Target minus comparison steepening',own['est'],ref['people'],own['lo'],own['hi'],obs=ref['rows']))
            method+=' Reference table ['+ref['calibration']+'](W11-'+ref['calibration']+'.md).'
            if word=='missed':
                basis='The interval excludes a proportional steepening of '+str(ref['smallest'])+' per trait standard deviation on this roster.'
        limit=a['limit']
    elif u.startswith('U21-'):
        setting=u.rsplit('-',1)[1]
        question='Does the role of the other person change the reaction to criticism at '+setting+'?'
        method='Compared roles with a peer in the same setting. Each person and feeling has a separate baseline. Anger has its own slopes. Sadness and shame share theirs. The table also gives the unpooled fit.'
        limit=a['limit']
        word='descriptive'
        basis='This description carries no calibrated decision.'
        prediction='Report the estimates and their uncertainty.'
        if '-rank-' in u:
            question='Do respect and comfort predict pride and success differently by role at '+setting+'?'
            method='Stacked pride and success with shared slopes. Compared the proportional changes in the two slopes for a higher-ranked partner against a peer. No simulated world calibrated this comparison.'
        elif '-table-' in u:
            question='How do the six feature slopes vary with partner role at '+setting+'?'
            method='For each feature and rating, fit the peer slope and the proportional changes above and below it. A weak denominator makes a ratio unreliable.'
        else:
            key=a['fit']
            est=key['ratio_contrast'].get('share_ratio',{})
            if est.get('est') is not None:
                rows.insert(0,r.field('Anger minus sadness and shame, difference of shares',est['est'],a['people'],est['lo'],est['hi'],obs=a['reports']))
            if 'margin' in a:
                word={'undecided':'could not say'}.get(a['decision'],a['decision'])
                prediction='With a higher-ranked partner, the criticism slope falls proportionally more for anger than for sadness and shame.'
                method+=' [Setting-specific simulation](W11-U21-cal-'+setting+'.md).'
                basis='The rule compares the difference of shares with zero and the margin from fit B.'
                if word=='void':
                    basis=key.get('reason') or 'A weak or unavailable denominator prevents a ratio decision.'
                elif est['lo']>0:
                    basis='The interval is above zero, against the predicted direction.'
                if word=='missed':
                    basis+=' The interval rules out a decrease of '+str(a['smallest'])+' in the difference of shares.'
    elif u=='U12-c':
        question='Which weighting rule forecasts the next pleasure rating most accurately?'
        source='OpenESM Wave 1, diary 0057. Same-person interaction reports in answer order.'
        prediction='Compare three forecast errors without a learning verdict.'
        method='Required three complete reports per half. Estimated the scale and weights from the early half alone. Predicted each late rating using the preceding interaction before updating. Compared fixed personal weights, an error update and decay towards common weights. The latter two use a step of 0.05. Averaged absolute errors within person, then across people, with 2,000 whole-person resamples, seed zero.'
        word='descriptive'
        basis='Lower mean absolute error indicates more accurate forecasts under that rule.'
        limit=a['limit']
    elif u in ('U12-cal','U27-cal'):
        source=('Constructed diaries matching OpenESM Wave 1, diary 0057.' if u=='U12-cal' else
                'Constructed diaries matching OpenESM Wave 1, diaries 0056 and 0057.')
        question='Can a constructed diary distinguish changing weights from a patch of harsher events?' if u=='U12-cal' else 'Can change in standing be distinguished from a noisy level?'
        prediction='Recover the planted signal in at least sixteen of twenty diaries while passing fewer than two of each required negative control.'
        word='calibrated'
        if u=='U12-cal':
            method='Simulated twenty diaries per condition. Checked fixed weights, stable traits, jumps and a bad patch, then tested increasing rates. Checked the exposure form before the form adjusting for the rise in exposure. The repair arm has its own control.'
            basis='Selected form for part (a) is '+(a['selected'] or 'none')+'.'
            for form in ('exposure','rise'):
                failed=[k for k in ('fixed','trait','jump','patch') if a['cells'][k][form]['passes']>=2]
                if a['cells']['fixed'][form]['median']>0:
                    failed.append('positive fixed median')
                basis+=' '+form.capitalize()+' failed controls include '+(', '.join(failed) if failed else 'none')+'.'
        else:
            method='For each feeling and diary, used twenty constructed diaries per setting, with two level-only noise conditions and three planted changes. Negative interval counts measure detection.'
            basis='Only a feeling that clears both controls and recovers a planted size can proceed.'
        limit=a['limit']
    elif u.startswith('U24c-'):
        question='When does each of five unpleasant feelings stand alone in diary '+u[-4:]+'?'
        prediction='Count isolated ratings and compare them with ratings accompanied by another raised feeling.'
        method='Used interaction reports with five valid answers. Exactly one response above the floor marks isolation. For each raised feeling, report the feature means and the share naming each partner kind at least once among reports naming any partner.'
        word='descriptive'
        basis='The same report may occur in the accompanied group of several feelings.'
        if a.get('unavailable'):
            basis+=' Unavailable features were '+', '.join(a['unavailable'])+'.'
        limit=a['limit']
    elif u in ('U13-0057','U13-0056'):
        k=u[-4:]
        a1=a['cells'][k]
        cal=read(r.RAW/'U13-cal/execute_SUMMARY.json')['cells'][k]
        if not cal['eligible']:
            raise ValueError('No calibrated grouping for '+k)
        z=a1['grouping']
        question='Do links within a need exceed links across needs in diary '+k+'?'
        prediction='Within-need links are stronger than cross-need links.'
        method='Compared cross-half links within and across feature groups on 2,000 whole-person draws. [Calibration and control table](W11-U13-cal.md).'
        rows=[r.field('Within minus across',z['est'],a1['people'],z['lo'],z['hi']),
              r.field('Null margin',cal['margin'],a1['people']),r.field('Smallest recovered grouping',cal['smallest'],a1['people'])]
        meets=z['lo']>0 and z['est']>=cal['margin']
        misses=z['hi']<cal['smallest']
        word='could not say' if meets==misses else ('met' if meets else 'missed')
        basis='The interval is compared with zero and the calibrated size. The estimate must also clear the margin.'
        if meets and misses:
            basis+=' The two rules overlap, so the more cautious reading is retained.'
        if word=='missed':
            basis+=' The interval rules out a grouping of '+str(cal['smallest'])+'.'
            if all((r.RAW/('U13-'+key)/'COMPLETE.json').exists() for key in ('0056','0057')):
                controls=read(r.RAW/'U13-cal/execute_SUMMARY.json')['cells']
                if all(controls[key]['eligible'] and
                       read(r.RAW/('U13-'+key)/'execute_SUMMARY.json')['cells'][key]['grouping']['hi'] < controls[key]['smallest']
                       for key in ('0056','0057')):
                    basis+=' Both diaries excluded their calibrated grouping sizes. The person model keeps one number until a richer source can test separate needs.'
        limit=a['limit']
    elif u in ('U13-table','U13-cal'):
        question='Do features of the same need repeat together across halves?'
        prediction='Compare within-need links against cross-need links while preserving the two halves of each person.'
        method='Average each cross-half correlation with its transpose. Compare pairs inside and across the standing and closeness groups. '
        method+=' Feature order by diary is '+'. '.join(k+' = '+', '.join(z['features']) for k,z in a['cells'].items())+'.'
        word='calibration' if u=='U13-cal' else 'descriptive'
        basis='The table shows the complete cross-half matrix.'
        if u=='U13-cal':
            source='Constructed fits using the repeatability of features in OpenESM Wave 1 diaries 0056 and 0057.'
            method+=' Twenty simulations per setting used whole-person draws. Cell labels give the common dial flag and the planted grouping size.'
            basis='Each diary must recover a planted size in sixteen of twenty simulations and pass fewer than two common-dial controls.'
        limit=a['limit']
    elif u.startswith('U28-'):
        for row in rows:
            if row['quantity']=='adjacent_pairs':
                row.update(size=a['adjacent_pairs'],unit='adjacent pairs')
        source='OpenESM Wave 1, diary 0057. Adjacent same-day interaction reports ordered by answer time.'
        question={'U28-before':'Does reported distress precede comfort?',
                  'U28-after':'How does comfort relate to the next sadness and anxiety ratings?',
                  'U28-mirror':'How much does the comfort slope change when the two reports trade places?'}[u]
        prediction='Descriptive comparison only.'
        method='Fit ordered and linear within-person slopes on consecutive interaction reports from the same day, without bridging missing answers. '
        method+=('Model later comfort from earlier sadness, anxiety and comfort.' if u.endswith('before') else
                 'Model each feeling from comfort and that feeling at the other report.')
        if u.endswith('mirror'):
            method+=' Reproduce [the forward fit](W11-U28-after.md), reverse time and subtract the reverse slope from the forward slope. Both calls use the same 200 draws of whole people, with separate strata for repeated copies.'
        word='descriptive'
        basis='Selection, daily drift and late comfort can also produce the observed pattern. No test of repair is registered.'
        limit=a['limit']
    elif u.startswith('U31-'):
        source=SOURCES['U31-bind']
        labels={'belonging':'time with a friend or family adult compared with time alone',
                'competence':'work, study or skilled household tasks compared with television',
                'body':'eating, exercise and personal health care compared with other activities',
                'doubt':'body activities after accounting for company, solitude, skilled activity and television'}
        key=u[4:]
        question={'belonging':'At equal happiness, does company predict more meaning than solitude?',
                  'competence':'At equal happiness, do skilled activities predict more meaning than television?',
                  'body':'At equal happiness, do body activities predict more meaning?',
                  'doubt':'Is the body contrast near zero after accounting for company and skilled activity?'}.get(key)
        prediction='The registered lift is positive.' if key in labels else 'This check is descriptive.'
        method='Compared meaning at equal happiness within each person, using sadness, stress, pain and tiredness as separate instruments. Absolute correlations must reach 0.10. The minimum includes the contrast holding observed happiness fixed and each qualifying instrument estimate. The maximum uses only qualifying instruments.'
        if key in labels:
            method+=' The comparison covers '+labels[key]+'.'
        if key=='doubt':
            prediction='Both extreme intervals lie inside the calibrated band around zero, with no positive lift meeting the margin.'
        elif key=='grid':
            question='How sensitive are the three meaning comparisons to the choice of instruments?'
            method=('Kept the complete episodes and people in each original comparison. Repeated the '
                    'meaning fits at minimum absolute correlations of 0.05 and 0.20, then omitted '
                    'sadness, stress, pain and tiredness one at a time at the original 0.10 threshold. '
                    'Each fit used 2,000 whole-person resamples with seed zero. The minimum includes '
                    'the estimate holding reported happiness fixed and each qualifying instrument. '
                    'The maximum uses qualifying instruments only. The retained flags identify them.')
            if a['weekday_split']!='unavailable' or len(a['cells'])!=3 or any(len(v)!=6 for v in a['cells'].values()):
                raise ValueError('Unexpected time-use grid coverage')
            for row in rows:
                _,name,condition,*rest=row['quantity'].split(' / ')
                counts=a['cells'][name][condition]['counts']
                row.update(size=counts['people'],observations=counts['rows'])
        elif key=='instruments':
            question='Which ratings qualified as instruments in each comparison?'
            method+=' Divided the ordinary slope by each instrumented slope. The retained flag equals one for a qualifying instrument. Weak instruments can produce extreme ratios, including values outside zero to one.'
            for name,cell in a['cells'].items():
                slopes=cell['slopes']
                for label,slope in slopes.items():
                    if label=='ols':
                        continue
                    prefix='cells / '+name+' / '
                    rows.append(r.field(prefix+'retained / '+label,int(label in cell['retained']),0))
                    if slope is not None and slope!=0:
                        rows.append(r.field(prefix+'ordinary over instrumented / '+label,slopes['ols']/slope,0))
        elif key=='replay':
            question='Does two-stage least squares reproduce the four company contrasts?'
            prediction='The estimates agree to three decimal places for each instrument.'
            method='Centred all columns within person. Regressed meaning on company, solitude and happiness by two-stage least squares. Each fit used both flags as their own instruments and one other rating for happiness. Subtracted the solitude coefficient from the company coefficient and compared it with [the registered fit](W11-U31-belonging.md).'
        elif key.startswith('table-'):
            question={'table-activity':'How do meaning and happiness differ across activity families?',
                      'table-company':'How do meaning and happiness differ with each kind of company?',
                      'table-cross':'How do meaning and happiness vary with activity and company together?'}[key]
            method+=' Compared each category with the same person’s other episodes. Used 2,000 whole-person resamples. The reverse fit holds meaning at its observed levels and uses 200 within-person shuffles. The two fits report their own support.'
            if key!='table-company':
                method+=' Activity codes are the first two digits of TRCODE, as in [the source inventory](W11-T31-bind.md).'
            if key!='table-activity':
                method+=' Used the six earlier MNG1 companion groups. A single episode may have several companions. Omitted unknown and conflicting company records.'
            if key=='table-cross':
                method+=' Required at least 500 rated episodes per combination before fitting.'
        elif key.startswith('year-'):
            question='How do the four meaning contrasts compare in '+key[-4:]+'?'
            method+=' Restricted the four fits to the named survey year.'
        elif key.startswith('null-'):
            question='Where does the '+key[5:]+' lift fall among 100 within-person reassignments?'
            method+=' The comparison covers '+labels[key[5:]]+'.'
            method+=' Kept each episode’s flags together. Reassigned them among the same person’s episodes on 100 copies and used 300 draws per fit.'
        word={'undecided':'could not say'}.get(a['decision'],a['decision'])
        basis='The margin and recoverable size belong to the source-specific simulated table.' if 'margin' in a else 'This is a check on the registered contrast.'
        if key=='grid':
            basis='The table covers 18 instrument checks. The separate weekday comparison lacks a documented day key.'
        if key=='replay':
            basis=str(sum(int(v['agrees']) for v in a['cells'].values()))+' of four point estimates agree to three decimal places.'
        if 'margin' in a:
            key=u[4:]
            method+=' [Source-sized simulation](W11-U31-cal-'+('body' if key=='doubt' else key)+'.md).'
            est=a['fit']['contrast'].get(key,{}).get('L_min',{})
            if est.get('est') is not None:
                rows.insert(0,r.field('Smallest retained lift',est['est'],a['fit'].get('counts',{}).get('people',''),est['lo'],est['hi']))
            if word=='missed':
                if key=='doubt':
                    basis+=' A lift crossed the registered positive margin. The near-zero rule therefore fails. The comparison band extends '+str(a['smallest'])+' points either side of zero.'
                else:
                    basis+=' The upper interval excludes a lift of '+str(a['smallest'])+' points.'
            if word=='void':
                basis=a['fit'].get('reason') or 'The operator found no usable comparison.'
        limit=a['limit']
    else:
        raise ValueError('Report description required for '+u)
    if u.startswith('U31-'):
        if 'fit' in a:
            counts=a['fit']['counts']
            for row in rows:
                row['size']=counts['people']
                row['observations']=counts['rows']
        if u=='U31-instruments' or u.startswith('U31-null-'):
            for row in rows:
                key=row['quantity'].split(' / ')[1] if u=='U31-instruments' else u[9:]
                counts=read(r.RAW/('U31-'+key)/'execute_SUMMARY.json')['fit']['counts']
                row.update(size=counts['people'],observations=counts['rows'])
        limit=(limit or a['limit']).split(' A mood shared')[0]+' A mood of the moment could colour every feeling answer while leaving the judgement of meaning unchanged. No rule on these six ratings can exclude it.'
    if u in ('U11-facets-Conscientiousness','U11-facets-Extraversion'):
        joint='joint' if u.endswith('Conscientiousness') else 'E joint'
        target='cells / '+joint+' / fit / ratio_contrast / difference'
        rows.sort(key=lambda row: row['quantity']!=target)
    sample=('Each matched fingerprint contributes to the pooled comparison.' if u=='UNUL-SL-B2' else
            'Counts refer to the listed projection. Repeated observations and people are counted separately.')
    if u=='UNUL-W9-SET2-phone-recovered-FM':
        people={c['name']:c['people'] for c in a['cells']}
        sample=(f"The main comparison covers {people['repeat_surprise']:,} returning players, "
                f"including {people['four_or_more_surprise']:,} who played at least four times. "
                f"The first-play comparison covers {people['heldout_first_surprise']:,} players.")
    spec=dict(question=question,prediction=prediction,source=source,sample=sample,
              method=method,verdict=word,basis=basis,limit=limit or a['limit'],
              withheld='Only aggregate evidence is released. Individual records and scores stay local.',
              headline=rows[0]['quantity'],status='aggregate report')
    r.register(u,rows,rec,spec)


def build():
    for d in sorted(r.RAW.glob('U*')):
        if (d/'COMPLETE.json').is_file() and not (r.STATE/'reviews'/(d.name+'-stream.json')).exists():
            release(d.name)
    rr.build()
    rr.build(check=True)


if __name__=='__main__':
    build()
