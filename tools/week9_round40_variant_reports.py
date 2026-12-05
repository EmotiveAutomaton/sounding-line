"""File completed Round 40 variants from verified aggregate receipts."""
from collections import Counter
from pathlib import Path

from runners.stage14.common import read
from tools import week9_round40_reports as base
from tools.week9_round40_fit_reports import interval
from tools import week9_round40_robustness_reports as robustness


def supported(card, unit):
    return (robustness.supported(unit) or unit.startswith(('HLF1-INV2-', 'HLF1-INV3-', 'HLF1-INV4-',
                             'SEN1-INV2-', 'SEN1-INV3-', 'SEN1-INV4-'))
            or card in ('INV7','INV6','INV5','SPD4')
            or unit in ('INV1-first','INV1-four','INV1-bands','SPD1-followup-support'))


def details(question, prediction, source, sample, method, verdict, basis, limit):
    return dict(question=question, short=question, prediction=prediction, source=source,
                sample=sample, method=method, verdict=verdict, basis=basis, limit=limit)


def phone_panel(unit, z):
    rows=[]
    statements=[]
    for group, arms in z['readings'].items():
        for name,arm in arms.items():
            if name=='disposition' or 'disposition' in arm:
                statements.append(f'{group}, {name}: no supported comparison.')
                continue
            c=arm['counts']
            label=group+' / '+name
            for key,result in arm['decisions'].items():
                rows.append(interval(label+' / '+key,result,c['n_players_used'],observations=c['n_heldout_ratings']))
            if name=='with_base':
                joint=[arm['decisions'][k]['verdict'] for k in ('d_beats_b','d_beats_c','d_beats_e')]
                verdict='met' if all(v=='met' for v in joint) else ('missed' if 'missed' in joint else 'undecided')
                statements.append(f"{group}: {verdict} ({', '.join(joint)} against b, c and e).")
            for weight in ('g0','w_CR','w_EV','w_RPE'):
                if arm.get('base') and weight in arm['base']:
                    rows.append(base.cell(label+' / '+weight,arm['base'][weight],c['n_players_used'],'people'))
    rule={'INV1-first':'Hold out the first play and fit on later plays.',
          'INV1-four':'Hold out the last play among players with four or more plays.',
          'INV1-bands':'Hold out the last play separately in the five registered play-count bands.'}[unit]
    s=details('Does distance-weighted carry beat the alternatives under this play selection?',
        'With the published base, distance weighting beats each of the three registered alternatives.',
        'Rutledge et al., Great Brain Experiment, original repeat-play release.',
        f"{z['counts']['people']:,} eligible repeat players before the play selection. Each table row gives its contributing players and held-out ratings.",
        rule+' Compare held-out gains with and without the published reward histories, using 2,000 whole-player draws.',
        'registered play selection', ' '.join(statements),
        'Play count selects people who returned to the game. Predicting an earlier play from later plays is a retrospective check.')
    s['headline']=next((r['quantity'] for r in rows if r['quantity'].endswith('with_base / d_beats_b')),None)
    return rows,s


