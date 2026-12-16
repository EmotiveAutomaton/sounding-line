"""Reviewed aggregate releases and live inventory for the December 16 interrupt."""
from pathlib import Path
from runners.stage14.common import filehash,read
from tools import week11_reports as r, week11_queue as q, r48_reports as rr

UNITS=['AQ2-bind','AQ2-all','AQ3-bind','AQ2-clean','AQ2-other','AQ3-next']
EXTRAS=['AQ2-extra-middle','AQ3-extra-balance']
FIRST='criticised_less_ignored'
OTHER='criticised_less_sidelined'


def actual(u):
    ident=('U28-' if u.startswith('AQ2-') else 'U31-')+u
    if u in EXTRAS and (q.STATE/'reviews'/(ident+'-repair1.json')).is_file():return ident+'-repair1'
    return ident


def label(s):
    return s.removeprefix('int_').removeprefix('status_').replace('_',' ')


def inventory(ready,published):
    lines=['## December 16 · Next interactions and activities','',
           'The [interrupt](../design/stage-15/week11/INTERRUPT_2026-12-16.md) uses AQ2 and AQ3 as the report IDs. '
           'The existing U28 diary and U31 time-use queues meter them separately under the Week 11 ceiling. '
           'The [handoff](../design/stage-15/week11/THEORY_HANDOFF_2026-12-16_ADDENDUM.md) assigns the simulation to a different project.',
           '', '| Unit | State | Report or owner |','|---|---|---|']
    rows=[]
    for u in UNITS+EXTRAS:
        ident=actual(u)
        d=q.gear.ROOT/ident
        f=rr.OUT/('W11-'+u+'.md')
        state='blocked'
        reason='Sounding Line · implementation and qualification'
        if (d/'COMPLETE.json').exists():
            if f.exists() and published.get(u)==filehash(f):
                state='landed'
                reason='[Verified report](r48/'+f.name+')'
            else:reason='Sounding Line · finished locally, publication check pending'
        elif (d/'FAILED.json').exists():reason='Sounding Line · inspect stopped attempt'
        elif (d/'RESERVATION.json').exists() and q.is_same_live_process(read(d/'RESERVATION.json')['native']):
            state='running'
            reason='Sounding Line · metered local CPU'
        elif ident in ready:
            state='runnable'
            reason='Sounding Line · qualified'
        elif u in ('AQ2-other','AQ3-next'):
            binding=q.gear.ROOT/actual(u[:3]+'-bind')
            if not (binding/'COMPLETE.json').exists():reason='Sounding Line · awaiting source counts'
            elif not read(binding/'execute_SUMMARY.json')['cells']['other_opens' if u=='AQ2-other' else 'bound']:
                reason='Sounding Line · closed at binding'
        charge=read(d/'COST.json')['charged_cpu_seconds'] if (d/'COST.json').is_file() else None
        if ident.endswith('-repair1'):
            charge=(charge or 0)+read(q.gear.ROOT/ident.removesuffix('-repair1')/'COST.json')['charged_cpu_seconds']
            reason+=' · includes original check failure'
        if charge is not None:reason+=f' · {charge:.2f} CPU-seconds'
        rows.append(dict(unit=u,attempt=ident,state=state,evidence=reason,finished=(d/'COMPLETE.json').exists(),
                         cpu_seconds=charge))
        lines.append(f'| {u} | {state} | {reason} |')
    base=[x for x in rows if x['unit'].count('-')==1]
    progress=dict(eligible=len(base),completed=sum(x['finished'] for x in base),filed=sum(x['state']=='landed' for x in base))
    lines[2:2]=[f"Interrupt package · {progress['filed']}/{len(base)} verified ({100*progress['filed']/len(base):.1f}%). "
                f"{progress['completed']} finished locally. Exploratory follow-ups count separately.",'']
    follow=[v for v in rows if v['unit'] in EXTRAS]
    opened=dict(eligible=len(follow),completed=sum(v['finished'] for v in follow),
                filed=sum(v['state']=='landed' for v in follow))
    lines[4:4]=[f"Exploratory work · {opened['filed']}/{len(follow)} verified ({100*opened['filed']/len(follow):.1f}%). "
                f"{opened['completed']} finished locally. The [two registrations](../design/stage-15/week11/AQ_FOLLOWUPS_2026-12-16.md) "
                "use the existing limits. AQ2-extra-middle follows AQ2-clean. AQ3-extra-balance follows AQ3-next.",'']
    specs=read(rr.SPECS)
    for v in rows:
        k='W11-'+v['unit']
        if k in specs:
            lines+=['','### ['+k+'](r48/'+k+'.md)','',*specs[k]['reader_block']]
    return lines+[''],dict(interrupt_units=rows,interrupt_progress=progress,exploratory_progress=opened)


