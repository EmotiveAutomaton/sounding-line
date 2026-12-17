"""Write IH support reports from verified aggregate files. No raw rows are read."""
# Use verified public files and the local review only.
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import read,filehash
from runners.drive.cards import week11_ih as ih
from tools import week11_queue as q,week11_reports as r,r48_reports as rr

QUESTIONS={
 11:'Which fields identify offers, predictions and responses across successive rounds?',
 8:'Which meeting ratings and time-use clocks are available?',
 10:'How much time separates interaction reports and what follows each one?',
 4:'Which transitions from adverse to clean interactions have support?',
 12:'Which diaries have six simultaneous feeling items and enough repeated prompts?',
 7:'Which game trials have earlier ratings, choice times and reconstructible totals?',
 5:'Which diaries measure desired company, social actions and feelings together?'}
SOURCES={11:'Public ultimatum game, Experiment 1. The retained terms allow aggregate tests. [Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC8544818/) and [analysis code](https://github.com/jpheffne/epe/blob/3031323d4140067b102d6db4fc5e7312038fa745/analysis/epe_ms_analyses.Rmd).',
 8:'Keyed first-meetings edition, version 1, tests only. Public Basic Activity files for the four time-use module years.',
 10:'OpenESM 0057, first wave, CC BY 4.0. The provider field dictionary accompanies the released form.',
 4:'OpenESM 0057 and 0056, first waves, CC BY 4.0.',
 12:'OpenESM editions in the LAT2 register. Each edition retains its own terms. Only field definitions and aggregate coverage leave the source.',
 7:'Public phone-game task projection, CC0. The first-play and repeat-play receipts fix the two panels.',
 5:'OpenESM field register and edition dictionaries. The focused forms are 0056 and 0076 (CC BY 4.0) and 0063 and 0060 (CC BY-NC 4.0).'}
DESIGN='Record field coverage and marginal counts before any comparisons. No directional prediction or model is registered.'

UG={
 'sub':'Participant key. Values omitted.',
 'role':'Self indicates the responder. Other indicates the third-party decision maker.',
 'trial':'Within-person round number.',
 'unfairness':'Offer unfairness variable. Use reward for the amount offered.',
 'RP':'Predicted amount for the responder before the offer.',
 'RP_RT':'Time to predict the offer.',
 'EP_X1':'Expected pleasantness on the horizontal axis.',
 'EP_Y1':'Expected activation on the vertical axis.',
 'EP_RT':'Time to place the predicted emotion on the grid.',
 'feedback_X1':'Experienced pleasantness after seeing the offer.',
 'feedback_Y1':'Experienced activation after seeing the offer.',
 'feedback_RT':'Time to place the experienced emotion on the grid.',
 'choice':'Accept or reject. The supplied model labels the probability of 1 as rejection.',
 'choice_RT':'Decision time.',
 'partnerName':'Displayed partner label. Values omitted.',
 'reward':'Amount offered to the responder, before the decision.',
 'RPE':'Offered amount less predicted amount.',
 'EPE_X1':'Experienced less predicted pleasantness.',
 'EPE_Y1':'Experienced less predicted activation.',
 'unfairness_norm':'Normalized unfairness variable.',
 'erqCogReapp':'Cognitive reappraisal score.',
 'erqExpSupp':'Expressive suppression score.',
 'erqTotal':'Emotion regulation total.',
 'tasDesFeel':'Difficulty describing feelings score.',
 'tasIdeFeel':'Difficulty identifying feelings score.',
 'tasExtThink':'Externally oriented thinking score.',
 'tasTotal':'Questionnaire total.',
 'tasLabel':'Questionnaire classification. The held readme supplies no thresholds.',
 'age':'Age field, header only.',
 'gender':'Header only. No demographic values read.',
 'study':'Study indicator.'}


