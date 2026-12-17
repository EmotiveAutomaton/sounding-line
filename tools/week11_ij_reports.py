"""File seven-part public reports from verified aggregate jobs and source support only."""
from pathlib import Path
import sys
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import read,filehash
from runners.drive.cards import week11_ij as ij
from tools import week11_queue as q,week11_reports as r,r48_reports as rr
from tools.week11_ij_inventory import closures,attempt

EXTRA=('AQ13-extra-nulls','AQ7-extra-nulls')

def proof(tag):
    a=attempt(tag)
    d,rec=r.proof(tag,a)
    terminal=read(d/'COMPLETE.json')
    usage=read(d/'EXECUTE_JOB_USAGE.json')
    review=q.STATE/'reviews'/(a+'.json')
    rev=read(review)
    if not (a==rev['unit']==terminal['unit'] and filehash(review)==filehash(d/'LOCAL_REVIEW.json')==terminal['review_sha256']
        and rev['pins'][str(ij.SHEET)]==ij.SHA==filehash(ij.SHEET) and usage['exit_code']==0
        and usage['includes_all_descendants_and_exited_processes'] and usage['cpu_seconds']==rec['cost_cpu_seconds']<=rev['cap']):
        raise ValueError('Receipt mismatch '+a)
    data=read(d/'execute_SUMMARY.json')
    assert data['unit']==a
    rec.update(review_sha256=filehash(review),sheet_sha256=ij.SHA,aggregate=data)
    if '-retry' in a:
        prior=[]
        for suf in ['','-retry1']:
            p=q.gear.ROOT/('U10-'+tag+suf)
            if p==d:break
            cost=read(p/'COST.json')
            assert cost['reservation_sha256']==filehash(p/'RESERVATION.json')
            assert filehash(p/'LOCAL_REVIEW.json')==filehash(q.STATE/'reviews'/(p.name+'.json'))
            term=next(i for i in [p/'FAILED.json',p/'PAUSED.json'] if i.is_file())
            prior.append(dict(attempt=p.name,terminal_sha256=filehash(term),charged=cost['charged_cpu_seconds'],reason=read(term).get('reason')))
        rec.update(prior=prior,all_attempts_cpu_seconds=rec['cost_cpu_seconds']+sum(z['charged'] for z in prior))
    return data,rec

def support(tag):
    n=ij.UNITS[tag]
    bind={13:10,4:4,5:5,12:12,11:11}[n]
    parent={12:'AQ12-cal-0062',11:'AQ11-next'}.get(n,f'AQ{bind}-bind')
    p=ij.parent(parent)
    d,ref=r.proof(parent,p)
    y=read(d/'execute_SUMMARY.json')['cells']
    if n==13:
        v=y['adjacent']['under_minutes']['90']
        data=dict(pairs=v['pairs'],people=v['people'],required_pairs=3000)
    if n==4:
        data={v['earlier']+' then '+v['later']:dict(pairs=v['pairs'],people=v['people'])
           for v in y['0057']['support'] if v['earlier'] in ('status only','belonging only') and v['later'] in ('respect only','comfort only')}
    if n==5:data=dict(people=y['focused']['0076']['items']['self_esteem']['people_20'],required=100)
    if n==12:data=dict(codes=y['eligible_codes'],required=4)
    if n==11:data=dict(people=y['both'],required=100)
    section=ij.SHEET.read_text('utf8').split('### AQ'+str(n)+'.',1)[1]
    limit=section.split('- **Limit.** ',1)[1].splitlines()[0]
    agg=dict(unit=tag,cells=data,decision='closed by support',limit=limit)
    return agg,dict(unit=tag,attempt=None,completed=read(q.gear.ROOT/'U10-AQ10-count/COMPLETE.json')['at'] if n in [4,5,13] else ref['completed'],
                    cost_cpu_seconds=0,aggregate=agg,source_receipt=ref,sheet_sha256=ij.SHA)

