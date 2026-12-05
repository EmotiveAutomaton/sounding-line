"""Report the registered sensitivity, half-sample and shuffle checks on their own scales."""
from runners.stage14.common import read
from tools import week9_round40_reports as base
from tools.week9_round40_fit_reports import interval
from tools.week9_round40_fit_reports import phone as personal_settings


def supported(unit):
    return unit.startswith(('SEN1-INV1-', 'HLF1-SPD', 'HLF1-INV1-', 'NUL10-INV2-', 'NUL10-INV1-', 'NUL10-SPD1-', 'NUL10-SPD2-', 'NUL10-INV3-', 'NUL10-INV4-', 'SET9-HLF1-', 'SET9-NUL10-', 'SET4-NUL10-', 'SET5-NUL10-', 'SET2-HLF1-', 'SET2-NUL10-')) or unit=='NUL10-SPD4-within-rater'


def joint(decisions):
    comparisons = [decisions[k]['verdict'] for k in ('d_beats_b','d_beats_c','d_beats_e')]
    return 'met' if comparisons==['met']*3 else ('missed' if 'missed' in comparisons else 'undecided')


def phone(unit,z):
    counts, result = z['counts'],z['readings']
    people,ratings=counts['n_players_used'],counts['n_heldout_ratings']
    reference=read(base.gear.ROOT/'INV1-forms/execute_SUMMARY.json')['readings']['registered_joint']
    rule=('Add the midpoint between every two grid values and hold out the final play.'
          if unit.endswith('fine') else 'Hold out repeat play '+unit[-1]+' and train on earlier plays only.')
    rows=[interval(k,v,people,observations=ratings) for k,v in result.get('decisions',{}).items()]
    verdict=joint(result['decisions']) if rows else 'unsupported'
    for k in ('g0','w_CR','w_EV','w_RPE'):
        if k in result.get('base',{}):
            rows.append(base.cell(k,result['base'][k],people,'people'))
    return rows,dict(question='Does the distance-weighted form still beat all three other carry forms under this setting?',
        prediction='The original prediction requires three positive lower interval bounds. The sensitivity check has no separate prediction.',
        source='Rutledge et al., Great Brain Experiment, original repeat-play archive.',
        sample=f'{people:,} players and {ratings:,} held-out ratings.',
        method=rule+' Retain the published reward histories and resample whole players 2,000 times.',
        verdict=verdict,basis=f'The joint result was {verdict}. The registered parent was {reference}.',
        limit='Players who return for later plays are a selected group. Each check changes just one setting.',
        headline='d_beats_b')


def split(unit,z):
    card=unit.split('-')[1]
    r=z['readings'];half=int(unit[-1])
    model=r['night'] if card=='SPD1' else r['model']
    n=model['people']; obs=model['occasions']; start=f'SHA-256 half {half}, {n} raters and {obs} eligible decisions.'
    q={'SPD1':'Does attraction predict an initial yes more strongly than shared interests in this half?',
       'SPD2':'Does neighbourhood income predict an initial yes at least as strongly as consensus intelligence in this half?',
       'SPD4':'Does interest similarity predict an initial yes in this half?'}[card]
    method={'SPD1':'Compare the two standardized ratings within rater and count both later-date response categories.',
            'SPD2':'Retain all partner information, hold career categories fixed and restrict choices to the selected raters.',
            'SPD4':'Fit interest similarity, the ambition gap and their product within rater.'}[card]
    rows=[interval(term,v,n,observations=obs) for term,v in model.get('terms',{}).items()]
    target='first minus second' if card!='SPD4' else 'int_corr'
    for k in ('valid_draws','requested_draws'):
        rows.append(base.cell(k,model[k],n,'people',observations=obs,reading='support'))
    if 'first_minus_second' in model:
        rows.append(interval('first minus second',model['first_minus_second'],n,observations=obs))
    if card=='SPD1':
        supp=r['followup_support'];size=supp['eligible_yes']+supp['eligible_no']
        for k in ('eligible_yes','eligible_no'):
            rows.append(base.cell(k,supp[k],size,'people',reading='support'))
    value=model.get('terms',{}).get('int_corr') if card=='SPD4' else model.get('first_minus_second')
    if value is None:
        verdict='unsupported'
        basis=f"Only {model['valid_draws']} of {model['requested_draws']} required resamples fitted. No interval or verdict is available."
        target='valid_draws'
    else:
        verdict='met' if value['lo']>0 else ('missed' if value['hi']<0 else 'undecided')
        basis=f"The primary contrast was {value['estimate']:.4f} [{value['lo']:.4f}, {value['hi']:.4f}]."
    if card=='SPD1':
        basis+=f" The follow-up had {supp['eligible_yes']} eligible yes and {supp['eligible_no']} eligible no responses. The later-date comparison is unsupported."
    return rows,dict(question=q,prediction='Evaluate the original registered direction within each half. The split has no independent prediction.',
        source='Columbia keyed speed-dating release and provider questionnaire, Fisman et al.',sample=start,
        method=method+' Use the parity of the first SHA-256 byte of the rater ID, with 2,000 whole-rater draws.',
        verdict=verdict,basis=basis,limit='Halving the roster widens intervals. Losing a verdict in one half does not establish a difference between halves.',
        headline=target)


