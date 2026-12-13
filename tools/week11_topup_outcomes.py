"""File the Round 43 comparison and calibration tables from verified final receipts."""
import csv
import re

from runners.stage14.common import read
from tools import week11_reports as base
from tools import week11_topup_reports as binding


def word(value):
    return {'undecided':'could not say'}.get(value,value)


def calibration(d, s):
    lines=(d/s['table']).read_text('utf8').splitlines()
    if any(re.search(r'[A-Za-z]:[\\/]|\\\\',line) for line in lines):
        raise ValueError('A private filesystem path appears in the proposed table')
    rows=[]
    for k,v in s['margins'].items():
        rows.append(base.field(k,v,s['worlds_per_cell'],unit='worlds per cell'))
    grid=[l for l in lines if l and not l.startswith('#')]
    for row in csv.DictReader(grid,delimiter='\t'):
        name=' / '.join(str(row[k]) for k in row if k.lower() in ('cell','shape','world','case','scenario'))
        for key,value in row.items():
            if key is None or value in ('',None) or key.lower() in ('shape','cell','world','case','scenario'):continue
            try:number=float(value)
            except ValueError:continue
            rows.append(base.field((name or 'simulation')+' / '+key,number,s['worlds_per_cell'],unit='worlds per cell'))
    body=' '.join(l.removeprefix('# ').replace('\t',' ') + '.' for l in s['planted_lines'])
    return rows,{'source_settings':s['settings'],'margins':s['margins'],'table_lines':lines,
                 'detectable':s.get('detectable',{}),'table_sha256':s['table_sha256']},body


