"""Released aggregate tables for the personal settings, dating, diary fits and simulated network."""
import csv
from collections import Counter

from runners.stage14.common import read
from tools import week9_round40_reports as base


def interval(label, result, count, key='estimate', low='lo', high='hi', reading='descriptive', observations=None):
    return base.cell(label,result[key],count,'people',(result[low],result[high]),observations,reading)


def phone(unit, summary):
    readings = summary['readings']
    own = unit == 'INV1-own'
    rows = []
    primary = []
    calibration = read(base.gear.ROOT/'INV0-game/execute_SUMMARY.json')['readings']['recovery']
    recoveries = [r['recovery'] for r in calibration if r['form']=='b_k' and r['setting']=='kappa' and r['plays']>=4]
    for label, panel in readings.items():
        for arm in ('with_base','without_base'):
            if arm not in panel or 'void' in panel[arm]:
                continue
            entry = panel[arm]
            for form, tests in entry.get('comparisons',{}).items():
                for key, estimate in tests.items():
                    name = f'{label} plays / {arm} / {form} / {key}'
                    registered = arm=='with_base' and form=='b' and key=='own_beats_stranger'
                    rows.append(interval(name,estimate,entry['counts']['n_players_used'],
                                         observations=entry['counts']['n_heldout_ratings'],
                                         reading='positive' if registered else 'descriptive'))
                    if registered:
                        primary.append((name,estimate['verdict']))
            for name, test in entry.get('repeats',{}).items():
                item = test['measured']
                n = item['n']
                prefix = f'{label} plays / {arm} / {name} / '
                registered = (name=='kappa' and arm=='without_base') or (name in ('rho','dial') and arm=='with_base')
                rows.append(interval(prefix+'corrected repeat',test['decision'],n,
                                     reading='positive' if registered else 'descriptive'))
                rows.append(interval(prefix+'raw repeat',item,n,'r','r_lo','r_hi'))
                for side in ('shuffle_lo','shuffle_hi'):
                    rows.append(base.cell(prefix+side,item[side],n,'people',reading='control'))
                if registered:
                    primary.append((prefix+'corrected repeat',test['decision']['verdict']))
    c = summary['counts']
    sample = f"{c['people']:,} repeat players and {c['plays']:,} plays. Each row names the frequency band and its contributing players."
    if own:
        question = 'Do personal carry settings predict a last play better than another player’s settings?'
        prediction = 'The personal settings beat another player’s for the simple carry, with the published base.'
        method = 'Hold out the last play in each frequency band. Compare mean squared error for own, group and other-player settings with 2,000 whole-player draws. Positive gains favour the personal settings.'
        limit = 'The game lasts minutes. The update model passed calibration only in the four-or-more band. Its settings can trade off.'
        headline = primary[0][0]
    else:
        question = 'Does the personal update share repeat across plays?'
        prediction = 'The corrected repeat of the update share without the base exceeds its own shuffle band.'
        method = 'Use players with at least four plays. Compare corrected split-half repeats with their shuffled upper limits. Read dial and fading with the base, and the update share without it.'
        limit = f'The update share was weakly recovered even in eligible simulations (mean recovery {min(recoveries):.3f} to {max(recoveries):.3f}). The fitted share and fading rate can trade off.'
        headline = next(k for k,v in primary if 'kappa' in k)
    score = sum(v=='met' for k,v in primary)
    basis = '. '.join(name+' '+verdict for name,verdict in primary)+'.'
    return rows, dict(question=question,short=question,prediction=prediction,
                      source='Rutledge et al., Great Brain Experiment, released repeat-play archive.',
                      sample=sample,method=method,limit=limit,basis=basis,headline=headline,
                      verdict=f'{score} of {len(primary)} registered comparisons met')


