"""File only verified offers-game and cleaning-game aggregates from Round 42."""
from tools.week11_reports import proof,read,field,iv,register


def reference_table(data):
    people, ratings = data['people'], data['ratings']
    rows = [field('Players contributing to both halves', people, data['people_before'], kind='support'),
            field('Sessions contributing to prediction', data['sessions'], data['sessions_before'],
                  kind='support', unit='sessions'),
            field('Mood ratings used for prediction', ratings, people, kind='support')]
    heading = rows[0]['quantity']
    for term, panel in data['panels'].items():
        fit = panel['fit']
        if fit['void']:
            continue
        for pair, result in fit['diff'].items():
            label = term + ' / ' + pair.replace('|', ' versus ')
            quantity = label + ' / held-out gain'
            rows.append(field(quantity, result['diff'], people, result['lo'], result['hi'], obs=ratings))
            if term == 'run' and pair == 'lsb_run|lsb':
                heading = quantity
            copies = panel['shuffles']
            rows.append(field(label+' / shuffled passes at 0.002', copies['met'][pair], copies['done'],
                              kind='control', unit='shuffles'))
            weights = panel['weights'][pair.split('|')[0]]
            # The larger model adds precisely one column last.
            for half in ('all', 'half0', 'half1'):
                w = weights[half]
                if w is not None:
                    rows.append(field(label+' / added weight / '+half, w['w'][-1], w['n_people'],
                                      w['lo'][-1], w['hi'][-1], obs=w['n_rows']))
    return rows, heading


def file_cleaning(unit):
    from tools.week11_diary_reports import finish, summary
    data, receipt = summary(unit)
    name = 'PowerWash Simulator Research Edition, Vuorre and colleagues, CC0 1.0.'
    people, sessions, ratings = data['people'], data['sessions'], data['ratings']
    sample = f'{people:,} distinct players contributed {ratings:,} scheduled mood ratings in {sessions:,} eligible sessions.'
    if unit == 'PSL1-pws-pairs':
        rows, headline = reference_table(data)
        void = all(p['fit']['void'] for p in data['panels'].values())
        finish(unit, receipt, data, rows,
               'Does knowing a player’s earlier cleaning rate improve prediction of mood in another session?',
               'Compare two additions to each base model. The first is the mean of preceding progress rates. The second is the absolute distance of the current rate from that mean.',
               name, sample + f" The initial five-rating screen included {data['people_before']:,} players.",
               'Use the scheduled mood item, the previous interval rates from the same session, and two bases: level, slope and bend, and four free lags with a tail, slope and bend. Hold out sessions within player, resample players 2,000 times and shuffle the added term within session 200 times. The shuffle counts use the phone-game reference gain of 0.002.',
               'Void held-out comparison' if void else 'Descriptive held-out comparison',
               'The operator found insufficient paired support or outcome variance.' if void else data['calibration'],
               'Session conditions and the timing of scheduled prompts can change both progress and mood. The available calibration measures lag weights and supplies no margin for these gains.',
               headline, status='second-source held-out comparison')
        return
    rows = [field('Eligible players', people, people, obs=ratings, kind='support'),
            field('Eligible sessions', sessions, people, obs=ratings, kind='support')]
    if unit == 'CAL4-GEN3-pws':
        headline = 'Within-session signal share used to set simulation noise'
        rows.append(field(headline, data['within_session_signal_fraction'], people, obs=ratings))
        if data.get('margin') is not None:
            headline = 'Calibrated negative-lobe margin'
            rows.append(field(headline, data['margin'], people, unit='invented players per world'))
        for world in data['worlds']:
            label = 'Plant '+str(world['plant'])
            for title, count in [('Worlds meeting the criterion',world['met']),('Void worlds',world['void'])]:
                rows.append(field(label+' / '+title, count/world['worlds'], world['worlds'], kind='control', unit='invented worlds'))
            rows.append(field(label+' / shuffled passes', world['shuffle_met'], world['shuffles'], kind='control', unit='shuffles'))
        if data['worlds']:
            null, smallest = data['worlds'][:2]
            basis = f"The null passed in {null['met']} of {null['worlds']} worlds. The smallest plant passed in {smallest['met']} of {smallest['worlds']}."
        else:
            basis = data['disposition']
        finish(unit, receipt, data, rows, 'Can the cleaning-game schedule detect a planted opposing contribution from earlier progress?',
               'At most one tenth of null worlds and at least half of worlds at the smallest plant should pass. Use the larger of 0.10 and the 95th percentile of the null opposing-weight ratio.',
               name+' The calibration uses the Round 42 invented progress world.', sample,
               'Use the observed counts, response positions, shared players and within-session signal fraction. Shuffle only actual progress intervals within their own session. The dated return identifies the exact simulation script and difference whenever the simulation ran.',
               'source calibration filed' if data.get('margin') is not None else 'calibration supplied no margin',
               basis, data.get('limit','The source signal cannot set a positive finite noise scale.'), headline,
               status='source-matched constructed calibration')
    else:
        cal, _ = summary('CAL4-GEN3-pws')
        from tools import r48_reports as rr
        if 'W11-CAL4-GEN3-pws' not in read(rr.SPECS) or data['margin'] != cal.get('margin'):
            raise ValueError('File the matching calibration before reading the cleaning-game fit')
        fit = data['fit']
        stream = fit['streams'][0]
        for quantity in ('w','w0','tail','lobe','lobe_ratio'):
            iv(rows,'Progress / '+quantity,stream[quantity],people,ratings)
        controls = fit['shuffles']
        rows.append(field('Shuffled progress sequences meeting negative-lobe rule',controls['negative_lobe'][0],
                          controls['n'],kind='control',unit='shuffles'))
        if data.get('margin') is not None:
            rows.append(field('Margin from cleaning-game calibration',data['margin'],people,obs=ratings))
        headline = 'Progress / lobe_ratio' if stream['lobe_ratio']['est'] is not None else 'Eligible players'
        finish(unit,receipt,data,rows,'Does earlier cleaning progress contribute in the opposite direction from the most recent progress?',
               'The immediate weight must be clearly positive and the three older weights must jointly clear the source-calibrated negative margin. More than 20 passes in 200 shuffles voids the reading.',
               name,sample,'Use actual progress per minute over consecutive scheduled prompts. Fit four separate lags and a fading older tail to eligible scheduled mood ratings. The bootstrap resamples players with all their sessions. [Source-matched calibration](W11-CAL4-GEN3-pws.md).',
               data['reading']['verdict'],data['reading']['reason'],data['limit'],headline)