def ug(x,put):
    n=x['responders']
    put('Adjacent consecutive trial pairs',x['adjacent'],n,x['trials'])
    for k,v in x['people_by_role'].items():put('People in role '+k,v,v)
    for k,v in x['trials_per_responder'].items():put('Responders with '+k+' trials',v,n)
    for k in ('trials','choices','refusals','refusal_share','people_distinct_labels_every_trial','missing_labels','adjacent_same_label'):
        if k in x:put(k.replace('_',' '),x[k],n,x['choices'] if k in ('refusals','refusal_share') else x['trials'])
    for c,t in x['rating_scales'].items():
        for key,v in t.items():put(c+' / observed '+key,v,n,t['answers'])
    lines=[]
    for c in x['columns']:
        if c.endswith('_scale'):
            desc='Scaled form of `'+c[:-6]+'`. The analysis uses scaling without centering for the prediction-error terms.'
        else:desc=UG.get(c,'No independent field definition in the retained materials.')
        lines.append(f'| `{c}` | {desc} |')
    extra=['## Held field key','','The held folder contains one data table, `study1_ug.csv`. The readme and methods describe the task. Short descriptions of ancillary fields follow the column labels where no separate dictionary is supplied. The time units of the response-time fields are unspecified here.','','| Field | Meaning |','|---|---|',*lines]
    sample=f"{x['records']:,} rows cover both roles. The responder panel has {n:,} people and {x['trials']:,} trials."
    method=('Order each responder by `trial` and require a difference of one. Read `reward` as the offer and `choice` as the decision. '
            'The 500 by 500 grid uses centered coordinates around zero, with higher X for pleasantness and higher Y for activation. '
            'The table gives observed endpoints separately for the four axes. Count refusals over recorded responder decisions only.')
    basis=(f"All {n:,} responders had distinct displayed partner labels throughout their trials." if x['people_distinct_labels_every_trial']==n
           else f"{x['people_distinct_labels_every_trial']:,} responders had a different label in every round.")
    basis+=' The method describes pseudorandom splits for Experiment 1. Its explicit statement about a unique proposer per round concerns a different game.'
    return sample,method,basis,'A label cannot establish a new human proposer. The pre-offer rating is a forecast about the offer.',extra


def meetings(x,put):
    m=x['meetings']
    n=m['raters']
    put('Adjacent complete meetings',m['adjacent_pairs'],m['raters_with_pairs'],m['meetings'])
    for label in ('raters','meetings','raters_with_pairs','ambiguous_rows','missing_keys','yes','answered','yes_share'):
        put(label.replace('_',' '),m[label],n,m['answered'] if label=='yes_share' else m['meetings'])
    lines=['## Keyed header','','All '+str(len(m['columns']))+' column labels appear in source order. Only the rater key, wave, order, position, round and the listed ratings were projected. Demographic columns were excluded from the data read.','',
           ', '.join('`'+k+'`' for k in m['columns']), '', '## Activity fields','',
           'The ordinary length in minutes is `TUACTDUR`. The duration within the diary day is `TUACTDUR24`. The stop clock is `TUSTOPTIME`.','',
           '| Year | Duration and stop fields present |','|---|---|']
    for year,fields in x['activity_fields'].items():
        lines.append(f'| {year} | '+', '.join('`'+c+'`' for c in fields)+' |')
        for k in ['TUACTDUR','TUACTDUR24','TUSTOPTIME']:
            put(year+' / '+k+' present',int(k in fields),1,'','header')
    sample=f"{n:,} raters and {m['meetings']:,} meeting records. The activity check reads annual headers only."
    method=('The keyed fields are '+', '.join(m['held_ratings'])+'. Order fields include '+', '.join(m['held_clock'])+
            '. Within each rater and wave require consecutive, unique order numbers with every held rating present at both meetings. The overall yes fraction uses all answered decisions.')
    basis=(f"{m['raters_with_pairs']:,} raters have at least one complete pair. The key defines order as the sequence that evening and position as the station. "
           'The activity headers carry both duration and stop time.')
    return sample,method,basis,'The key does not document how the order was assigned. An order number cannot establish random assignment.',lines


def support(put,label,v):
    count=v['pairs'] if 'pairs' in v else v['reports']
    put(label,count,v['people'],count)


def dist(put,prefix,cols):
    for field,z in cols.items():
        name=prefix+field
        if not z['held']:continue
        put(name+' / answers',z['answers'],z['people'],z['answers'])
        assert sum(v['count'] for v in z['levels'])==z['answers']
        for item in z['levels']:
            level=item['level']
            key=name+' / level '+str(level)
            put(key+' / count',item['count'],z['people'],z['answers'])
            put(key+' / share',item['share'],z['people'],z['answers'])


