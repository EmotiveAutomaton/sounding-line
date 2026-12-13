"""Report the registered Round 42 diary and time-use comparisons from verified terminals."""
from tools.week11_reports import field, iv, proof, read, register
from runners.drive.cards import week11_bundle as bundle


def summary(unit):
    directory, receipt = proof(unit)
    return read(directory/'execute_SUMMARY.json'), receipt


def finish(unit, receipt, data, rows, question, prediction, source, sample, method,
           verdict, basis, limit, headline, *, status='registered aggregate return'):
    if headline not in {r['quantity'] for r in rows}:
        raise ValueError('Missing registered headline for '+unit)
    receipt['aggregate'] = data
    if unit.startswith(('HLF3-GEN2-K6-','NUL12-GEN2-K6-')):
        source += ' Rutledge et al. (2014) fitted fading sums on this phone game. The Round 42 literature review also identified a ten-error supplementary model on a different task in Blain and Rutledge (2020). The review did not recover its individual lag estimates.'
    elif unit.startswith('SEN3-TRC1-'):
        source += ' The Round 42 review of Anglim et al. (2020) identified associations between personality traits and well-being scales. It did not recover the trait-by-scale table needed for a direct numerical comparison with this diary.'
    elif unit in ('SEN3-MNP2-second-episode','MNP2-rochester'):
        source += ' Rothrauff and Cooney (2008) studied generativity and well-being in MIDUS. The Round 42 review found that their model combined well-being indicators into one factor. It provides no mastery-by-generativity estimate for purpose.'
    elif unit == 'RGE1-forgiving-0060':
        source += ' McCullough et al. (2014) repeatedly measured forgiveness after a particular transgression and measured anger at the follow-up visit. The Round 42 review found no daily anger trajectory in that study.'
    register(unit, rows, receipt, dict(
        question=question, prediction=prediction, source=source, sample=sample, method=method,
        verdict=verdict, basis=basis, limit=limit, headline=headline, status=status,
        withheld='The released table contains group summaries. The dated record preserves the '
                 'operator output, including unavailable estimates.'))


def rate_row(label, passes, total):
    return field(label, passes/total, total, kind='control', unit='invented worlds')


def set5s(unit='SET5S-0057', attempt=None):
    # Register the logical study once. Its measured cost includes every interrupted attempt.
    from tools.week11_reports import RAW, filehash
    directory, receipt = proof(unit, attempt)
    terminal = read(directory/'COMPLETE.json')
    if terminal['unit'] != directory.name or terminal['review_sha256'] != filehash(directory/'LOCAL_REVIEW.json'):
        raise ValueError('Final shuffle review differs')
    data = read(directory/'execute_SUMMARY.json')
    charges = {}
    for reservation in RAW.glob('SET5S-0057*/RESERVATION.json'):
        folder = reservation.parent
        cost = read(folder/'COST.json')
        if cost['reservation_sha256'] != filehash(reservation) or read(reservation)['card'] != 'SET5S':
            raise ValueError('Mismatched shuffle charge')
        if folder != directory and not (folder/'FAILED.json').is_file():
            raise ValueError('Unsettled or duplicate shuffle run')
        charges[folder.name] = cost['charged_cpu_seconds']
    receipt['attempt_costs_cpu_seconds'] = charges
    receipt['cost_cpu_seconds'] = sum(charges.values())
    counts = data['counts']
    draws = counts['draws']
    rows = []
    comparisons = data['readings']['comparisons']
    for label, item in sorted(comparisons.items()):
        rows.append(field(label+' / same as original '+item['parent'], item['same_as_parent'], draws,
                          kind='control', unit='shuffles'))
        for verdict, number in sorted(item['by_verdict'].items()):
            rows.append(field(label+' / classified '+verdict, number, draws, kind='control', unit='shuffles'))
    rows.append(field('Measured CPU-seconds across attempts',receipt['cost_cpu_seconds'],len(charges),kind='support',unit='attempts'))
    names = {'int_angry':'anger', 'int_ashamed':'shame', 'int_proud':'pride', 'int_sad':'sadness'}
    sentences = []
    for label, item in comparisons.items():
        feeling = label.split(' / ')[0].split('/')[-1]
        sentences.append(f'For {names.get(feeling, feeling)}, {item["same_as_parent"]} of {draws} shuffles reproduced the original decision.')
    basis = ' '.join(sentences) if sentences else 'No eligible original comparison.'
    finish(unit,receipt,data,rows,'How often does shuffling the timing of feelings reproduce the original diary decision?',
           'Count each original SET5 decision and how often it recurs in 200 registered within-person shuffles.',
           'OpenESM 0057 and its original ratings dictionary. [Week 9 parent fit](W9-SET5-fits-0057.md).',
           f"{counts['people']:,} people and {counts['occasions']:,} valid occasions in the original roster.",
           'Shuffle complete feeling vectors within person and matching item-availability pattern. Keep the need ratings, day split, floor handling, original thresholds and seeds. Reproduce the original conclusions before the first shuffle.',
           'descriptive shuffle control' if draws else 'original comparison unavailable',
           basis,
           'Personal response distributions and same-prompt relationships among feelings survive the shuffle. Reproducing a decision under this control limits what its timing can establish.',
           rows[0]['quantity'],status='within-person shuffle control')


def full_replay(unit):
    data,receipt=summary(unit)
    rows=[field('Made-world scripts completed',data['scripts']-data['failed'],data['scripts'],
                kind='support',unit='scripts')]
    for name in ('identical','within_one_run','different'):
        rows.append(field(name.replace('_',' ')+' tables',data[name],len(data['tables']),kind='control',unit='tables'))
    for t in data['tables']:
        rows.append(field(t['table']+' / '+t['reading'],1,1,kind='control',unit='table'))
    finish(unit,receipt,data,rows,'Do the nine supplied made worlds reproduce their reference tables here?',
           'Use the comparator and tolerance supplied in the Round 42 bundle for each table.',
           'Round 42 model code, constructed data and supplied reference tables.',
           f"{data['scripts']} original scripts produced {len(data['tables'])} tables.",
           'Run the unmodified bundle comparator with --all on the workstation. It runs the scripts in scratch directories. The dated record retains the comparator’s line and elapsed time for each table.',
           'registered replay completed',
           f"{data['identical']} tables were identical, {data['within_one_run']} were within one run, and {data['different']} differed.",
           'Reproduction concerns the numerical implementation of these made worlds. Every empirical study has its own source and calibration.',
           'Made-world scripts completed',status='invented replay')


def shorter_memory_control(unit):
    data, receipt = summary(unit)
    parent, parent_receipt = summary(data['parent'])
    receipt['primary_terminal_sha256'] = parent_receipt['terminal_sha256']
    halves = unit.startswith('HLF3-')
    rows, readings = [], []
    for label, panel in sorted(data['panels'].items()):
        fit = panel['fit']
        stream = fit['streams'][data['stream']]
        n, obs = fit['n_people'], fit['n_rows']
        for key, name in [('shape','memory shape'),('w0','immediate reward prediction-error weight')]:
            iv(rows,label+' / '+name,stream[key],n,obs)
        sh = fit['shuffles']
        hits = sh[data['kind']][data['stream']]
        rows.append(field(label+' / shorter-memory margin',.20,n,kind='control'))
        rows.append(field(label+' / shorter-memory shuffle passes',hits,sh['n'],kind='control',unit='shuffles'))
        readings.append(f"The {label} reading was {panel['reading']['verdict']}, with {hits} of {sh['n']} shuffle passes.")
    if parent['people'] != data['people'] or parent['plays'] != data['plays']:
        raise ValueError('Control and parent rosters differ')
    question = ('Does the six-lag shorter-memory reading recur in both halves of the players?' if halves else
                'Does the six-lag shorter-memory reading survive 2,000 within-play shuffles?')
    method = ('Divide whole players by the first byte of SHA-256 of their original person key modulo two. Retain each player’s eligible plays. Use 200 within-play shuffles per half.' if halves else
              'First reproduce the original fit and its 200 shuffles. Run the same operator with 2,000 shuffles and check that every observed weight and interval matches the parent.')
    finish(unit,receipt,data,rows,question,
           'On the reward prediction-error stream, retain the 0.20 shorter-memory margin, the positive immediate-weight check and the ten-percent shuffle ceiling.',
           'Rutledge smartphone game. The same reviewed repeat-play roster supplied the six-lag comparison.',
           f"{data['people']:,} players contributed {data['plays']:,} eligible plays before the control.",
           method+' Keep the original play parity, learning rate, six lags, start index and 2,000 person bootstraps.',
           ' · '.join(panel['reading']['verdict'] for _,panel in sorted(data['panels'].items())),
           ' '.join(readings),'The comparison reuses the same players and game. It tests the six-lag observation window.',
           rows[0]['quantity'],status='participant-half control' if halves else 'extended within-play shuffle')


