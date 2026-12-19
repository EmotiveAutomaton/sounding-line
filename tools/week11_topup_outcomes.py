"""File the Round 43 comparison and calibration tables from verified final receipts."""
import csv
import re

from runners.stage14.common import read,filehash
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
    if u=='T81-feelings-0057':return False
    d,rec=base.proof(u);s=read(d/'execute_SUMMARY.json')
    card=u.split('-')[0]
    source=binding.SOURCES.get(card,binding.DIARY)
    sample='Separate counts are reported for each fitted panel.'
    status='released aggregates'
    if u=='TAUD-class':
        old=read(base.PUBLIC.parent/'DRIVE/D29.json')
        receipt=base.RAW.parent/'drive-wave-20261017-w1/D29/COMPLETE.json'
        model=base.ROOT/'runners/drive/cards/timing_stopping.py'
        if (filehash(receipt)!=old['verification']['complete_sha256'] or old['bootstrap_draws']!=2000
                or filehash(model)!='8295e81b1e32ac246a9e36f727230a95562b71c641aeec9a8e76a794b7388635'
                or old['permutation_p_two_sided'] is None):
            raise ValueError('The earlier D29 control can no longer be verified')
        later='The original D29 stopped-word count analysis already dealt even-session means across the 53 writers 2,000 times.'
        s['later_control_reviews']={'SL-D29':dict(disposition='complete controls; skip',reason=later,
                                                    source='results/phase_2_4_stage_15/DRIVE/D29.json',
                                                    terminal_sha256=filehash(receipt),original_deals=2000)}
        rows=[base.field('Sounding Line green rows',s['green_rows'],s['repository_rows'],unit='Sounding Line records')]
        for name,n in s['by_form'].items():rows.append(base.field('Form '+name,n,74,unit='green rows'))
        rows.extend(base.field(r['study']+' / '+r['form']+' / '+s['later_control_reviews'].get(r['study'],{}).get('disposition',r['status']),1,1,unit='registered row') for r in s['rows'])
        public=s;headline=rows[0]['quantity'];v='audit roster classified';status='source binding'
        q='Which previously positive Sounding Line results need which controls?'
        pred='Classify all 74 registered quantities before any new control refit.'
        method='Matched the exact December 12 table by repository and the word green, then read each registered quantity. Undated week labels were ordered by the corresponding dated returns. The source order resolves equal dates.'
        basis='26 within-person effects, 22 between-person comparisons, seven readings of text and 19 acts or choices. Three sealed rows are listed only. The earlier trait-routing control satisfies the registered check. The original measurements and row-by-row decisions are in the dated record.'
        basis+=' '+later+' The dated record preserves the opening classification and this subsequent control review.'
        source='December 12 cross-project results inventory. Only Sounding Line registrations enter the table.'
        limit='This is an inventory. Each audit tests its original quantity separately. For the seven text readings one is also sealed.'
    elif u in ('TAUD-SL-D11','TAUD-SL-D33','TAUD-SL-D38','TAUD-SL-EV1','TAUD-SL-V2','TAUD-SL-S6'):
        public=s;source='CoAuthor. Original D11 data and verified predecision fit.'
        rows=[base.field(label,v['effect'],s['people'],*(v['ci95'] or ['','']),obs=s.get('menus',s.get('words',s.get('events',s.get('decisions')))))
              for label,v in [('Original coefficient',s['original']),('Adjusted coefficient',s['adjusted'])]]
        headline='Adjusted coefficient';v=s['reading'];q='Does the suggestion-acceptance result survive controls for full session duration and decision count?'
        pred='The positive own-fit coefficient survives the original position controls plus full length and count.'
        method='Reconstructed the original design and point result before adding the two session covariates. Refit the same partially pooled logistic model and its 2,000 whole-writer bootstrap replicates.'
        basis=s['world'];limit=s['limit']
        if u=='TAUD-SL-S6':
            source='CoAuthor. Original supported word onsets, crowd conflict measures and recorded session clocks.'
            q='Does personal word surprise still predict pauses after controlling for session progress and length?'
            pred='The own-history coefficient stays positive after holding word position, session duration and word count fixed.'
            method='Reproduced the original joint own-history, donor-history and crowd-conflict fit. Refit it on the same word onsets with three additional session controls. The interval resamples whole writers 2,000 times.'
        if u=='TAUD-SL-D33':
            source='CoAuthor. Verified D33 evaluation words and original P6 session clocks.'
            q='Does personal word surprise still predict pauses after position and session size are included?'
            pred='The positive own-history coefficient survives the added position, duration and word-count controls.'
            method='Reproduced the original random-intercept fit on its exact words. Added word position, full session duration and completed word count. The adjusted interval uses the original 2,000 whole-writer bootstrap refits.'
        if u=='TAUD-SL-D38':
            source='CoAuthor. Authenticated corrected-choice D38 event gradients and original session clocks.'
            q='Does later avoidance of similar suggestions survive adjustment for session length, position and count?'
            pred='The positive change in the acceptance gradient survives the three recorded session controls.'
            method='Reproduced the original equal-writer, equal-half contrast. Added full session length, position of the correction, and decision count while retaining session and event weights. Resampled whole writers 2,000 times.'
            rows.append(base.field('Estimable full-rank draws',s['valid_bootstraps'],s['bootstraps'],unit='bootstrap draws'))
        if u=='TAUD-SL-EV1':
            source='CoAuthor. Original EV1 scored words and logged pre-word pauses.'
            q='Does engine departure predict longer pauses when word position is held fixed?'
            pred='The departure slope stays positive after word position is held.'
            method='Reproduced the verified within-session fit before adding log word position. Session fixed effects absorb full session duration and total counts. The 2,000 bootstrap samples resampled whole writers.'
        if u=='TAUD-SL-V2':
            source='CoAuthor. Frozen personal and population action forecasts and their original session clocks.'
            q='Do personal forecasts still outperform population forecasts after accounting for three session measures?'
            pred='The personal forecast retains a lower mean squared probability error on held-out writers.'
            method='Reconstructed the original difference in half-Brier loss. Adjusted both forecasts for the same three session measures using five whole-writer folds. Estimated uncertainty with 2,000 whole-writer bootstrap samples.'
            rows[0]['quantity']='Original personal forecast gain'
            rows[1]['quantity']=headline='Adjusted personal forecast gain'
    elif u=='TAUD-S15-W6-KP1-COMPLETE-20261121':
        public=s
        source='CoAuthor (Lee, Liang and Yang, 2022). The KP1 word cohort and verified session clocks are those used in the original study.'
        sample=f"{s['people']} writers contributed {s['words']:,} eligible words across {s['sessions']} sessions."
        q='Do unexpected pauses predict less predictable continuations after accounting for position and session size?'
        pred='The continuation slope stays positive after adjustment. The original practical bar was 0.02 natural-log units per within-writer standard deviation of residual pause.'
        method='Replayed the original fixed-writer slope and 2,000 whole-writer bootstrap draws. Added log-transformed word position, full-session duration and word count to the same model on the same words.'
        rows=[base.field(label,s[key]['effect'],s['people'],*s[key]['ci95'],obs=s['words'])
              for key,label in [('original','Original continuation slope'),('adjusted','Adjusted continuation slope')]]
        headline=rows[1]['quantity']
        v=s['reading']
        basis=('The adjusted interval lies at or below zero.' if v=='gone' else
               'The adjusted interval and the original practical bar are shown for comparison. '+s['world'])
        limit=s['limit']
    elif u=='TAUD-S15-W6-WLG1-20261121-repair1':
        public=s
        source='CoAuthor (Lee, Liang and Yang, 2022). Historical WLG1 single-character insertions and verified P6 session clocks.'
        sample=f"{s['people']} writers across {s['sessions']:,} sessions supplied {s['starts']:,} sentence-start pauses and {s['comparisons']:,} other word-start pauses."
        q='Are sentence-start pauses longer after accounting for position, session duration and word count?'
        pred='The median writer ratio is at least 1.5 and its interval lies above one.'
        method='Within writer, regressed log pause on the three log-transformed controls allowing separate boundary intercepts. Adjusted pauses to the same writer-specific reference, then repeated the original ratio of median seconds and 2,000 whole-writer draws.'
        rows=[base.field('Original sentence-start ratio',s['original']['effect'],s['people'],*s['original']['ci95'],obs=s['intervals'])]
        if s['unidentified_writers']:
            rows.append(base.field('Writers with an unidentified adjusted ratio',s['unidentified_writers'],s['people'],kind='support'))
            basis='The two boundary types could not be compared at a common session setting for every writer. The full-roster adjusted ratio has no estimate.'
        else:
            rows.append(base.field('Adjusted sentence-start ratio',s['adjusted']['effect'],s['people'],*s['adjusted']['ci95'],obs=s['intervals']))
            basis=('The adjusted interval is at or below one.' if s['reading']=='gone' else s['world'])
        headline=rows[1]['quantity'];v=s['reading']
        limit=s['limit']
    elif u in ('TAUD-S15-W7-LGH3-ICSI-CONTEXT','TAUD-S15-W7-LGH3-ICSI-CONTEXT-repair1'):
        public=s
        source='ICSI Meeting Corpus, original ICSI transcripts and assigned close-talk channels, CC BY 4.0.'
        sample=f"{s['observations']:,} held-out laughter-only events, {s['people']} speakers and {s['meetings']} meetings."
        q='Do acoustic groups distinguish laughter contexts after accounting for meeting length, position and frequency?'
        pred='The first three registered context facts exceed their shuffle references after adjustment.'
        method='Reproduced the original seeded split, fitted groups and eight aggregate tables. The adjusted fraction is the share of remaining variance explained by acoustic group after log meeting length, elapsed fraction, final-third status and log laughter count. Intervals use 2,000 whole-meeting draws. The pointwise reference comes from 200 residual shuffles within meetings.'
        facts=['Another speaker recently began laughing','Three or more speakers laughed','The laugher began speaking','Laugh began in the last third']
        rows=[]
        for p in s['panels']:
            label=facts[p['fact']-1]
            rows.append(base.field(label+' / original fraction',p['original'],s['people'],obs=s['observations']))
            rows.append(base.field(label+' / original shuffle threshold',p['original_shuffle95'],s['people'],kind='control'))
            if p['adjusted'] is None:
                continue
            low,high=p['interval'] or (None,None)
            rows.append(base.field(label+' / adjusted fraction',p['adjusted'],s['people'],low,high,obs=s['observations']))
            rows.append(base.field(label+' / valid bootstrap draws',p['bootstrap_valid'],2000,unit='draws',kind='control'))
            rows.append(base.field(label+' / valid shuffles',p['shuffles_valid'],200,unit='shuffles',kind='control'))
            if p['shuffle95'] is not None:
                rows.append(base.field(label+' / adjusted shuffle threshold',p['shuffle95'],s['people'],kind='control'))
                rows.append(base.field(label+' / shuffles reaching observed fraction',p['exceedances'],200,unit='shuffles',kind='control'))
        headline=rows[0]['quantity'];v=s['reading']
        undefined=', '.join(facts[p['fact']-1] for p in s['panels'] if p['adjusted'] is None)
        basis='No independently estimable adjusted fraction for '+undefined+'. Meeting position determines the last-third fact. '+s['world']
        limit=s['limit']
    elif u=='TAUD-W10-OWN1-all-heldback-b2-bind-positions':
        c=s['cells'];public={'decision':s['decision'],'cells':c}
        source='Awad et al., Moral Machine original choice records.'
        q='Can the original held-back choices be linked to their session counts and recorded encounter positions?'
        pred='The eligible browser roster and its per-browser choice counts reproduce, and each bound choice has a unique original key.'
        sample='The returning-browser cohort used for the Week 10 comparison.'
        method='Rebuilt the choice pairs from the original responses, reproduced the seeded split and verified each eligible browser against its original dimension counts. Disagreeing or missing positions were recorded as unavailable.'
        prefix='held back, not later / '
        rows=[base.field(prefix+'returning browsers',c['visitors'],c['visitors'],unit='eligible browsers',kind='support')]
        for label,key in [('eligible choices','eligible_choices'),('choices with a recorded position','positions_known'),('held-back choices','heldback_choices')]:
            rows.append(base.field(prefix+label,c[key],c['eligible_choices'],unit='eligible choices',kind='support'))
        headline=prefix+'choices with a recorded position';v=s['decision']
        basis='The choice roster and split passed the source checks.'
        limit='The original split held back choices by a seeded hash. Encounter position and session choice count are available, but elapsed time is unknown. This source check establishes which choices the adjusted comparison can use.'
    elif u=='TAUD-W10-OWN1-all-heldback-b2':
        public={k:s[k] for k in ('label','reading','source_counts','assessed','cells','below_floor')}
        source='Awad et al., Moral Machine original choices, linked by reviewed record keys.'
        q='Do own choices predict held-back choices at matched encounter positions and session counts?'
        pred='The browser’s trace improves on both the crowd and a stranger. The gain against the crowd also clears zero on the dimension closest to an even split in the trace.'
        sample='Returning browsers with both trace and held-back choices at the same recorded position and session count. Each fitted cell has at least 100 such browsers. Cells can overlap.'
        method='At each exact position and session count, repeated the original predictive comparison, its 2,000 whole-browser resamples and its 200 exchanges of complete traces. The most widely supported cell is listed first. The margin is 0.000136 nats per choice.'
        prefix='held back, not later / '
        rows=[base.field(prefix+'exposure cells with enough visitors',len(s['assessed']),s['cells'],unit='exposure cells',kind='support')]
        joint = [c for c in s['assessed'] if all(v == 'met' for v in c['verdicts'].values())]
        guarded = sum(c['guard_low'] is not None and c['guard_low'] > 0 for c in joint)
        for label, count in [('both comparisons met', len(joint)), ('both met and nearest-even check cleared zero', guarded)]:
            rows.append(base.field(prefix+label, count, len(s['assessed']), unit='assessed exposure cells', kind='support'))
        sample += ' Position is the release’s scenario label. A session’s count includes only eligible choices.'
        for c in s['assessed']:
            tag=prefix+str(c['count'])+' choices, position '+str(c['position'])+' / '
            for gain,comp in [('own_over_crowd','own_beats_crowd'),('own_over_stranger','own_beats_stranger')]:
                x=c['gains'][gain];sh=c['shuffles'][comp]
                rows.append(base.field(tag+gain+' in nats per choice',x['d'],c['people'],x['lo'],x['hi'],unit='browser fingerprints',obs=c['held']))
                rows.append(base.field(tag+comp+' in shuffled traces',sh['met'],sh['n'],unit='shuffles',kind='control'))
            if c['guard_low'] is not None:
                rows.append(base.field(tag+'nearest-even crowd gain, lower interval endpoint',c['guard_low'],c['guard_people'],unit='contributing browsers',kind='control'))
        headline=rows[0]['quantity'];v=s['reading']
        if s['assessed']:
            first=s['assessed'][0]
            basis=('At the most widely supported position and count, the own versus crowd reading was '+first['verdicts']['own_beats_crowd']
                   +' and the own versus stranger reading was '+first['verdicts']['own_beats_stranger']+'.')
            headline=prefix+str(first['count'])+' choices, position '+str(first['position'])+' / own_over_crowd in nats per choice'
            basis += f' Both comparisons met in {len(joint)} of {len(s["assessed"])} assessed groups. In {guarded} the gain also cleared zero on the closest-to-even dilemma dimension.'
            if all(x['hi'] < .000136 for x in first['gains'].values()):
                basis += ' In the largest group both intervals lay entirely below the practical margin. The registered rule can classify a small positive gain as met.'
        else:
            basis='No exact position and session count reached the original support floor in both halves.'
        limit='The split is not in time. Prediction here concerns other choices by the same browser. It cannot establish that earlier choices predict later ones. Elapsed session time was unavailable, and the full audit remains undecided.'
    elif u=='TAUD-W10-LEK1-game-bind-fit':
        public={'decision':s['decision'],'cells':s['cells']};rows=[]
        source='Rutledge repeat-play phone game, held-out changes in happiness after signed reward surprises.'
        q='Does a common fading rate strictly between zero and one predict ratings on other plays?'
        pred='The held-out skill profile peaks inside the grid in both the two-play and four-play panels.'
        sample='The same players and actual consecutive attempts as the original game comparison. A single play has no opposing fold.'
        method=('Reproduced the entire eleven-rate grid with 2,000 whole-player draws. Each panel was checked on 200 shuffles of ratings '
                'inside each player, and 100 populations apiece with no signal, immediate responses, or fully persistent responses. '
                'The bounds use identifiable replicates only. A kept joint reading requires both play counts to pass independently.')
        for k,panel in s['cells'].items():
            fit=panel['original'];n=fit['players'];prefix=k+'-play prefix'
            rows.append(base.field(prefix+' / contributing players',fit['contributing'],n,unit='source players',kind='support'))
            if fit['void']:continue
            if len(fit['best_grid'])==1:
                rows.append(base.field(prefix+' / best common rate',fit['best_grid'][0],fit['contributing'],*fit['best_interval'],unit='players'))
            for label,freq in panel['controls'].items():
                rows.append(base.field(prefix+' / '+label+' identifiable',freq['valid'],freq['total'],unit='replicates',kind='control'))
                if freq['valid']:
                    rows.append(base.field(prefix+' / '+label+' interior',freq['met'],freq['valid'],unit='valid replicates',kind='control'))
                    rows.append(base.field(prefix+' / '+label+' upper false-positive bound',freq['upper95'],freq['valid'],unit='valid replicates',kind='control'))
        headline='4-play prefix / best common rate';v=s['decision']
        basis='Two-play prefix '+s['cells']['2']['reading']+'. Four-play prefix '+s['cells']['4']['reading']+'.'
        limit='The common rate describes prediction across these game plays. The comparison leaves individual fading rates and their causes unresolved.'
    elif u=='TAUD-W9-SET2-phone-recovered-FM':
        public={'panels':s['panels'],'reading':s['reading']};rows=[]
        source='Rutledge repeat-play phone game and the Round 39 game simulator.'
        q='Do person-specific surprise slopes improve prediction of held-out mood ratings?'
        pred='Personal slopes pulled toward the group improve predictions over group slopes when each model fits the same personal baseline.'
        sample='The original held-out first-play panel, repeat players, and the subset with four or more plays. The two repeat panels overlap.'
        method=('Reproduced all nine original estimates and whole-player intervals, then checked their 200 within-player shuffles. '
                'Each panel also received 100 simulated populations on its recorded reward histories and rating clocks, with common settings, '
                'play offsets, noise, rounding and arbitrary responses. The single-surprise world matches the surprise-only model.')
        for model,panel in s['panels'].items():
            est=panel['estimate'];n=panel['counts']['people']
            rows.append(base.field(model+' / held-out slope gain',est['d'],n,est['d_lo'],est['d_hi'],unit='panel players',obs=panel['counts']['ratings']))
            for label in ('shuffle','worlds'):
                freq=panel[label]
                rows.append(base.field(model+' / '+label+' identifiable',freq['valid'],freq['total'],unit='replicates',kind='control'))
                if freq['valid']:
                    rows.append(base.field(model+' / '+label+' positive',freq['met'],freq['valid'],unit='valid replicates',kind='control'))
                    rows.append(base.field(model+' / '+label+' upper false-positive bound',freq['upper95'],freq['valid'],unit='valid replicates',kind='control'))
        headline='repeat_surprise / held-out slope gain';v=s['reading']
        basis='Repeat-player surprise-only primary. '+', '.join(k+' '+p['reading'] for k,p in s['panels'].items())+'.'
        limit='The game lasted minutes. A single common surprise input can test the surprise-only fit. The signed and three-term fits retain descriptive sensitivity checks.'
    elif u=='TAUD-W9-SPD1-keyed-bind-fit':
        public=s;rows=[];source='The keyed Columbia speed-dating release and provider codebook.'
        q='Does attraction exceed shared interests in initial choices after accounting for encounter order?'
        pred='Attraction exceeds shared interests that night. The separate later-contact prediction requires both documented follow-up outcomes.'
        sample='One initial observation per eligible rating and one follow-up response per eligible rater.'
        method=('Reproduced the original within-rater fit and 2,000 whole-rater intervals. Added date order and any identifiable variation in '
                'encounter count and nominal duration. Checked follow-up support using only the two documented answer codes.')
        for form,fit in s['cells'].items():
            for k,x in {**fit.get('terms',{}),**({'attraction minus shared interests':fit['first_minus_second']} if 'first_minus_second' in fit else {})}.items():
                rows.append(base.field(form+' / '+k,x['estimate'],fit['people'],x['lo'],x['hi'],obs=fit['occasions']))
        for k in ('eligible_yes','eligible_no'):
            rows.append(base.field('follow-up / '+k,s['followup'][k],s['followup']['eligible_yes']+s['followup']['eligible_no'],unit='eligible respondents',kind='support'))
        headline='adjusted / attraction minus shared interests' if 'first_minus_second' in s['cells']['adjusted'] else 'original / attraction minus shared interests'
        v=s['decision'];basis='Identifiable controls included '+', '.join(s['included'])+'. Follow-up eligibility and outcome counts are given separately.'
        limit='Actual elapsed session time was unavailable. A follow-up sample with one observed outcome cannot estimate the difference.'
    elif u=='TAUD-W9-INV4-0057-all-prompts':
        public={k:value for k,value in s.items() if k!='local_files'};rows=[]
        source='openESM diary 0057, original answered-prompt clocks, Week 9 shuffle tables and Round 40 overnight generator.'
        q='Does overnight sadness carry beyond the change expected from the hours that passed?'
        pred='Sadness clears both the registered reset margin and the ordinary elapsed-time prediction in the original diary.'
        sample='Each feeling uses its own recorded answers. The simulation preserves each corresponding participant and prompt clock.'
        method=('Replayed the original estimates and their intervals from 2,000 whole-person resamples, and checked the historical within-person shuffle counts. '
                'At each measured clock, simulated resets for the carry criterion and ordinary decay for excess carry, '
                'with 100 populations each at four- and ten-hour decay times. The audit requires at least 190 identifiable shuffles '
                'and a one-sided 95% upper false-positive bound of at most 5% in each applicable control.')
        historical=read(base.RAW.parent/'drive-week9-20261129/INV4-0057-all-prompts/execute_SUMMARY.json')['readings']
        for item,label in [('int_sad','Sadness'),('int_enthusiastic','Enthusiasm'),('fun','Fun')]:
            for name,comparison in [('above_decay','Excess over ordinary decay'),('carries','Overnight carry')]:
                panel=s['panels'][item][name];measured=panel['original']
                prefix=label+' / '+comparison
                sizes=historical[item]['table']['counts']
                people=sizes['n_people_night_pairs'] if name=='carries' else sizes['n_people']
                rows.append(base.field(prefix,measured['est'],people,measured['lo'],measured['hi'],
                                       unit='people',obs=sizes['n_night_pairs'] if name=='carries' else panel['occasions']))
                for context,v in [('Within-person shuffles',panel['shuffle']),*[(k+'-hour simulated populations',t) for k,t in panel['worlds'].items()]]:
                    rows.append(base.field(prefix+' / '+context+' / identifiable',v['valid'],v['total'],unit='replicates',kind='control'))
                    if v['valid']:
                        rows.append(base.field(prefix+' / '+context+' / positive',v['met'],v['valid'],unit='valid replicates',kind='control'))
                        rows.append(base.field(prefix+' / '+context+' / upper false-positive bound',v['upper95'],v['valid'],unit='valid replicates',kind='control'))
        v=s['reading'];headline=rows[0]['quantity'];primary=s['panels']['int_sad']
        basis='Sadness overnight carry: '+primary['carries']['reading']+'. Sadness above ordinary decay: '+primary['above_decay']['reading']+'.'
        limit='The clock records answers. The simulated reset is fixed at seven on that clock. Actual sleep, waking times and their effect on each answer are unknown.'
    elif u=='TAUD-W9-BND1-dating':
        public=s; rows=[]
        q='Does partner intelligence still predict a yes when date order is included?'
        pred='Greater consensus intelligence predicts a yes. Similarity in ambition is a separate two-sided prediction.'
        source='Columbia Speed Dating Experiment, original keyed data and provider dictionary.'
        a=s['adjusted']
        sample=f"{a['n_dates']:,} dates, {a['n_raters']} raters and {a['n_partners']} partners in the adjusted models."
        method=('Replayed the three registered within-rater models, including their spline and separate ambition-distance arms. '
                'Added estimable session controls to each model. Used the original 2,000 whole-rater and whole-partner draws, '
                'recentring within rater on each partner draw. Other raters supplied each partner consensus.')
        labels={'c_int':'Consensus intelligence','dist':'Absolute ambition distance','above':'Partner above self',
                'below':'Partner below self','c_attr':'Consensus attractiveness','amb_linear':'Linear ambition'}
        for which,label in [('adjusted','Adjusted'),('original','Original')]:
            result=s[which]
            for term,title in labels.items():
                cell=result[term]
                for suf,count in [('r','raters'),('p','partners')]:
                    rows.append(base.field(label+' / '+title+' / '+count,cell['est'],result['n_'+count],
                                           cell['lo_'+suf],cell['hi_'+suf],unit=count,obs=result['n_dates']))
        headline=rows[0]['quantity'];v=s['reading']
        basis=(f"After adjustment, intelligence was {a['c_int']['clear']} across the two cluster intervals. "
               f"The registered two-sided ambition band was {a['decisions']['band']['verdict']}.")
        limit=('Separately estimable session controls: '+', '.join(s['included'])+
               '. Rater intercepts absorb constant encounter counts and nominal session length. Actual elapsed session duration is unavailable.')
    elif u=='TAUD-S15-W8-ADP1-R48':
        public={key:value for key,value in s.items() if key!='local_files'}
        source='Rutledge et al., Great Brain Experiment first plays (Dryad, CC0). The three equal-rate scenarios come from Round 37 pf_accel.'
        sample=f"{s['people']:,} players provided twelve happiness ratings during their first game."
        q='Do bad surprises fade more slowly after controlling for shuffled ratings and equal fading rates?'
        pred='Both held-out rate differences exceed their shuffled references and false positives stay rare in every equal-rate scenario.'
        method=('Repeated the original player split, rate grid and 2,000 whole-player resamples. Refit both panels on 200 within-player rating permutations. '
                'Repeated the same fits on 100 simulated populations per equal-rate scenario using the original rating clocks.')
        rows=[]
        for name,label in [('all_players','All held-out players'),('endpoint_sensitivity','Scale-end exclusion')]:
            panel=s['panels'][name]; observed=panel['original']
            rows.append(base.field(label+' / bad minus good fading rate',observed['estimate'],panel['people'],observed['lower'],observed['upper']))
            rows.append(base.field(label+' / identifiable shuffles',panel['valid'],200,unit='shuffles',kind='control'))
            if panel['shuffle95'] is not None:
                rows.append(base.field(label+' / 95th percentile of shuffled rate differences',panel['shuffle95'],panel['valid'],unit='shuffles',kind='control'))
        for name,panel in s['worlds'].items():
            rows.append(base.field(name+' / identifiable populations',panel['valid'],100,unit='populations',kind='control'))
            rows.append(base.field(name+' / both lower bounds positive',panel['joint_positive'],panel['valid'],unit='populations',kind='control'))
            if panel['upper95'] is not None:
                rows.append(base.field(name+' / upper false-positive bound',panel['upper95'],panel['valid'],unit='populations',kind='control'))
        v=s['reading'];headline=rows[0]['quantity']
        shuffle_passes=sum(p['valid']==200 and p['original']['lower']>0 and p['original']['estimate']>p['shuffle95'] for p in s['panels'].values())
        world_passes=sum(p['valid']==100 and p['upper95'] is not None and p['upper95']<=.05 for p in s['worlds'].values())
        basis=(f'Panels clearing zero and their own shuffled upper tail: {shuffle_passes} of 2. '
               f'Equal-rate scenarios meeting the 5% upper false-positive bound: {world_passes} of 3. Retention requires every check to pass.')
        limit='The rates use a discrete grid. The observations cover a few minutes of game play, and scale endpoints can change how long a surprise appears to last.'
    elif u=='TAUD-S15-W8-ACC1-R48':
        public={k:val for k,val in s.items() if k!='local_files'};rows=[]
        q='Does the held-out acceleration result survive shuffling and five no-acceleration scenarios?'
        pred='All three observed acceleration slopes clear the corresponding shuffle thresholds and false positives stay rare in every null scenario.'
        source='Great Brain Experiment first plays, Rutledge et al. (Dryad, CC0). Round 37 pf_accel2 supplies the simulation parameters.'
        sample=f"{s['people']:,} first-play clocks with 30 trials and 12 ratings each."
        method=('Replayed the original 70/30 split and all three held-out fits. Shuffled ratings independently within player 200 times. '
                'Simulated 100 populations at the original clocks in each of five no-acceleration scenarios. A positive verdict '
                'requires three lower whole-player interval bounds above zero. Each scenario has a one-sided 95% exact upper bound on its false-positive rate.')
        names={'common':'Common fading rate','two_rates':'Separate fading rates','endpoint':'Scale-end exclusion'}
        old=read(base.RAW.parent/'drive-week8-20261127/ACC1-first-plays/verify_SUMMARY.json')['panels']
        for key,label in names.items():
            panel=s['shuffled'][key];original=panel['original']
            n=old['endpoint_sensitivity' if key=='endpoint' else 'all_players']['test']
            rows.append(base.field(label+' / observed slope',original['estimate'],n,original['lower'],original['upper']))
            if panel['shuffle_95'] is not None:
                rows.append(base.field(label+' / 95th percentile of shuffled slopes',panel['shuffle_95'],panel['valid'],unit='shuffles',kind='control'))
        for world,panel in s['worlds'].items():
            rows.append(base.field(world+' / populations with three positive lower bounds',panel['joint_positive'],panel['replicates'],unit='populations',kind='control'))
            rows.append(base.field(world+' / identifiable populations',panel['valid'],panel['replicates'],unit='populations',kind='control'))
            if panel['upper95'] is not None:
                rows.append(base.field(world+' / upper bound on false-positive probability',panel['upper95'],panel['valid'],unit='valid populations',kind='control'))
        v=s['reading']
        passed=sum(p['valid']==200 and p['original']['lower']>0 and p['original']['estimate']>p['shuffle_95'] for p in s['shuffled'].values())
        cleared=sum(p['upper95'] is not None and p['upper95']<=.05 for p in s['worlds'].values())
        basis=f'{passed} of three observed slopes cleared zero and their shuffle thresholds. {cleared} of five simulated scenarios met the required 5% upper bound on false positives.'
        limit='The worlds reproduce rating counts and timings. They simulate rewards and personal variation. A rating covers several trials, and the size of a simulated reward is specific to the generator.'
        rec['component_costs_cpu_seconds']={'calibration':rec['cost_cpu_seconds'],'shuffle':read(base.RAW/(u+'-bind-shuffles')/'COST.json')['charged_cpu_seconds']}
        rec['total_cost_cpu_seconds']=sum(rec['component_costs_cpu_seconds'].values())
        headline=rows[0]['quantity']
    elif u=='TAUD-S15-W8-ACC1-R48-bind-shuffles':
        public={k:val for k,val in s.items() if k!='local_files'};rows=[]
        q='Does the held-out reward-acceleration slope survive shuffling ratings within each player?'
        pred='All three original slopes exceed the upper tail of their own within-player shuffle comparison.'
        source='Rutledge et al., Great Brain Experiment, verified first plays (Dryad, CC0).'
        sample=f"{s['participants']:,} players in the original seeded development and evaluation split."
        method=('Reproduced the original three estimates, endpoints and whole-player intervals. '
                'Shuffled the twelve observed ratings separately within each player 200 times on their original clocks. '
                'Refitted development rates and evaluated on held-out players, including the original endpoint restriction.')
        for name,panel in s['cells'].items():
            rows.append(base.field(name+' / valid shuffled fits',panel['valid'],200,unit='shuffles',kind='control'))
            if panel['shuffle_95'] is not None:
                rows.append(base.field(name+' / 95th percentile of shuffled slopes',panel['shuffle_95'],200,unit='shuffles',kind='control'))
            rows.append(base.field(name+' / shuffles at or above original slope',panel['reached'],panel['valid'],unit='shuffles',kind='control'))
        v='shuffle control';basis='The no-acceleration simulations at the original sample size remain a separate part of the audit.'
        limit='The shuffles preserve each player’s ratings and their times but break temporal dependence between successive values.'
        headline=rows[0]['quantity']
    elif u=='TAUD-S15-W8-GAT3-DN-bind-fit':
        public={};v=s['decision'];rows=[]
        q='Do other raters’ judgments still predict choices after accounting for date order?'
        pred='Partners judged more ambitious receive more yes decisions after the other consensus ratings and session controls are held.'
        source='Columbia Speed Dating Experiment, original keyed encounter table and data dictionary.'
        sample='The registered model includes ambition, intelligence and attractiveness. The second model adds the deciding person’s liking.'
        method=('Excluded each deciding rater’s ratings when forming partner consensus. Reproduced the historical models and their '
                '2,000 whole-rater and whole-partner resamples and 200 within-rater decision shuffles. Refit both models with '
                'recorded date order, logged encounter count and nominal minutes. Rater-constant controls are absorbed by the rater intercept.')
        for model,panel in s['cells'].items():
            public[model]={key:val for key,val in panel.items() if key not in ('original','adjusted')}
            for form in ('original','adjusted'):
                fit=panel[form]
                public[model][form]={k:val for k,val in fit.items() if k!='null'}
                if 'status' in fit:
                    continue
                for j,term in enumerate(fit['terms']):
                    for cluster in ('rater','partner'):
                        group=fit['intervals'][cluster]
                        lo,hi=group['intervals'][j] if group['intervals'] is not None else (None,None)
                        rows.append(base.field(f'{model} / {form} / {term} / {cluster} interval',fit['point'][j],fit[cluster+'s'],lo,hi,unit=cluster+'s',obs=fit['dates']))
                    if fit['shuffle_95'] is not None:
                        rows.append(base.field(f'{model} / {form} / {term} / 95th shuffle percentile',fit['shuffle_95'][j],
                                               fit['valid_shuffles'],unit='shuffles',kind='control'))
        headline=next((r['quantity'] for r in rows if r['quantity']=='B / adjusted / amb / partner interval'),rows[0]['quantity'])
        basis='The original and adjusted coefficients use probability points per rating point. The second model is descriptive.'
        limit='The data key gives nominal four-minute rounds. Actual session length including breaks and a calibrated matched simulation are unavailable.'
    elif u=='TAUD-CRV1-timing-bind-fit':
        public=s;v=s['decision'];rows=[]
        q='Do timing differences between infant and adult readings survive order and exposure adjustment?'
        pred='Infant-directed readings have longer vowels and fewer syllables per second of phonation.'
        source='Rosslund et al. (2024), Norwegian parents reading the same picture book to an infant and an adult. OSF mbuzs v1, CC BY 4.0. https://doi.org/10.1098/rsos.240572'
        sample='Parents with both readings in a visit. Each parent has equal total weight.'
        method=('Replayed the original paired estimates and 2,000 whole-parent resamples. '
                'For each visit, differenced infant and adult readings and adjusted for block order, '
                'log ratios of observation counts and log ratios of annotated passage spans. '
                'The adjusted contrast is evaluated at equal exposure with order balanced.')
        for key,label in [('vowel_ms','Vowel duration difference (ms)'),
                          ('syllables_per_phonation_second','Articulation rate difference (syllables per phonation second)')]:
            panel=s['cells'][key]
            for model,stat in [('original','mean'),('adjusted','estimate')]:
                fit=panel[model]
                if fit[stat] is not None:
                    lo,hi=fit['interval'] or (None,None)
                    rows.append(base.field(label+' / '+model,fit[stat],fit['people'],lo,hi,obs=fit['paired_sessions']))
            rows.append(base.field(label+' / valid adjusted resamples',panel['adjusted']['valid_draws'],2000,unit='draws',kind='control'))
            for reason,count in panel['exclusions'].items():
                rows.append(base.field(label+' / '+reason.replace('_',' '),count,panel['original']['paired_sessions'],unit='paired visits',kind='control'))
        headline=rows[0]['quantity']
        basis='The recorded controls permit a partial adjustment. Actual session exposure and the audit’s matched simulation are unavailable.'
        limit=s['limit']+' Parents in the same family may be related across bootstrap clusters.'
    elif u=='TAUD-GAT1-bind-fit':
        public=s; n=s['raters']; obs=s['encounters']; rows=[]
        q='Does shared interest still amplify partner ratings after accounting for date order and count?'
        pred='The within-rater interaction remains positive after adding the recorded session controls.'
        source='Columbia Speed Dating Experiment, original keyed encounter file and accompanying data key.'
        sample=f'{n} raters and {obs:,} encounters on the same eligibility rules as the original GAT1.'
        method=('Reproduced the original product coefficient and 2,000 whole-rater bootstrap draws. '
                'Added date order, the number of logged encounters per rater and nominal minutes at four minutes per round. '
                'Counted encounters before applying rating exclusions. Redundant controls enter once.')
        for key,label in [('original','Original'),('adjusted','Adjusted')]:
            panel=s['cells'][key]
            if panel['estimate'] is not None:
                low,high=panel['interval'] or (None,None)
                rows.append(base.field(label+' rating by shared-interest coefficient',panel['estimate'],n,low,high,obs=obs))
            rows.append(base.field(label+' valid whole-rater draws',panel['valid_draws'],2000,kind='control',unit='bootstrap draws'))
        rows.append(base.field('Encounters missing a usable session control',s['missing_controls'],obs,unit='encounters'))
        headline=next((r['quantity'] for r in rows if r['quantity'].startswith('Adjusted rating')),rows[0]['quantity'])
        v=s['decision']
        basis=('Independently estimable added controls: '+', '.join(s['independent_controls'])+'.'
               if s['independent_controls'] else 'No additional control could be fitted independently on the full roster.')
        limit=('The key gives nominal date length. The actual elapsed session time, including breaks, is unavailable. '
               'All ratings came from the same person at one sitting. No matched simulation establishes the sensitivity of the full adjustment.')
    elif u=='TAUD-CRV1-pitch-bind':
        public=s; cells=s['cells']; status='source binding'
        source=('Hilton, Moser and Mehr, v1 (doi:10.5281/zenodo.5525161). Recording protocol, Procedure 3a–d, '
                'pages 1–2, Music Lab revision b54579a5a861394cab0740be1e496256410b054f.')
        sample='The protocol specifies four tasks. This check uses the two requested speech conditions.'
        q='Can the paired pitch comparison distinguish listener effects from recording order?'
        pred='The registered refit requires session length, position and count.'
        method='Checked the protocol, released filenames, timing dictionary and fieldsite companion. Tested the rank of the paired condition and position columns under fixed and counterbalanced orders.'
        rows=[base.field('Planned protocol position / '+label,cells[key],4,unit='protocol tasks')
              for label,key in [('infant-directed speech','infant_position'),('adult-directed speech','adult_position')]]
        rows.append(base.field('Independent columns in the paired planned-order design',cells['planned_design_rank'],cells['design_columns'],unit='design columns'))
        headline=rows[-1]['quantity'];v=s['decision']
        basis='Planned order and addressee coincide. The released clips give no actual take order, elapsed session duration or total take count for each speaker.'
        limit='The clips were elicited in separate takes. This audit cannot bound an order-adjusted pitch effect. The original descriptive paired comparison stands.'
    elif u=='TAUD-W9-INV1-own':
        public=s
        source='Rutledge et al., Great Brain Experiment repeat plays and the Round 40 carry-forms generator.'
        sample='Separate groups of players with two, three, or at least four plays. Each last play was held out.'
        q='Do personal reward settings predict the last play better than a stranger’s settings?'
        pred='The observed advantage exceeds the range generated by common settings, and rarely survives shuffling.'
        method='Reproduced the original fit and intervals. Verified the 200 historical within-player rating shuffles. Simulated 40 common-setting games per cohort with the original play counts and rating clocks. Refit the registered operator with the published reward terms and 2,000 player resamples.'
        rows=[]
        for panel in s['panels']:
            label=panel['band']+' plays'
            estimate=panel['original']
            rows.append(base.field(label+' / held-out squared-error advantage',estimate['estimate'],panel['people'],estimate['lo'],estimate['hi']))
            rows.append(base.field(label+' / shuffled positive verdicts',panel['shuffle_votes'].get('met',0),s['shuffles'],unit='shuffles',kind='control'))
            rows.append(base.field(label+' / estimable null worlds',panel['valid_worlds'],s['worlds_per_band'],unit='worlds',kind='control'))
            if panel['null95'] is not None:
                for tag,value in zip(('lower','upper'),panel['null95']):
                    rows.append(base.field(label+' / '+tag+' simulated null bound',value,panel['people'],kind='control'))
        headline=rows[0]['quantity'];v=s['reading']
        basis='. '.join('Players with '+p['band']+' plays: '+p['reading'] for p in s['panels'])+'. The intervals give the sizes compatible with each observed advantage.'
        limit=s['limit']
    elif u=='TAUD-S15-W6-PST-0056-MORE-20261121':
        public=s
        source='Ryvkina (2023), openESM diary 0056 and its original item dictionary. [Provider record](https://zenodo.org/records/17386601).'
        sample=f"{s['people']} people supplied {s['prompts']:,} dated prompts. Each slope has its own paired support."
        q='Do personal event responses repeat across diary halves after accounting for level and spread?'
        pred='The observed adjusted cross-half covariances exceed the pointwise references from dealing second halves across people.'
        method='Reproduced the original time and odd/even splits, event counts, weights and adjustment. Dealt the entire second-half profile 200 times on each original support set, recalculating weights and the spread-selection rule after every deal.'
        rows=[]
        for panel in s['panels']:
            label=panel['split']+' / '+panel['name']
            if not panel['estimable']:
                rows.append(base.field(label+' / supported people',panel['people'],s['people'],kind='support'))
                continue
            rows.append(base.field(label+' / adjusted covariance',panel['original'],panel['people'],*panel['interval']))
            rows.append(base.field(label+' / valid deals',panel['valid'],s['deals'],unit='deals',kind='control'))
            if panel['null95'] is not None:
                for tag,value in zip(('lower','upper'),panel['null95']):
                    rows.append(base.field(label+' / '+tag+' shuffle bound',value,panel['people'],kind='control'))
        headline=rows[0]['quantity'];v=s['reading']
        compared=[p for p in s['panels'] if p.get('above') is not None]
        basis=f"{sum(p['above'] for p in compared)} of {len(compared)} comparable adjusted covariances exceeded their upper pointwise shuffle bound. "+s['world']
        limit=s['limit']
    elif card=='T75':
        q='How do the three dating comparisons read within each recorded gender group?'
        source='Keyed Columbia speed-dating release. The original codebook identifies two rater gender categories.'
        pred='Describe the prior three dating comparisons separately within each recorded group.'
        method='Repeated the warmth, intelligence versus ambition, and received-liking comparisons within rater group. Uncertainty follows the corresponding rater or partner resampling. Each released estimate counts distinct contributors after exclusions.'
        rows=[]
        if s['floor']!=11 or set(s['groups'])-{'female','male'}:
            raise ValueError('Unregistered group or reporting floor in T75')
        for category,group in s['groups'].items():
            for name,cell in group.items():
                if set(cell)!={'est','lo','hi','people','observations'} or cell['people']<s['floor']:
                    raise ValueError('Unreleasable T75 cell')
                rows.append(base.field(category+' / '+name,cell['est'],cell['people'],cell['lo'],cell['hi'],
                                       obs=cell['observations'] if cell['observations'] is not None else ''))
        public=s;headline=rows[0]['quantity'];v='within-group descriptions'
        basis='The table gives the estimate, interval and contributor count for each estimable comparison within its own group.'
        limit=s['limit']
    elif card=='T74':
        public=s;v=s['reading'];limit=s['limit'];source='Keyed Columbia speed dates and the provider’s liking scale.'
        q='Are daters who give ambition more weight liked less by their partners?'
        pred='Mean received liking correlates negatively with the share assigned to ambition and falls below the dealt-share band.'
        method='Averaged received liking over other people on the provider’s 1–10 scale. Compared ranks with 200 deals and 2,000 rater draws. The separate within-rater comparison holds consensus attractiveness and resamples whole raters for the slope difference.'
        rows=list(binding.numbers(s['liked'],'Received liking and ambition share'))
        rows.append(base.field('Out-of-scale liking responses excluded',s['out_of_scale_liking'],'',unit='responses'))
        rows.extend(binding.numbers(s['slopes'],'Descriptive group slopes'))
        rows.extend(binding.numbers(s['difference'],'Descriptive difference'))
        headline=rows[0]['quantity']
        basis='The interval and dealt band refer to received liking. The high-share, lower-self-rating slope difference is descriptive.'
    elif card=='T72':
        public=s;n=s['people']
        source='Keyed Columbia speed dates. The warmth measure averages fun and sincerity.'
        limit='Self-rated warmth and other raters’ consensus both contain measurement error. Dates are first encounters.'
        if u=='T72-cal':
            q='Can this date roster distinguish an own-warmth peak from a monotone preference?'
            pred='The calibrated interval separates an own-level peak from the registered alternatives.'
            method='Replayed all five Week 9 worlds on the retained rater-partner roster, with 100 repeats per world and separate rater and partner uncertainty. Selected the smallest candidate margin covering the null widths.'
            rows=[base.field('Calibrated distance margin',s['margin'],n,obs=s['dates'])]
            for name,c in s['cells'].items():rows.extend(binding.numbers(c,name,c['worlds'],unit='made worlds'))
            basis='The table gives recovery for the planted peak and all four alternatives.'
            v='source calibration filed';status='constructed calibration'
        else:
            q='Do speed daters prefer partners whose warmth matches their own?'
            pred='A negative distance coefficient beyond the calibrated margin, with declines on both sides, indicates a peak.'
            method='Excluded each deciding rater from the partner’s warmth consensus. Fitted the registered two-sided band operator, holding consensus intelligence and attractiveness. Bootstrapped raters and partners separately.'
            rows=[]
            for name,t in s['fit'].items():
                if not isinstance(t,dict) or 'est' not in t:continue
                for group,unit,n_group in [('r','raters',n),('p','partners',s['fit']['n_partners'])]:
                    rows.append(base.field(name+' / '+unit,t['est'],n_group,t['lo_'+group],t['hi_'+group],unit=unit,obs=s['dates']))
            v=s['reading'];basis='The source-shaped calibration recovered a planted peak beyond the registered margin in '+str(read(base.RAW/'T72-cal/execute_SUMMARY.json')['cells']['BAND']['peak_beyond_margin'])+' of 100 worlds.'
        headline='dist / raters' if u=='T72' else rows[0]['quantity']
    elif card=='T73':
        public={k:v for k,v in s.items() if k!='local_files'}
        source='Keyed Columbia speed dates. The share of preference points allocated to ambition sets each rater’s third.'
        limit=s['limit'];rows=[]
        pred='In the top third the intelligence-minus-ambition slope clears its source-calibrated margin after holding partner attractiveness.'
        for third,c in s['cells'].items():
            rows.append(base.field(third+' / raters',c['people'],c['people'],obs=c['dates']))
            if u=='T73-cal':
                rows.extend(binding.numbers(c['margins'],third,20,unit='made surveys per cell'))
                with (d/c['table']).open(encoding='utf8') as stream:
                    table=list(csv.DictReader((l for l in stream if l.strip() and not l.startswith('#')),delimiter='\t'))
                for i,cell in enumerate(table,1):
                    for label,value in cell.items():
                        try:x=float(value)
                        except (ValueError,TypeError):continue
                        rows.append(base.field(f'{third} / simulation row {i} / {label}',x,20,unit='made surveys per cell'))
            else:
                rows.extend(binding.numbers(c['fit'],third,c['people']))
                rows.append(base.field(third+' / margin',c['m_family'],c['people']))
        if u=='T73-cal':
            q='What gap effect could the three preference groups distinguish in simulated dates?'
            method='For each third, reran the binary-outcome simulator at its unique rater count, median date count and observed yes fraction. Tied boundary shares stay together.'
            v='source calibration filed';status='constructed calibration';basis='Numerical tables preserve all three simulations and their separate margins.'
        else:
            q='Do raters who prioritize ambition favor partners rated more intelligent than ambitious?'
            method='Estimated a separate within-rater gap slope in each third with consensus attractiveness held. Excluded the deciding rater from all three consensus scores. Used 1,000 whole-rater draws and 200 within-rater shuffles.'
            v=word(s['cells']['upper']['reading']['verdict']);basis='Only the top third was registered. The other two slopes are descriptions.'
        headline=next((r['quantity'] for r in rows if r['quantity']=='upper / held / gap / beta'),rows[0]['quantity'])
    elif u=='TAUD-S15-W7-ATL-DIARIES':
        public=s
        q='Did conflict predict irritation in the unread diary, and did atlas shuffle coverage reproduce?'
        pred='Reported argument stress is positively associated with reporting irritation in the same diary entry.'
        source='openESM. The conflict replay uses [Hawks (2023) · 0003](https://zenodo.org/records/17347390), CC BY-NC 4.0. The remaining diary coverage was verified from the corrected Week 7 aggregate records for [Mostajabi (2024) · 0042](https://zenodo.org/records/22809647), [Mostajabi (2024) · 0043](https://zenodo.org/records/22809648), [Mostajabi (2024) · 0044](https://zenodo.org/records/22809652), [Ryvkina (2023) · 0056](https://zenodo.org/records/17386601), [Ryvkina (2023) · 0057](https://zenodo.org/records/17361658), [Beck (2022) · 0060](https://zenodo.org/records/22764751), [van Woerkom (2022) · 0063](https://zenodo.org/records/22953213), [van Halem (2020) · 0070](https://zenodo.org/records/23334150), [Neubauer (2020) · 0072](https://zenodo.org/records/17361779), [Sicorello (2024) · 0073](https://zenodo.org/records/22809936), [Bayer (2026) · 0076](https://zenodo.org/records/22911022). Each record links its source and licence.'
        sample='The focal estimate uses diary 0003. All twelve diary inventories contribute to coverage, including planned cells without a usable reference.'
        method='Replayed the original within-person logistic slope, adjusted for the person mean, per one standard deviation of within-person argument stress. Repeated the original 2,000 whole-person bootstrap draws and 200 shuffles of event ratings within people. For all twelve diaries, checked archived shuffled-item intervals against the corrected inventory, keeping both the planned and the comparable denominators.'
        rows=[base.field('Argument stress and irritation occurrence / standardized log-odds slope',s['estimate'],s['people'],*s['interval'],obs=s['prompts'])]
        for label,value in zip(('lower','upper'),s['null95']):
            rows.append(base.field('Conflict comparison / '+label+' pointwise shuffle reference',value,s['deals'],kind='control',unit='shuffles'))
        for c in s['coverage']:
            for k,name in [('planned','planned item pairs'),('comparable','pairs with a complete shuffle band'),('outside','pairs outside the pointwise band')]:
                rows.append(base.field('Diary '+c['member']+' / '+name,c[k],c['planned'],unit='planned item pairs',kind='descriptive'))
        basis='The focal slope and its interval reproduced. Irritation was more likely in entries reporting more argument stress than usual. Its slope exceeded the upper pointwise shuffle reference. All twelve diaries matched the corrected counts, including diary 0070 with no comparable cells. The audit remains undecided without a matched null simulation.'
        limit=s['limit']+' The argument scale combines whether an argument occurred with how stressful it felt.';v=s['reading'];status='historical references verified and focal comparison replayed';headline=rows[0]['quantity']
    elif u in ('TAUD-S15-W6-PRD1-20261121','TAUD-S15-W6-PSD1-20261122'):
        public=s;rows=[]
        for panel in s['pooled']:
            name='published combination / '+panel['contrast']
            rows.append(base.field(name,panel['estimate'],2,*panel['interval'],unit='diaries'))
            for word,val in zip(('lower','upper'),panel['null95']):
                rows.append(base.field(name+' / '+word+' fixed-weight shuffle reference',val,s['deals'],kind='control',unit='paired shuffles'))
            rows.append(base.field(name+' / defined paired shuffles',panel['defined_deals'],s['deals'],kind='control',unit='paired shuffles'))
        for panel in s['panels']:
            name=panel['panel']+' / '+panel['contrast']
            rows.append(base.field(name,panel['estimate'],panel['people'],*panel['interval'],obs=panel['occasions']))
            for word,val in zip(('lower','upper'),panel['null95']):
                rows.append(base.field(name+' / '+word+' within-person shuffle reference',val,s['deals'],kind='control',unit='shuffles'))
            rows.append(base.field(name+' / defined shuffles',panel['defined_deals'],s['deals'],kind='control',unit='shuffles'))
        is_pride='-PRD1-' in u
        source='[Ryvkina (2023)](https://doi.org/10.5334/jopd.83), openESM diaries [0056](https://zenodo.org/records/17386601) and [0057](https://zenodo.org/records/17361658), CC BY 4.0. The archived analyses supply the pooling records.'
        sample='Respondents and eligible prompts are counted separately in each diary. The combined estimate uses two diaries.'
        q=('Is perceived admiration more closely associated with pride than enthusiasm?' if is_pride else 'Does criticism raise shame more than admiration lowers it?')
        pred=('The registered admiration slope for proud occurrence exceeds the one for enthusiastic occurrence.' if is_pride else 'The registered shame contrast is the criticism slope minus the absolute admiration slope.')
        method=('Replayed the original six-event occurrence model within each diary. Shuffled paired feelings within each respondent.' if is_pride else 'Replayed shame occurrence on the six original status events. Shuffled shame within each respondent and recalculated the joint coefficient contrast.')+' Each diary has 200 draws. The combined reference uses independent diary permutations and the published inverse-variance weights.'
        basis=('In both diaries, perceived admiration had a stronger positive association with reporting pride than with reporting enthusiasm. ' if is_pride else 'In both diaries, the positive criticism slope for shame was larger than the absolute negative admiration slope. ')+'The pooled contrast exceeded its fixed-weight shuffle reference. Neither comparison establishes which report reflects an earlier event. The audit remains undecided without a matched null simulation.'
        v=s['reading'];limit=s['limit'];headline=rows[0]['quantity'];status='within-person control and fixed-weight combined reference'
    elif u.startswith('TAUD-SL-ES1') or u in ('TAUD-S15-W6-LB4-0070-20261120','TAUD-S15-W6-LB4-0076-20261120','TAUD-S15-W6-LB6-0063-20261120') or u in ('TAUD-S15-W6-LB2-0042-20261120','TAUD-S15-W6-LB2-0043-20261120') or u=='TAUD-S15-W6-LB3-0072-20261120' or u in ('TAUD-S15-W6-LD1-0056-20261120','TAUD-S15-W6-LB1-0060-20261120','TAUD-S15-W6-LB1-0060-20261120-repair1') or u in ('TAUD-S15-W6-LD3-0057-20261120','TAUD-S15-W6-LD3-0057-20261120-repair1'):
        public=s;rows=[]
        for panel in s['panels']:
            name=panel['panel']+' / '+panel['contrast']
            rows.append(base.field(name+' / observed contrast',panel['estimate'],panel['people'],*(panel['interval'] if panel['interval'] is not None else ('','')),obs=panel['occasions']))
            if 'defined_deals' in panel:
                rows.append(base.field(name+' / defined shuffle fits',panel['defined_deals'],s['deals'],kind='control',unit='shuffles'))
                rows.append(base.field(name+' / undefined shuffle fits',panel['undefined_deals'],s['deals'],kind='control',unit='shuffles'))
            for tail,x in zip(('lower','upper'),panel['null95']):
                rows.append(base.field(name+' / '+tail+' within-person shuffle reference',x,s['deals'],kind='control',unit='shuffles'))
        source='OpenESM diary '+u[-4:]+', original ES1 interaction items and qualified roster.'
        sample='Counts are specific to the complete-case panel. Each person supplies at least ten eligible occasions.'
        q='How does the original interaction-rating contrast compare with a within-person shuffle?'
        pred='Preserve the joint feeling vector and change its pairing with events inside each person.'
        method='Replayed the original standardized within-person joint regression on each registered panel. Applied 200 shuffles and retained the original participant-level interval and the pointwise shuffle reference.'
        v=s['reading'];basis='Each reported contrast matched the original before shuffling. The table gives its precision and its shuffle band.'
        limit=s['limit'];headline=rows[0]['quantity'];status='within-person timing control'
        if u in ('TAUD-S15-W6-LD3-0057-20261120','TAUD-S15-W6-LD3-0057-20261120-repair1'):
            source='OpenESM 0057, qualified LD3 solitary-activity prompts.'
            sample='The original eligible respondent and occasion counts are given for each registered contrast.'
            basis='Both primary contrasts fall outside their respective pointwise shuffle bands, in opposite directions. The intellectual-activity contrast is positive and the overwhelmed contrast is negative. The other 112 coefficients are descriptive. Without a matched null simulation the audit remains undecided.'
            q='Do solitary activity and feeling contrasts survive shuffling ratings within each person?'
            method='Refitted the original LD3 operator on each of 200 whole-feeling-vector shuffles within person and missingness pattern. Each table row retains its registered complete-case roster and original interval.'
        if u=='TAUD-S15-W6-LD1-0056-20261120':
            source='OpenESM 0056, original LD1 paired diary ratings.'
            sample='The registered occurrence contrast uses the same eligible prompts for shame and sadness.'
            q='Does company change how failure relates to shame compared with sadness?'
            method='Replayed the registered difference between two logistic interaction coefficients. Shuffled the paired feelings 200 times within person while keeping failure and company fixed. The original participant bootstrap supplies the interval.'
        if u in ('TAUD-S15-W6-LB1-0060-20261120','TAUD-S15-W6-LB1-0060-20261120-repair1'):
            source='OpenESM 0060 student diary, original LB1 roster and seven registered contrasts.'
            basis='The seven original estimates reproduced. Six contrasts returned 200 defined shuffle fits. Row 17 returned 199, so its shuffle band is withheld. The original bootstrap also withheld its interval after 327 of 2,000 draws were undefined.'
            sample='Each contrast includes only prompts and respondents eligible for its original panel.'
            q='How do the seven student-diary contrasts compare with shuffling outcomes within students?'
            method='Replayed each registered contrast and eligible roster. The same joint outcome permutation served every panel, within student and outcome availability. Earlier predictors stayed fixed. Original participant intervals are shown where they were estimable. A shuffle band requires 200 defined fits. The table counts undefined fits separately.'
        if u=='TAUD-S15-W6-LB3-0072-20261120':
            source='OpenESM 0072 parent diary, original LB3 roster and five registered contrasts.'
            sample='Each comparison uses its registered complete parent-days.'
            q='How do the five family-diary contrasts compare with shuffling outcomes within parents?'
            method='Replayed all five original estimates and rosters. Assigned the joint outcome vector to other eligible days within parent and availability pattern, retaining the original predictors. The table separates participant intervals from pointwise shuffle bands.'
            pred='Shuffle the daily outcomes within each parent. The registered positive contrasts concern blocked action, threat, exclusion and child distress. The fun contrast was predicted to be negative.'
            basis='All five original estimates reproduced. Threat and child distress had positive participant intervals and lay above their shuffle bands. Blocked action and fun also lay above their bands, but their participant intervals included zero. Exclusion lay inside its band. Without a matched null simulation the audit cannot rule out a calibrated effect size.'
        if u in ('TAUD-S15-W6-LB2-0042-20261120','TAUD-S15-W6-LB2-0043-20261120'):
            member=s['panels'][0]['panel']
            source='OpenESM '+member+' interaction diary, original LB2 complete-case roster.'
            sample='Anger and nervousness use the same interactions for each estimate.'
            q='Does dominance change the association of unpleasantness with anger more than with nervousness?'
            pred='The registered interaction contrast is positive. The linear contrast is a sensitivity check.'
            method='Replayed the original occurrence contrast using ratings above 5 on the 0 to 100 slider and the linear sensitivity. Held the predictors fixed and jointly shuffled both feelings within each respondent 200 times.'
            above=all(len(p['null95'])==2 and p['estimate']>p['null95'][1] and p['interval'] is not None and p['interval'][0]>0 for p in s['panels'])
            basis=('The registered contrast and its linear sensitivity were positive, had participant intervals above zero, and exceeded their respective pointwise shuffle bands. ' if above else 'The table gives each original interval and pointwise shuffle reference. ')+'The audit remains undecided without a matched source-sized null simulation.'
        if u in ('TAUD-S15-W6-LB4-0070-20261120','TAUD-S15-W6-LB4-0076-20261120','TAUD-S15-W6-LB6-0063-20261120'):
            m=s['panels'][0]['panel']
            q,pred={'0070':('Which ratings of the situation and feelings track student silliness?', 'The expectedness and importance slopes and the fear-minus-sadness contrast were predicted to be negative.'),
                    '0076':('Does playfulness decrease with stress after accounting for pleasantness?', 'The registered stress slope for playfulness is negative.'),
                    '0063':('Which workplace ratings track inspiration after other ratings are held fixed?', 'The registered task-competence and appreciation slopes are positive.')}[m]
            source='OpenESM '+m+', original matched within-person panel.'
            sample='Each quantity retains its original people and complete occasions.'
            method='Replayed each registered estimate with both original implementations. Shuffled the outcome 200 times across eligible occasions within person, keeping all predictors fixed. Retained the participant intervals and counted undefined fits before computing pointwise references.'
            basis={'0070':'Students reported more silliness when the situation was less expected. The importance slope lay inside its shuffle band. The fear-minus-sadness contrast exceeded the upper shuffle reference, in the opposite direction to the prediction, but its participant interval included zero.',
                   '0076':'The stress slope was negative after accounting for pleasantness. Its participant interval excluded zero, and the estimate fell below the lower shuffle reference.',
                   '0063':'Both inspiration slopes were positive. Task competence and appreciation each had a participant interval above zero and an estimate above its own upper shuffle reference.'}[m]+' The audit remains undecided without a matched null simulation.'
    elif u=='TAUD-SL-IN13A':
        public=s
        rows=[]
        for panel in s['panels']:
            name=panel['label']+' / '+panel['item']
            rows.append(base.field(name+' / signed original contrast',panel['estimate'],s['people'],*panel['interval'],obs=s['observations']))
            rows.append(base.field(name+' / lower whole-writer deal reference',panel['null95'][0],s['deals'],kind='control',unit='deals'))
            rows.append(base.field(name+' / upper whole-writer deal reference',panel['null95'][1],s['deals'],kind='control',unit='deals'))
            if panel['within'] is not None:
                rows.append(base.field(name+' / within-writer contrast',panel['within'],s['within_people'],kind='descriptive'))
            rows.append(base.field(name+' / original sensitivity',panel['sensitivity'],s['people'],kind='support'))
        headline=rows[0]['quantity']
        source='Crowd-enVENT qualified numeric reports. The published IN13A analysis fixed the directions in a separate set of writers.'
        sample=f"{s['people']:,} held-out writers and {s['observations']:,} reports. {s['within_people']:,} writers supplied repeated reports."
        q='How do the 273 held-out emotion and appraisal contrasts compare with whole-writer reassignments?'
        pred='Audit each original contrast with the discovery direction fixed. A kept judgment requires a matched simulation.'
        method='Dealt whole appraisal and response-style profiles 200 times between writers with the same number of reports, aligned in source order. Also estimated the signed contrast after centering labels, ratings and response style within each writer. The original interval is simultaneous across the 273 contrasts. Deal bounds are pointwise.'
        v=s['reading'];basis='Every observed contrast replayed. Each panel reports its original sensitivity, reference band and estimable within-writer comparison. No overall effect was registered.'
        limit=s['limit'];status='whole-writer profile control'
    elif u in ('TAUD-SL-IN5','TAUD-SL-TR1','TAUD-SL-TR1-carry','TAUD-SL-IN11','TAUD-SL-IN12'):
        public=s;v=s['reading'];limit=s['limit']
        if u=='TAUD-SL-IN5':
            q='Does unresolved threat predict the strength of reported fear after reassigning intensity profiles?'
            pred='The original slope exceeds its whole-profile deal and the registered practical threshold.'
            source='Troiano et al., Crowd-enVENT, original fear-event numeric appraisal release.'
            headline='Standardized unresolved-threat slope'
            method='Replayed the original fit with unpleasantness, confidence and response style held. Reassigned intensity profiles to writers with the same number of reports. Estimated a separate within-writer slope on repeated fear reports.'
        elif u in ('TAUD-SL-IN11','TAUD-SL-IN12'):
            source='Troiano et al., Crowd-enVENT, qualified numeric ratings on elicited emotion reports.'
            if u.endswith('IN11'):
                q='Are suddenness and lack of remedy differently associated with intensity and duration?'
                pred='The original crossover exceeds 0.10 and the whole-profile reassignment.'
                headline='Standardized intensity-duration crossover'
                method='Refit both outcomes with the original prompt, event duration, unpleasantness and response-style controls. Dealt paired intensity and duration outcomes across writers with matching prompt rosters. Refit the crossover on repeated reports after removing each writer’s mean.'
            else:
                q='Does a fixed two-item instability score predict the reported intensity of negative feelings?'
                pred='The original pooled intensity slope exceeds the registered 0.10 bar and the shuffled score slope.'
                headline='Negative-emotion intensity SD per inventory point'
                method='Replayed the original pooled negative-prompt model. Reassigned one complete instability score per writer 200 times, keeping each writer’s reports, prompt, confidence and response-style controls fixed.'
        else:
            source='Rutledge et al., CC0 phone-game release, Dryad doi:10.5061/dryad.prr4xgxkk.'
            if u.endswith('-carry'):
                q='Does previous-play luck predict the first happiness rating of the next observed play?'
                pred='The original within-person slope exceeds its within-person shuffle.'
                headline='Within-player carryover slope'
                method='Verified and replayed the original adjacent observed pairs. Permuted later-play ratings among eligible pairs inside each player and applied the original within-person slope on each draw.'
            else:
                q='Does a player’s response sensitivity recur across plays after accounting for estimation noise?'
                pred='Noise-corrected persistence exceeds the whole-player deal and the original practical threshold.'
                headline='Noise-corrected sensitivity correlation'
                method='Replayed the original correction on supported adjacent plays. Dealt complete later-play profiles between players with equal numbers of eligible pairs, retaining the order and sampling errors in each profile.'
        sample='The table gives the source roster and eligible report or play-pair count.'
        basis='The deal interval is the central 95 percent of 200 control estimates. The original uncertainty interval resamples whole people.'
        rows=[base.field(headline,s['estimate'],s['people'],*s['interval'],obs=s['observations']),
              base.field('Lower control percentile',s['null95'][0],s['deals'],unit='deals'),
              base.field('Upper control percentile',s['null95'][1],s['deals'],unit='deals')]
        if s.get('within') is not None:
            rows.append(base.field('Within-writer slope',s['within'],s['within_people'],unit='repeat writers'))
    elif u in ('TAUD-SL-MD1','TAUD-SL-MD3'):
        public=s;v=s['reading'];limit=s['limit']
        source='Rutledge et al., CC0 phone-game release, Dryad doi:10.5061/dryad.prr4xgxkk.'
        sample='One verified first play per person. The table gives the number entering the reported model.'
        if u=='TAUD-SL-MD1':
            q='Does accumulated reward improve prediction of the two held-out happiness ratings?'
            pred='The original proportional error gain must reach one percent with a nonzero level coefficient.'
            method='Replayed the original fit and selected the forgetting factor anew for each of 200 within-person shuffles. Training and held-out ratings were shuffled separately. Reapplied the zero-dose fixed-design instrument at the original counts.'
            headline='Proportional held-out error gain'
            basis='The observed gain and its original participant interval are shown beside the shuffled and zero-dose controls.'
            labels={'shuffles':'Within-person shuffles','at_least_observed':'Shuffles reaching the original gain','shuffle_upper':'95th percentile of shuffled gains','null_gain':'Zero-dose gain'}
        else:
            q='Does the below-start standing slope survive adjustment for session size, position and count?'
            pred='The interval for the original below-start slope clears the standing-free trajectory margin.'
            method='Replayed the original participant-intercept logit and checked trial position and cumulative prior risky choices for every trial. One complete session per person makes total session characteristics constant inside the intercept. The original interval and trajectory controls therefore apply to the same fit.'
            headline='Below-start slope per game-score SD in log odds'
            basis='The interval is compared with the original standing-free trajectory margin.'
            labels={'decisions_per_person':'Decisions in each first play','bar':'Registered trajectory margin','null_trajectories':'Original standing-free trajectories'}
        rows=[base.field(headline,s['estimate'],s['people'],*s['interval'],unit='people')]
        rows.extend(base.field(label,s[key],s['people'],unit='people') for key,label in labels.items())
    elif u in ('TAUD-SL-B2','TAUD-SL-B2-reader1'):
        public=s;v=s['reading'];basis=s['world'];limit=s['limit']
        source='Awad et al. (2018), Moral Machine, original CC BY all-session choice release.'
        q='Does the refusal difference persist at matched scenario positions and visit sizes?'
        pred='The matched contrast exceeds five percentage points.'
        method='Replayed the original equal-exposure comparison. Within each fingerprint, matched the counts for all four scenario types at the same visit size and scenario position. Reapplied the original three-choice floor and fingerprint interval. No elapsed visit clock is available.'
        headline='Original equal-exposure difference'
        rows=[base.field(headline,s['original']['difference'],s['people'],*s['original']['interval'],unit='fingerprints'),
              base.field('Fingerprints with sufficient matched exposure',s['matched'],s['people'],unit='fingerprints'),
              base.field('Fingerprints below matched exposure',s['unsupported'],s['people'],unit='fingerprints'),
              base.field('Eligible cohort decisions without a consistent position',s['invalid_positions'],s['people'],unit='fingerprints')]
        if s['adjusted']:
            est=s['adjusted'];headline='Position- and visit-size-matched difference'
            rows.append(base.field(headline,est['difference'],s['matched'],*est['interval'],unit='fingerprints'))
        else:
            basis+=' Fewer than 1,000 fingerprints met the original support floor under position matching.'
    elif u in ('TAUD-SL-SP1','TAUD-SL-SP2'):
        public=s;v=s['reading'];basis=s['world'];limit=s['limit']
        source='Földváry Ličina et al. (2018), ASHRAE Global Thermal Comfort Database II, v2.1, CC BY 4.0.'
        q=('Does neutral temperature track outdoor weather differently across cooling types after respondent reassignment?'
           if u.endswith('SP1') else 'Does sensation change more per degree in air-conditioned buildings after respondent reassignment?')
        pred='The original positive building contrast exceeds the whole-respondent shuffle band.'
        method='Reproduced the original building estimate and checked respondent coverage within its contributing cooling groups. Repeated respondents keep their score profiles in record-key order. Reassignment requires donors in the same building with the same number of reports.'
        headline=('Neutral-temperature response to outdoor temperature, naturally ventilated minus air-conditioned'
                  if u.endswith('SP1') else 'Sensation per degree, air-conditioned minus naturally ventilated')
        rows=[base.field(headline,s['original'],s['all_buildings'],*s['original_ci'],obs=s['original_rows'],unit='buildings'),
              base.field('Measurements contributing to the two target groups',s['target_rows'],s['target_rows'],unit='measurements'),
              base.field('Measurements missing respondent codes',s['missing_id'],s['target_rows'],unit='measurements'),
              base.field('Measurements with codes shared across buildings',s['ambiguous_id'],s['target_rows'],unit='measurements'),
              base.field('Measurements on the person-control roster',s['restricted_rows'],s['target_rows'],unit='measurements'),
              base.field('Respondents with an exchangeable profile',s['movable'],s['people'],unit='respondents')]
        if s.get('null95'):
            rows.extend([base.field('Contrast on the identifiable roster',s['restricted_effect'],s['restricted_buildings'],unit='buildings'),
                         base.field('Whole-profile shuffle lower limit',s['null95'][0],s['people'],unit='respondents'),
                         base.field('Whole-profile shuffle upper limit',s['null95'][1],s['people'],unit='respondents')])
        else:
            basis+=' The supported roster cannot supply the registered whole-respondent reassignment.'
    elif u in ('TAUD-SL-D12-accept','TAUD-SL-D17','TAUD-SL-PMAP-rhythm','TAUD-SL-CA5r','TAUD-SL-DR1-context','TAUD-SL-S4b-rel','TAUD-SL-IN1'):
        public=s;source='CoAuthor. Verified D12 acceptance proportions in odd and even sessions.'
        n=s['people'];obs=s['original'];lo,hi=s['null95']
        rows=[base.field('Matched half correlation',obs['effect'],n,*obs['ci95']),
              base.field('Shuffled lower bound',lo,n),base.field('Shuffled upper bound',hi,n),
              base.field('Excess above the shuffled upper bound',s['excess'],n)]
        q='Does acceptance of suggestions repeat across sessions when writers are correctly paired?'
        headline='Matched half correlation';v=s['reading'];pred='Correctly paired halves exceed correlations after dealing whole halves to other writers.'
        method='Reproduced the original correlation on its exact writer roster, then dealt complete even-session halves across writers 200 times. Both fits used the same acceptance rates.'
        basis=s['world'];limit=s['limit']
        if u=='TAUD-SL-IN1':
            source='Crowd-enVENT. The original numeric generation ratings for the four prompted emotions.'
            q='Do writers report stronger feelings when their appraisals match the prompted emotion?'
            pred='The observed trigger-fit slope exceeds the upper limit after whole-writer intensity profiles are reassigned.'
            method='Reproduced the original adjusted slope and reassigned entire intensity profiles 200 times among writers with identical prompt rosters. Centered ratings and controls within repeat writers for a second fit with a 2,000-draw writer bootstrap.'
            rows[0]['quantity']=headline='Standardized trigger-fit slope'
            rows.append(base.field('Writers with an exchangeable prompt roster',s['movable'],n))
            w=s['within']
            if w.get('status')=='ok':
                rows.append(base.field('Within-writer trigger-fit slope',w['estimate'][0],w['clusters'],*w['interval'][0],obs=w['rows']))
            else:
                basis+=' The within-writer fit returned '+w['status']+'.'
        if u=='TAUD-SL-S4b-rel':
            source='CoAuthor. Original S4(b) whole-session halves and logged suggestion-menu navigation.'
            q='Does a writer’s preference for pointer browsing repeat across sessions?'
            pred='The correlation for correctly paired writers exceeds the upper bound after reassigning second halves.'
            method='Reproduced the pointer share among menus browsed exclusively by pointer or exclusively by keyboard on both original halves. Reassigned complete second halves across writers 200 times. The original interval resamples whole writers.'
        if u=='TAUD-SL-D17':
            rows[0]['quantity']=headline='Writer intraclass correlation'
            source='CoAuthor. Verified D17 per-character typing intervals and original mixture weights.'
            q='Does the share of slow pauses repeat across the same writer’s sessions?'
            pred='The original writer intraclass correlation exceeds the upper limit after dealing session weights.'
            method='Recovered the original intraclass correlation and its full roster. Repeated the original session-weight deal 200 times, preserving the number of sessions per writer.'
        if u=='TAUD-SL-PMAP-rhythm':
            source='CoAuthor. The original PMAP rhythm and handling profiles and frozen comparison roster.'
            q='Does typing rhythm identify writers better than handling after accounting for chance matches?'
            pred='The identification advantage for rhythm exceeds the upper limit after whole profiles are reassigned.'
            method='Reproduced each writer’s original identification scores for rhythm and handling. Applied the same random reassignment to both sets of complete second-half profiles 200 times and recomputed the accuracy difference.'
            rows[0]['quantity']=headline='Rhythm minus handling identification accuracy'
        if u=='TAUD-SL-CA5r':
            source='Jester. The verified full original roster, numeric ratings and frozen joke-topic weights.'
            q='Do joke-topic preferences repeat more within a person than across randomly paired people?'
            pred='The mean within-person correlation exceeds the upper bound from reassigning whole topic profiles.'
            method='Reconstructed the original paired topic correlations. Reassigned complete second-half profiles across raters 200 times, preserving the covariance of topics within each profile. Resampled whole raters 2,000 times for the point estimate interval.'
            rows[0]['quantity']=headline='Mean within-person topic correlation'
        if u=='TAUD-SL-DR1-context':
            source='CoAuthor. Original writing-style galleries and independent prompt-context donors.'
            q='Does writing style identify authors beyond prompt context when whole profiles are reassigned?'
            pred='The paired accuracy advantage exceeds the upper bound from reassignment within the three fixed roles.'
            method='Rebuilt the three original galleries and their independent context predictions. Reassigned complete second-half author profiles 200 times within their assigned roles. The same reassignment was used for style and context.'
            rows[0]['quantity']=headline='Style minus context identification accuracy'
    elif card=='T22' or u=='T91-cond-0057':
        public=s;rows=[];conditional=card=='T91'
        q=('Do interaction features predict feelings after accounting for both reported sliders?' if conditional else
           'Does reported pleasure improve prediction of feelings after accounting for interaction features?')
        pred='Describe the change in held-out prediction for each feeling.'
        method=('Used indicators for the tenths of both sliders and their standardized product, then added the features.' if conditional else
                'Compared features alone with features plus reported pleasure. Repeated the comparison after 20 within-person pleasure shuffles for each feeling.')
        method+=' The registered model comparison used odd and even diary days and 2,000 bootstrap draws on the real data.'
        for name,c in s['panels'].items():
            if c.get('void'):
                rows.append(base.field(name+' / usable respondents',c['people'],c['people'],obs=c['observations']))
                continue
            rows.append(base.field(name+' / held-out gain',c['est'],c['people'],c['lo'],c['hi'],obs=c['observations']))
            if 'reach_real' in c:rows.append(base.field(name+' / shuffles reaching observed gain',c['reach_real'],c['shuffles'],unit='within-person shuffles'))
        headline=rows[0]['quantity'];v='description';basis='Each feeling has its own complete-response roster, estimate and interval.';limit=s['limit']
        if conditional:
            sample='OpenESM diary 0057. The contributing people and interactions are counted separately for each feeling.'
            basis=('Adding the six features improved held-out prediction of anger, loneliness and pride. '
                   'Each gain is a difference in predictive skill, measured against a person’s own baseline prediction error.')
    elif card=='T91' and '-cal-' in u:
        public=s;rows=[];source='Round 43 rank simulator at the verified diary respondent count and mean interaction count.'
        q='Which third patterns can the rank test detect at this diary’s observed size?'
        pred='Fewer than two in twelve null worlds cross the source-specific threshold, and recovery is tabulated at each planted size.'
        method='Replayed all eight registered cells, with twelve constructed diaries per cell. Tested the held-out share beyond two dimensions. Took the largest 95th percentile across the three specified null cells for this diary.'
        rows.append(base.field('Margin for held-out share',s['margin'],s['people'],obs=s['observations']))
        grid=(line for line in (d/s['table']).read_text('utf8').splitlines() if line and not line.startswith('#'))
        for c in csv.DictReader(grid,delimiter='\t'):
            if c.get('shape')!=s['source_shape']:raise ValueError('Rank calibration shape differs')
            for k in c:
                if k not in ('cell','shape','N_REP'):
                    rows.append(base.field(c['cell']+' / '+k,float(c[k]),int(c['N_REP']),unit='constructed diaries'))
        for label,val in s['recovery'].items():
            rows.append(base.field(label+' / fraction detected at calibrated margin',val,12,unit='constructed diaries'))
        headline='Margin for held-out share';v='source calibration filed';status='constructed calibration'
        hits=s['recovery']
        smallest=s['detection'].removeprefix('THIRD_')
        basis=(f'The smallest planted third pattern recovered in at least 80% of worlds was {smallest}. '
               f'At sizes 0.2 and 0.4 the test detected {round(12*hits["THIRD_0.2"])} and '
               f'{round(12*hits["THIRD_0.4"])} of 12 respectively. '
               'The calibrated margin is the share of held-out pattern strength beyond the first two.')
        limit='The simulator fixes twelve feelings and six features. Source-specific calibration matches respondent count and mean occasions.'
    elif card=='T91':
        public=s;r=s['result'];n=r['counts'].get('people',0);rows=[]
        q='Do the effects of interaction features on feelings require more than two patterns?'
        pred='The held-out share beyond two patterns clears this diary’s margin and its within-person shuffle check.'
        method=('Split each feeling rating at its most balanced threshold and estimated within-person feature associations. '
                'Learned patterns on nine groups of people and measured their strength on the tenth, rotating through all ten. '
                'The share is the held-out strength after the first two patterns divided by total held-out strength. '
                'Its interval omits one group at a time. The control shuffled occasions within each person.')
        sample=(f'OpenESM diary {u[-4:]}, {n:,} people and {r["counts"]["rows"]:,} interactions. '
                f'{r["counts"]["features"]} features and {r["counts"]["feelings"]} feelings entered the fit.')
        rows.extend(binding.numbers({k:r[k] for k in ('beyond','share','strength','counts','cuts')},'Rank test',n))
        rows.append(base.field('Shuffles reaching observed excess strength',r['shuffles']['beyond'],r['shuffles']['n'],unit='within-person shuffles'))
        for index,pattern in enumerate(r.get('patterns',[])[2:4],3):
            rows.extend(binding.numbers(pattern,'Pattern '+str(index),n))
        rows.append(base.field('Source-specific share margin',s['margin'],n))
        headline=next((x['quantity'] for x in rows if x['quantity']=='Rank test / share'),rows[0]['quantity'])
        v=word(s['reading']['verdict'])
        beyond=r['share']
        basis=(f'{beyond["est"]:.1%} of held-out pattern strength lay beyond two patterns '
               f'(95% interval {beyond["lo"]:.1%} to {beyond["hi"]:.1%}). The diary’s calibrated margin was '
               f'{s["margin"]:.2%}. {r["shuffles"]["beyond"]} of {r["shuffles"]["n"]} shuffles reached the observed excess. '
               'The third and fourth sets of loadings are in the table. A loading describes a pattern across ratings.')
        if v=='missed' and s['detection']=='none in this table':v='could not say'
        limit=s['limit']+' Nonlinear responses to two underlying dimensions can generate additional patterns.'
    elif card=='T52':
        public=s;n=s['people'];windows=s['windows'];limit=s['limit']
        source='OpenESM diary '+u.rsplit('-',1)[-1]+'. Daily need and feeling ratings on the calendar admitted by T52-list.'
        rows=[base.field('Eight-day windows',windows,n,obs=windows),
              base.field('People with more than one window in a run',s['informative_people'],n)]
        if s['margin'] is not None:
            rows.append(base.field('Source-specific older-to-current weight ratio margin',s['margin'],n))
        if s['smallest_recovered'] is not None:
            rows.append(base.field('Smallest recovered planted older share',s['smallest_recovered'],n))
        if '-cal-' in u:
            q='How large an opposite older-day effect can this diary recover?'
            pred='The source-shaped calibration recovers a reversal in at least 80 of 100 worlds while passing its null check.'
            method='Reproduced each run of consecutive days and resampled whole people. Tested four planted older-day shares, including zero, in 100 worlds each. Twenty within-run shuffles per world checked the decision rule. The null worlds set the margin across all seven older days.'
            for plant,c in s['cells'].items():
                for metric,title in [('anchored','positive same-day anchor'),('met','reversal detected')]:
                    rows.append(base.field('Planted share '+plant+' / '+title,c[metric],c['worlds'],unit='constructed diaries'))
            v='source calibration filed';status='constructed calibration';headline='Planted share 0.0 / reversal detected'
            basis='The source met its sensitivity and null criteria.' if s['source_has_power'] else 'The source did not meet both its sensitivity and null criteria.'
        else:
            q='Do older days of a reported need predict feelings in the opposite direction?'
            pred='An older-to-current weight ratio falls below the source-specific negative margin with a positive current-day anchor.'
            method='Fitted today and seven older need ratings to the target day’s feeling within uninterrupted diary runs. Resampled whole people 2,000 times for the interval and shuffled need ratings within runs 200 times.'
            fit=s.get('fit')
            if fit:
                for start,key,low,high,label in [(0,'weights','weight_lo','weight_hi','Need weight'),(1,'ratios','ratio_lo','ratio_hi','Older-to-current ratio')]:
                    for i,(value,lo,hi) in enumerate(zip(fit[key],fit[low],fit[high]),start):
                        rows.append(base.field(label+' / lag '+str(i),value,fit['people'],lo,hi,obs=windows))
            if s['shuffled_crossings'] is not None:
                rows.append(base.field('Shuffles crossing the source margin',s['shuffled_crossings'],s['shuffles'],unit='shuffled diaries'))
            headline='Need weight / lag 0' if fit else rows[0]['quantity'];v=s['reading']
            basis='The decision uses the oldest-day comparisons jointly, the same-day anchor, and the diary’s own calibration.'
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
    elif u=='T51-forms-cal':
        public=s;rows=[]
        for k,v1 in s['plants'].items():
            rows.extend([base.field(k+' / correctly selected',v1['correct'],v1['worlds'],unit='worlds'),
                         base.field(k+' / void paired comparisons',v1['void'],v1['worlds'],unit='worlds')])
        headline=rows[0]['quantity'];q='Can the offers-game design distinguish a second reference rate from a slope?'
        pred='Each planted form must win in at least 16 of its 20 worlds before the empirical comparison opens.'
        method='Generated the December 9 offers-game worlds at 201 responders with 20 trials each. Both plants matched the original older-event ratio. Applied the registered paired-play gain operator to each world.'
        v=s['reading'];basis='Each responder occurs in one play half only. The empirical forms comparison is closed.' if not s['opens'] else 'Both forms cleared the recovery gate.'
        source='December 9 constructed game and earlier aggregate expectation-adjusted kernel.';limit=s['limit'];status='constructed calibration'
    elif u=='T23-dial-0057':
        public=s;v=s['reading'];n=s['people']
        rows=[base.field('Outcomes passing their null calibrations',len(s['eligible']),n)]
        for k in ('links','facet_difference','dials','power'):
            if k in s:rows.extend(binding.numbers(s[k],k,'' if k=='power' else n))
        q='Does the shared dial across feelings track Conscientiousness?'
        headline=next((r['quantity'] for r in rows if r['quantity']=='links / Conscientiousness'),rows[0]['quantity'])
        pred='Compare the general response dial with Conscientiousness and with the dealt-trait band.'
        method='Averaged dials on the two fitted day halves for feelings and pleasure passing all three source nulls. Linked them to keyed baseline traits with 2,000 person draws and 200 trait deals. The facet difference uses paired person draws.'
        basis='The retained outcomes are '+(', '.join(s['eligible']) or 'none')+'. The chronological comparison is filed for the same diary.'
        limit='Two items measure each facet. This diary has no Meaning item. A forecast that learns more slowly than the diary can resolve remains open.'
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
    canonical={'TAUD-S15-W6-LB1-0060-20261120-repair1':'TAUD-S15-W6-LB1-0060-20261120','TAUD-S15-W6-LD3-0057-20261120-repair1':'TAUD-S15-W6-LD3-0057-20261120','T81-feelings-0057-order1':'T81-feelings-0057','TAUD-SL-B2-reader1':'TAUD-SL-B2'}
    name=canonical.get(u,u.replace('-calendar1-','-'))
    if u=='TAUD-W9-SPD1-keyed-bind-fit':
        name='TAUD-W9-SPD1-keyed'
    if u=='TAUD-W10-LEK1-game-bind-fit':
        name='TAUD-W10-LEK1-game'
    if u=='TAUD-CRV1-pitch-bind':
        name='TAUD-CRV1-pitch'
    if u=='TAUD-GAT1-bind-fit':
        name='TAUD-GAT1'
    if u=='TAUD-CRV1-timing-bind-fit':
        name='TAUD-CRV1-timing'
    if u=='TAUD-S15-W8-GAT3-DN-bind-fit':
        name='TAUD-S15-W8-GAT3-DN'
    if u in ('TAUD-S15-W6-WLG1-20261121-repair1','TAUD-S15-W7-LGH3-ICSI-CONTEXT-repair1'):
        name=u.removesuffix('-repair1')
    if name!=u:
        rec['unit']=name
        if u in ('TAUD-S15-W6-LD3-0057-20261120-repair1','TAUD-S15-W6-LB1-0060-20261120-repair1','TAUD-S15-W6-WLG1-20261121-repair1','TAUD-S15-W7-LGH3-ICSI-CONTEXT-repair1'):
            predecessor=read(base.RAW/name/'COST.json')['charged_cpu_seconds']
            rec['attempt_costs_cpu_seconds']={name:predecessor,u:rec['cost_cpu_seconds']}
            rec['total_cost_cpu_seconds']=predecessor+rec['cost_cpu_seconds']
        if card=='T81':
            spec['method']+=' The corrected fit verifies each stored weight vector against its named outcome before linking traits.'
    base.register(name,rows,rec,spec);return True