def prompt(x,put):
    a=x['adjacent']
    for k,prefix in [('adjacent','All adjacent interactions'),('both_features_complete','All features answered at both')]:
        z=x[k]
        support(put,prefix,z)
        for label in ('created','answered'):
            for pct,v in zip((25,50,75),z[label+'_quartiles_minutes']):
                put(f'{prefix} / end to {label} / minute p{pct}',v,z['people'],z['pairs'])
        support(put,prefix+' / later prompt began before earlier answer',z['overlap'])
        for key,desc in [('under_minutes','signed'),('nonnegative_under_minutes','nonnegative')]:
            for limit,v in z[key].items():support(put,f'{prefix} / {desc} gap under {limit} minutes',v)
    p=x['next_prompt']
    for name,z in p.items():
        if name!='next_kinds':support(put,'Next prompt / '+name.replace('_',' '),z)
    for name,z in p['next_kinds'].items():support(put,'Next partner / '+name,z)
    support(put,'No-interaction reports',x['no_interaction'])
    dist(put,'Interaction / ',{'beh_help':x['help']})
    dist(put,'No interaction / ',x['no_interaction_levels'])
    sample=f"{a['pairs']:,} adjacent interaction pairs from {a['people']:,} people. The next-prompt check starts with {p['interaction_reports']['reports']:,} interaction reports."
    method=('Use answer order within person and day. For interaction pairs measure minutes from the earlier answer to the next creation and answer. '
            'Strict creation-time cuts include overlaps in the signed series. The nonnegative series removes them. '
            'For next prompts retain both branches of the form. Use the first named partner category. Compute each item share over its own answered reports.')
    basis=(f"{p['next_no_interaction']['reports']:,} non-interaction reports immediately followed interactions. "
           f"The helping item has {x['help']['answers']:,} answers. Its first-wave codebook, page 17, describes helping others during that interaction.")
    lines=['## Diary 0057','','[Provider release](https://doi.org/10.5281/zenodo.17361658). On page 17 of the first-wave codebook, `beh_help` reads “I helped others.” Responses range from 1 (does not apply) to 6 (applies completely).',
           '', 'The no-interaction form contains '+', '.join('`'+c+'`' for c in x['no_interaction_levels'])+'. Blank answers do not enter the denominator. For the two sliders the table lists each observed value.']
    return sample,method,basis,'Creation and answer times date reports. Unanswered prompts and the true times of encounters are outside this sequence.',lines


def grid(x,put):
    for k in ('0057','0056'):
        a=x[k]
        for tag,t in [('required fields',a),('complete features',a['all_features_both'])]:
            label=k+' / '+tag+' / '
            for z in ('all_adjacent','classifiable','any_hit_to_clean','complete_hit_to_clean'):
                support(put,label+z.replace('_',' '),t[z])
            for item in t['support']:
                support(put,label+item['earlier']+' then '+item['later'],item)
            if 'people_in_two_or_more_distinct_cells' in t:
                put(label+'people in at least two one-sided cells',t['people_in_two_or_more_distinct_cells'],t['classifiable']['people'])
    sample=' and '.join(k+f" has {x[k]['all_adjacent']['pairs']:,} adjacent pairs from {x[k]['all_adjacent']['people']:,} people" for k in ['0057','0056'])+'.'
    method=('Order interactions by answer within person and day. A status hit uses criticism or being upstaged above 1. A belonging hit uses being ignored or sidelined above 1. '
            'Clean requires all four at 1. Split clean interactions at 5 for respect and, on 0057, comfort. Count each person once per cell. '
            'The first table requires the fields used to classify each side. The second requires all features on both sides. The bare hit-to-clean count requires just a known hit and four later floor ratings.')
    basis=(f"Diary 0057 has {x['0057']['people_in_two_or_more_distinct_cells']:,} people with pairs in at least two different single-hit, single-relief cells. The table retains empty cells.")
    return sample,method,basis,'Diary 0056 has no comfort item. The four-cell overlap is defined only on 0057. No feeling enters these counts.',[]