def walk(v,path=''):
    # Every numeric field comes from the aggregate. Interval estimates stay paired.
    if isinstance(v,dict):
        if 'est' in v and isinstance(v['est'],(int,float)):
            yield path,v['est'],v.get('lo',''),v.get('hi','')
            v={k:z for k,z in v.items() if k not in ('est','lo','hi')}
        for k,z in v.items():
            if k in ('void_seeds','held','converged','moderated'):continue
            yield from walk(z,(path+' / ' if path else '')+k.replace('_',' '))
    elif isinstance(v,list):
        for j,z in enumerate(v):yield from walk(z,path+' / '+str(j+1))
    elif isinstance(v,(int,float)):
        yield path,int(v) if isinstance(v,bool) else v,'',''

SOURCES={10:'OpenESM 0057, first wave, CC BY 4.0.',13:'OpenESM interaction diary, first wave, CC BY 4.0.',
         4:'OpenESM 0057, first wave, CC BY 4.0.',5:'OpenESM 0076, CC BY 4.0.',
         7:'Phone game, released task projection, CC0. A running total can be reconstructed. Its display was not established.',
         11:'Ultimatum game, public Study 1, responder trials. Retained terms allow aggregate tests.',
         8:'Keyed first-meeting edition, version 1, tests only.',12:'OpenESM 0062, momentary form.',
         14:'Previously released aggregate reports in this repository.'}