def dating(unit,z):
    c=z['counts']
    src='Columbia keyed speed-dating release and its original questionnaire, Fisman et al.'
    if unit=='SPD1-followup-support':
        n=c['eligible_yes']+c['eligible_no']
        rows=[base.cell('Eligible '+k,c['eligible_'+k],n,'people') for k in ('yes','no')]
        return rows,details('Does the later-date outcome contain both documented answers among eligible respondents?',
            'Both response categories are necessary to estimate a later-date contrast.',src,
            f'{n} eligible respondents supplied a singly coded answer of 1 or 2.',
            'Count one response per eligible rater using the questionnaire key. Exclude every unbound export code.',
            'unsupported','Only one documented response category occurred among eligible raters.',
            'The export provides no binding for its additional code or its missing answers. No later-date effect is estimable.')
    mod=z['readings']['model']
    rows=[interval(k,mod['terms'][k],mod['people'],observations=mod['occasions'],
                   reading='positive' if k=='int_corr' else 'descriptive') for k in ('int_corr','gap','product')]
    t=mod['terms']['int_corr']
    verdict='met' if t['lo']>0 else ('missed' if t['hi']<0 else 'undecided')
    return rows,details('Does interest similarity predict an initial yes after accounting for the ambition gap?',
        'The interest-similarity coefficient is above zero with its interval.',src,
        f"{mod['people']} raters supplied {mod['occasions']} eligible decisions.",
        'Fit interest correlation, the ambition gap and their product within rater. Resample whole raters for the intervals.',
        verdict,f"The interest-similarity coefficient was {t['estimate']:.4f} [{t['lo']:.4f}, {t['hi']:.4f}]. The gap and product are descriptive.",
        'Correlation between two lists of 17 interests is a narrow measure of what two people share.')


def decisions(parent,z):
    r=z['readings']
    if parent=='INV2':
        return {k:v['verdict'] for k,v in r.get('decisions',{}).items()}
    return {item+' / '+k:v['verdict'] for item,arm in r.items() for k,v in arm.get('decisions',{}).items()}


def diary_variant(item,z,diary):
    card,u=item['card'],item['unit']
    parent='INV4' if card=='INV7' else u.split('-')[1]
    rows,sample,state,basis=diary.diary(parent,u,z)
    q=diary.Q[parent]
    if card=='INV7':
        q='Which measured feelings carry across the night beyond ordinary waking decay?'
        return rows,details(q,'Descriptive across the bound items.', 'openESM diary '+z['counts']['member'],
            sample,'For each bound feeling, compare consecutive within-day and overnight prompts under the registered clock rules. Use whole-person intervals.',
            'descriptive overnight inventory',basis,
            'The practical threshold came from a simulated item. Coarser response scales can miss it. The clock measures answered prompts and does not measure sleep.')
    parent_name,=item['needs']
    original=decisions(parent,read(base.gear.ROOT/parent_name/'execute_SUMMARY.json'))
    observed=decisions(parent,z)
    changes=[f'{k} ({original.get(k,"unsupported")} to {observed.get(k,"unsupported")})'
             for k in sorted(original.keys() | observed.keys()) if original.get(k)!=observed.get(k)]
    compare=f'{len(changes)} decision changes against {parent_name}'
    if changes: compare+=': '+', '.join(changes)
    if not original and not observed: compare+='; neither roster supplied a supported comparison'
    suffix=u.rsplit('-',1)[-1]
    setting={'quarter':'hold out one quarter of days','half':'hold out half of days',
             'days28':'require 28 days','10occasions':'require ten complete occasions',
             '10nights':'require ten nights','6nights':'require six nights',
             'half0':'use even hash parity','half1':'use odd hash parity'}[suffix]
    method='Repeat the parent analysis with one change: '+setting+'. Retain the original decision bars and resample whole people.'
    if card=='HLF1':
        other=u[:-1]+str(1-int(u[-1]))
        otherdir=base.gear.ROOT/other
        if (otherdir/'COMPLETE.json').is_file():
            from runners.stage14.common import filehash
            terminal=read(otherdir/'COMPLETE.json')
            assert terminal['verified'] and terminal['results']['execute_SUMMARY.json']==filehash(otherdir/'execute_SUMMARY.json')
            twin=decisions(parent,read(otherdir/'execute_SUMMARY.json'))
            diff=[k for k in sorted(observed.keys()|twin.keys()) if observed.get(k)!=twin.get(k)]
            compare+='; the two halves differ on '+(', '.join(diff) if diff else 'no supported decision')
    return rows,details(q,'A sensitivity check retains its parent’s registered direction.',
        'openESM diary '+z['counts']['member'],sample,method,'descriptive robustness check',basis+' '+compare+'.',
        diary.LIMIT[parent]+' Smaller rosters give wider intervals. These checks do not change the primary verdict.')