def binding2(b,rows):
    def count(name,c):
        rows.append(r.field(name,c['pairs'],c['people'],kind='support',obs=c['pairs']))
    c=b['complete']
    count('Pairs with all twelve answers',c)
    count('Adjacent pairs before filtering',b['adjacent'])
    for k,v in b['feelings'].items():count('Both '+label(k)+' ratings',v)
    for t in ('later_floor','earlier_floor'):count(label(t),b[t])
    for t in ('partner_before_filter','partner'):
        for kind,n in b[t].items():count(label(t)+' / '+kind,n)
    for k,v in b['levels'].items():
        prefix=label(k)+' / '
        rows.append(r.field(prefix+'floor',v['floor'],v['people'],obs=v['answers']))
        for j,(n,s) in enumerate(zip(v['counts'],v['shares']),1):
            rows.append(r.field(prefix+f'level {j} count',n,v['people'],obs=v['answers']))
            rows.append(r.field(prefix+f'level {j} share',s,v['people'],obs=v['answers']))
    question='How often can we compare two consecutive interactions reported on the same day?'
    prediction='The different-kind comparison requires at least 3,000 complete pairs with two distinct reported partner kinds.'
    sample=f"{c['pairs']:,} pairs from {c['people']:,} people had all six features on both reports."
    method=('Form consecutive pairs within each person and day before removing any missing ratings. Count levels over '
            'answered interaction reports once per item, including reports without a neighbor. Use the first answered partner kind.')
    body=(f"The later report had all four unpleasant features at their lowest level in {b['later_floor']['pairs']:,} pairs. "
          f"The earlier report did so in {b['earlier_floor']['pairs']:,}. "
          f"Partner kinds differed in {b['partner']['different']['pairs']:,} pairs. "
          +('The different-kind comparison opens.' if b['other_opens'] else 'The different-kind comparison stays closed.'))
    return question,prediction,sample,method,body,[sample,body]


def fmt(v,key='est'):
    if v.get(key) is None:return 'not estimable'
    point=f"{v[key]:.4f}"
    return point+(f" [{v['lo']:.4f}, {v['hi']:.4f}]" if 'lo' in v else '')


def put(rows,name,v,n,obs='',key='est',kind='descriptive'):
    val=v.get(key)
    rows.append(r.field(name,'' if val is None else val,n,v.get('lo',''),v.get('hi',''),kind,obs))