def file_unit(u):
    if u in ('CAL4-GEN3-pws','GEN3-pws-kernel'):
        return file_cleaning(u)
    d,rec=proof(u);v=read(d/'execute_SUMMARY.json');rec['aggregate']=v;rows=[]
    pws=u=='GEN3-pws-bind';cal=u=='CAL4-GEN3-ugm';terms=u.endswith('-terms')
    if pws:
        n=v['people'];head='People with five paired well-being prompts'
        rows=[field(head,v['people_with_five'],n,obs=v['qualified_segments']),field('Scheduled responses with eligible well-being and progress',v['wellbeing_with_rate'],n,obs=v['prompt_rows'])]
        rows += [field(k+' scheduled responses',val,n,obs=v['prompt_rows']) for k,val in v['six_types'].items()]
        q='Does PowerWash supply scheduled mood ratings beside within-session progress?';pred='Only a scheduled well-being response with a comparable prior progress reading in the same session qualifies.';how='Bind all six prompt types, the server receipt clock and the within-job progression field. Break the sequence at an ambiguous interval, job change, progress reversal or session restart.';verdict='source binding filed';basis=v['decision'];lim=v['limit'];src='PowerWash Simulator Research Edition, Vuorre and colleagues (2023), CC0 1.0.';sample=f'{n:,} people with scheduled prompt records; eligibility is reported separately.'
    elif cal:
        n=v['people'];head='Calibrated negative-lobe margin'
        rows.extend([field(head,v['margin'],n,unit='invented responders per world'),field('Real within-play signal fraction used to set noise',v['measured_within_play_signal_fraction'],n,obs=n*v['trials']),field('Simulation noise standard deviation',v['noise'],n,unit='invented responders per world')])
        for w in v['worlds']:
            des='Plant '+str(w['plant'])
            rows.extend([field(des+' / worlds meeting criterion',w['met']/w['worlds'],n,kind='control',obs=w['worlds'],unit='invented responders per world'),field(des+' / worlds void',w['void'],n,kind='control',obs=w['worlds'],unit='invented responders per world'),field(des+' / shuffled passes',w['shuffle_met'],n,kind='control',obs=w['shuffles'],unit='invented responders per world')])
        q='Can the offers-game kernel detect a planted older-offer effect?';pred='False positives at most 0.10 and at least 0.50 recovery at the smallest plant. Use the greater of 0.10 and the null 95th percentile.';how='Use the supplied every-trial world at the original responder count, trial length and observed current-offer signal share. Run the four registered plants with their original seeds.';verdict='source calibration filed';basis='The no-plant world met in '+str(v['worlds'][0]['met'])+' of 100 simulations and the smallest plant met in '+str(v['worlds'][1]['met'])+' of 100. The margin and shuffle counts are shown in the table.';lim=v['limit'];src='Round 42 every-trial made world matched to Heffner, Son and FeldmanHall Study 1.';sample=f'{n} invented responders in each world, {v["trials"]} trials per responder. The real source contributes only its shape and noise setting.'
    else:
        n=v['people'];q='Do older offers affect felt valence beyond the current offer?';src='Heffner, Son and FeldmanHall (2021), Study 1, responder-role records as bound for UGM1.';sample=f'{n} responders, {v["trials"]} trials before the first gap.';lim='Responders rated how they felt after each computer offer. Each responder played one sequence.'
        if terms:
            head='Responders present in both play halves';rows=[field(head,v['paired_people'],n,kind='support',obs=v['trials'])];pred='Use the GEN1 training-fold rate and compare held-out level, slope and bend terms.';how='Test the registered gain operator on the one-play-per-responder split. Check eligibility before assigning a selected rate or a weight.';verdict='void due to unpaired plays';basis=v['decision']
        else:
            pred='Test the signed weight of older offers at the source-matched margin, with passing within-play shuffles.';how='Time starts at the first trial. Estimate four free lag weights and the older tail, with 2,000 whole-responder bootstrap draws and 200 shuffles. The primary and expectation-adjusted streams are fitted separately.'
            head='offer / lobe_ratio';verdict=v['panels']['offer']['reading']['verdict'];basis='Actual offer: '+verdict+'. Expectation-adjusted stream: '+v['panels']['offer_minus_expected']['reading']['verdict']+'. See CAL4-GEN3-ugm for sensitivity.'
            for k,z in v['panels'].items():
                fit=z['fit'];s=fit['streams'][0]
                for key in ('w','w0','tail','lobe','lobe_ratio','shape'):iv(rows,k+' / '+key,s[key],n,v['trials'])
                rows.append(field(k+' / negative-lobe shuffle passes',fit['shuffles']['negative_lobe'][0],n,kind='control',obs=fit['shuffles']['n']))
            rows.append(field('Calibrated older-offer margin',v['margin'],n,kind='control'))
            for w in v['shape_rates']:
                rows.append(field('Calibration pass fraction, plant '+str(w['plant']),w['met']/w['worlds'],w['worlds'],kind='control',unit='invented worlds'))
            null,small=v['shape_rates'][:2]
            basis+=f" The actual-offer calibration passed in {null['met']} of {null['worlds']} no-plant worlds and {small['met']} of {small['worlds']} at the smallest plant. The companion uses the offer minus the responder's expectation."
    register(u,rows,rec,dict(question=q,prediction=pred,source=src,sample=sample,method=how,verdict=verdict,basis=basis,limit=lim,withheld='Only group summaries are filed. Participant keys and trial histories are absent. The closest actual-offer comparison is UGM1; the phone-game precedent is Rutledge et al. (2014).',headline=head,status='registered aggregate return'))