def phone(x,put):
    for label in ('first','returning'):
        p=x[label]
        for key in ['players','plays','trials','previous_row_has_rating','previous_row_has_post_trial_rating','first_row_baselines',
                    'risky_trials','risky_share','choice_rt','choice_rt_share','gain','loss','mixed','other_signs',
                    'starts','opening_values','finite_outcomes','rebuildable_trials','complete_totals','all_totals_rebuildable',
                    'recorded_starts_match_opening','recorded_starts_match_pretrial']:
            put(label+' / '+key.replace('_',' '),p[key],p['players'],p['trials'])
        assert sum(p[k] for k in ['gain','loss','mixed','other_signs'])==p['trials']
    n=x['source_counts']['participants']
    for kind in ('source_counts','repeat_audit'):
        for k,v in x[kind].items():put(kind+' / '+k.replace('_',' '),v,n)
    put('Development players',x['development_players'],n)
    t=x['source_counts']
    sample=(f"{t['participants']:,} people supplied {t['raw_plays']:,} plays. Of {t['first_play_retained']:,} verified first plays, "
            f"{x['development_players']:,} went to development and {x['first']['players']:,} to the held-out panel. "
            f"The returning panel includes {x['returning']['players']:,} people and {x['returning']['plays']:,} plays.")
    method=('Apply the original seeded first-play split and the repeat eligibility rule separately. Count a previous-row rating only within a play. '
            'Also show that count after removing the initial baseline. Add each outcome to the play opening value, requiring every increment through the trial. '
            'Gain permits a zero lower endpoint, loss a zero upper endpoint and mixed requires opposite signs. Report one risky share per panel.')
    basis=' '.join(label.capitalize()+' plays with a finite running total throughout the play numbered '+format(x[label]['complete_totals'],',')+'.' for label in ('first','returning'))
    return sample,method,basis,'The first stored rating precedes trial one. The returning and first-play panels can overlap. A reconstructed total need not be the displayed balance.',[]

def format_scale(v):
    if v is None:return 'absent'
    declared=str(v.get('categories') or 'unspecified').replace('|','/').replace('\n',' ')
    lo,hi=v.get('low'),v.get('high')
    if not v['observed_levels']:obs='no recorded levels'
    elif lo is None or hi is None:obs='distinct codes '+str(v['observed_levels'])
    else:obs=f"{lo:g} to {hi:g}, {v['observed_levels']} distinct"
    return declared+' declared, '+obs


def lattice(x,put):
    put('Diary editions meeting both thresholds',len(x['entrants']),x['diaries'],'','diaries')
    lines=['## Simultaneous feeling sets','','The same prompt must carry every listed item. Forms and reference periods stay separate. An edition enters once if any listed form reaches both thresholds. Axis labels below identify explicitly graded pleasure, valence, energy or activation. A named feeling alone does not establish an axis.','',
           '| Edition and form | Items | Complete prompts | People | People at 20+ | Pleasure | Activation | Enters |',
           '|---|---:|---:|---:|---:|---|---|---|']
    details=[]
    for a in x['forms']:
        label=a['diary']+' / '+(a['occasion']+' '+str(a['form']))
        for key in ('count','complete_prompts','people','people_20','enters'):
            put(label+' / '+key.replace('_',' '),a[key],a['people'],a['complete_prompts'])
        lines.append('| '+label+' | '+ ' | '.join(str(v) for v in (a['count'],a['complete_prompts'],a['people'],a['people_20'],
                      ', '.join(a['pleasure']) or '—',', '.join(a['activation']) or '—','yes' if a['enters'] else 'no'))+' |')
        details+=['','### '+label,'']
        if a['note']:details+=[a['note'],'']
        if a['absent']:details+=['Missing fields from the declared list include '+', '.join(a['absent'])+'.','']
        groups={}
        for c,v in a['items'].items():
            groups.setdefault(format_scale(v),[]).append(c)
            for attr in ('observed_levels','low','high'):
                put(label+' / '+c+' / '+attr.replace('_',' '),v.get(attr),1,'','field')
        details+=['- '+scale+' · '+', '.join('`'+c+'`' for c in items) for scale,items in groups.items()]
    sample=f"The register covers {x['diaries']} diary editions. The inventory separates {len(x['forms'])} sets of ratings."
    method=('Use the LAT2 fields and the documented reference period. Count complete rows, then people with at least 20 such prompts in the same set. '
            'Require at least six items and at least 100 qualifying people. Record dictionary levels separately from observed endpoints.')
    basis='The qualifying editions are '+', '.join(x['entrants'])+'.' if x['entrants'] else 'No edition reached both thresholds.'
    return sample,method,basis,'Entry establishes joint coverage only. Form choices and recall periods are explicit, and the two axes on diary 0073 remain unnamed.',lines+details