def describe(tag,z):
    v=z['cells']
    if tag=='AQ13-extra-nulls':
        assert v['draws']==len(v['cells'])*20==160
        for name,key in (('anger','Q1'),('joint','Q2d')):
            assert v[name]==sum(c[key]['hits'] for c in v['cells'].values())
        return ('Exploratory. How often do new diaries cross either original cutoff?',
                'Count each estimate strictly below its original floor. The full rule also requires an interval check.',
                'Simulate 20 diaries in each of eight conditions without the target effect. Keep diary 0056’s sample sizes, weights, spread and both cutoffs fixed. Use new seeds 20000 through 20159. Q1 measures the anger contrast and Q2d measures the joint contrast.',
                f"Of {v['draws']} diaries, {v['anger']} crossed the anger cutoff and {v['joint']} crossed the joint cutoff. These counts bound possible passes of the full rule in these draws only.",
                v['draws'],'simulated diaries','anger')
    if tag=='AQ7-extra-nulls':
        assert v['draws']==sum(len(c['games']) for c in v['cells'].values())==40
        assert all(len(c['games'])==20 for c in v['cells'].values())
        assert v['hits']==sum(c['hits'] for c in v['cells'].values())
        return ('Exploratory. How often do new games falsely suggest a jump at break-even?',
                'The interval must lie above zero and the estimate must exceed the original maximum.',
                'Keep the original fifth of players, options, play averages and win share. Simulate 20 games with no total effect and 20 with a smooth effect, using seeds 30000 through 30039. Apply both parts of the original rule to every game.',
                f"The rule passed in {v['cells']['nothing']['hits']} of 20 games with no effect and {v['cells']['smooth']['hits']} of 20 with a smooth effect. With only 20 draws per condition, rare false alarms remain possible.",
                v['draws'],'simulated games','hits')
    n=ij.UNITS[tag]
    people=z.get('people',v.get('people',0))
    label='people'
    head=None
    question=tag
    basis=z.get('note','')
    pred='Description only. No direction receives a reading.'
    method='The design uses complete records and preserves the original unit of observation.'
    if tag=='AQ11-next' and z['decision']=='closed by support':
        return ('Did enough people both refuse and accept low offers?', 'At least 100 people must have made both choices.',
                'Use the responder’s own trials. Include every tie at the lower third of offer amounts. Count each responder once.',
                f"Of {people} responders, {v['both']} made both choices. Holding ties together puts {v['low_share']:.1%} of offers in the lower group. Neither the consecutive-trial comparison nor the first-six check opens.",people,label,None)
    if tag=='AQ12-cal-0062' and not v['opens']:
        return ('Are enough settings common in diary 0062 to test for a third pattern?', 'Four settings must each account for at least five percent of prompts.',
                'Count every nonmissing location on the momentary form before fitting or simulating any outcomes. Treat the location codes as separate categories.',
                f"Only {v['eligible_codes']} of {len(v['counts'])} settings reached the minimum. The count excludes {v['missing_location']:,} prompts with no recorded location. No simulated or observed rank was fitted.",v['prompts'],'answered prompts','eligible codes')
    if z['decision']=='closed by support':
        return ('Does the source meet the registered minimum for '+tag+'?', 'Check availability before comparing outcomes.',
                'Use the prior source counts. No additional fit was run.',closures()[tag],1,'source check',None)
    if tag=='AQ10-count':
        question='How many days allow a comparison of company at the following prompt?'
        pred='Require 1,000 days with variation in the next report from 300 or more people.'
        method='Keep interaction reports with both adjacent prompts answered on the same day. Count days separately within people. Pool two-hour creation bands under 5% into the next band, or backward at the end.'
        basis=f"{v['entering_days']:,} days from {v['entering_people']:,} people qualify. The company test opens."
        head='entering days'
    if tag=='AQ13-replay-0057':
        question='Does the new paired runner reproduce the earlier diary comparison?'
        pred='Require exact agreement on 27 quantities before using the second diary.'
        method='For anger, exclusion and loneliness compare criticism with being ignored. Reverse the two reports and repeat. Cluster each ordered fit by person and use 200 shared draws of people for the difference.'
        people=v['int_angry']['people']
        basis='All 27 estimates and interval endpoints reproduce W11-AQ2-all exactly. This checks the runner on known data.'
    if tag=='AQ13-bind-0056':
        question='Which pairs in diary 0056 can enter the two time directions?'
        people=v['joint']['people']
        method='Form adjacent same-day interaction pairs first. Require five features on both reports and both answers for the named feeling. Quiet means four adverse features at their minimum on the answer side.'
        basis=f"The joint analysis can use {v['joint']['pairs']:,} pairs from {people} people. The two time directions use the same complete records before any quiet cut."
        head='joint / pairs'
    if tag=='AQ13-table-0057':
        question='Exploratory. What follows each of fourteen feelings in diary 0057?'
        people=v['int_angry']['people']
        method='Read the six individual features and two contrasts in both directions. Keep all six features on the answer side. For six prespecified feelings compare directions in 200 joint draws of people. The other eight have point estimates only.'
        basis='The directions were selected with this diary in view. Each contrast and each floor share is shown for comparison with the second source.'
        head='int angry / results / int angry / criticised less ignored / difference'
    if tag=='AQ13-cal-0056':
        question='How far can the forward and reverse fits separate without typed friction?'
        people,label=20,'diaries per cell'
        pred='Find the lowest point in eight absent cells. Require 16 of 20 below it at a planted size to define a detectable mean.'
        method='Use 260 made diaries, seeds 1000 to 1259. The first maker uses the held AQ2 weights and tunes entry counts on plain diaries. The second includes asymmetric onsets and a shared quarrel. Read point estimates only. Q1 compares criticism with ignoring for anger. Q2 compares sidelining with ignoring for anger and shame, then subtracts the two.'
        basis='The table gives the extremes and the recovered plant, if any, for each registered comparison. An unrecovered size cannot license a missed reading.'
        head='bounds / Q1 / floor'
    if n==13 and tag.endswith('0056') and tag.split('-')[1] not in ('cal','bind'):
        part=tag.split('-')[1]
        question={'anger':'Does anger in 0056 repeat the direction for criticism versus ignoring?',
                  'cross':'Do anger and shame separate on sidelining versus ignoring in 0056?',
                  'clean':'Do the estimates change with a quiet answer report?',
                  'other':'Do the estimates change across different partner categories?',
                  'halves':'Do the estimates recur in two halves of people?'}[part]
        method='Use adjacent reports with five features held on each side. On the quiet cut four features are constant on the answer side and drop out. Share 200 draws of people across time directions and across the two feelings in the joint contrast. Retain each direction separately.'
        people=sum(next(iter(t.values()))['people'] for t in v.values())
        if part in ('anger','cross'):
            pred='The forward contrast less its mirror falls below the made floor. Apply the interval and far-side rules of AQ13 in order.'
            head='anger / anger / results / int angry / criticised less ignored / difference' if part=='anger' else 'cross / cross / joint / sidelined less ignored'
            basis='The rule compares the paired estimate with the calibrated extremes. A missed reading also requires a recovered plant.'
        else:basis='This restriction checks stability only. The quiet cut selects on the answer report.'
    if tag=='AQ10-cal-company':
        question='How often do made diaries give opposing signs for reports of company?'
        pred='Fewer than two false regulates readings per twenty diaries in each absent cell. Report the first isolated regulation recovered in at least sixteen.'
        method='Use the actual day lengths, company share, two floors and pooled clock-band shares. Draw the two categorical controls independently at their marginal proportions. Use 22 cells of 20 diaries, seeds 1000 through 1439. Fit each feeling separately within days and reverse time. The calibration precedes the shuffle check.'
        people,label=20,'diaries per cell'
        void=sum(c['void_count'] for c in v['summaries'].values())
        basis=f"The first attempt stopped on a nonconvergent fit. The repeat retained all seeds. {void} diaries lack a complete pair of fits and contribute no estimate. For admission, count each unavailable null diary as a possible alarm and each unavailable plant as unrecovered. Cells failing that conservative check include "+(', '.join(v['failed_cells']) or 'none')+'.'
        head='null alarms'
    elif n==10 and tag!='AQ10-count':
        question={'company-check':'Do both feelings go with lower pleasure for the same person?',
          'company-0057':'Does company follow loneliness and shame in opposite directions?',
          'company-0056':'What follows shame alone in diary 0056?',
          'company-near':'What changes when both gaps are at most three hours?',
          'company-halves':'Do comparable signs occur in two halves of people?',
          'company-all':'How do the interaction and no-interaction forms compare?',
          'company-table':'What follows the remaining feelings and pleasure?',
          'company-person':'What changes when comparisons span the whole person?',
          'same':'Does the next interaction have the same kind of partner?',
          'help':'What goes with reported help at the next interaction?'}[tag[5:]]
        method='Use consecutive answered prompts on a single day. Compare each feeling separately, with pooled clock bands and interaction and partner categories held. Cluster by person. For company, hold the earlier prompt and interchange the two neighbors for the reverse comparison. The difference interval combines the two standard errors in quadrature.'
        if tag.endswith('check'):
            method='Fit pleasure fifths on each feeling separately inside a person, using average ranks for ties and the ordered slope. The table also gives mean levels by interaction and partner category.'
        if tag.endswith('person'):method+=' Compare within people instead of days.'
        if tag.endswith('all'):method+=' Record both forms separately and together. Include an indicator for the form in the combined fit.'
        if tag.endswith('same'):method+=' Restrict the next prompt to interactions with known partner categories.'
        if tag.endswith('help'):method+=' Use the next reported interaction on the same day for the helping rating.'
        if tag.endswith('0057'):
            pred='Loneliness goes with more company next and shame with less. Both must go with lower pleasure. A backward crossing in the same direction or more than ten extreme shuffles in either leg removes a directional reading.'
            head='int lonely / forward'
        if not basis:basis='This is a diagnostic comparison. It supplies no separate directional decision.'
    if n==7:
        part=tag[4:]
        question={'cal':'Can a smooth response to losses look like a jump at the starting total?',
                  'even':'Do players gamble more when just below their starting total?',
                  'all':'How stable is the estimate across five groups of players?',
                  'rating':'Does the estimate persist when the last happiness rating is held fixed?',
                  'since':'Does the estimate change after accounting for time since a loss?'}[part]
        method='Compare choices inside each play, grouping uncertainty by player. Hold the options, gamble type, trial, three fading sums of past outcomes, balance relative to the start and its square. The estimate is the additional log odds of gambling below the start.'
        if part=='cal':
            pred='Compare two smooth models with steps of 0.05, 0.10 and 0.20. Require eight intervals above zero in ten games to establish a detectable step.'
            method+=' Use the first seeded fifth of players. Simulate ten games for each condition on the observed options. Center predictors on each observed play, then rebuild balances and histories before each simulated choice.'
            basis=f"The highest estimate without a step was {v['highest']:.4f}. "+(f"The smallest recovered step was {v['size']:.2f}." if v['size'] is not None else 'No tested step met the recovery rule.')
            head='highest'
        else:
            if part=='even':
                pred='The interval must lie above zero and the estimate must exceed every simulated estimate without a step. A miss requires an interval wholly below a recovered step size.'
                cal=ij.cells('AQ7-cal')
                basis=f"The largest smooth-game estimate was {cal['highest']:.4f}. The smallest recovered step was {cal['size']}. Compare both with the interval for the first seeded fifth."
            if part=='rating':method+=' Use only the baseline and trials immediately following a reported rating. Include that preceding rating.'
            if part=='since':method+=' Include elapsed trials since a negative outcome, counting from the start until the first loss.'
            if part=='all':method+=' Split returning players once using seed zero. Report the five estimates and their unweighted mean.'
            if part!='even':basis='This is a sensitivity check on the same returning players. It cannot independently confirm the primary estimate.'
            head='mean' if part=='all' else 'fifths / 1 / behind'
    if tag=='AQ8-carry':
        question='Do ratings of the preceding date predict a yes to the next person?'
        method='Within each rater, compare consecutive meetings in the same wave. Hold the current six ratings, overall liking and position in the evening. First add the earlier overall liking, then the six earlier ratings. Coefficients are in log odds per rating point.'
        basis=f"The binding counted {v['bound_pairs']:,} adjacent pairs with every field present. Omitting guesses about the other person’s decision as specified leaves {v['pairs']:,} pairs. The theory makes no prediction about which attributes might carry over."
        head='fit1 / earlier like'
    if tag=='AQ14-tally':
        question='Which recorded comparisons met their rules, and which could not decide?'
        people,label=len(v['readings']),'comparisons'
        method='Read each comparison from its original released table. Count the two registered personal-weight questions separately in each diary. Keep descriptions and failed screens separate. Add false-alarm rates only where the calibration gives the matching rule.'
        basis=tally_text(v)+' [Questions, estimates, intervals, sensitivity and limits](../WEEK11_AQ14.md).'
        head='registered'
    return question,pred,method,basis,people,label,head