def diary(u,a,rows):
    cut=u.split('-')[-1]
    cells=a['cells']
    interpretation=a['reading']
    focal=['int_angry','int_excluded']
    questions={'all':'Do criticism and being ignored predict different feelings at the next interaction?',
               'clean':'Does the pattern persist when the rated interaction has minimal unpleasant features?',
               'other':'Does the pattern persist when the reported kind of partner changes?'}
    prediction=('Criticism minus being ignored must be positive for anger and negative for exclusion after subtracting the reverse fit. '
                'Both ordered intervals must clear zero. The advance guess was anger alone.')
    names={'int_angry':'anger','int_excluded':'exclusion','int_lonely':'loneliness'}
    names.update({k:label(k) for k in cells if k not in names})
    def support(z):
        return z['counts']['strata'],z['counts']['rows']
    def pair_text(k,d):
        n,o=support(cells[k][d])
        return f'{o:,} report pairs from {n:,} people'
    sample=f"Forward fits used {pair_text(focal[0],'forward')}. Reverse fits used {pair_text(focal[0],'mirror')}."
    if any(support(cells[k][d])!=support(cells[focal[0]][d]) for k in cells for d in ('forward','mirror')):
        sample='For anger, '+sample[0].lower()+sample[1:]+' Counts for the other feelings appear separately.'
    choice={'all':'All complete pairs were eligible.',
            'clean':'The outcome report had all four unpleasant features at their lowest level. The eligible pairs change when time reverses. Only respect and comfort vary among the held features.',
            'other':'Both reports named a partner kind and the first answered kinds differed.'}[cut]
    method=('Pair consecutive interaction reports from each person on the same day. '+choice+
            ' Read each feeling from six features of the other interaction while holding the features of its own interaction. '
            'Leave the earlier feeling out. Subtract the reverse estimate from the forward estimate. '
            'Use 200 shared whole-person draws for anger, exclusion and loneliness, treating repeated copies as separate people. '
            'Intervals for the differences use the paired draws. Other feelings have point comparisons only. '
            'Single-direction coefficient intervals are the operator’s own uncertainty estimates. '
            'The linear form gives scale only. In each difference row, people count the union across directions.')
    short=[]
    for k in focal:
        item=cells[k]
        primary=item['contrasts'][FIRST]
        for form in ('ordered','linear'):
            z=primary[form]
            put(rows,names[k]+' / criticised less ignored / '+form+' / forward less mirror',z.get('difference',{}),
                item['people_union'],kind=('positive' if k==focal[0] else 'negative') if form=='ordered' else 'descriptive')
        short.append(f"{names[k].capitalize()}, criticism minus being ignored, forward less reverse. "
                     f"Ordered {fmt(primary['ordered'].get('difference',{}))}. Linear {fmt(primary['linear'].get('difference',{}))}.")
    issues=[]
    for k,item in cells.items():
        for side in ('forward','mirror'):
            z=item[side]
            n,o=support(z)
            title=names[k]+' / '+side
            if z['void']:issues.append(title+' '+z['reason'])
            for c in ('rows','strata_in_pairs','pairs'):
                if c in z['counts']:
                    desc={'rows':'report pairs','strata_in_pairs':'people with comparisons','pairs':'within-person comparisons'}[c]
                    rows.append(r.field(title+' / '+desc,z['counts'][c],n,kind='support',obs=o))
            for form,column in (('ordered','coef'),('linear','linear')):
                for name,v in (z.get(column) or {}).items():
                    put(rows,title+' / '+form+' / '+label(name).replace('src ','source '),v,n,o)
        for contrast,forms in item['contrasts'].items():
            for form,entry in forms.items():
                title=names[k]+' / '+label(contrast)+' / '+form
                if k in focal and contrast==FIRST:directions=('forward','mirror')
                else:directions=('forward','mirror','difference')
                for side in directions:
                    n,o=support(item[side]) if side!='difference' else (item['people_union'],'')
                    put(rows,title+' / '+('forward less mirror' if side=='difference' else side),entry.get(side,{}),n,o)
                if item['requested']:
                    rows.append(r.field(title+' / complete paired draws',entry['completed'],item['people_union'],kind='control',obs=item['requested']))
                    if 'unavailable' in entry:issues.append(title+' '+entry['unavailable'])
    reading=interpretation['primary']
    conclusion='The registered reading was “'+reading+'”.'
    if interpretation['secondary_only']:conclusion+=' Only a secondary form holds.'
    secondary=[]
    for k,key in (('int_lonely',FIRST),('int_excluded',OTHER),('int_lonely',OTHER)):
        val=cells[k]['contrasts'][key]['ordered']
        secondary.append(names[k]+' after criticism versus being '+key.split('_')[-1]+' '+fmt(val.get('difference',{})))
    body=conclusion+' '+' '.join(short)+' The three secondary ordered differences were '+', '.join(secondary)+'.'
    if issues:body+=' Unavailable fits or draws were '+', '.join(issues)+'. The linear figures never decide a leg.'
    if cut=='clean' and cells[focal[0]]['contrasts'][FIRST]['ordered'].get('difference',{}).get('hi',1)<0:
        conclusion+=' The anger difference ran in the opposite direction to the prediction.'
        body+=' The anger difference ran in the opposite direction to the prediction.'
    return questions[cut],prediction,sample,method,body,[choice+' '+sample,*short,conclusion]