def dating(card, summary):
    r = summary['readings']
    rows = []
    follow = base.gear.ROOT/'SPD1-followup-support/execute_SUMMARY.json'
    if card=='SPD1':
        question='Does attraction predict the initial yes, and shared interest predict a later date?'
        prediction='Attraction exceeds shared interests on the night. Shared interests predict later contact after accounting for attraction and match count.'
        method='Fit initial choices within rater using standardized attributes. At follow-up use one response per person with complete match ratings. Resample whole raters 2,000 times.'
        limit='Only returning raters provide follow-up. The provider documents 1 for yes and 2 for no.'
        groups={'night':r['night'],'later':r['later']}
        basis='Attraction exceeded shared interests on the night.'
        kind='first prediction met, follow-up unsupported'
        headline='night / first minus second'
        # The original follow-up estimates are numerical roundoff on a constant outcome.
        # Use the independently checked support count before accepting these coefficients.
        supported=False
        if (follow.parent/'COMPLETE.json').is_file():
            v=read(follow); c=v['counts']
            supported=v['readings']['two_documented_outcomes']
            basis+=f" The valid follow-up had {c['eligible_yes']} yes and {c['eligible_no']} no answers."
            for name in ('eligible_yes','eligible_no','source_other'):
                rows.append(base.cell(name,c[name],summary['counts']['raters'],'source raters',reading='support'))
        if not supported:
            groups.pop('later')
            basis+=' The follow-up fit supplied no interpretable contrast under the provider’s coding.'
        else:
            later=r['later'].get('terms',{}).get('shar')
            kind='night prediction met, follow-up '+('met' if later and later['lo']>0 else 'undecided')
    else:
        question='Does neighbourhood income predict acceptance more strongly than other raters’ intelligence ratings?'
        prediction='The income weight is positive and at least as large as the intelligence weight.'
        method='Predict choices within rater from partner log neighbourhood income and leave-one-rater-out intelligence, both standardized, holding partner career categories fixed. Use 2,000 whole-rater draws.'
        limit='Neighbourhood income describes where a student grew up. It approximates family means and cannot measure standing in the room.'
        groups={'within rater':r['model']}
        diff=r['model'].get('first_minus_second')
        kind='income advantage missed' if diff and diff['hi']<0 else 'could not say'
        basis='The income interval included zero. The intelligence weight exceeded the income weight in the paired comparison.' if kind=='income advantage missed' else 'The paired contrast did not settle the registered prediction.'
        headline='within rater / first minus second'
    for arm, entry in groups.items():
        if 'terms' not in entry:
            basis+=' '+arm+' fit: '+entry.get('status','not identified')+'.'
            continue
        for term,x in [*entry['terms'].items(),('first minus second',entry['first_minus_second'])]:
            rows.append(interval(f'{arm} / {term}',x,entry['people'],observations=entry['occasions']))
    sample=f"The source contained {summary['counts']['rows']:,} decisions from {summary['counts']['raters']} raters. The table gives complete-case counts by fit."
    return rows,dict(question=question,short=question,prediction=prediction,source='Columbia original keyed speed-dating release and provider codebook, Fisman et al.',
                     method=method,limit=limit,sample=sample,basis=basis,verdict=kind,headline=headline)