def shuffle(unit,z):
    c,r=z['counts'],z['readings']
    spd4=unit=='NUL10-SPD4-within-rater'
    dating=unit.startswith('NUL10-SPD') or unit=='SET9-NUL10-within-rater'
    game=unit.startswith(('NUL10-INV1-','SET4-NUL10-','SET2-NUL10-'))
    prompt='prompts' in c
    draws=c['shuffles'] if spd4 else c['draws']
    records=({'interest similarity':dict(parent=r['original'],by_verdict=r['shuffle_decisions'],
                 same_as_parent=r['shuffle_decisions'].get(r['original'],0))} if spd4 else r.get('comparisons',{}))
    if game and unit=='NUL10-INV1-forms-within-player':
        records={arm+' / '+key:data for arm,comparisons in r.items() for key,data in comparisons.items()}
    rows=[]
    for key,a in records.items():
        counts=a['by_verdict']
        if sum(counts.values())!=draws or a['same_as_parent']!=counts.get(a['parent'],0):
            raise ValueError('Shuffle count mismatch for '+key)
        rows.append(base.cell(key+' / same as original '+a['parent'],a['same_as_parent'],draws,'shuffles'))
        for decision in sorted(set(counts)|{'met','missed','undecided'}):
            rows.append(base.cell(key+' / '+decision,counts.get(decision,0),draws,'shuffles'))
    if dating:
        roster=f"{c['people']} raters, {c['occasions']} decisions."
    elif unit.startswith('SET5-NUL10-'):
        roster=f"{c['people']:,} people and {c['occasions']:,} valid occasions before item-specific exclusions."
    elif game:
        roster=f"{c['people']:,} repeat players and {c['plays']:,} plays."
    else:
        roster=f"{c['people']} people, {c['days']} person-days in this panel."
        if prompt:
            roster+=f" The original clock retained {c['prompts']:,} answered prompts."
    info=dict(question='How often does a within-person shuffle give the original verdict?',
        prediction='No direction was registered for the shuffle reference.',
        source=('Columbia original keyed speed-dating release, Fisman et al.' if dating else
                'Rutledge et al., Great Brain Experiment, original repeat-play archive.' if game else
                'openESM member '+unit.split('-')[2]+' and its original item dictionary.'),
        sample=roster,method=('Shuffle choices within rater and repeat the original fit.' if dating else
             'Shuffle observed mood ratings within player, keeping play membership, the reward sequence and all rating positions fixed. Refit with and without the published reward histories.' if game else
             'Shuffle observed feelings within each person across answered prompts. Preserve each missing response and the full original prompt clock.' if prompt else
             'Shuffle observed daily outcomes within each person, leaving missing days fixed. Repeat the original operator with its original uncertainty calculation.'),
        verdict='descriptive shuffle control' if rows else 'unsupported',
        basis=(f'{draws} shuffles for each of {len(records)} comparisons. The table counts each decision and repeats of the original decision.' if rows else r['disposition']),
        limit='Shuffling preserves each person’s levels and removes the original ordering or pairing. These counts do not establish why the original verdict arose.')
    if unit.startswith('SET2-NUL10-'):
        panels=c['panels']
        info['sample']=' '.join(f"{k.replace('_',' ')}: {v['people']:,} players and {v['plays']:,} plays." for k,v in panels.items())
        info['method']='Shuffle ratings within each player in the held-out first-play panel and separately within each repeat player across their eligible plays. Use the same repeat-play shuffle for the four-or-more subset. Keep reward histories, rating positions, within-play and between-play splits, and each original comparison fixed.'
        info['limit']='The first-play and repeat-play samples overlap. The four-or-more sample is a subset of the repeat players. The decision frequencies are descriptive and the game lasts minutes.'
        return rows,info
    if unit.startswith('SET5-NUL10-'):
        m=c['diary']
        info.update(source=('Neubauer et al., Study 2, CC BY 4.0.' if m=='ewhvs' else
                            'openESM member '+m+' and its original ratings dictionary.'),
                    method='Shuffle joint feeling ratings within person and within the original outcome and predictor availability patterns. Hold the day split and predictors fixed and repeat the original floor and count rules.',
                    limit='Feelings and needs were reported together. Shuffling preserves personal rating levels and removes the original pairing with the need ratings.')
        if not draws:
            rows.append(base.cell('People with valid occasions',c['people'],c['people'],'people',
                                  observations=c['occasions'],reading='support'))
            info['headline']=rows[0]['quantity']
        return rows,info
    if unit.endswith('-support-replay') and unit.startswith('NUL10-INV3-'):
        reasons=r['original_support']
        accepted={'no five-occasion roster','no roster with 5 complete occasions'}
        if (draws or records or not z['control']['original_reproduced']
                or set(reasons)!={'int_enthusiastic','occup_enthusiastic'}
                or not set(reasons.values())<=accepted):
            raise ValueError('Support replay differs from the registered no-roster result')
        for item in sorted(reasons):
            rows.append(base.cell(item+' / people with five complete occasions',0,c['people'],
                                  'people examined',observations=c['prompts'],reading='support'))
        info.update(headline=rows[0]['quantity'],verdict='unsupported',
                    basis='Zero people had five occasions jointly rating sadness, fun and either enthusiasm item. Zero shuffles ran.',
                    method='Repeat the original complete-item and five-occasion support checks on both enthusiasm branches.',
                    limit='The questionnaire routed the items to different prompts. These data cannot estimate the requested contrast.')
        return rows,info
    if unit.startswith('SET4-NUL10-'):
        info['method']='Shuffle observed mood within each player. Keep the original reward histories and trial order. Repeat the comparisons of the three models and of the personal second-difference weight.'
    if unit.startswith('NUL10-INV3-'):
        info['method']='Shuffle pairs of pleasant ratings jointly within person and response pattern, holding sadness and missing positions fixed. Repeat the original two-item comparison.'
    elif unit.startswith('NUL10-INV4-'):
        info['method']='Shuffle each observed feeling within person at its original answered positions. Repeat the original overnight comparison.'
    if unit=='NUL10-INV1-forms-within-player':
        joint_result=records['with_base / registered_joint']
        info['headline']='with_base / registered_joint / same as original '+joint_result['parent']
        info['basis']+=f" The joint decision with the published base matched the original in {joint_result['same_as_parent']} of {draws} shuffles."
    return rows,info