def binding3(b,rows):
    a=b['after']
    p=b['before']
    for title,k in [('Next','after'),('Previous','before')]:
        v=b[k]
        for name,col,size in [('readable matched pairs','matched','matched_people'),('activities present','held','people'),
                              ('known companions','readable','readable_people'),('start times recorded','valid_start','people')]:
            rows.append(r.field(title+' / '+name,v[col],v[size],kind='support',obs=v[col]))
        rows.append(r.field(title+' / people with two or more neighbors',v['two_or_more'],v['people'],kind='support'))
        for fam,ct in v['by_family'].items():
            rows.append(r.field(title+' / family '+fam+' / readable companions',ct['readable'],ct['held'],
                                unit='neighboring activities',kind='support',obs=ct['held']))
    rows.append(r.field('Pairs matched before requiring readable companions',b['matched'],b['matched_people'],kind='support',obs=b['matched']))
    rows.append(r.field('Rated episodes with start clock '+b['clock'],b['valid_start'],b['people'],kind='support',obs=b['episodes']))
    question='How many equally happy episode pairs have readable neighboring activities?'
    prediction='The matched comparison requires at least 500 pairs with known companions on the following activities. The adjusted fit requires the activity codes, companions and clock.'
    sample=f"{b['episodes']:,} episodes from {b['people']:,} people gave {b['matched']:,} pairs from {b['matched_people']:,} people before checking companions."
    method=('Within a person and year, join only the immediately adjacent activity numbers. Match two episodes when happiness is equal and sadness and stress move in opposite directions. '
            'Keep conflicting and missing companions unknown. The source clock is '+b['clock']+'. The family rows count available neighbors in each two-digit activity family.')
    conclusion='Both forms can run.' if b['form_a'] else 'Only the adjusted form can run.' if b['bound'] else 'The source does not bind.'
    body=(f"Companions were known for both following activities in {a['matched']:,} pairs from {a['matched_people']:,} people "
          f"and for both preceding activities in {p['matched']:,} pairs from {p['matched_people']:,} people. "+conclusion)
    return question,prediction,sample,method,body,[sample,body,'This step counts usable pairs. It makes no comparison of what people chose.']