def glossary(c):
    # Short index glosses only. No questionnaire text or individual responses.
    return {'want_other_people':'present preference for solitude or company',
            'interaction_type':'mode of the last interaction','interaction_when':'when the interaction happened',
            'interaction_number':'number of people interacting','interaction_pleasant':'pleasantness of that interaction',
            'interaction_meaningful':'meaningfulness of the interaction','interaction_frequency':'frequency of this kind of interaction',
            'interaction_playful':'playfulness during the interaction','pa':'positive affect',
            'social_company':'company at the prompt','part_of_company':'sense of belonging to the group',
            'appreciated':'feeling appreciated by others','misunderstood':'feeling misunderstood by others',
            'chose_doing':'choice over the current activity','feels_like_obligation':'perceived obligation',
            'good_at_this':'perceived ability at the activity','doubt':'doubt about ability',
            'talkative':'how talkative the person was','helpful':'helpfulness toward other people',
            'starts_arguments':'starting arguments with others','argument_family':'argument with family',
            'argument_friend':'argument with a friend','interacted_family':'interaction with family',
            'interacted_friend':'interaction with a friend'}.get(c,c.replace('_',' '))


def wanted(x,put):
    a=x['interactions']
    support(put,'0056 / all seventeen answers',a['complete'])
    support(put,'0056 / all interactions',a['all_interactions'])
    put('0056 / people with ten complete reports',a['people_10'],a['complete']['people'],a['complete']['reports'])
    dist(put,'0056 / ',a['levels'])
    lines=['## The three focused diaries','',
           'The short glosses index the provider wording. The edition links give the source instruments. Counts concern recorded answers, including a recorded negative answer. They do not count endorsements. Different branches can leave no jointly complete records.','']
    for k,detail in x['focused'].items():
        ref={'0060':'22764751','0063':'22953213','0076':'22911022'}[k]
        lines+=['### ['+k+'](https://doi.org/10.5281/zenodo.'+ref+')','','| Item set | Fields | Complete prompts | People with 20+ |','|---|---|---:|---:|']
        for group,block in detail['blocks'].items():
            for key in ('complete_prompts','people_20'):
                if key in block:put(k+' / '+group+' / '+key,block[key],block['people'],block['complete_prompts'])
            lines.append('| '+group+' | '+', '.join('`'+f+'`' for f in block['fields'])+' | '+str(block.get('complete_prompts','unavailable'))+' | '+str(block.get('people_20','—'))+' |')
        lines+=['','| Field | Provider meaning, abbreviated | Occasion | Scale | Prompts | People | People with 20+ |',
                '|---|---|---|---|---:|---:|---:|']
        for c,t in detail['items'].items():
            lines.append('| `'+c+'` | '+glossary(c)+' | '+t['occasion']+' | '+format_scale(t['scale'])+' | '+
                         ' | '.join(str(t.get(key,'—')) for key in ('complete_prompts','people','people_20'))+' |')
            if t['held']:
                put(k+' / '+c+' / complete',t['complete_prompts'],t['people'],t['complete_prompts'])
                put(k+' / '+c+' / people at 20',t['people_20'],t['people'],t['complete_prompts'])
        lines.append('')
    lines+=['## Search across the register','',
            'Search the field name, description, wording and answer labels for want, avoid, urge, withdraw, alone, company, seek, help, talk, call, confront, argue, quarrel and conflict. Include inflections and argument. The first table keeps relevant actions and social context. The second retains other text matches for inspection. A blank term means that a related field was added by dictionary review.','']
    for flag,title in [(True,'Social actions, preferences and context'),(False,'Other matches requiring review')]:
        lines+=['### '+title,'','| Diary | Field | Occasion | Matched stems | People | Prompts |','|---|---|---|---|---:|---:|']
        for item in x['matches']:
            if item['reviewed_social']!=flag:continue
            lab=item['diary']+' / '+item['field']
            if item['held']:put('Search / '+lab,item['complete_prompts'],item['people'],item['complete_prompts'])
            lines.append('| '+item['diary']+' | `'+item['field']+'` | '+item['occasion']+' | '+', '.join(item['terms'])+
                         ' | '+str(item.get('people','—'))+' | '+str(item.get('complete_prompts','—'))+' |')
        lines.append('')
    sample=(f"Diary 0056 has {a['complete']['reports']:,} complete interactions from {a['complete']['people']:,} people. "
            f"The wording search covers {x['fields_searched']:,} fields across {x['diaries_searched']} editions.")
    method=('Require five interaction features and twelve feelings for the joint count. Use all answers to each item separately for shares. '
            'The three other diaries have separate counts for each item set and each form. The search counts people and prompts with a recorded answer.')
    basis=(f"{a['people_10']:,} people have at least ten complete reports. Diary 0076 asks about desired company. "
           'Diary 0063 records current company. Diary 0060 records interactions and arguments.')
    return sample,method,basis,'A preference, a situation and a reported action are different measurements. The wording search alone cannot link them.',lines