def file_one(u):
    d,rec=base.proof(u);s=read(d/'execute_SUMMARY.json')
    card=u.split('-')[0]
    source=binding.SOURCES.get(card,binding.DIARY)
    sample='Separate counts are reported for each fitted panel.'
    status='released aggregates'
    if u=='TAUD-class':
        rows=[base.field('Sounding Line green rows',s['green_rows'],s['repository_rows'],unit='Sounding Line records')]
        for name,n in s['by_form'].items():rows.append(base.field('Form '+name,n,74,unit='green rows'))
        rows.extend(base.field(r['study']+' / '+r['form']+' / '+r['status'],1,1,unit='registered row') for r in s['rows'])
        public=s;headline=rows[0]['quantity'];v='audit roster classified';status='source binding'
        q='Which previously positive Sounding Line results need which controls?'
        pred='Classify all 74 registered quantities before any new control refit.'
        method='Matched the exact December 12 table by repository and the word green, then read each registered quantity. Undated week labels were ordered by the corresponding dated returns. The source order resolves equal dates.'
        basis='26 within-person effects, 22 between-person comparisons, seven readings of text and 19 acts or choices. Three sealed rows are listed only. The earlier trait-routing control satisfies the registered check. The original measurements and row-by-row decisions are in the dated record.'
        source='December 12 cross-project results inventory. Only Sounding Line registrations enter the table.'
        limit='This is an inventory. Each audit tests its original quantity separately. For the seven text readings one is also sealed.'
    elif u=='TAUD-SL-D11':
        public=s;source='CoAuthor. Original D11 data and verified predecision fit.'
        rows=[base.field(label,v['effect'],s['people'],*(v['ci95'] or ['','']),obs=s['menus'])
              for label,v in [('Original coefficient',s['original']),('Adjusted coefficient',s['adjusted'])]]
        headline='Adjusted coefficient';v=s['reading'];q='Does the suggestion-acceptance result survive controls for full session duration and decision count?'
        pred='The positive own-fit coefficient survives the original position controls plus full length and count.'
        method='Reconstructed the original design and point result before adding the two session covariates. Refit the same partially pooled logistic model and its 2,000 whole-writer bootstrap replicates.'
        basis=s['world'];limit=s['limit']
    elif u=='TAUD-SL-D12-accept':
        public=s;source='CoAuthor. Verified D12 acceptance proportions in odd and even sessions.'
        n=s['people'];obs=s['original'];lo,hi=s['null95']
        rows=[base.field('Matched half correlation',obs['effect'],n,*obs['ci95']),
              base.field('Shuffled lower bound',lo,n),base.field('Shuffled upper bound',hi,n),
              base.field('Excess above the shuffled upper bound',s['excess'],n)]
        q='Does acceptance of suggestions repeat across sessions when writers are correctly paired?'
        headline='Matched half correlation';v=s['reading'];pred='Correctly paired halves exceed correlations after dealing whole halves to other writers.'
        method='Reproduced the original correlation on its exact writer roster, then dealt complete even-session halves across writers 200 times. Both fits used the same acceptance rates.'
        basis=s['world'];limit=s['limit']
    elif s.get('table') and 'margins' in s:
        rows,public,basis=calibration(d,s)
        q='What size of effect could the registered procedure distinguish at this source’s observed counts?'
        pred='Measure the null envelope and recovery of planted effects before interpreting the source.'
        method='Replayed the pinned simulator at the source counts with its registered seeds and cell grid. The dated record preserves every numerical row and the recovery table.'
        v='source calibration filed';headline=rows[0]['quantity'];status='constructed calibration'
        limit='The simulated designs establish sensitivity to the planted forms and effect sizes in this source only.'
        source='Round 43 constructed worlds and the corresponding study’s verified source counts.'
        if s.get('detectable'):basis+=' Downward and upward detection are assessed independently in both noise conditions.'
    elif u.startswith('T21-feelings-list-'):
        public=s;rows=[]
        for label,cell in s['floors'].items():
            rows.append(base.field(label+' / share at one',cell['at_one'],cell['observed'],unit='observed responses'))
        headline=rows[0]['quantity'];v='feeling roster filed';status='source binding'
        q='Which interaction feelings have fewer than half their responses at the floor?'
        pred='Each passing field gets a separate pile-matched calibration before the joint fit.'
        method='Repeated the field-level floor selection on the verified source binding, retaining the original response denominator for each item.'
        basis='The eligible fields are '+', '.join(s['eligible'])+'.'
        limit='The resulting roster covers only questions with fewer than half their observed responses at one.'
    elif u.startswith('T21-feelings-'):
        public={k:v for k,v in s.items() if k!='local_files'}
        n=s['joint']['counts']['people'];rows=list(binding.numbers(s['joint']['outcomes'],'feeling',n))
        rows+=list(binding.numbers(s['joint']['dials'],'dial across feelings',n))
        headline=next((x['quantity'] for x in rows if x['quantity'].endswith(' / repeat_split')),rows[0]['quantity'])
        q='Do individual weights on interaction features repeat across eligible feelings?'
        pred='Read each eligible feeling only against its own calibrated pile margin.'
        method='Fitted all eligible ratings and pleasure in one shrinkage model. The odd/even and early/late day splits, 2,000 whole-person draws and 200 shuffles match T21.'
        basis='. '.join(f"{k}: split {word(a['a']['verdict'])}, gain {word(a['b']['verdict'])}" for k,a in s['readings'].items())+'.'
        v='joint feeling comparisons filed';limit='The common complete-response roster and the exclusion of floor-heavy items constrain the interpretation. The complementary SET5S shuffle has its own report when complete.'
    elif card=='T21':
        public={'margins':s['margins'],'panels':s['panels']}
        rows=[];phrases=[]
        for name,panel in s['panels'].items():
            if panel.get('void'):
                phrases.append(name+' was void: '+str(panel.get('reason')))
                continue
            counts=panel['counts'];n=counts['people']
            panel_rows=list(binding.numbers(panel.get('outcomes',{}),name,n))
            rows.extend(panel_rows)
            rows.append(base.field(name+' / people',n,n,obs=counts['rows']))
            for label,t in panel['readings'].items():
                phrases.append(name+' / '+{'a':'split repeat','b':'held-out gain','dial':'dial repeat','whole':'whole repeat'}[label]+' '+word(t['verdict']))
        rows.extend(base.field(k,m,'',unit='calibration') for k,m in s['margins'].items())
        headline=next((r['quantity'] for r in rows if r['quantity'].endswith('/ repeat_split')),rows[0]['quantity'])
        q='Do personal weights on interaction features repeat and forecast pleasure on held-out days?'
        pred='The registered repeat of the personal split and the held-out gain over common weights each clear their own source-calibrated margin.'
        method='Fitted the supplied shrinkage operator to the reported interactions using odd and even days, 2,000 whole-person draws and 200 shuffles. The net-feature panel and the dial are descriptions.'
        v='personal-weight comparisons filed' if '-strata-' not in u else 'interaction-count strata described'
        basis='. '.join(phrases)+'. '
        count_fit=read(base.RAW/('T21-cal-'+u[-4:])/'execute_SUMMARY.json')
        basis+=' '.join(l.removeprefix('# ').replace('\t',' ')+'.' for l in count_fit['planted_lines'])
        limit='Six or fewer reported features cover part of what moved her. A missing feature can look like a personal weight. Pleasure and features are measured at one prompt, and the dial may reflect slider use.'
    elif card=='T42':
        public={k:v for k,v in s.items() if k!='unit'}
        if 'description' in s:
            a=s['description'];q='Do respondents who distinguish unpleasant feelings more strongly report anger more often?'
            method='Compared each person’s average pairwise feeling correlation on odd days with her anger frequency on even days. Resampled whole people 2,000 times.'
            ci=a.get('interval') or [None,None];rows=[base.field('Cross-day rank correlation',a.get('estimate'),a['people'],*ci)]
            v='description';basis='The correlation is descriptive and has no registered direction.'
        else:
            q='Do people who report anger more often distinguish provocations from other unpleasant occasions differently?'
            method='Used the registered cross-day sort operator and its source-specific moved-bar margin. Both noise cells had to recover a half-unit planted slope in at least 16 of 20 diaries.'
            r=s['result'];n=r.get('counts',{}).get('people','');rows=list(binding.numbers(r,'sort',n))
            v=word(s['reading']['verdict']);basis=s['reading'].get('why',s['reading'].get('reason',''))+'. The source calibration recovered a half-unit downward slope in both cells and could not resolve the corresponding upward slope.'
        pred='Use the qualified source-shaped sensitivity for the registered discrimination comparison. The grain panel is descriptive.'
        headline=next((r['quantity'] for r in rows if r['quantity'].endswith('link_dp')),rows[0]['quantity'])
        limit='One prompt supplies both the reports of provocation and anger. Reporting thresholds and sparse unpleasant occasions limit the comparison.'
    elif card=='T31':
        public={'margins':s['margins'],'panels':s['panels']};rows=list(binding.numbers(public['panels'],u));rows.extend(base.field(k,m,'',unit='calibration') for k,m in s['margins'].items())
        q={'T31-stress':'Does stress accompany meaning within a respondent when activity family is held fixed?',
           'T31-care-child':'Do child-care episodes carry more meaning after holding happiness fixed?',
           'T31-care-adult':'Do adult-care episodes carry more meaning after holding happiness fixed?',
           'T31-v2':'How do happiness and meaning relate with fatigue and stress held fixed?',
           'T31-who':'How does the reported presence of a child or partner relate to meaning and happiness?'}[u]
        pred='Use the source-specific family or caring margin for the registered stress or care reading. The secondary panels are descriptions.'
        method='Compared episodes within the same ATUS respondent, with 1,000 respondent bootstrap draws and 200 shuffles. The released panels identify the held columns and analytical counts.'
        a=s['panels'];v=word(a['reading']['verdict']) if 'reading' in a else (word(a[u]['reading']) if u in a else 'description')
        basis='Full and held comparisons, reference margins, return counts and shuffled exceedances are tabulated separately.'
        headline=next((row['quantity'] for row in rows if '/ held /' in row['quantity'] and row['quantity'].endswith('beta')),rows[0]['quantity'])
        limit=s['limit']
    elif card=='T23' and 'drift' in u:
        public=s;n=s['people'];ci=s['drop']
        rows=[base.field('Decline in split repeat across time',ci['est'],n,ci['lo'],ci['hi'],obs=s['interactions']),base.field('Source margin',s['m_drop'],n)]
        q='Does the personal split repeat less across early and late days than across interleaved days?'
        pred='The decline clears its source-calibrated margin.'
        method='Applied the registered drift verdict to the saved T21 early/late and odd/even fits. Both comparisons use the same diary.'
        v=word(s['reading']['verdict']);basis=s['reading']['reason']+'. '+s['power'];limit=s['limit'];headline=rows[0]['quantity']
    elif card=='T81':
        public=s;rows=[]
        for feeling,panel in s['panels'].items():
            rows.extend(binding.numbers(panel['links'],'trait links / '+feeling))
            rows.append(base.field(feeling+' / recovery at a planted correlation of 0.3',
                                   panel['power_at_point_three'],panel['point_three_worlds'],unit='simulated worlds'))
        headline=rows[0]['quantity']
        q='Do baseline traits track the shares of personal weights assigned to Status and Belonging?'
        pred='Compare the two designated trait axes with their shares and the band from dealing traits across people.'
        method='Aligned source-keyed baseline traits with fitted weights and drew whole respondents 2,000 times. Each link has 200 dealt-trait comparisons. Corrected links divide by the square root of positive repeat.'
        basis='. '.join(k+' — '+t['reading']+' at simulated 0.3-link recovery '+str(t['power_at_point_three']) for k,t in s['panels'].items())+'.'
        v='trait comparisons filed';limit=s['limit']
    else:return False
    rec.update(aggregate=public,source_class='P')
    spec=dict(question=q,prediction=pred,source=source,sample=sample,method=method,verdict=v,
              basis=basis,limit=limit,withheld='Public group summaries. Source rows and individual fits stay on the workstation.',
              headline=headline,status=status)
    base.register(u,rows,rec,spec);return True