def middle(a,rows):
    question='Does the anger difference persist when both directions use the same middle interaction?'
    prediction=('Exploratory follow-up to [the reflected comparison](W11-AQ2-clean.md). The negative direction recurs only '
                'if the entire ordered anger interval is below zero. Exclusion is secondary.')
    method=('Within a person and day, take consecutive triplets before filtering. Require all six features and the '
            'feeling at each report. All four unpleasant features of the middle interaction must be at their floors. '
            'Hold respect and comfort there. Compare criticism minus being ignored on the preceding report with the same '
            'contrast on the following report. Use the middle feeling both times. Subtract the latter fit from the former '
            'on 200 paired draws of people. Fewer than 20 people with comparisons or an incomplete interval leaves the direction open.')
    short=[]
    samples=[]
    for k,name in [('int_angry','Anger'),('int_excluded','Exclusion')]:
        cell=a['cells'][k]
        if not cell['people_union']:
            rows.append(r.field(name+' / no complete triplets',0,0,kind='support',obs=0))
            samples.append('No triplets qualified for '+name.lower()+'.')
            continue
        n=cell['people_union']
        f=cell['forward']['counts']
        m=cell['mirror']['counts']
        if any(f[key]!=m[key] for key in ('rows','strata','strata_in_pairs','pairs')):raise ValueError('Unequal samples')
        if n!=f['strata']:raise ValueError('Unequal person sets')
        samples.append(f"{name} used {f['rows']:,} middle interactions from {n:,} people. "
                       f"{f['strata_in_pairs']:,} people contributed comparisons with different ratings.")
        short.append('For '+name.lower()+', the result was '+cell['description']+'. '+
                     ' '.join(v.capitalize()+' '+fmt(cell['contrasts'][FIRST][v].get('difference',{}))+'.'
                              for v in ('ordered','linear')))
        for form in ('ordered','linear'):
            entry=cell['contrasts'][FIRST][form]
            for d,title in [('difference','earlier less later'),('forward','earlier source'),('mirror','later source')]:
                put(rows,name+' / '+form+' / '+title,entry.get(d,{}),n,f['rows'])
            rows.append(r.field(name+' / '+form+' / paired draws',entry['completed'],n,kind='control',obs=cell['requested']))
            if 'unavailable' in entry:short.append(name+' '+entry['unavailable'])
        for label_text,key in [('middle interactions','rows'),('people with comparisons','strata_in_pairs'),('comparisons','pairs')]:
            rows.append(r.field(name+' / '+label_text,f[key],n,kind='support',obs=f['rows']))
    body=' '.join(short+['The matched comparison changes which days and people qualify. Differences in interval overlap cannot establish a difference between samples.'])
    return question,prediction,' '.join(samples),method,body,[
        'Exploratory. The same middle report supplies the feeling for both estimates. Compare criticism with being ignored on the earlier report, then subtract that comparison on the later report.',
        *samples,*short]


