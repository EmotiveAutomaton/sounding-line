"""File only verified offers-game and cleaning-game aggregates from Round 42."""
from tools.week11_reports import proof,read,field,iv,register
def file_unit(u):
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
        n=v['people'];q='Do older offers affect felt valence beyond the current offer?';src='Heffner, Son and FeldmanHall (2021), Study 1, responder-role records as bound for UGM1.';sample=f'{n} responders, {v["trials"]} trials before the first gap.';lim='The offers came from a computer. Fairness ratings after up to twenty offers may differ from mood ratings in a gambling game.'
        if terms:
            head='Responders present in both play halves';rows=[field(head,0,n,kind='support',obs=v['trials'])];pred='Use the GEN1 training-fold rate and compare held-out level, slope and bend terms.';how='Test the registered gain operator on the one-play-per-responder split. Check eligibility before assigning a selected rate or a weight.';verdict='void due to unpaired plays';basis=v['decision']
        else:
            pred='Test the signed weight of older offers at the source-matched margin, with passing within-play shuffles.';how='Time starts at the first trial. Estimate four free lag weights and the older tail, with 2,000 whole-responder bootstrap draws and 200 shuffles. The primary and expectation-adjusted streams are fitted separately.'
            head='offer / lobe_ratio';verdict=v['panels']['offer']['reading']['verdict'];basis='Actual offer: '+verdict+'. Expectation-adjusted stream: '+v['panels']['offer_minus_expected']['reading']['verdict']+'. See CAL4-GEN3-ugm for sensitivity.'
            for k,z in v['panels'].items():
                fit=z['fit'];s=fit['streams'][0]
                for key in ('w','w0','tail','lobe','lobe_ratio','shape'):iv(rows,k+' / '+key,s[key],n,v['trials'])
                rows.append(field(k+' / negative-lobe shuffle passes',fit['shuffles']['negative_lobe'][0],n,kind='control',obs=fit['shuffles']['n']))
    register(u,rows,rec,dict(question=q,prediction=pred,source=src,sample=sample,method=how,verdict=verdict,basis=basis,limit=lim,withheld='Only group summaries are filed. Participant keys and trial histories are absent. The closest actual-offer comparison is UGM1; the phone-game precedent is Rutledge et al. (2014).',headline=head,status='registered aggregate return'))