def phone_half(unit,z):
    c,r=z['counts'],z['readings']
    if '-own-' in unit:
        rows,details=personal_settings('INV1-own',z)
    else:
        rows=[interval(key,v,c['people']) for key,v in r['decisions'].items()]
        verdict=joint(r['decisions'])
        if verdict!=r['registered_joint']:
            raise ValueError('Joint decision differs from its three registered contrasts')
        details=dict(question='Does distance weighting outperform the three other carries in this half of the players?',
                     prediction='With the published reward histories, all three lower interval bounds must exceed zero.',
                     source='Rutledge et al., Great Brain Experiment, original repeat-play archive.',
                     sample=f"{c['people']:,} repeat players and {c['plays']:,} plays.",verdict=verdict,
                     basis='The joint distance-weighting decision was '+verdict+'.',headline='d_beats_b',
                     method='Hold out the last eligible play and compare prediction gains with 2,000 whole-player draws.',
                     limit='The game lasts minutes and the roster contains only returning players.')
    details['method']+=' Use the registered source-player SHA-256 split and the published base.'
    details['limit']+=' Halving the roster widens uncertainty.'
    return rows,details


def dating_settings_half(unit,z):
    counts,fit=z['counts'],z['readings']
    n=counts['people']
    names={'level':'usual yes rate','slope_0':'attractiveness weight',
           'slope_1':'intelligence weight','slope_2':'ambition weight'}
    rows=[]
    for key,name in names.items():
        entry=fit['repeat'][key]
        for label,value,lo,hi in [('corrected repeat','repeat_sb','sb_lo','sb_hi'),
                                  ('raw repeat','r','r_lo','r_hi')]:
            if entry[value] is not None:
                rows.append(base.cell(name+' / '+label,entry[value],entry['n'],'raters',
                                      (entry[lo],entry[hi])))
    decisions=fit['decisions']
    verdict=decisions['level']['verdict']
    weights=', '.join(names[k]+' '+decisions[k]['verdict'] for k in names if k!='level')
    return rows,dict(question='Do a rater’s usual yes rate and attribute weights repeat in this half of the roster?',
        prediction='Only the usual yes rate was predicted to repeat. The registered repeatability threshold is 0.5.',
        source='Columbia speed-dating study, original keyed distribution, Fisman et al.',
        sample=f"Hash half {unit[-1]}, {n} raters, {counts['occasions']:,} dating decisions. Each interval uses its contributing raters.",
        method='Estimate each rater’s usual yes rate and weights for partner attractiveness, intelligence and ambition as judged by the other raters. Compare odd- and even-order dates and report whole-rater intervals.',
        headline='usual yes rate / corrected repeat',verdict=verdict,
        basis='The level prediction was '+verdict+'. The other repeatability decisions were '+weights+'.',
        limit='Each rater met about fifteen partners for four minutes each. Halving the rater roster widens uncertainty.')