def settings(summary):
    c=summary['counts']; m=c['diary'];rows=[];scores=Counter();dials=[]
    question='Which personal feeling levels and need weights repeat across diary days?'
    control=summary['control']['bad_feeling_on_shortfall']
    source='Neubauer et al., Study 2 (ewhvs), CC BY 4.0.' if m=='ewhvs' else f'openESM member {m}, original dictionary and qualified ratings.'
    sample=f"{c['people']:,} people and {c['occasions']:,} valid occasions before item-specific exclusions."
    method='Split by day parity and resample whole people. Read settings only where the SET1 count gate passed. Above 20% at the scale floor, score the censored fit. Plain fits in those cells are descriptive.'
    r=summary['readings']
    headline=None
    if 'disposition' in r:
        rows.append(base.cell('People with valid occasions',c['people'],c['people'],'people',observations=c['occasions'],reading='support'))
        basis=f"Only {c['people']} people and {c['occasions']} occasions survived the clock rule. The registered directional control and settings estimate could not be evaluated."
        kind='could not say'
    else:
        for label,entry in r.items():
            if 'plain' not in entry:
                continue
            plain=entry['plain']; n=entry['complete_people']; held=plain['counts']['n_heldout']
            for k,x in plain['repeat'].items():
                if x.get('repeat_sb') is not None:
                    qty=label+' / plain / '+k+' / corrected repeat'
                    rows.append(interval(qty,x,x['n'],'repeat_sb','sb_lo','sb_hi'))
            for k,x in plain['heldout'].items():
                if isinstance(x,dict) and x.get('d') is not None:
                    rows.append(interval(label+' / plain / '+k,x,held,'d','d_lo','d_hi'))
            rows.append(base.cell(label+' / share at scale floor',entry['floor_share'],n,'people'))
            censored=entry.get('censored')
            if censored:
                for k,x in censored['repeat'].items():
                    if x.get('sb') is not None:
                        rows.append(interval(label+' / censored / '+k+' / corrected repeat',x,x['n'],'sb','sb_lo','sb_hi'))
            available=(censored['repeat'] if censored else plain['repeat'])
            for setting in entry['scored_settings']:
                keys=[k for k in available if k.startswith('share_')] if setting=='share' else [('base' if censored else 'level') if setting=='level' else setting]
                for k in keys:
                    x=available.get(k,{})
                    if x.get('sb_lo') is None or x.get('sb_hi') is None:
                        scores['unavailable']+=1
                        continue
                    verdict='met' if x['sb_lo']>=.5 else 'missed' if x['sb_hi']<.5 else 'undecided'
                    scores[verdict]+=1
                    qty=label+(' / censored / ' if censored else ' / plain / ')+k+' / corrected repeat'
                    if not headline:headline=qty
                    if setting=='dial':
                        dials.append(label+' '+verdict+(' at 0.7' if x['sb_lo']>=.7 else ' at 0.5') )
            if not entry['plain_descriptive'] and 'own_group' in plain['decisions']:
                scores['heldout '+plain['decisions']['own_group']['verdict']]+=1
        if control is not None:
            rows.append(base.cell('Bad feeling on need shortfall / positive control',control,c['people'],'source people',reading='control'))
        kind='registered settings by item' if any(k in scores for k in ['met','missed','undecided']) else 'no settings passed the count gate'
        basis='Eligible settings and held-out comparisons: '+(', '.join(f'{n} {k}' for k,n in sorted(scores.items())) or 'none')+'.'
        if dials: basis+=' Dial comparisons: '+', '.join(dials)+'.'
        if headline is None and rows:headline=rows[0]['quantity']
    return rows,dict(question=question,short=question,prediction='At seven days personal weights fail. In the longest diaries the dial and one need share pass.',
                     source=source,sample=sample,method=method,verdict=kind,basis=basis,
                     limit='Needs and feelings were rated together. Multiple occasions share the same day, making the simulation’s day-count calibration optimistic.',
                     headline=headline or rows[0]['quantity'])