def timeuse(u,a,rows):
    extra='-extra-' in u
    names={'company':'company','alone':'alone','skilled':'skilled activity','television':'television','body':'bodily activity'}
    samples=[]
    readings=[]
    rank=[]
    details=[]
    for form in ('A','B','Shared','Balanced'):
        if form not in a['forms']:continue
        bank=a['forms'][form]
        matched=form!='B'
        counts='pairs' if matched else 'episodes'
        title={'A':'Matched pairs','B':'Adjusted fit','Shared':'Same pairs in both directions',
               'Balanced':'Same happiness and total sadness plus stress'}[form]
        first=bank['cells']['company']
        f,m=first['forward'],first['mirror']
        samples.append(f"{title} for company used {f[counts]:,} {counts} from {f['people']:,} people for the following activity "
                       f"and {m[counts]:,} {counts} from {m['people']:,} people for the preceding activity.")
        d=first['difference']
        scale='share difference' if matched else 'ordered log-odds contrast'
        readings.append(f"{title}, company. The {scale} after the episode minus the one before was {fmt(d,'estimate')}, {d['reading']}.")
        for kind,word in names.items():
            item=bank['cells'][kind]
            name=title+' / '+word
            for key,direction in [('difference','forward less mirror'),('forward','forward'),('mirror','mirror')]:
                z=item[key]
                label_text=name+' / '+direction
                size=z.get('people','')
                unit='people'
                if key=='difference':
                    if extra:size=item['forward']['people']
                    else:size=item['completed'];unit='paired shuffles'
                val=z.get('estimate')
                rows.append(r.field(label_text+' / '+z['reading'],'' if val is None else val,size,
                                    z.get('lo',''),z.get('hi',''),obs=z.get(counts,''),unit=unit))
                if 'linear' in z:
                    rows.append(r.field(label_text+' / linear scale only',z['linear'],size,obs=z.get(counts,''),unit=unit))
                if key=='difference':continue
                for field in ('sadder','stressed'):
                    # The shuffle band belongs to the difference. Its two components are point estimates.
                    if field in z:
                        rows.append(r.field(label_text+' / share for '+field,z[field],size,obs=z[counts]))
                if 'counts' in z:
                    for measure,lbl in [('pairs','different-outcome comparisons'),('strata_in_pairs','people with comparisons')]:
                        rows.append(r.field(label_text+' / '+lbl,z['counts'][measure],size,kind='support',obs=z[counts]))
                if z.get('dropped'):rank.append(word+' '+direction+' dropped '+', '.join(z['dropped']))
                if z.get('reason'):details.append(label_text+' '+z['reason'])
            rows.append(r.field(name+' / complete paired shuffles',item['completed'],bank['shuffles'],kind='control',unit='requested shuffles'))
        if bank['void']:details.append(title+' unavailable draws '+str(bank['void']))
        if bank['changed_rank']:details.append(title+' changes in rank '+str(bank['changed_rank']))
    caution='With five kinds, one outside its band by chance alone is expected in about one run in four.'
    method=('Compare the activity immediately after a rated episode with the activity immediately before it. '
            'Company uses companion codes 20, 21, 24, 25, 51, 53 and 54. Alone uses only 18 or 19. Other known company can fall outside both categories. '
            'The other kinds use [the original activity codes](W11-U31-bind.md). '
            'In matched pairs, happiness ties and the sadder episode has less stress. '
            'Subtract the more stressful episode’s share from the sadder episode’s share. '
            'Rebuild the pairs after each of 1,000 shuffles of intact six-rating rows within each person. ')
    if extra:
        question='Does matching the sum of sadness and stress change the comparison of company?'
        method+=('Both directions must have known companions for both episodes. The tighter comparison additionally '
                 'matches the sum of sadness and stress. Both cuts use the same shuffles. The sum weights the two scales equally. ')
        for key,word in names.items():
            z=a['change'][key]
            n=a['forms']['Balanced']['cells'][key]['forward']['people']
            put(rows,'Tighter less common / '+word+' / '+z['reading'],z,n,key='estimate')
            rows.append(r.field('Tighter less common / '+word+' / paired changes',z['completed'],1000,kind='control',unit='requested shuffles'))
        delta=a['change']['company']
        readings.append(f"With the total matched, the after-minus-before difference in company changed by {fmt(delta,'estimate')}, {delta['reading']}.")
        method+=('The last comparison subtracts the common-set difference from the tighter one within each shuffle. '
                 'This separate exploratory check requires at least 20 people and all 1,000 draws. '
                 'The tighter set falls below the 500 pairs required to open the original matched comparison. '
                 'The original test stands on its own sample. No direction was predicted. ')
    else:
        question='At equal happiness, do sadder and more stressful episodes precede different activities?'
        meta=a['families']
        method+=('The adjusted ordered fit compares the sadness and stress coefficients in a model containing all six ratings, '
                 'current company and solitude, activity family and four-hour start bands. The first time band and family '
                 +meta['reference']+' are the references. Families with fewer than 500 observations were pooled ('+
                 (', '.join(meta['pooled']) or 'none')+'). Check within-person rank for each fit. '
                 +('Rank exclusions were '+', '.join(rank)+'. ' if rank else 'No columns were dropped. ')+
                 'Its 200 shuffles move only the six ratings. The linear scale is descriptive. ')
    method+=('Use the same shuffle in each direction. Brackets give the central 95% of shuffled estimates for that quantity, '
             'including the forward difference less its reverse. The individual shares have no bands. '
             'These reference bands describe shuffles. They do not estimate sampling uncertainty.')
    if any(v['lower'] != '' or v['upper'] != '' for v in rows if ' / share for ' in v['quantity']):
        raise ValueError('A component share inherited a contrast band')
    if not extra:
        v=a['forms']['B']['cells']['company']
        if (v['forward']['reading'],v['mirror']['reading'],v['difference']['reading'])==('inside the band','outside the band','outside the band'):
            readings.append("The adjusted difference came from the preceding activity. Following company stayed within its band.")
    body=' '.join(readings+[caution]+details)
    prefix='Exploratory. ' if extra else ''
    return question,prefix+'No direction was specified. Company comes first.',' '.join(samples),method,body,[
        'Compare the sadder episode with the more stressful one at equal happiness. Company follows the survey code list and excludes some types of companions. Brackets show the middle 95% of within-person shuffles.',
        *samples,*readings,caution,'The comparison cannot distinguish the theory from a tracker of five needs.']