def settings_half(unit,summary):
    counts,models=summary['counts'],summary['readings']
    rows=[]
    for label,result in models.items():
        base.values(result,label+' / ',result['counts']['n_heldout'],rows)
    _,limit=base.decision_info('SET2')
    plain=models['repeat_surprise']['decisions']['pooled_vs_group']['verdict']
    standard=models['repeat_standard']['decisions']['pooled_vs_group']['verdict']
    return rows,dict(question='Do personal reward weights improve held-out game ratings in this player half?',
        short='Do personal reward weights improve prediction in this player half?',
        prediction=base.decision_info('SET2')[0],source=base.SOURCE['SET2'],
        sample=f"Source-player hash half {unit[-1]}. {counts['people']:,} returning players and {counts['plays']:,} repeat plays. Each panel keeps its original eligibility.",
        method='Hash the original player identifier before taking a half in each panel. Run the original fits, play and rating splits, registered count gates and whole-player intervals.',
        verdict='registered comparisons by panel',basis=f'Personal slopes versus the group in the repeat-play panel: surprise only {plain}, standard reward predictors {standard}.',
        limit=limit+' The two disjoint halves have less precision than the full sample.',
        headline=rows[0]['quantity'])


def project(unit,z):
    if unit.startswith('SET2-HLF1-'):
        return settings_half(unit,z)
    rows,details=(dating_settings_half(unit,z) if unit.startswith('SET9-HLF1-') else phone(unit,z) if unit.startswith('SEN1-') else phone_half(unit,z)
                  if unit.startswith('HLF1-INV1-') else split(unit,z)
                  if unit.startswith('HLF1-') else shuffle(unit,z))
    if unit.startswith('SET9-HLF1-'):
        details['short']='Does the usual yes rate repeat across dates in this half?'
    elif unit.endswith('-support-replay'):
        details['short']='Did anyone qualify for the paired-item shuffle?'
    elif unit.startswith('SEN1-'):
        details['short']='Does distance weighting still win under the changed game setting?'
    elif unit.startswith('HLF1-INV1-'):
        details['short']='Does the registered game comparison hold in this half?'
    elif unit.startswith('HLF1-'):
        details['short']='Does the registered dating contrast hold in this half?'
    else:
        details['short']='How often does shuffling give the original verdict?'
    return rows,details