def inverted_game(summary):
    counts = summary['counts']
    rows = []
    labels = {'base': 'usual mood', 'dial': 'response to surprise',
              'rho_bad': 'fading of bad surprises', 'rho_good': 'fading of good surprises'}
    primary = {}
    for panel, fit in summary['readings'].items():
        plays, _, model = panel.split('_')
        roster = counts['after_' + plays]
        people, ratings = roster['people'], roster['ratings']
        prefix = f'{plays} plays / {model} / '
        rows.append(base.cell(prefix + 'share of ratings at the floor', fit['floor'], people,
                              'people', observations=ratings))
        rows.append(base.cell(prefix + 'mean effective sample size', fit['mean_ess'], people, 'people'))
        for setting, label in labels.items():
            rep = fit['repeat'][setting]
            admitted = setting in fit['eligible_verdicts']
            verdict = fit['checks'][setting]['verdict']
            role = 'registered' if admitted else 'descriptive'
            name = prefix + label + ' / '
            rows.append(base.cell(name + 'mean posterior to prior width', fit['narrowing'][setting],
                                  people, 'people', observations=ratings))
            rows.append(base.cell(name + 'share whose setting remains uncertain', fit['cannot_tell_share'][setting],
                                  people, 'people', observations=ratings))
            if rep['sb'] is None:
                rows.append(base.cell(name + 'people with an odd and an even play', rep['n'],
                                      people, 'people', reading='support'))
                continue
            rows.append(interval(name + 'uncorrected repeat', rep, rep['n'], 'r', 'r_lo', 'r_hi'))
            quantity = name + role + ' corrected repeat / ' + verdict
            rows.append(interval(quantity, rep, rep['n'], 'sb', 'sb_lo', 'sb_hi'))
            if admitted:
                primary[plays, setting] = (quantity, verdict)
    if set(primary) != {('2', 'base'), ('4', 'base'), ('4', 'dial')}:
        raise ValueError('Unexpected set of eligible game comparisons')
    source = 'Rutledge et al., Great Brain Experiment, original repeat-play archive.'
    sample = '; '.join(f"{counts['after_' + str(k)]['people']:,} players with the first {k} complete"
                       for k in (1, 2, 4)) + '.'
    question = 'Which personal mood settings repeat after one, two and four phone-game plays?'
    decisions = ', '.join(f"{k} plays, {labels[s]} {v}" for (k, s), (_, v) in sorted(primary.items()))
    return rows, dict(question=question, short=question, source=source, sample=sample,
        prediction='Usual mood and response to surprise pass. Both fading rates are predicted to fail their descriptive comparisons.',
        method='Use each player’s first consecutive plays, split odd from even plays and resample whole players 2,000 times. Compare the corrected repeat interval with 0.7 for usual mood and 0.5 for response at four plays. Mean posterior width must fall below 0.8 of prior width. Fading rates are descriptive at all counts. One play supplies no between-play repeat.',
        verdict='registered settings: ' + decisions, basis='The table gives the repeat intervals, mean narrowing and uncertain-player shares at each play count. The fading-rate comparisons use 0.7 and carry no individual interpretation.',
        limit='Both attempts to reproduce the inverted model calibration missed. The actual-source rerun is checked separately. Returning players are selected, the game lasts minutes and rating-scale stretch can resemble a larger response to surprise.',
        headline=primary['4', 'dial'][0])


def friendship(directory,summary):
    rows=[]
    with (directory/'friend-worlds.tsv').open(encoding='utf8',newline='') as stream:
        for entry in csv.DictReader(stream,delimiter='\t'):
            label=f"{entry['world']}, {entry['n_people']} nodes, grouping {entry['groups_passed']}"
            for key,value in entry.items():
                if key not in ('world','n_people','groups_passed','N_REP'):
                    rows.append(base.cell(label+' / '+key,float(value),int(entry['N_REP']),'constructed worlds'))
    q='Can the registered friendship comparison recover its planted network patterns?'
    return rows,dict(question=q,short=q,prediction='This rehearsal checks the supplied world frequencies. The friendship prediction on people awaits an admitted network.',
        source='Round 40 friendship simulator and supplied reference, no participant data.',
        sample=f"{summary['counts']['cells']} simulated conditions and {summary['counts']['worlds']} worlds.",
        method='Rebuild the supplied network worlds and compare decision frequencies in each condition with the reference.',
        verdict='constructed reference matched' if summary['readings']['scenario_verdict_shares_match'] else 'constructed reference differed',
        basis='The decision frequencies were compared separately for every registered simulation condition.',
        limit='Grouping and network structure can produce apparent likeness. Simulated frequencies cannot establish likeness in human friendships.',headline=rows[0]['quantity'])


def project(unit,card,directory,summary):
    if card=='INV1':return phone(unit,summary)
    if card in ('SPD1','SPD2'):return dating(card,summary)
    if card=='SET5':return settings(summary)
    if card=='SET3':return inverted_game(summary)
    if card=='KIN1':return friendship(directory,summary)
    raise ValueError('Unknown result projection')