def shelf(z):
    c=z['counts'];r=z['readings'];groups=Counter(r['dispositions']);n=c['pairs']
    assert sum(groups.values())==len(r['pairs'])==n
    supported=n-groups['unsupported']
    totals={'tested pairs':supported,'total beats mirror':groups['total only']+groups['both'],
            'adapting beats mirror':groups['adapting only']+groups['both'],
            'both':groups['both'],'neither':groups['neither'],'unsupported':groups['unsupported']}
    rows=[base.cell(k,v,n,'registered pairs') for k,v in totals.items()]
    for pair,v in r['pairs'].items():
        if 'group' in v:
            for k in ('total_gain','adapting_gain'):
                rows.append(interval(pair+' / '+k,v[k],v['people'],key='est'))
    return rows,details('How often does either diary form beat its future mirror across the registered pairs?',
        'Descriptive counts across the full retained SET10 roster.','openESM diary '+c['member'],
        f"{n} registered pairs and {c['people']} people before each pair's eligibility checks.",
        'Average repeated prompts within day. Require 14 distinct days and compare the two carry forms to their literal future mirrors on held-out days, with whole-person intervals.',
        'descriptive shelf',f"{supported} supported pairs. Running total only {groups['total only']}, adapting only {groups['adapting only']}, both {groups['both']}, neither {groups['neither']}.",
        'Many comparisons share people, prompts and feelings. Chance can produce positive intervals across this roster.')


def pleasant_pairs(z):
    c = z['counts']
    pairs = z['readings']['pairs']
    totals = Counter(pair['state'] for pair in pairs.values())
    if sum(totals.values()) != c['possible_pairs'] or set(totals) - {'alike', 'differ', 'could not say'}:
        raise ValueError('Invalid diary pair counts')
    rows = [base.cell('Pairs / ' + k, totals[k], len(pairs), 'item pairs')
            for k in ('alike', 'differ', 'could not say')]
    rows.append(base.cell('Pairs with an estimable interval', c['estimated_pairs'], len(pairs), 'item pairs'))
    for pair, entry in pairs.items():
        table = entry['table']
        if table is None:
            reason = entry.get('reason', 'No person with five common occasions')
            rows.append(base.cell(pair + ' / ' + reason + ' / could not say', 1, 1, 'item pair', reading='support'))
            continue
        people = table['counts']['n_people']
        if all(table.get(key) is not None for key in ('d', 'd_lo', 'd_hi')):
            rows.append(base.cell(pair + ' / slope difference / ' + entry['state'], table['d'], people, 'people',
                                  (table['d_lo'], table['d_hi']), observations=table['counts']['n_occ'],
                                  reading='descriptive'))
        for key, label in (('slope_a', 'first item slope'), ('slope_b', 'second item slope')):
            if all(table.get(k) is not None for k in (key, key + '_lo', key + '_hi')):
                rows.append(base.cell(pair + ' / ' + label, table[key], people, 'people',
                                      (table[key + '_lo'], table[key + '_hi']),
                                      observations=table['counts']['n_occ']))
        for key in ('floor_a', 'ceil_a', 'floor_b', 'ceil_b'):
            if table.get(key) is not None:
                rows.append(base.cell(pair + ' / ' + key, table[key], people, 'people',
                                      observations=table['counts']['n_occ']))
    scope = {'0056': 'The sadness item applies after an interaction. Activity-only prompts give no contrast, and the satisfaction sliders have no verified numeric endpoints.',
             '0057': 'The sadness item applies after an interaction. Activity-only prompts give no contrast, and the satisfaction sliders have no verified numeric endpoints.',
             '0060': 'The sadness item describes often feeling sad. The two negatively phrased positive-affect items are reverse-scored. Differences can reflect item wording.',
             '0062': 'This comparison uses the daily reports.',
             '0072': 'This comparison uses the parent’s ratings of their own feelings.'}.get(c['member'], '')
    return rows, details('How often do two pleasant feelings change alike with sadness?',
        'No direction was registered.', 'openESM ' + c['member'] + ', released ratings and item dictionary.',
        f"{c['people']:,} people and {c['occasions']:,} dated occasions before pair-specific exclusions.",
        'Compare every unordered pair of positive-affect items on common occasions. Require five complete occasions per person and use 2,000 whole-person draws. Count a pair as different only when its entire interval is at or beyond one side of the registered 0.03 equivalence margin.',
        'descriptive item comparison', f"{totals['alike']} pairs fell alike, {totals['differ']} differed, and {totals['could not say']} were undecided.",
        ('Items were answered together. Multiple pairs share the same items and people. ' + scope).strip())