BUILDERS={11:ug,8:meetings,10:prompt,4:grid,12:lattice,7:phone,5:wanted}

def name(n):
    return f'AQ{n}-bind'


def attempt(n):
    base='U10-'+name(n)
    for suffix in ('-retry2','-retry1',''):
        unit=base+suffix
        if (q.STATE/'reviews'/(unit+'.json')).is_file():
            return unit
    return base


def inventory(ready,published):
    rows=[]
    for n in ih.ORDER:
        u=name(n)
        ident=attempt(n)
        folder=q.gear.ROOT/ident
        report=rr.OUT/('W11-'+u+'.md')
        done=(folder/'COMPLETE.json').exists()
        cost=0.
        for suffix in ('','-retry1','-retry2'):
            f=q.gear.ROOT/('U10-'+u+suffix)/'COST.json'
            if f.exists():cost+=read(f)['charged_cpu_seconds']
        if done:
            if report.is_file() and published.get(u)==filehash(report):
                state='landed'
                reason='Verified report'
            else:
                state='complete locally'
                reason='Report awaiting publication verification' if report.is_file() else 'Preparing report'
            if report.is_file():reason=f'[{reason}](r48/{report.name})'
        elif (folder/'FAILED.json').exists() or (folder/'PAUSED.json').exists():
            state,reason='blocked','Sounding Line · review the terminal and cost'
        elif (folder/'RESERVATION.json').exists() and q.is_same_live_process(read(folder/'RESERVATION.json')['native']):
            state,reason='running','Metered count'
        elif ident in ready:
            rev=read(q.STATE/'reviews'/(ident+'.json'))
            gate=q.headroom(rev)
            state,reason='runnable',('Waiting for '+gate+' headroom' if gate else 'Qualified for dispatch')
        else:
            state,reason='in preparation','Sounding Line · source and fixture checks'
        rows.append(dict(unit=u,attempt=ident,state=state,evidence=reason,finished=done,cpu_seconds=cost))
    progress=dict(eligible=len(rows),completed=sum(z['finished'] for z in rows),filed=sum(z['state']=='landed' for z in rows))
    lines=['## December 16 · Second interrupt · IH','',
           f"Local work on the [seven bindings](../design/stage-15/week11/INTERRUPT_2026-12-16_B.md) is {progress['completed']}/7 complete ({progress['completed']/7:.0%}). Publication is verified for {progress['filed']}/7 ({progress['filed']/7:.0%}). These counts are separate from the main sheet and the first interrupt.",
           '', '| Unit | State | Evidence or next step | CPU seconds |','|---|---|---|---:|']
    for row in rows:
        lines.append('| {unit} | {state} | {evidence} | {cpu_seconds:.2f} |'.format(**row))
    if progress['completed']==7 and attempt(8)=='U10-AQ8-bind-retry1':
        lines+=['',f"The seven bindings used {sum(z['cpu_seconds'] for z in rows):.2f} CPU seconds across eight attempts. AQ8 includes the original CSV header failure and its successful retry on the same source. The corrected reader accepts carriage returns, line feeds and paired line endings.",
                '',"Block 137 listed the six remaining bindings in sheet order. The dispatcher tried AQ7 before AQ5. Its memory check deferred AQ7 before a reservation was made. AQ5 obtained a slot first and AQ7 followed. Block 138 repeated only AQ8. All historical fillers were already exhausted."]
    lines+=['','The first filing includes the [initial seven-unit table](WEEK11_IH_FIRST.md). The historical shuffles and description tables are complete. The December 16 sheet sets the conditions for comparisons.','']
    return lines,dict(ih_units=rows,ih_progress=progress,ih_sheet_sha256=ih.SHA)