def release(u):
    ident=actual(u)
    d,rec=r.proof(u,ident)
    t=read(d/'COMPLETE.json')
    rev=q.STATE/'reviews'/(ident+'.json')
    if not (t['unit']==ident and filehash(rev)==filehash(d/'LOCAL_REVIEW.json')==t['review_sha256']):
        raise ValueError('Wrong review')
    usage=read(d/'EXECUTE_JOB_USAGE.json')
    if not (usage['exit_code']==0 and usage['includes_all_descendants_and_exited_processes']
            and usage['cpu_seconds']==rec['cost_cpu_seconds']<=read(rev)['cap']):
        raise ValueError('Invalid meter')
    a=read(d/'execute_SUMMARY.json')
    if a['unit']!=ident:raise ValueError('Wrong unit')
    rec.update(aggregate=a,review_sha256=filehash(rev))
    if ident.endswith('-repair1'):
        original=ident.removesuffix('-repair1')
        old=q.gear.ROOT/original
        review=q.STATE/'reviews'/(original+'.json')
        failed=read(old/'FAILED.json')
        cost=read(old/'COST.json')
        first=read(old/'EXECUTE_JOB_USAGE.json')
        if not (failed['unit']==original and failed['reason'].endswith("has no attribute 'check'")
                and filehash(review)==filehash(old/'LOCAL_REVIEW.json')
                and first['exit_code']==0 and first['includes_all_descendants_and_exited_processes']
                and first['cpu_seconds']==cost['charged_cpu_seconds']
                and cost['reservation_sha256']==filehash(old/'RESERVATION.json')
                and read(old/'execute_SUMMARY.json')==dict(a,unit=original)):
            raise ValueError('Unmatched prior attempt')
        rec['prior_attempt']=dict(unit=original,failed_sha256=filehash(old/'FAILED.json'),
                                  review_sha256=filehash(review),aggregate_sha256=filehash(old/'execute_SUMMARY.json'),
                                  cpu_seconds=first['cpu_seconds'],reason=failed['reason'],exact_replay=True)
        rec['combined_cpu_seconds']=rec['cost_cpu_seconds']+first['cpu_seconds']
        if rec['combined_cpu_seconds']>read(review)['cap']:raise ValueError('Excess combined charge')
    rows=[]
    source=('OpenESM 0057, first wave.' if u.startswith('AQ2') else 'American Time Use Survey, Well-Being Module and Basic Activity and Who files, 2010, 2012, 2013 and 2021.')
    if u=='AQ2-bind':fields=binding2(a['cells'],rows)
    elif u=='AQ3-bind':fields=binding3(a['cells'],rows)
    elif u=='AQ2-extra-middle':fields=middle(a,rows)
    elif u.startswith('AQ2-'):fields=diary(u,a,rows)
    else:fields=timeuse(u,a,rows)
    question,prediction,sample,method,basis,paragraph=fields
    block=paragraph+[a['limit']]
    if len(block)>12 or any('\n' in x for x in block):raise ValueError('Reader block too long')
    if not rows or len(set(v['quantity'] for v in rows))!=len(rows):raise ValueError('Missing or repeated labels')
    s=dict(question=question,prediction=prediction,sample=sample,source=source,method=method,
           basis=basis,limit=a['limit'],verdict=a['decision'],reader_block=block,
           withheld='Only aggregate evidence is released. Individual records stay private.',
           headline=rows[0]['quantity'],status='aggregate report')
    r.register(u,rows,rec,s)