def simulation_counts(rows, label, result):
    if sum(result['counts'].values()) != result['worlds']:
        raise ValueError('Incomplete simulation dispositions')
    for outcome, count in result['counts'].items():
        rows.append(rate_row(label+' / fraction '+outcome, count, result['worlds']))


def cell_label(cal, j):
    trait, feeling, need = cal['pairs'][j//2]
    first, second = (feeling, need) if j%2 == 0 else (need, feeling)
    return f'{trait}, {first} minus {second}'


def calibration(unit):
    data, receipt = summary(unit)
    rows = []
    if unit.startswith('CAL4-ANG1'):
        n = data['shape']['people']
        for name, key in [('Setting-bound margin','setting_margin'),('Person-bound margin','person_margin')]:
            rows.append(field(name, data[key], n, unit='people in simulated diary', kind='control'))
        for case in data['registered_worlds']:
            simulation_counts(rows, f"{case['contrast']}, planted share {case['planted_share']}", case)
        shape = data['shape']
        for label, counts in [('anger response', shape['answer_counts']), ('setting', shape['kind_counts'])]:
            for idx, count in enumerate(counts, 1):
                rows.append(field(f'Source {label} {idx}, occasions', count, n, obs=shape['eligible']))
        where = unit[-4:]
        method = 'Use the published split world with the observed setting frequencies, ordinal floor, study-day halves and diary size. Each world uses 2,000 bootstrap draws and 50 shuffles.'
        basis = 'At an even split, each direction passed in at most one of twenty worlds. '
        for kind, plant in [('setting_bound', .6),('person_bound', .4)]:
            c = next(v for v in data['registered_worlds'] if v['contrast']==kind and v['planted_share']==plant)
            basis += f"The {kind.replace('_',' ')} direction recovered {c['counts']['met']} of {c['worlds']} worlds at share {plant}. "
        question = 'Can the diary separate stable anger differences from setting-specific differences?'
        source = 'The Round 42 split simulation matched to EMOTIONS diary '+where+'.'
        sample = f"{n:,} invented respondents per world, using the diary shape of {shape['eligible']:,} interactions."
    elif unit.startswith('CAL4-TRC1'):
        n = data['people']
        for key, margin in data['margins'].items():
            j, adjusted = map(int, key.split('/'))
            tag = 'after general factor' if adjusted else 'original'
            rows.append(field(f'{cell_label(data,j)}, {tag} / margin', margin, n,
                              unit='people in simulated diary', kind='control'))
        for c in data['worlds']:
            tag = 'after general factor' if c['after_general'] else 'original'
            simulation_counts(rows, f"{cell_label(data,c['pair_index'])}, {tag}, {c['world']}", c)
        question = 'At this diary’s response frequencies, which trait comparisons can recover a known difference?'
        method = 'Use source-specific item availability and response scales. Require agreement of the raw and reliability-corrected differences. Set a separate margin in each direction and before and after the general factor. '+data['shuffles']
        source = 'Round 42 trait simulation matched to EMOTIONS diary 0057.'
        sample = f"{n:,} people with a baseline trait, {data['prompts']:,} dated prompts in the simulation mask. Twenty worlds of each kind."
        basis = 'On the original table, the smallest planted difference was recovered in fewer than half the worlds for all eight directional comparisons. The four-need ranking and the full 23-mark factor have no dedicated source-shaped calibration.'
    elif unit.startswith('CAL4-RGE1'):
        n = data['counts']['people']
        for key, margin in data['margins'].items():
            rows.append(field(key+' / margin',margin,n,unit='people in simulated diary',kind='control'))
        for c in data['worlds']:
            simulation_counts(rows, c['contrast']+', '+c['world'], c)
        for key, count in data['counts'].items():
            rows.append(field('Source shape / '+key,count,n,unit='people in source roster'))
        diary = unit[-4:]
        question = f'Can diary {diary} distinguish respect-specific anger change from shared pleasantness?'
        method = ('Fit the crossed comparison at the observed item cuts and interaction frequency. Set separate thresholds for all pairs, angry and criticised episodes, and carry.' if diary=='0057' else
                  'Use one daily opportunity, the observed answer cuts and the source’s missing-day rate. Set thresholds for adjacent-day change and carry. The daily questionnaire supplies no episode population.')
        method += ' The four registered null worlds are ONE, UNEQ, FLOORX and ANY.'
        source = f'Round 42 crossed anger simulation matched to OpenESM diary {diary}.'
        sample = f"{n:,} people supplied the source shape, with {data['counts']['complete_pairs']:,} complete pairs. Each condition uses twenty invented worlds."
        parts = []
        for key in data['margins']:
            c = next(v for v in data['worlds'] if v['contrast']==key and v['world']=='STATUS_0.1')
            parts.append(f"{key} recovered {c['counts']['met']} of {c['worlds']} at the smallest status-specific plant")
        basis = '. '.join(parts)+'. The thresholds apply to this diary and population of pairs.'
    elif unit == 'CAL4-MNP2-tus':
        n = data['people']
        for key in ('margin_product','margin_sum','null_95'):
            rows.append(field(key,data[key],n,unit='people in simulated time-use sample',kind='control'))
        for i, count in enumerate(data['answer_counts']):
            rows.append(field('Source episodes with meaning rating '+str(i),count,n))
        measures = ['median raw lift contrast','raw positive fraction','raw negative fraction',
                    'median tau contrast','median tau half-width','product fraction at 0.10',
                    'product fraction at 0.15','sum fraction at 0.10','sum fraction at 0.15',
                    'negative tau fraction','against fraction with ceiling guard','ceiling-blocked fraction',
                    'median top share in high third','median top share overall','median smallest cell']
        for values in data['world_rows']:
            if len(values)!=22 or int(values[0])!=n:
                raise ValueError('Thirds simulation schema differs')
            for label, value in zip(measures, values[3:18], strict=True):
                rows.append(field(values[1]+' / '+label, float(value), int(values[2]),
                                  kind='control',unit='invented worlds',obs=n))
            for label, value in zip(('product','raw positive','against'),values[19:],strict=True):
                rows.append(field(values[1]+' / shuffle fraction '+label,float(value),int(values[18]),
                                  kind='control',unit='shuffles'))
        question = 'On a seven-point episode scale, can the rank contrast distinguish a sum from a product?'
        source = 'Round 42 thirds simulation matched to the American Time Use Survey Well-Being Module.'
        sample = f'{n:,} invented respondents per world. Forty worlds for each combination of three generating rules and four response scales.'
        method = 'Compare high and low activity-score thirds using Kendall’s tau. Reproduce the source rating histogram through shared cut points. The no-plant and planted rates in the table use the supplied calibration’s decision rule, with shuffle rates listed separately.'
        basis = 'The product rule passed in every pure-product world and in zero pure-sum worlds. For the half-product on a top-heavy scale, it passed in zero of forty. Both the raw contrasts and the ceiling-guarded results are retained.'
    else:
        raise ValueError(unit)
    prior = {'ANG1':'The sheet names Endler and Hunt (1968) on person and situation in questionnaires.',
             'TRC1':'Marengo et al. (2021) studied trait associations with affective-system questionnaires.',
             'RGE1':'Heylen et al. (2015) describe anger profiles in recalled episodes. Their study uses a different time measure.',
             'MNP2':'The supplied literature review cites Lubinski and Humphreys (1990) on curvature and interactions. It records no published mastery-by-generativity thirds table.'}
    source += ' '+prior[unit.split('-')[1]]
    finish(unit,receipt,data,rows,question,'Keep a reading descriptive where the null pass rate exceeds 10% or fewer than half the smallest plants are recovered.',source,sample,method,
           'source calibration filed',basis.strip(),data['limit'],rows[0]['quantity'],status='invented calibration')


def anger(unit):
    data, receipt = summary(unit)
    cal, cal_receipt = summary(data['calibration'])
    receipt['calibration_terminal_sha256'] = cal_receipt['terminal_sha256']
    f = data['fit']
    n = f['counts']['n_people_used']
    rows = []
    for quantity in ('setting_share','var_person','var_setting','var_person_plus_setting'):
        if f[quantity]:
            iv(rows,quantity,f[quantity],n,f['counts']['n_occasions'])
    value(rows,'Occasion variance',f['var_occasion'],n)
    for key, count in f['counts'].items():
        rows.append(field(key,count,f['counts']['n_people'],kind='support',unit='people with ratings'))
    conclusions = []
    decisions = {}
    for name, margin, plant in [('setting_bound',cal['setting_margin'],.6),('person_bound',cal['person_margin'],.4)]:
        cases = {c['planted_share']:c for c in cal['registered_worlds'] if c['contrast']==name}
        null, alt = cases[.5], cases[plant]
        raw = bundle.operator('split').verdict(f,name,m=margin)
        sh = f['shuffles']
        if name=='setting_bound':
            passes = sum(x is not None and x>margin for x in sh['setting_share_lo'])
        else:
            passes = sum(x is not None and x<margin for x in sh['setting_share_hi'])
        rows.extend([field(name+' / calibrated margin',margin,n,kind='control'),
                     field(name+' / shuffled intervals meeting margin',passes,n,kind='control',obs=sh['n']),
                     rate_row(name+' / null pass fraction',null['counts']['met'],null['worlds']),
                     rate_row(name+' / smallest plant recovered',alt['counts']['met'],alt['worlds'])])
        qualified = null['counts']['met']<=.10*null['worlds'] and alt['counts']['met']>=.5*alt['worlds']
        final = ('void' if f['void'] else 'void on shuffles' if passes>.1*sh['n']
                 else raw['verdict'] if qualified else 'descriptive')
        decisions[name] = dict(operator=raw['verdict'],filed=final,margin=margin,shuffle_passes=passes,
                               shuffled=sh['n'],planted_met=alt['counts']['met'],planted_total=alt['worlds'])
        conclusions.append(f"{name.replace('_',' ')} was {final} (operator {raw['verdict']}, {passes}/{sh['n']} shuffled intervals passed and {alt['counts']['met']}/{alt['worlds']} smallest plants recovered)")
    receipt['readings'] = decisions
    method=('Split each person’s rated interactions by odd and even study day.' if not unit.startswith('SEN3-')
            else data['variant']+' The margins and calibration worlds are from the primary 0057 study.')
    finish(unit,receipt,data,rows,'How much of what separates people in anger depends on the type of interaction?',
           'Test setting and person dominance separately at their diary-specific margins. Read a share only where the interval for combined person and setting variance clears zero.',
           ('OpenESM interaction diary 0056.' if unit=='ANG1-0056' else 'EMOTIONS interaction diary 0057.')+' The sheet’s nearest reference is Endler and Hunt (1968), a questionnaire study.',
           f"{f['counts']['n_people']:,} people supplied {f['counts']['n_occasions']:,} occasions across {f['counts']['n_kinds']} "+('partner categories.' if unit.endswith('other-kind') else 'activity categories.')+f' The split uses {n:,} people.',
           method+' Resample people 2,000 times. The shuffle table counts intervals on the appropriate side of each margin. A setting-label shuffle preserves stable person differences.',
           'setting and person comparisons filed', '. '.join(conclusions)+'.',
           'The split places anger differences on the observed rating scale. A floor compresses that scale. This diary cannot show a feeling becoming a habit or an identity over years.','setting_share' if f['setting_share'] and f['setting_share']['est'] is not None else 'n_people_used')


def value(rows, label, estimate, size, lower=None, upper=None, **kwargs):
    if estimate is None:
        return
    bounds = (lower, upper) if lower is not None and upper is not None else ('','')
    rows.append(field(label,estimate,size,*bounds,**kwargs))


def feeling_shares(unit):
    data, receipt = summary(unit)
    rows = []
    readable = []
    for name, fit in data['fits'].items():
        n, occasions = fit['counts']['n_people_used'], fit['counts']['n_occasions']
        label = name.removeprefix('int_')
        rows.append(field(label+' / eligible people',n,n,kind='support',obs=occasions))
        total = fit['var_person_plus_setting'] or {}
        if total:
            iv(rows,label+' / combined stable variance',total,n,occasions)
        share = fit['setting_share'] or {}
        if total.get('lo') is not None and total['lo']>0 and share.get('lo') is not None:
            iv(rows,label+' / setting share',share,n,occasions)
            readable.append(name)
    if len(readable)!=data['eligible']:
        raise ValueError('Rank denominator differs from the reportable shares')
    headline='Feelings with an interpretable setting share'
    rows.append(field(headline,len(readable),len(data['fits']),kind='support',unit='feeling items'))
    value(rows,'Rank of anger by descending setting share',data['rank'],len(readable),unit='feeling items')
    pair=data['paired']
    if pair['difference'] is not None:
        headline='Anger minus sadness, difference in setting shares'
        iv(rows,headline,pair['difference'],pair['support']['people'])
    rows.append(field('People contributing to both shares',pair['support']['both'],
                      pair['support']['people'],kind='support'))
    rank_text=(f"Anger ranked {data['rank']} among {len(readable)} interpretable point estimates."
               if data['rank'] is not None else 'The anger share could not enter the ranking.')
    finish(unit,receipt,data,rows,'Is the setting share of anger larger than the setting shares of other feelings?',
           'Describe the activity-specific fraction of each stable feeling difference. Compare anger directly with sadness under shared person resampling.',
           'OpenESM interaction diary 0057. The released inventory supplies fourteen ordinal items and two sliders for pleasure and activity.',
           f"{len(data['fits'])} items were fitted separately. {pair['support']['both']:,} people contributed to both the anger and sadness estimates.",
           'Split occasions by odd and even study day and fit the original activity categories. Each item uses 2,000 whole-person bootstrap draws and 200 activity shuffles. Estimate the anger-minus-sadness interval with the same resampling weight for each person across both items. Read a share only when the lower bound on combined stable variance is positive.',
           'descriptive setting shares filed',rank_text+' The paired difference and its 95% interval appear in the table. The ranks order point estimates.',
           'Activity categories and response floors affect each observed variance. The study does not trace development from a feeling to a habit or identity.',headline)


def trait_cells(unit):
    data, receipt = summary(unit)
    cal, cc = summary(data['calibration'])
    receipt['calibration_terminal_sha256'] = cc['terminal_sha256']
    f = data['fit']
    counts = f['counts']
    names, traits = counts['mark_names'], counts['trait_names']
    rows, decisions = [], []
    needs = unit == 'TRC1-needs-row'
    general = unit == 'TRC2-general'
    sensitivity = unit.startswith('SEN3-TRC1-')
    op = bundle.operator('cells')
    binding, _ = summary('TRC1-bind-clock2')
    for adj in ([False, True] if general else [False]):
        tag = 'After the general factor' if adj else 'Original'
        part = f['general']['after_general'] if adj else f
        t = part['table']
        corrected = part['corrected']
        for j, mark in enumerate(names):
            rel = part['reliability']
            value(rows, tag+' / '+mark+' reliability', rel['est'][j],
                  counts['P'], rel['lo'][j], rel['hi'][j], unit='diarists in roster')
            for i, trait in enumerate(traits):
                n = int(t['n'][i][j] or 0)
                prefix = f'{tag} / {trait}, {mark}'
                for version, src in [('raw', t), ('corrected', corrected)]:
                    value(rows,prefix+' / '+version,src['rho'][i][j],n,src['lo'][i][j],src['hi'][i][j])
                if t['perm_lo'][i][j] is not None:
                    rows.append(field(prefix+' / lower permutation bound',t['perm_lo'][i][j],n,kind='control',obs=counts['n_perm']))
                    rows.append(field(prefix+' / upper permutation bound',t['perm_hi'][i][j],n,kind='control',obs=counts['n_perm']))
        for j, pair in enumerate(part['pairs']):
            raw_label = f"{pair['trait']}, {pair['mark']} minus "+(pair['other'] or 'largest other signed need')
            if not needs and raw_label != cell_label(cal,j):
                raise ValueError('Empirical and calibrated comparison orders differ')
            prefix = tag+' / '+raw_label
            margin = .05 if needs else cal['margins'][f'{j}/{int(adj)}']
            for k in ('raw','corrected'):
                if pair[k]:
                    x = pair[k]
                    value(rows,prefix+' / '+k+' contrast',x['est'],counts['P'],x['lo'],x['hi'],unit='diarists in roster')
            sh = f['shuffles']['after_general' if adj else 'raw']
            passed, drawn = op._shuffle_met(sh,j,margin)
            rows.append(field(prefix+' / comparison margin',margin,counts['P'],kind='control',unit='diarists in roster'))
            rows.append(field(prefix+' / shuffled passes',passed,drawn,kind='control',unit='scored shuffles'))
            nominal = op.verdict(f,pair['kind'],m=margin,pair=j,after_general=adj)
            decision = 'descriptive'
            reason = 'No source-matched four-need ranking calibration.'
            if not needs:
                worlds = [v for v in cal['worlds'] if v['pair_index']==j and v['after_general']==adj]
                controls = [v for v in worlds if v['world'] in {'NONE','HALO','EQUAL','SHARED'}]
                plant = next(v for v in worlds if v['world']==('FEEL_tiny' if j%2==0 else 'NEED_tiny'))
                fp = max(v['counts']['met']/v['worlds'] for v in controls)
                power = plant['counts']['met']/plant['worlds']
                rows.append(field(prefix+' / largest null pass fraction',fp,plant['worlds'],kind='control',unit='worlds per condition'))
                rows.append(rate_row(prefix+' / smallest plant recovery',plant['counts']['met'],plant['worlds']))
                reason = f"Highest null pass rate {fp:.0%}, smallest-plant recovery {plant['counts']['met']}/{plant['worlds']}."
                corrected_present = pair['corrected'] and all(pair['corrected'][k] is not None for k in ('est','lo','hi'))
                if not general and corrected_present and fp<=.10 and power>=.50:
                    decision = nominal['verdict']
                if general:
                    reason += ' The simulation used twelve auxiliary items and the empirical factor used all 23 marks.'
            if nominal['verdict']=='void' or (drawn and passed>.10*drawn):
                decision = 'void'
            shared = data.get('shared_fear_stress') and {pair['mark'],pair['other']}=={'FEAR','Stress'}
            if sensitivity and shared:
                decision = 'descriptive'
                reason = 'The TRD1 Stress composite includes the FEAR item. Both directions are descriptive.'
                nominal = dict(verdict='not read')
            decisions.append(dict(table=tag,comparison=raw_label,operator=nominal['verdict'],filed=decision,
                                  margin=margin,shuffle_passes=passed,scored_shuffles=drawn,reason=reason))
    if general:
        g = f['general']
        for j, name in enumerate(g['columns']):
            value(rows,'General-factor loading / '+name,g['loadings'][j],counts['P'],
                  g['loadings_lo'][j],g['loadings_hi'][j],unit='diarists in roster')
        for i, trait in enumerate(traits):
            v = g['trait_row']
            value(rows,'General-factor association / '+trait,v['est'][i],counts['P'],v['lo'][i],v['hi'][i],unit='diarists in roster')
    supported_marks = data['variant_support'] if sensitivity else binding['marks']
    for mark in names:
        if mark in supported_marks:
            c = supported_marks[mark]
            rows.append(field('People with answers on odd and even days / '+mark,c['both_halves'],data['people'] if sensitivity else binding['people'],kind='support'))
    receipt['comparisons'] = decisions
    sample = (f"{counts['P']:,} diarists and {counts['n_rows']:,} dated prompts in EMOTIONS 0057. "
              "Each correlation shows the people with both measures. Contrasts use those cell-specific "
              "samples. Entries labelled ‘diarists in roster’ give the recruitment base, with analytic counts in the component cells.")
    method = ('Estimate rank correlations between baseline traits and each person’s mean rating. '
              'Show raw and odd/even reliability-corrected associations, whole-person 95% bootstrap intervals '
              'and shuffled-trait controls. A care-related act is a descriptive proxy only.')
    if sensitivity:
        q = 'How do the trait and feeling comparisons change under the registered diary sensitivity?'
        pred = 'Repeat the eight registered directional comparisons at the original 0057 margins, using the named change. Shared anxiety with Stress is descriptive.'
        method += ' '+data['setting']
        basis = ' '.join(d['comparison']+' was '+d['filed']+'.' for d in decisions)
        limit = 'Prompt selection changes which items have answers. The parent margins were calibrated on the original prompt mixture. A shared item cannot distinguish two constructs.'
    elif general:
        q = 'How do the trait associations change after the shared diary factor is removed?'
        pred = 'Compare each mark before and after taking out the first component built from the other marks.'
        method += ' Tables include the factor loadings and trait–factor correlations.'
        changed = [d['comparison'] for d in decisions if d['table']!='Original' and next(
            x['operator'] for x in decisions if x['comparison']==d['comparison'] and x['table']=='Original')!=d['operator']]
        basis = ('At the calibrated margins, '+str(len(changed))+' of eight nominal operator readings changed after adjustment. '
                 +('Changed comparisons were '+', '.join(changed)+'. ' if changed else '')+
                 'These are descriptions. The factor used all 23 measured marks and the separate calibration used 20.')
        limit = 'This component can mix mood, response style and common experiences during the term. A residual correlation does not identify one mechanism.'
    elif needs:
        q = 'Does each baseline trait have its largest signed association with its designated need?'
        pred = 'Compare each designated need with the strongest of the other three, with Stress sign-reversed in the ranking.'
        basis = 'The registered four-need ranking has no separate source-matched calibration. Its three contrasts and shuffled pass counts at the registered 0.05 margin are descriptive.'
        limit = 'Students reported how met their needs were. Estimating the importance each student gives a need requires a different measure.'
    else:
        q = 'Does each trait correlate more closely with its feeling or its need rating?'
        pred = 'A directional gap must clear its calibrated margin on both raw and reliability-corrected estimates.'
        basis = ('None of the eight directional comparisons reached 50% recovery at the smallest planted difference. '
                 'The count of traits established on either side is zero. Agreeableness has only a behavioural CARE proxy and stays separate.')
        limit = 'The diary measures average reported feelings and need levels. It cannot estimate a person’s need weights. Each channel uses one item in one student sample.'
    finish(unit,receipt,data,rows,q,pred,'EMOTIONS Study 2, wave one. Marengo et al. (2021) report questionnaire associations between affective systems and traits. This study uses repeated diary ratings.',sample,method,
           'descriptive trait comparisons',basis,limit,rows[0]['quantity'])


def time_use(unit):
    data, receipt = summary(unit)
    cal, cc = summary('CAL4-MNP2-tus')
    receipt['calibration_terminal_sha256'] = cc['terminal_sha256']
    second = unit == 'SEN3-MNP2-second-episode'
    rows = []
    if second:
        parent, parent_receipt = summary('MNP2-tus')
        receipt['primary_terminal_sha256'] = parent_receipt['terminal_sha256']
        if parent['people'] != data['people'] + data['without_second']:
            raise ValueError('Second-episode attendance differs from the primary roster')
        rows.extend([field('Respondents with a second eligible episode',data['people'],parent['people'],kind='support'),
                     field('Respondents with only one eligible episode',data['without_second'],parent['people'],kind='support')])
    f = data['fit']
    if second and f is None:
        return finish(unit,receipt,data,rows,'Does the activity-by-company contrast recur on a different episode?',
                      'Repeat the primary rank and equivalence comparisons at the original margins.',
                      'American Time Use Survey Well-Being Module, the same respondent roster as MNP2-tus.',
                      f"{data['people']:,} respondents had a second eligible episode.",
                      'Select one different episode by a seeded hash of the source respondent key. Apply the primary operator and its cell floor.',
                      'void','The operator returned no supported table.','The second draw uses the same respondents and source.',
                      rows[0]['quantity'],status='second-episode sensitivity')
    c = f['counts']
    n = c['n']
    for k, name in [('tau_contrast','Kendall tau contrast, high minus low')]:
        iv(rows,name,f[k],n)
    for i, people in enumerate(c['n_third_a']):
        prefix = 'Activity-score third '+str(i+1)
        iv(rows,prefix+' / tau',f['tau'][i],people)
        iv(rows,prefix+' / share at highest meaning rating',f['top_share'][i],people)
        for scale in ('raw','rn'):
            iv(rows,prefix+' / '+scale+' lift',f['lift'][i][scale],people)
        for j in range(3):
            for key, label in [('cells','mean meaning'),('cell_rn','rank-normal mean')]:
                cell = f[key][i][j]
                if not cell['suppressed']:
                    iv(rows,f'{prefix}, company-score third {j+1} / {label}',cell['mean'],cell['n'])
    for scale in ('raw','rn'):
        iv(rows,scale+' / lift contrast',f['lift_contrast'][scale],n)
    decisions = {}
    for k, result in {**data['operator_readings'],**data['raw_descriptions']}.items():
        margin = cal['margin_sum'] if k=='sum_like' else 0 if k.startswith('raw') else cal['margin_product']
        rows.append(field(k+' / margin',margin,n,kind='control'))
        rows.append(field(k+' / shuffle passes',result['shuffle_met'],n,kind='control',obs=f['shuffles']['n']))
        decisions[k] = dict(operator=result['verdict'],shuffles=result['shuffle_met'],draws=f['shuffles']['n'])
    # The two intervals of acceptance overlap. The nominally passing equivalence
    # criterion is expected to pass its own shuffles in the supplied operator.
    # Apply the sheet's common guard separately and preserve both readings.
    by_world = {r[1]:r for r in cal['world_rows']}
    weak = [w for w,r in by_world.items() if w.startswith('HALF_') and float(r[8])<.5]
    pn = decisions['product_like']; sn = decisions['sum_like']
    pn['filed'] = 'descriptive' if weak else pn['operator']
    sn['filed'] = 'void on sheet shuffle guard' if sn['shuffles']>.1*sn['draws'] else sn['operator']
    decisions['against']['filed'] = 'descriptive; no planted reverse association'
    for k in data['raw_descriptions']:
        decisions[k]['filed'] = 'descriptive raw scale'
    receipt['comparisons'] = decisions
    if second:
        for kind, null_prefix, planted_prefix, col in [('product_like','SUM_','HALF_',8),
                                                       ('sum_like','PRODUCT_','SUM_',11)]:
            item = decisions[kind]
            worst_null = max(float(r[col]) for w,r in by_world.items() if w.startswith(null_prefix))
            least_recovery = min(float(r[col]) for w,r in by_world.items() if w.startswith(planted_prefix))
            item.update(max_null_rate=worst_null,min_plant_recovery=least_recovery)
            if item['draws'] == 0 or item['shuffles'] > .10 * item['draws'] or item['operator'] == 'void':
                item['filed'] = 'void'
            elif worst_null > .10 or least_recovery < .50:
                item['filed'] = 'descriptive'
            else:
                item['filed'] = item['operator']
        basis = ' '.join(f"{label} was {item['operator']} by its operator and {item['filed']} after controls. "
                         f"{item['shuffles']} of {item['draws']} empirical shuffles passed. "
                         f"The primary calibration’s highest null pass rate was {item['max_null_rate']:.1%} "
                         f"and lowest planted recovery was {item['min_plant_recovery']:.1%}."
                         for label,item in [('The product comparison',pn),('The equivalence comparison',sn)])
        return finish(unit,receipt,data,rows,'Does the activity-by-company contrast recur on a different episode?',
                      'Repeat the primary rank comparison and equivalence check at their original margins.',
                      'American Time Use Survey Well-Being Module, four releases used by TUS1. The respondents and the activity and company scores come from the primary MNP2-tus study.',
                      f"{n:,} respondents contributed one episode each. Of {data['primary_people']:,} primary respondents, "
                      f"{data['without_second']:,} had no second eligible episode and {c['n_dropped']:,} selected episodes lacked complete scores.",
                      'Draw among each respondent’s remaining episodes using a separate seeded hash of the respondent key. Train both scores on the other respondents. Retain the seven-point response, nine cells, 2,000 person bootstraps and 200 shuffles.',
                      f"Product comparison {pn['filed']}, equivalence comparison {sn['filed']}",basis,
                      'The calibration used the primary episode distribution. The second draw reuses respondents, and activity and company are proxies for mastery and generativity.',
                      'Kendall tau contrast, high minus low',status='second-episode sensitivity')
    basis = (f"The rank contrast meets both numerical bands. The product criterion had {pn['shuffles']}/{pn['draws']} shuffled passes, "
             f"but the half-product in {', '.join(weak)} recovered less than half its known effects. "
             f"The equivalence criterion passed {sn['shuffles']}/{sn['draws']} shuffles. The operator treats those as informative for equivalence. "
             'Under the sheet’s common shuffle rule that reading is void. The two overlapping bands do not distinguish an additive from a multiplicative process in these data.')
    finish(unit,receipt,data,rows,'Does company’s association with episode meaning grow across thirds of the activity score?',
           'Compare rank associations in high and low activity-score thirds. The product margin is 0.10 and the sum-equivalence margin is 0.15.',
           'American Time Use Survey Well-Being Module. This reuses the TUS1 respondents and activity/company scores. The supplied literature review cites Lubinski and Humphreys (1990) on curvature and interactions.',
           f"{data['people']:,} respondents supplied one seeded episode each. {n:,} contributed to the fit and {c['n_dropped']} lacked complete scores.",
           'Train activity and company scores on other respondents. Use the meaning rating from one seeded episode per person, nine raw and rank-normal cell means, three Kendall correlations, 2,000 respondent bootstraps and 200 shuffles.',
           'descriptive rank increase; equivalence void on shuffles',basis,
           'Activity family and company are proxies. One episode cannot establish a mechanism of personal purpose, and these respondents already contributed to TUS1.',
           'Kendall tau contrast, high minus low')


def rochester(unit='MNP2-rochester'):
    data, receipt = summary(unit)
    n = data['complete']
    roster = data['people']
    rows = [field('People with three released scores',n,roster,kind='support'),
            field('People missing at least one score',data['excluded_incomplete'],roster,kind='support')]
    names = {'Purplife_1POMP': 'purpose', 'Envtmas_1POMP': 'environmental mastery', 'LGS1_TOT': 'generativity'}
    for name, count in data['missing_by_field'].items():
        rows.append(field('Missing / '+names[name],count,roster,kind='support'))
    comparison = 'Kendall tau contrast, high minus low'
    fit = data['fit']
    decisions = []
    if fit is not None:
        iv(rows,comparison,fit['tau_contrast'],n)
        for i, count in enumerate(fit['counts']['n_third_a']):
            prefix = f'Mastery third {i+1}'
            iv(rows,prefix+' / purpose and generativity tau',fit['tau'][i],count)
            iv(rows,prefix+' / share at the top of the purpose scale',fit['top_share'][i],count)
            for scale in ('raw','rn'):
                if fit['lift'][i][scale] is not None:
                    iv(rows,prefix+' / '+scale+' purpose lift',fit['lift'][i][scale],count)
            for j, cell in enumerate(fit['cells'][i]):
                if not cell['suppressed']:
                    name = f'{prefix}, generativity third {j+1}'
                    iv(rows,name+' / mean purpose',cell['mean'],cell['n'])
                    iv(rows,name+' / mean rank-normal purpose',fit['cell_rn'][i][j]['mean'],cell['n'])
        for scale, contrast in fit['lift_contrast'].items():
            if contrast is not None:
                iv(rows,scale+' / lift contrast',contrast,n)
        trials = fit['counts']['n_shuffle']
        for name, result in data['readings'].items():
            hits = result.get('shuffle_met')
            if hits is not None:
                rows.append(field(name+' / shuffled passes',hits,trials,kind='control',unit='shuffles'))
            if name.startswith('raw'):
                continue
            decision = 'void' if hits is not None and hits > .10*trials else result['verdict']
            note = f' ({hits} of {trials} shuffled passes)' if hits is not None else ''
            labels = {'against': 'The criterion for a weaker association in the high-mastery third',
                      'product_like': 'The product criterion', 'sum_like': 'The equivalence criterion'}
            decisions.append(f'{labels[name]} was {decision}{note}.')
    receipt['wave'] = 2002
    receipt['reporting_scope'] = 'Class P. Local tests only. The provider record states no licence. Aggregate reporting is permitted under R48.'
    head = comparison if any(r['quantity']==comparison for r in rows) else rows[0]['quantity']
    basis = ' '.join(decisions) if decisions else 'The registered comparison supplied no estimable rank contrast.'
    finish(unit,receipt,data,rows,
           'In Rochester, does the association of generativity with purpose differ across thirds of mastery?',
           'The product reading requires a positive rank-correlation contrast of at least 0.10. The sum reading requires its interval inside ±0.15. An opposing reading also checks the share at the scale ceiling.',
           'Rochester Adult Longitudinal Study, Generativity and Well-being. The OSF v1 export contains the provider’s scored questionnaires. [Source and scoring materials](https://osf.io/z7x89/).',
           f'{roster:,} unique people in the wide export. {n:,} had all three 2002 scores. The analysis excluded {roster-n} people with at least one missing score. Missing-score counts overlap. The 2014 columns describe the same cohort.',
           'Use the first released wave. Fit the registered thirds operator to purpose, environmental mastery and generativity on a 0–1 scale, with 2,000 person bootstraps, 200 within-third shuffles and a floor of 11 for cell means. The provider averaged available items to score each instrument.',
           'Descriptive independent-source comparison' if head==comparison else 'Void rank contrast',
           basis+' The sheet supplies no simulation matched to these Rochester scores. Raw lifts are descriptive.',
           'The questionnaires were completed at the same wave. Shared response tendencies can contribute to the associations, and the score does not observe anyone spreading competence.',
           head,status='independent Rochester cohort, 2002')


def anger_change(unit):
    data, receipt = summary(unit)
    cal, cc = summary(data['calibration'])
    receipt['calibration_terminal_sha256'] = cc['terminal_sha256']
    f = data['fit']
    rows, decisions = [], []
    counts = f['counts']
    op = bundle.operator('closes')
    axes = [('closes_specifically','all'),('ends_carry','all')]
    sensitivity = unit.startswith('SEN3-RGE1-')
    if unit=='RGE1-0057' or sensitivity:
        axes.insert(1,('closes_specifically','episode'))
    for subset,fit in f['fit'].items():
        if fit is None:
            continue
        n, pairs = fit['n_people'], fit['n_pairs']
        for key in ('angle','angle_carry','naive'):
            if fit.get(key):
                iv(rows,subset+' / '+key,fit[key],n,pairs)
        for key in ('B','M','rank1_resid'):
            if fit.get(key) is not None:
                for i, row in enumerate(fit[key]):
                    for j,x in enumerate(row):
                        label = f"{subset} / {key} / {f['names']['feel'][i]} with {f['names']['feat'][j]}"
                        iv(rows,label,x,n,pairs)
        for i,x in enumerate(fit['floor_share_next']):
            value(rows,subset+' / next rating at floor, '+f['names']['feel'][i],x,n,obs=pairs)
        value(rows,subset+' / next respect at ceiling',fit['top_share_closer'],n,obs=pairs)
    for kind, subset in axes:
        key = kind+'-'+subset
        m = cal['margins'][key]
        if m is None:
            decisions.append(dict(comparison=key,filed='void',reason='No source margin.'))
            continue
        v = op.verdict(f,kind,m=m,which=subset)
        sims = [z for z in cal['worlds'] if z['contrast']==key]
        fp = max(z['counts']['met']/z['worlds'] for z in sims if z['world'] in ('ONE','UNEQ','FLOORX','ANY'))
        power = next(z for z in sims if z['world']=='STATUS_0.1')
        fit = f['fit'].get(subset)
        ps = f['shuffles'].get(subset)
        n = fit['n_people'] if fit else 0
        passed = op._shuffle_met(ps,kind,m) if ps is not None else None
        draws = f['shuffles']['n'] if ps is not None else 0
        if passed is not None:
            rows.append(field(key+' / shuffled passes',passed,draws,kind='control',unit='shuffled copies'))
        rows.extend([field(key+' / calibrated margin',m,n,kind='control'),
                     field(key+' / largest null pass fraction',fp,power['worlds'],kind='control',unit='worlds per condition'),
                     rate_row(key+' / smallest plant recovered',power['counts']['met'],power['worlds'])])
        final = v['verdict']
        if final!='void' and (fp>.10 or power['counts']['met']<.5*power['worlds'] or n<100):
            final='descriptive'
        elif final=='missed' and (subset=='episode' or kind=='ends_carry'):
            final='undecided'
        decisions.append(dict(comparison=key,filed=final,operator=v['verdict'],margin=m,shuffle_passes=passed,draws=draws,
                              largest_null_rate=fp,smallest_plant_met=power['counts']['met'],plant_worlds=power['worlds']))
    receipt['comparisons']=decisions
    rows.append(field('Complete adjacent pairs on all four items',data['complete_pairs'],counts['n_people_pairs'],kind='support'))
    basis = '. '.join(f"{v['comparison']} was {v['filed']}"+
                      (f" at {v['margin']:.4g} ({v['smallest_plant_met']}/{v['plant_worlds']} smallest plants)" if 'margin' in v else '')
                      for v in decisions)+'. The simple fall in anger is shown as a description.'
    is_interaction = unit=='RGE1-0057' or sensitivity
    source = ('EMOTIONS 0057 interaction diary.' if is_interaction else 'OpenESM daily diary '+unit[-4:]+'.')
    method = ('Use the next occasion of the same person on the same or following day. Retain intervening rows with missing items. '
              'The angle contrasts the two feelings across both features. Use 2,000 person bootstrap draws and 200 within-person feature shuffles.')
    if sensitivity:
        method = data['setting']+' Retain the parent clock and all other settings, with 2,000 person bootstrap draws and 200 within-person feature shuffles.'
        basis += ' These comparisons use the original 0057 calibration margins. The changed setting has no separate source-sized calibration.'
        rows.append(field('Complete pairs before changing the setting',data['base_complete_pairs'],counts['n_people'],kind='support',unit='diarists in roster'))
        rows.append(field('Complete episode pairs under changed setting',data['complete_episode_pairs'],counts['n_people'],kind='support',unit='diarists in roster'))
    finish(unit,receipt,data,rows,'Does respect predict a more specific fall in anger than connection does?',
           'Cross changes in anger and sadness with respect and connection at the next occasion. Require calibrated sensitivity before interpreting a miss.',
           source+' Heylen et al. (2015) studied anger profiles in recalled episodes.',
           f"{counts['n_people_pairs']:,} people contributed adjacent pairs. {data['complete_pairs']:,} pairs had all four items at both endpoints.",
           method,'registered sensitivity filed' if sensitivity else 'source-calibrated comparisons filed',basis,
           'The person reports both the feeling and the feature. The comparison can remove one common pleasantness factor. Multiple common factors and reverse influence remain possible.',
           rows[0]['quantity'])


def forgiving(unit='RGE1-forgiving-0060'):
    data, receipt = summary(unit)
    counts = data['counts']
    rows = []
    for key, label in [('prompts','Answered diary records'),('all_four_same_prompt','Prompts with all four responses'),
                       ('days','Recorded person-days'),('complete_days','Days with all four ratings'),
                       ('consecutive_pairs','Consecutive day pairs'),('complete_pairs','Pairs with all four ratings on both days')]:
        rows.append(field(label,counts[key],counts['people'],kind='support',unit='respondents in roster'))
    for label, s in data['complete_by_feeling'].items():
        rows.append(field('Complete pairs for '+label,s['pairs'],s['people'],kind='support'))
    fit = data['fit']
    if fit:
        for i, feeling in enumerate(data['names']['feel']):
            s = data['complete_by_feeling'][feeling]
            for j, feature in enumerate(data['names']['feat']):
                for key, label in [('B','next-day slope'),('M','change in carry')]:
                    iv(rows,f'{feeling} / {feature} / {label}',fit[key][i][j],s['people'],s['pairs'])
        for key, label in [('angle','Crossed feeling and feature contrast'),('angle_carry','Crossed carry contrast')]:
            if isinstance(fit.get(key),dict):
                iv(rows,label,fit[key],counts['people_with_complete_pairs'],counts['complete_pairs'])
        simple = fit.get('naive')
        if simple and simple.get('est') is not None:
            rows.append(field('Difference in anger change across forgivingness levels',simple['est'],
                              data['operator_counts']['n_people_pairs'],simple['lo'],simple['hi'],
                              obs=counts['consecutive_pairs'],unit='respondents with adjacent reports before item exclusions'))
        sh = data['shuffles']['all']
        if sh:
            for label, hits in sh['met'].items():
                rows.append(field('Zero-margin control / '+label,hits,data['shuffles']['n'],unit='shuffled copies',kind='control'))
    target = 'angry / forgiving / next-day slope'
    present = any(r['quantity']==target for r in rows)
    basis = (f"Of {counts['consecutive_pairs']:,} consecutive day pairs, {counts['complete_pairs']:,} supplied all four ratings on both days. "
             f"The operator checks its participant floor before item exclusions. The complete-pair estimates use {counts['people_with_complete_pairs']:,} people."
             if present else 'The registered operator supplied no supported anger–forgivingness slope. The table gives the available pairs for each feeling.')
    finish(unit,receipt,data,rows,'Does reported forgivingness accompany a change in anger between consecutive diary days?',
           'Describe the cancellation and carry comparisons with forgivingness in place of respect. The branch registers no directional verdict.',
           'Beck, openESM 0060 v2.0.0. Noncommercial use under CC BY-NC 4.0. The provider dictionary defines three five-point ratings and a separate binary loneliness item.',
           f"{counts['people']:,} respondents supplied {counts['prompts']:,} records. {counts['people_with_complete_pairs']:,} had at least one consecutive pair with all four measures on both days.",
           'Average each available rating by respondent and study day. A reported absence of loneliness supplies the second feature. The operator centres within person and pairs adjacent days. The intervals resample whole respondents. There is no indexed criticism episode.',
           'descriptive daily comparison' if present else 'void for the requested slope',basis,
           'The forgivingness rating identifies neither a wrong nor its recipient. A day without reported loneliness can include time alone. Daily averages leave the order of events within a day unresolved.',
           target if present else 'Pairs with all four ratings on both days',status='descriptive source extension')


def interaction_table(unit):
    data, receipt = summary(unit)
    feelings, features = data['names']['feel'], data['names']['feat']
    counts = data['counts']
    rows, omissions = [], {}
    headline = 'Adjacent pairs before item-specific exclusions'
    rows.append(field(headline, counts['n_pairs_all'], counts['n_people_pairs'], kind='support'))
    measures = {'B':'next feeling slope', 'rank1_resid':'slope after removing one common factor',
                'M':'change in carry from the previous feeling'}
    for subset, panel in data['matrices'].items():
        missing = 0
        for i, feeling in enumerate(feelings):
            support = data['support'][feeling][subset]
            people, pairs = support['people'], support['pairs']
            rows.append(field(f'{subset} / complete pairs / {feeling}', pairs, people, kind='support'))
            for key, name in measures.items():
                matrix = panel.get(key) if panel else None
                for j, feature in enumerate(features):
                    cell = matrix[i][j] if matrix else None
                    if cell is None or cell['est'] is None:
                        missing += 1
                        continue
                    iv(rows, f'{subset} / {name} / {feeling} with {feature}', cell, people, pairs)
        omissions[subset] = missing
    receipt['unavailable_estimates_by_panel'] = omissions
    diary = unit[-4:]
    connection = ('The 0056 diary has no connection item. This table describes respect and four status ratings.'
                  if diary == '0056' else 'The connection feature is '+data['connection']+'.')
    total = len(feelings)*len(features)*len(measures)*len(omissions)
    finish(unit,receipt,data,rows,
           'Which reported feelings change with the social features of the next interaction?',
           'Describe the registered feeling-by-feature tables in all adjacent pairs and in episodes beginning with anger and criticism above the scale floor.',
           'OpenESM interaction diary '+diary+' and its original Wave 1 item inventory. '+connection,
           f"{counts['n_people']:,} people reported {counts['n_rows']:,} interactions. The table gives complete pairs and contributors separately for every feeling in each panel.",
           'Pair adjacent answered interactions across at most one day. Centre each item on the person and scale by its pooled within-person deviation. The slope holds the previous feeling and social ratings fixed. The carry term measures how a next-interaction feature changes the association with the previous feeling. Intervals use 2,000 whole-person bootstrap draws. The ordinal items and the two 0–100 sliders retain their source identities.',
           'descriptive matrices filed',
           f"{total-sum(omissions.values())} of {total} registered estimates were available. Missing estimates in all pairs and episode pairs were {omissions['all']} and {omissions['episode']}, respectively. "+connection,
           'Both occasions are self-reported. Removing the best rank-one slope pattern can leave other shared influences. These cells have no registered directional decision.',headline)


def social_rule_report(unit):
    import csv
    data,receipt=summary(unit)
    replay, reference=proof('SOC1-replay')
    receipt['comparison_terminal_sha256']=reference['terminal_sha256']
    baseline={}
    with (replay/'execute_social.txt').open(encoding='utf8') as f:
        for r in csv.DictReader((l for l in f if not l.startswith('#')),delimiter='\t'):
            case=(r['set'],int(r['N']),float(r['spread']),r['form'],int(r['abilities']=='unequal'),
                  float(r['pride_step']),float(r['fear_step']))
            baseline[case]={k:float(r[k+'_med']) for k in ('h_last','recip','fight_first','fight_last','payoff')
                            if r[k+'_med']!='NA'}
    def directions(cells):
        def get(metric,form='FULL',spread=0.,n=24,unequal=0,step=.2):
            kind='BASE' if form=='NONE' else 'CONST' if step!=.2 else 'MAIN'
            return cells[kind,n,spread,form,unequal,step,.5][metric]
        contrasts={'fights declined':get('fight_first')-get('fight_last'),
                   'help was reciprocal':get('recip'),
                   'care increased reciprocity':get('recip')-get('recip','CARE_OFF'),
                   'sadness increased reciprocity':get('recip')-get('recip','SADNESS_OFF'),
                   'ranking exceeded status-off':get('h_last')-get('h_last','STATUS_OFF'),
                   'ranking exceeded rage alone':get('h_last')-get('h_last','NONE'),
                   'fear reduced ranking':get('h_last','FEAR_OFF')-get('h_last'),
                   'fear reduced fights':get('fight_last','FEAR_OFF')-get('fight_last'),
                   'fear improved payoff':get('payoff')-get('payoff','FEAR_OFF'),
                   'a larger status step increased ranking':get('h_last',step=.4)-get('h_last',step=.1)}
        for form in ('FULL','STATUS_OFF'):
            contrasts[form+' / unequal ability increased ranking at zero spread']=(
                get('h_last',form,unequal=1)-get('h_last',form))
            for n in (24,48):
                for low,high in ((0,.25),(.25,.5),(.5,1.)):
                    contrasts[f'{form} / {n} agents / ranking rose at spread {low} to {high}']=(
                        get('h_last',form,high,n)-get('h_last',form,low,n))
        return contrasts
    ref=directions(baseline)
    panels={s:{} for s in data['switches']}
    rows=[]
    for r in data['cases']:
        case=tuple(r['case'])
        switch=r['switch']
        medians={}
        for name,cell in r['measures'].items():
            if cell is None:
                continue
            med,low,high=cell
            label=f"{switch} / {case[0]} / {case[1]} agents / spread {case[2]} / {case[3]} / unequal {case[4]} / prior steps {case[5]}, {case[6]} / {name}"
            rows.append(field(label,med,r['worlds'],low,high,unit='invented worlds'))
            medians[name]=round(med,4)
        panels[switch][case]=medians
    readings=[]
    for switch,panel in panels.items():
        if set(panel)!=set(baseline):
            raise ValueError('Rule grid differs from the verified replay')
        new=directions(panel)
        rev=[k for k,x in new.items() if ref[k]*x<0]
        tied=[k for k,x in new.items() if x==0 and ref[k]!=0]
        label=switch.replace('_',' ')
        readings.append(label+' reversed '+(', '.join(rev) if rev else 'no measured direction')
                        +('. Tied at the reported precision: '+', '.join(tied) if tied else ''))
        for k,x in new.items():
            rows.append(field(label+' / directional comparison / '+k,x,30,kind='descriptive',unit='worlds per condition'))
    finish(unit,receipt,data,rows,'Which conclusions of the original social-world comparison change when one rule changes?',
           'Repeat the same 80 model conditions and seeds. Change status after every decisive contest, allow beliefs to decay by one percent a round, or scale the status step by four or eight.',
           'The Round 42 constructed social world and its verified 80-condition replay.',
           f"{len(data['cases'])} changed conditions with 30 invented worlds each. Each world ran for 4,000 rounds.",
           'Within each condition, the table gives the median and 10th and 90th percentiles across worlds. Signed comparisons use the four-decimal precision of the original replay. A shared contest gives neither agent a status win.',
           'descriptive model-rule comparison','. '.join(readings)+'.',
           'No threshold was registered for calling a hierarchy shallow or established. These comparisons concern the specified model and supply no human effect.',rows[0]['quantity'],status='invented simulation')


def social(unit):
    if unit=='SOC1-rules':
        return social_rule_report(unit)
    d,receipt=proof(unit)
    data=read(d/'execute_SUMMARY.json')
    rows=[]
    if unit=='SOC1-replay':
        first=(d/'execute_social.txt').read_bytes()
        second=(d/'verify_social.txt').read_bytes()
        reference=(bundle.BASE/'pf_social.txt').read_bytes()
        exact=first==reference
        line_only=first.replace(b'\r\n',b'\n')==reference.replace(b'\r\n',b'\n')
        if first!=second or exact!=data['matches_bytes'] or line_only!=data['matches_lines']:
            raise ValueError('Replay summary differs from its native files')
        rows.append(field('Identical tables across two native runs',int(first==second),2,kind='control',unit='native runs'))
        rows.append(field('Native table identical to supplied bytes',int(exact),data['data_rows'],kind='control',unit='conditions'))
        rows.append(field('Native table identical after line-ending comparison',int(line_only),data['data_rows'],kind='control',unit='conditions'))
        conclusion=('Both native tables and the supplied table are byte-identical.' if exact else
                    'Both native tables are byte-identical. The supplied table uses different line endings. All headers, labels and numerical rows match after comparing line endings.' if line_only else
                    'The native runs agree with each other and differ from the supplied table beyond line endings.')
        numeric=[line for line in first.decode('utf8').splitlines() if line and not line.startswith('#')]
        columns=numeric[0].split('\t')
        records=[l.split('\t') for l in numeric[1:]]
    elif unit=='SOC1-grid':
        columns=['set','N','spread','form','abilities','pride_step','fear_step','N_REP']
        columns += [k+'_'+q for k in data['measures'] for q in ('med','p10','p90')]
        records=[r['table'].split('\t') for r in data['cases']]
        conclusion='The table extends the original grid to 12 and 96 agents. Six forms at zero spread use 100 worlds per condition at 24 agents.'
    else:
        raise ValueError(unit)
    for cell in records:
        c=dict(zip(columns,cell,strict=True))
        label=f"{c['set']} / {c['N']} agents / spread {c['spread']} / {c['form']} / abilities {c['abilities']} / steps {c['pride_step']},{c['fear_step']}"
        for measure in ('h_first','h_last','spearman','fight_first','fight_last','recip','twoway','payoff'):
            vals=[c[measure+'_'+q] for q in ('med','p10','p90')]
            if 'NA' not in vals:
                med,low,high=map(float,vals)
                rows.append(field(label+' / '+measure,med,int(c['N_REP']),low,high,unit='invented worlds'))
    finish(unit,receipt,data,rows,'Do the specified rules produce a ranking and reciprocal help in invented groups?',
           'Reproduce rankings and help under matched and varying agent weights. The sheet gives no threshold for the presence of a ranking.',
           'The Round 42 social world. The supplied prior-art review identifies Puga-Gonzalez, Hildenbrandt and Hemelrijk (2009) as a model of hierarchy and reciprocation.',
           f'{len(records)} conditions. Each is summarized across independently seeded invented worlds.',
           'Each world runs for 4,000 rounds of paired encounters. The table shows medians with 10th and 90th percentiles across worlds. These ranges describe simulation variability.',
           'constructed comparison filed',conclusion,
           'Six chosen rules represent six affective channels. Their constants have no human fit. The simulation alone supplies no evidence about people.',rows[0]['quantity'],
           status='invented simulation')