def tally_text(v):
    w=v['words']
    return (f"Of {v['registered']} registered comparisons, {w.get('met',0)} met their rules, "
            f"{w.get('missed',0)} missed, {w.get('could not say',0)} could not decide and {w.get('void',0)} were void. "
            f"The {v['descriptions']} descriptions have no vote. "
            f"Across {v['measured']} comparisons with matching calibration rates, the sum of the selected null rates is {v['expected']:.3f} favourable readings. "
            f"For {v['upper_count']} others, the less restrictive checks sum to {v['upper_sum']:.3f} before the margin. "
            f"The other {v['no_rate']} have no directly applicable rate. The full expectation is unknown.")

def table_text(v):
    lines=['# What can a single number predict?','',
        'The six favourable readings come from two diaries. In each diary, more than two patterns linked events to feelings, personal weights repeated across days, and those weights improved predictions of pleasure. These comparisons concern ratings. None establishes that equally distressed people choose different actions because different needs went unmet.','',
        'Each row links to its original study. The estimate retains the scale and interval from that study. The time-use comparisons give shuffle bands instead of confidence intervals. The size column gives the smallest simulated effect recovered reliably, where available. A void comparison failed its measurement screen.','',
        '| Study | Question | Design | Reading | Estimate [interval] | Detectable size | Limit |',
        '|---|---|---|---|---|---|---|']
    for a in v['readings']:
        t=a['unit']
        figures='<br>'.join(f"{name.capitalize()} {x['est']:.4g} [{x['lo']:.4g}, {x['hi']:.4g}]" for name,x in a['figures'].items()) or 'No eligible estimate'
        if a['note']:figures+='<br>'+a['note']
        parts=[f'[{t}](r48/W11-{t}.md)',a['question'],'Registered' if a['registered'] else 'Description',
               a['word'] if a['registered'] else '—',figures,a['size'],a['limit']]
        lines.append('| '+' | '.join(s.replace('|',' / ') for s in parts)+' |')
    lines+=['','## How many favourable readings could arise by chance?','',tally_text(v),'',
        'For the two rank comparisons and four personal-weight comparisons, use the largest observed rate among the corresponding no-effect simulations. For the two grouping comparisons, use the shared-weight control. The sum is a sensitivity calculation. It does not estimate a probability for the theory. The six bounds use each simulation’s directional screen before imposing its extra margin. They are empirical upper bounds for those same simulations.','',
        'Two comparisons were void. One borrowed a calibration for a different outcome. The two time-direction tests and the phone-game comparison used the same simulations to set their extremes. Testing against those extremes would force a zero alarm rate. The company comparison had incomplete fits when people skipped prompts. None of these seven supplies an independent false-alarm rate.','',
        'The studies reuse people and diaries. Adding expected counts does not require independence, but a comparison of hit and miss totals is not a test.','',
        '[Released tally](r48/W11-AQ14-tally.md) · [All December 16 units](WEEK11_RETURN.md)','']
    return '\n'.join(lines)