def project(item,z,diary):
    u,card=item['unit'],item['card']
    if robustness.supported(u):return robustness.project(u,z)
    if card=='INV1':return phone_panel(u,z)
    if card in ('SPD4','SPD1'):return dating(u,z)
    if card=='INV5':return shelf(z)
    if card=='INV6':return pleasant_pairs(z)
    return diary_variant(item,z,diary)


def restricted_dating(item):
    """The R56 companion is confined to the private research working directory."""
    import csv
    from io import StringIO
    from runners.stage14.common import filehash, atomic
    from tools.week8_filing import write

    assert item['unit']=='SPD3-research-only'
    d=base.gear.ROOT/item['unit']
    terminal=read(d/'COMPLETE.json')
    cost=read(d/'COST.json')
    assert terminal['verified'] and terminal['review_sha256']==item['review_sha256']
    assert filehash(base.ROOT/item['review'])==item['review_sha256']
    assert cost['reservation_sha256']==filehash(d/'RESERVATION.json')
    assert all(filehash(d/k)==v for k,v in terminal['results'].items())
    z=read(d/'execute_SUMMARY.json')
    assert z['readings']['research_only']
    out=base.STATE/'restricted-research'/item['unit']
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    statements=[]
    for code,g in z['readings']['provider_strata'].items():
        income=g['income']
        for term,result in {**income['terms'],'income minus intelligence':income['first_minus_second']}.items():
            rows.append(interval(code+' / income model / '+term,result,income['people'],observations=income['occasions']))
        for term,result in g['band_terms'].items():
            for key,roster,size in [('r','raters','n_raters'),('p','partners','n_partners')]:
                rows.append(base.cell(code+' / band / '+term+' / '+roster,result['est'],g['band_counts'][size],
                    roster,(result['lo_'+key],result['hi_'+key]),observations=g['band_counts']['n_dates']))
        statements.append('Provider group '+code+' at the registered band checks: '+
                          ', '.join(k+' '+v['verdict'] for k,v in g['band'].items())+'.')
    buf=StringIO(newline='')
    writer=csv.DictWriter(buf,base.reports.FIELDS,lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
    write(out/'table.csv',buf.getvalue())
    write(out/'REPORT.md','\n\n'.join(['# Research-only comparison by provider group',
        '1. Question. How do the income and ambition-band comparisons read within each registered rater group?',
        '2. Prediction. No directional difference between the two groups was registered.',
        '3. Source. Columbia keyed speed-dating release. The table uses the original group codes.',
        '4. Method. Construct the partner lookup before splitting raters. Fit the registered SPD2 and BND1 models in each group.',
        '5. Results. Counts, intervals and coefficient units are in [the research table](table.csv). '+' '.join(statements),
        '6. Reading. Within-group estimates are descriptive. A difference in significance does not estimate a difference between groups.',
        '7. Limit. These are two subgroups of one university student sample.'])+'\n')
    atomic(out/'receipt.json',dict(terminal_sha256=filehash(d/'COMPLETE.json'),cost_sha256=filehash(d/'COST.json'),
        review_sha256=item['review_sha256'],report_sha256=filehash(out/'REPORT.md'),table_sha256=filehash(out/'table.csv')))