def file_one(n):
    u=name(n)
    unit=attempt(n)
    d,rec=r.proof(u,unit)
    review=q.STATE/'reviews'/(unit+'.json')
    t=read(d/'COMPLETE.json')
    job=read(d/'EXECUTE_JOB_USAGE.json')
    rev=read(review)
    if not (unit==t['unit']==rev['unit'] and filehash(review)==filehash(d/'LOCAL_REVIEW.json')==t['review_sha256']
            and rev['pins'][str(ih.SHEET)]==ih.SHA==filehash(ih.SHEET)
            and job['exit_code']==0 and job['includes_all_descendants_and_exited_processes']
            and job['cpu_seconds']==rec['cost_cpu_seconds']<=rev['cap']):
        raise ValueError('Binding receipt check failed for '+unit)
    a=read(d/'execute_SUMMARY.json')
    if a['unit']!=unit or a['decision']!='binding filed':
        raise ValueError('Wrong binding')
    if n == 8 and unit == 'U10-AQ8-bind-retry1':
        prior=q.gear.ROOT/'U10-AQ8-bind'
        cost=read(prior/'COST.json')
        fail=read(prior/'FAILED.json')
        old=read(prior/'LOCAL_REVIEW.json')
        old_review=q.STATE/'reviews'/(prior.name+'.json')
        changed=[Path(k).name for k in old['pins'] if old['pins'][k]!=rev['pins'].get(k)]
        if not (fail['unit']==prior.name and cost['reservation_sha256']==filehash(prior/'RESERVATION.json')
                and filehash(old_review)==filehash(prior/'LOCAL_REVIEW.json')
                and set(old['pins'])==set(rev['pins']) and changed==['week11_ih_8.py']
                and old['cap']==rev['cap'] and rev['fixture']['three_newlines']
                and rev['fixture']['quoted_comma']):
            raise ValueError('AQ8 retry is missing its prior charge or source proof')
        rec['previous_attempt']=dict(unit=prior.name,terminal_sha256=filehash(prior/'FAILED.json'),
                                     completed=fail['at'],review_sha256=filehash(old_review),
                                     cost_cpu_seconds=cost['charged_cpu_seconds'],
                                     reason='CSV header reader did not accept carriage-return separators.')
        rec['all_attempts_cpu_seconds']=rec['cost_cpu_seconds']+cost['charged_cpu_seconds']
    rows=[]
    def put(label,value,n,obs='',kind='people'):
        if value is not None:
            rows.append(r.field(label,int(value) if isinstance(value,bool) else value,n,obs=obs,unit=kind,kind='support'))
    sample,method,basis,limit,extra=BUILDERS[n](a['cells'],put)
    if not rows or len(set(r['quantity'] for r in rows))!=len(rows):
        raise ValueError('Check labels '+u)
    if extra:
        path=rr.OUT/('W11-'+u+'-fields.md')
        path.write_text('# '+u+' · Source fields\n\n'+'\n'.join(extra)+'\n',encoding='utf8',newline='\n')
        method+=f' See the [field inventory]({path.name}).'
        rec['field_inventory_sha256']=filehash(path)
    rec.update(review_sha256=filehash(review),sheet_sha256=ih.SHA,decision=a['decision'],table_rows=len(rows))
    spec=dict(question=QUESTIONS[n],prediction=DESIGN,sample=sample,source=SOURCES[n],method=method,
              basis=basis,limit=limit,verdict='binding filed',reader_block=[sample,basis,limit],
              withheld='All registered aggregate counts are reported. Response records and identifiers remain private. For instrument text outside a verified reuse grant, the inventory gives a field gloss and the provider reference.',
              headline=rows[0]['quantity'],status='aggregate report')
    r.register(u,rows,rec,spec)
    print(u,'verified local quantities',len(rows),rec['cost_cpu_seconds'])


def refresh():
    from tools import week11_r44_return as rt
    for n in ih.ORDER:
        if (q.gear.ROOT/attempt(n)/'COMPLETE.json').is_file():
            file_one(n)
    rr.build()
    rt.render()
    first=q.RETURN.with_name('WEEK11_IH_FIRST.md')
    if not first.exists():
        original=q.RETURN.read_text('utf8')
        section=original.split('## December 16 · Second interrupt · IH',1)[1].split('The first filing includes',1)[0]
        first.write_text(original.splitlines()[0]+'\n\n# Seven bindings at the first local filing\n\n'+
                         'Recorded '+read(q.PUBLIC/'CURRENT.json')['as_of'][:16].replace('T',' ')+' UTC. The [current table](WEEK11_RETURN.md) tracks subsequent changes.\n'+section.rstrip()+'\n',encoding='utf8',newline='\n')
    rr.build(check=True)


if __name__=='__main__':
    refresh()