def file_one(tag,closed):
    z,rec=support(tag) if closed else proof(tag)
    if ij.UNITS.get(tag)==7:
        z['limit']='A loss of points is a loose analogy to an insult. The break-even effect is already known. Even a jump here could arise from a single value with a reference point. A smooth fading sum is the narrower comparison.'
    question,pred,method,basis,size,label,head=describe(tag,z)
    if question==tag or not basis:raise ValueError('Need specific report wording '+tag)
    data=z['cells']
    if tag=='AQ14-tally':
        detail=q.RETURN.with_name('WEEK11_AQ14.md')
        detail.write_text(table_text(data),encoding='utf8',newline='\n')
        rec['table_sha256']=filehash(detail)
        data={**data,'readings':{str(j)+' '+x['unit']:{'figures':x['figures'],'alarm fraction':x['alarm']} for j,x in enumerate(data['readings'],1)}}
    if 'bounds' in z:data={**data,'calibrated bounds':z['bounds']}
    rows=[]
    for name,est,lo,hi in walk(data):
        if not name:raise ValueError(tag)
        kind='support' if closed or z['decision'] in ('binding filed','closed by support') else 'control' if '-cal' in tag or tag in EXTRA else 'descriptive'
        count=size
        if tag in EXTRA and name.startswith('cells / '):
            count=1 if ' / games / ' in name else 20
        if name.startswith('fifths / '):count=data['fifths'][int(name.split(' / ')[1])-1]['people']
        rows.append(r.field(name,est,count,lo,hi,kind=kind,unit=label))
    names={v['quantity'] for v in rows}
    if not rows or len(rows)!=len(names) or head and head not in names:raise ValueError((tag,head,list(names)[:4]))
    source=SOURCES[ij.UNITS[tag]] if tag not in EXTRA else ('Simulations calibrated to OpenESM 0056, CC BY 4.0.' if tag.startswith('AQ13-') else 'Simulations calibrated to the released phone game, CC0.')
    if tag=='AQ10-company-0056':source=source.replace('0057','0056')
    if tag.startswith('AQ13-') and tag not in EXTRA:source=source.replace('diary,','diary '+tag[-4:]+',')
    sample=f'{size:,} {label} in the analysis.' if label!='source check' else 'The binding closes this branch before outcome analysis.'
    if '-cal' in tag and z['decision']!='closed by support':sample+=' These are constructed worlds.'
    rec.update(decision=z['decision'],table_rows=len(rows))
    spec=dict(question=question,prediction=pred,sample=sample,source=source,method=method,
           basis=basis,limit=z['limit'],verdict=z['decision'],reader_block=[sample,basis,z['limit']],
           withheld='Only aggregate results are released. No individual records or keys are included.',
           headline=head or rows[0]['quantity'],status='aggregate report')
    r.register(tag,rows,rec,spec)
    print(tag,len(rows))

def refresh():
    from tools import week11_r44_return as rt
    closed=closures()
    if filehash(ij.SHEET)!=ij.SHA:raise ValueError('Sheet changed')
    for tag,n in ij.UNITS.items():
        if n==12 and tag.endswith('0076'):continue
        if tag in closed or q.successful(attempt(tag)):file_one(tag,tag in closed)
    for tag in EXTRA:
        if q.successful(attempt(tag)):file_one(tag,False)
    rr.build()
    rt.render()
    rr.build(check=True)

if __name__=='__main__':refresh()
