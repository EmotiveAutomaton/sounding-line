"""File the Round 42 opening returns from final receipts and independently hash their released tables."""
from pathlib import Path
import csv,io,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from runners.stage14.common import filehash,read
from runners.drive.cards import week11_gear as gear
from tools import r48_reports as rr
RAW=gear.ROOT; PUBLIC=RAW.parent.parent/'WEEK11'; STATE=ROOT/'.agent-state/drive-20261209/week11'
def save(p,v):
    data=(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
    if not p.exists() or p.read_bytes()!=data:p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(data)
def field(q,e,n,lo='',hi='',kind='descriptive',obs='',unit='people'):
    return dict(quantity=q.replace('|',' vs '),estimate=e,lower=lo,upper=hi,size=n,unit=unit,observations=obs,reading=kind)
def register(u,rows,rec,s,cl='P'):
    key='W11-'+u;PUBLIC.mkdir(parents=True,exist_ok=True)
    dest=PUBLIC/(u+'.json');save(dest,rec);p=rr.OUT/(key+'.csv')
    buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n');w.writeheader();w.writerows(rows);p.write_bytes(buf.getvalue().encode())
    if cl=='S':
        lock=read(rr.SEALED);h=filehash(p)
        if key in lock and lock[key]!=h:raise ValueError('Changed released table')
        lock[key]=h;save(rr.SEALED,lock)
    sp=read(rr.SPECS);sp[key]=dict(week=11,record=dest.relative_to(ROOT).as_posix(),short=s['question'],**{'class':cl},**s)
    save(rr.SPECS,sp)
def proof(u,attempt=None):
    d=RAW/(attempt or u);t=read(d/'COMPLETE.json');c=read(d/'COST.json')
    if not t.get('verified') or c['reservation_sha256']!=filehash(d/'RESERVATION.json'):raise ValueError('Terminal proof '+u)
    for k,h in t.get('results',{}).items():
        if filehash(d/k)!=h:raise ValueError('Aggregate pin '+u)
    for k,h in t.get('aggregates',{}).items():
        if filehash(d/'gated-return'/k)!=h:raise ValueError('Seal pin '+u)
    rec=dict(unit=u,attempt=d.name,completed=t['at'],terminal_sha256=filehash(d/'COMPLETE.json'),cost_cpu_seconds=c['charged_cpu_seconds'])
    return d,rec
def iv(rows,prefix,x,n,obs=''):
    if x.get('est') is None:return
    if isinstance(x['est'],list):
        for j,v in enumerate(x['est']):
            if v is not None:rows.append(field(prefix+' / lag '+str(j),v,n,x['lo'][j] if x['lo'][j] is not None else '',x['hi'][j] if x['hi'][j] is not None else '',obs=obs))
    else:rows.append(field(prefix,x['est'],n,x.get('lo') if x.get('lo') is not None else '',x.get('hi') if x.get('hi') is not None else '',obs=obs))
def game(u):
    d,rec=proof(u);s=read(d/'execute_SUMMARY.json');rec['aggregate']=s
    rows=[];findings=[];head=None
    if u=='GEN2-weights':
        for label,v in s['panels'].items():
            for sample in ('all','half0','half1'):
                f=v[sample];n=f['n_people'];obs=f['n_rows']
                for i,name in enumerate(v['names']):
                    root=f'{label}, {sample}, {name}'
                    for k,lo,hi in [('w','lo','hi'),('std','std_lo','std_hi')]:
                        rows.append(field(root+(' / weight' if k=='w' else ' / standardized weight'),f[k][i],n,f[lo][i],f[hi][i],obs=obs))
                    if sample=='all':rows.append(field(root+' / sign agrees in both halves',int(v['sign_agrees'][i]),n,kind='control'))
                for j,stream in enumerate(f['kernel3']):
                    for i,val in enumerate(stream['w']):
                        rows.append(field(f'{label}, {sample}, stream {j+1}, implied lag {i}',val,n,stream['lo'][i],stream['hi'][i],obs=obs))
        head=rows[0]['quantity'];v='descriptive weights';basis='All three bases and both play halves are shown. The registered handoff assigns no directional verdict. Several memory curves can produce the same sign pattern.'
        pred='Report the weights, their standardized forms, the implied three-trial weights and their consistency across play halves.'
    elif 'readings' in next(iter(s['panels'].values())):
        for label,p in s['panels'].items():
            f=p['fit'];n=f['n_people'];obs=f['n_rows']
            for j,t in enumerate(f['streams']):
                prefix=f"{label}, {t['stream']}"
                for k in ('w','excess','ratio','tail','tail_excess','w0','lobe','lobe_ratio','shape'):iv(rows,prefix+' / '+k,t[k],n,obs)
                for k in ('negative_lobe','shorter_memory','longer_memory'):
                    rows.append(field(prefix+' / '+k+' shuffle passes',f['shuffles'][k][j],n,kind='control',obs=f['shuffles']['n']))
                if j==2 and not head:head=prefix+' / shape'
            findings.append(label+' — '+', '.join(k.replace('_',' ')+' '+x['verdict'] for k,x in p['readings'].items()))
        v='outcome-stream comparisons filed';basis='. '.join(findings)+'. The three comparisons are separate.'
        pred='On the outcome stream, a negative older weight must exceed the 0.10 relative margin. The shorter- and longer-memory shape margins are 0.20. The controls use 200 shuffled copies.'
    else:
        for label,p in s['panels'].items():
            f=p['fit'];n=f.get('n_people',s['people']);obs=f.get('n_obs_used','')
            if f.get('void'):findings.append(label+' void');continue
            for k,t in f['skill'].items():rows.append(field(label+' / '+k+' held-out skill',t['skill'],n,t['lo'],t['hi'],obs=obs))
            for k,t in f['diff'].items():
                sh=p['shuffles'];v='void' if sh['met'][k]>.10*sh['done'] else t['verdict']
                rows.append(field(label+' / '+k+' held-out gain',t['diff'],n,t['lo'],t['hi'],obs=obs));head=head or rows[-1]['quantity']
                rows.append(field(label+' / '+k+' shuffle passes',sh['met'][k],n,kind='control',obs=sh['done']))
                findings.append(k.replace('|',' versus ')+' '+v)
            for model,wt in p.get('weights',{}).items():
                for sample in ('all','half0','half1'):
                    for j,name in enumerate(wt['names']):
                        t=wt[sample];rows.append(field(f'{label}, {model}, {sample}, {name} weight',t['w'][j],t['n_people'],t['lo'][j],t['hi'][j],obs=t['n_rows']))
        v='held-out prediction comparison';basis='. '.join(findings)+'. For the slope-reference rows the sign is interpretable only where the gain is met.'
        pred='The added term must increase held-out skill by at least 0.002 with a positive interval and passing shuffles.'
    spec=dict(question='How does the timing of rewards predict ratings in the phone game?',prediction=pred,source='The released Rutledge smartphone gambling game. Prior work: Rutledge, Skandali, Dayan and Dolan (2014) modeled momentary happiness using fading reward and expectation histories.',sample=f'{s["people"]:,} repeat players and {s["plays"]:,} plays on the matched roster before any endpoint exclusions. Counts by fit appear below.',method='Use the three registered event streams, hold apart play halves, and resample whole players 2,000 times. The fixed and chosen rates come from GEN1. The weights are descriptive. Where the sheet defines a shuffled comparison, its pass count and denominator appear together.',verdict=v,basis=basis,limit='Each play contains twelve ratings in a gambling game. The primary older-event contrast uses lags three through seven. Faster forgetting and tracking a rise can look alike here.',withheld='Released aggregate fits only. Individual play histories are omitted. The Round 42 bundle contains the fixed-rate and two-rate simulation sign patterns.',headline=head,status='released aggregates')
    if u.startswith('SEN3-GEN2-'):
        from runners.drive.cards.week11_game import VARIANTS
        length, start=VARIANTS[u]
        spec['method']+=f' This sensitivity fit uses {length} free lag weights and an older-event contrast starting at lag {start}.'
        spec['limit']=f'Each play contains twelve ratings. The older-event contrast uses lags {start} through {length-1}. A different memory shape can account for a slope or bend in the original model.'
    register(u,rows,rec,spec)
def sealed(u):
    d=RAW/u;c=read(d/'COST.json');is_m=u.startswith('MNP2');rehearse=u.endswith('rehearsal')
    if rehearse:d,rec=proof(u)
    else:
        p=STATE/'block-2'/(u+'.exit.json');assert read(p)['native']==12 and (d/'FAILED.json').is_file() and not list((d/'gated-return').glob('*.csv'))
        rec=dict(unit=u,completed=read(p)['at'],native_code=12,terminal_sha256=filehash(d/'FAILED.json'),cost_cpu_seconds=c['charged_cpu_seconds'])
    rows=[]
    if rehearse:
        p=d/'gated-return/comparisons.csv';rec['gate_table_sha256']=filehash(p)
        with p.open(newline='',encoding='utf8') as f: table=list(csv.DictReader(f))
        labels=(['Purpose mean, mastery third '+str(i+1)+', generativity third '+str(j+1) for i in range(3) for j in range(3)]+[k+' lift, mastery third '+str(i+1) for k in ('Raw','Rank-normal') for i in range(3)]+['Tau, mastery third '+str(i+1) for i in range(3)]+['Tau contrast, high minus low','Raw lift contrast, high minus low']) if is_m else [t+' with '+m for t in ('Agreeableness','Emotional stability','Extraversion','Conscientiousness','Openness') for m in ('purpose','mastery','control','generativity')]+['Purpose column lead']
        for a in table:
            lab=labels[int(a['cell'])-1];n=int(a['n']);rows.append(field(lab,a['estimate'],n,a['lower'],a['upper']))
            if is_m:
                for k in (x[:-7] for x in a if x.endswith('_passes')):
                    if int(a[k+'_passes'])>=0:rows.append(field(lab+' / '+k+' shuffle passes',a[k+'_passes'],n,kind='control',obs=a[k+'_draws']))
            elif int(a['reading'])>=0:
                rows.append(field('Purpose versus mastery lead',a['pair_est'],n,a['pair_lo'],a['pair_hi']))
                for k in ('passes','pair_passes'):
                    if int(a[k])>=0:rows.append(field(lab+' / '+k,a[k],n,kind='control',obs=a['shuffles']))
    question=('Does the generativity link to purpose grow with mastery?' if is_m else 'Is conscientiousness closest to purpose among the traits and scales?')
    sp=dict(question=question,prediction=('Compare high- and low-mastery thirds by their generativity–purpose Kendall correlations. Product-like margin 0.10, sum-like margin 0.15.' if is_m else 'Compare the designated purpose correlation to every rival trait, then to mastery. Both registered margins are 0.05.'),
      source=('Invented respondents on the pinned Spark target.' if rehearse else 'MIDUS 2 survey and National Study of Daily Experiences. The existing SLD3 roster supplies this second reading. See the source credits and retained terms.'),
      sample=('Only constructed records contributed.' if rehearse else 'No releasable analytical count. Reusing the earlier roster adds no independent sample.'),
      method=('Register fine, coarse and summary forms before launch. The CPU-only sealed job counts distinct contributors and linked groups inside the boundary, with a floor of eleven.'),
      verdict='constructed rehearsal passed' if rehearse else 'withheld',basis=('The target returned its gate-verified aggregate table from invented rows. This establishes execution only.' if rehearse else 'The research job returned native code 12. It released no table, estimate, interval, analytical count or shuffle rate. The same form is not retried.'),
      limit=('Three scales from one sitting on an existing panel roster. The earlier MNP1 reading is from the same source.' if is_m else 'Short scales from the same sitting share response tendencies. This roster overlaps the earlier purpose studies.'),
      withheld=('The rehearsal returned the registered group aggregates.' if rehearse else 'No registered form cleared the installed release procedure. A numerical effect cannot be inferred from the exit code.')+(' Prior work: no published mastery-by-generativity product table was found in the supplied review.' if is_m else ' Prior work: Anglim et al. (2020) connect conscientiousness and purpose. The supplied review did not verify this particular ranking.'),
      headline=rows[-1]['quantity'] if rows and rows[-1]['reading']!='control' else (rows[0]['quantity'] if rows else None),status='invented aggregates' if rehearse else 'withheld by sealed job')
    register(u,rows,rec,sp,'S')
def binding(u,attempt=None):
    d,rec=proof(u,attempt);v=read(d/'execute_SUMMARY.json');rec['aggregate']=v
    rows=[];head=None
    if u=='STR2-bind':
        ref={6:'afraid',7:'nervous',8:'upset',9:'ashamed',10:'hostile'}
        assert v["source_item_numbers"]==[8,10,9,7,6]
        rec["aggregate"]=dict(v,variables={"na"+str(i+1):ref[n] for i,n in enumerate(v["source_item_numbers"])})
        rec["label_correction"]="Diary item numbers against Thompson (2007), Table 2, p. 235. The earlier draft mistakenly used the printed table order directly for the archived variable order. The absence of a stress item is unchanged."
        rows.append(field('Documented evening stress items',0,5,unit='registered negative affect items'));head=rows[0]['quantity']
        q='Does the six-needs diary ask about evening stress?';src='Neubauer Study 2 dictionary, cross-checked against [Thompson (2007), Table 2, p. 235](https://doi.org/10.1177/0022022106297301). The five negative variables map in archive order to upset, hostile, ashamed, nervous and afraid.';sample='Five evening negative-affect items reviewed.'
        method='Compare every documented evening item with the registered stress construct. An item about fear or feeling upset cannot stand in for stress.';limit='This finding applies to the evening questionnaire in this edition. A second diary with an explicit stress item remains eligible.'
    elif u=='RGE1-bind':
        q='Which interaction and daily pairs can measure what follows anger?';src='EMOTIONS interaction diaries 0057 and 0056 and OpenESM daily diaries 0062 and 0072.';sample='Contributors and complete pairs are counted independently in each source.'
        method='Use the source-validated answer timestamps to order interaction prompts. A next interaction must fall on the same day or the following day. Calculate daily comparisons from complete days with a one-day calendar gap. A missing denominator supplies no rate.';limit='On 0056 there is no connection item. Respect and anger reported at the same prompt do not establish their causal order.'
        for k,z in v['diaries'].items():
            for name in ('rows','pairs','episode_pairs','complete_person_days','consecutive_pairs','anger_at_floor','respect_at_ceiling'):
                if z.get(name) is not None:rows.append(field(k+' / '+name,z[name],z.get('episode_people',z['people']) if name=='episode_pairs' else z.get('pairs_people',z.get('paired_people',z['people'])) if name in ('pairs','consecutive_pairs','anger_at_floor','respect_at_ceiling') else z['people']))
            for item,c in z['item_support'].items():rows.append(field(k+' / '+item+' answers',c['rows'],c['people']))
        head=next((r['quantity'] for r in rows if r['quantity']=='0057 / pairs'),rows[0]['quantity'])
    elif u=='ANG1-bind':
        q='Which interaction categories can the two diaries support?';src='EMOTIONS provider codebooks and OpenESM diaries 0057 and 0056.';sample='Each diary counted separately.'
        method='Count activity types and first reported partner categories at interaction prompts. Use activity if three to eight codes each cover at least five percent. Combine rare partner codes under the registered alternative.';limit='The categories describe the interaction setting as reported by the same person.'
        for k,z in v['diaries'].items():
            rows.append(field(k+' / supported activity categories',z['sufficient_type_codes'],z['people'],obs=z['rows']))
            for name in ('type_codes','partner_codes'):
                for i,c in z[name].items():rows.append(field(k+' / '+name+' / '+c['label'],c['rows'],c['people'],obs=z['rows']))
        head=rows[0]['quantity']
    else:
        q='Which registered diary marks have documented coverage and reliability?';src='EMOTIONS Study 2, wave one, held original codebook, pages 16–19, and OpenESM diary 0057.';sample=f'{v["people"]:,} diarists with dated records.'
        method='For each registered mark, count people with four answers, branch-specific responses, and both odd and even days. Report the odd/even correlation and Spearman–Brown reliability. No prompt number is required to assign a day to either half.';limit='A reported act of helping is the descriptive CARE proxy. The anxious item does not enter the Stress mark. Documentation does not establish validity as a need measure.'
        for k,c in v['marks'].items():
            for name in ('people_four','both_halves','interaction_answers','other_answers','odd_even','spearman_brown'):
                if c[name] is not None:rows.append(field(k+' / '+name,c[name],c['both_halves'] if name in ('odd_even','spearman_brown') else v['people'],obs=c['rows']))
        head=rows[0]['quantity']
    register(u,rows,rec,dict(question=q,prediction='File coverage against the source dictionary before a scientific fit.',source=src,sample=sample,method=method,verdict='binding filed',basis=v['decision'],limit=limit,withheld='Only aggregate design and coverage information is reported. No individual ratings or identifying keys appear. The nearest measurement reference is the original source dictionary.',headline=head,status='source binding'))
def second_diary_rehearsal():
    from runners.drive.cards import week11_str2 as study
    unit = study.UNIT
    directory, record = proof(unit)
    terminal = read(directory/'COMPLETE.json')
    if study.check(unit, directory) != terminal['results']:
        raise ValueError('Second-diary rehearsal output differs from the verified files')
    cases = read(directory/'execute_SUMMARY.json')['cases']
    rows = []
    decisions = []
    for world, case in cases.items():
        result = case['result']
        n = result['counts']['n_people']
        for measure in ('explained', 'carry_s', 'carry_e', 'ratio'):
            value = result[measure]
            rows.append(field(world+' / '+measure, value['est'], n, value['lo'], value['hi'],
                              obs=result['counts']['n_pairs'], unit='simulated people'))
        for control in ('shuffles', 'shuffles_link'):
            counts = result[control][study.KIND]
            rows.append(field(world+' / '+control+': positive at 0.5', counts['met'], counts['n'],
                              kind='control', unit='shuffles'))
        readings = [case['verdicts'][str(bar)]['verdict'] for bar in study.BARS]
        decisions.append(f'{world} gave {readings[0]} at 0.5 and {readings[1]} at 0.25.')
    record.update(constructed=True, aggregate=cases)
    register(unit, rows, record, dict(
        question='Can the waiting stress comparison read both invented long diaries at both registered thresholds?',
        prediction='Needs-driven stress and stress with an autonomous component should yield different carry ratios.',
        source='Round 42 preflight stress generator and original stress operator. Constructed data only.',
        sample='Two invented diaries of 500 people over 60 days, with six needs and 10% random day loss.',
        method='One fixed seed per case. The OWN case gives 25% of stress variance to an autonomous component. Each call uses 2,000 person resamples and 200 shuffles of each kind. Carry is the association of stress across adjacent days. Its ratio compares carry after accounting for needs with carry before adjustment.',
        headline='RESIDUAL / ratio', verdict='constructed rehearsal completed', basis=' '.join(decisions),
        limit='One generated diary per case exercises the input and decision rules. Detection rates and the behavior of human stress remain unknown.',
        withheld='Only generated group statistics are reported.', status='constructed rehearsal'))


def opening():
    for u in ('MNP2-rehearsal','TRS1-rehearsal','MNP2-research','TRS1-research'):sealed(u)
    for u in ('GEN2-weights','GEN2-kernel','GEN2-free','GEN2-bands'):game(u)
    binding('ANG1-bind');binding('STR2-bind');binding('TRC1-bind','TRC1-bind-clock2')
    if (RAW/'RGE1-bind-answered-h1'/'COMPLETE.json').exists():binding('RGE1-bind','RGE1-bind-answered-h1')
    for u in ('PSL1-run','PSL1-peak','PSL1-ends','SEN3-GEN2-K6','SEN3-GEN2-K10','SEN3-GEN2-lobe2','SEN3-GEN2-lobe4'):
        if (RAW/u/'COMPLETE.json').is_file():game(u)
    rr.build();rr.build(check=True)


def revision_meter(unit):
    from runners.drive.cards import week11_t92_meter as meter, week11_t92_lengths as lengths
    module = {meter.UNIT: meter, lengths.UNIT: lengths}[unit]
    directory, record = proof(unit)
    if module.check(unit, directory) != read(directory/'COMPLETE.json')['results']:
        raise ValueError('Meter output differs from verified terminal')
    s = read(directory/'execute_SUMMARY.json')
    record.update(aggregate=s, source_class='P')
    n, people = s['events'], s['authors']
    common = ('Five folds kept each author together. Training folds supplied median pleasantness for empty sides '
              'and fitted a standardized multinomial logistic regression. The original pilot retained menu sizes. '
              'The meter averages over all 35 uniform sets of three distractors for each recorded purpose, with equal credit for tied leaders. '
              'Intervals resample whole authors 2,000 times, conditional on the fitted predictions.')
    labels = dict(full='length and pleasantness meter', meter='length and pleasantness meter',
                  recovery='historical reader', blind='historical blind reader', lengths='length alone',
                  added='gain from adding pleasantness', meter_minus_reader='meter minus reader',
                  meter_minus_blind='meter minus blind reader')
    rows = [field(labels[k], v['est'], people, v['lo'], v['hi'], obs=n, unit='authors')
            for k, v in s['intervals'].items()]
    source = 'ArgRewrite human revision records, archived pilot choices and ToMpathy G62 sentence appraisals.'
    sample = '616 revisions from 86 authors, balanced across eight purposes. Each test menu contains four purposes.'
    withholding = 'Only aggregate scores and counts are released. Sentences, appraisals and author keys stay local.'
    if unit == meter.UNIT:
        for k, label in [('valid_sides','appraised sentence sides'), ('blank_sides','empty sentence sides'),
                         ('unanswered_nonempty','unanswered nonempty sides')]:
            rows.append(field(label,s[k],2*n,unit='sentence sides',kind='support'))
        rows.append(field('shuffled fits at least as accurate as the meter',s['shuffle_at_least_meter'],
                          s['shuffles'],unit='shuffles',kind='control'))
        rows.append(field('mean shuffled meter accuracy',s['shuffle_mean'],s['shuffles'],unit='shuffles',kind='control'))
        question='Can sentence lengths and pleasantness recover revision purpose as accurately as the reader?'
        prediction='The plain meter was expected to fall behind the reader.'
        method=common+' The meter used each side’s word count and pleasantness. Each control permuted purpose within author and refitted all five folds.'
        basis='The meter beat the blind reader. Its estimated deficit against the revision reader has an interval that includes zero.'
        limit='The unrecorded pilot distractor identities prevent an exact same-menu comparison. The interval allows a meaningful reader advantage. Equivalence was not tested.'
        headline='meter minus reader'
    else:
        question='Does pleasantness improve purpose prediction beyond sentence length alone?'
        prediction='Exploratory follow-up to T92. Compare four features with the two sentence lengths on identical revisions and folds.'
        method=common+' Both models used the same held-out authors, outcomes and menus.'
        basis='The estimate favored adding pleasantness. The paired interval includes zero.'
        limit='The contrast concerns incremental prediction in this corpus. One-sided edits and word counts can identify revision patterns independently of a pleasantness reading.'
        headline='gain from adding pleasantness'
    register(unit, rows, record, dict(question=question,prediction=prediction,source=source,sample=sample,
             method=method,verdict=s['reading'],basis=basis,limit=limit,withheld=withholding,
             headline=headline,status='author-grouped comparison'))
if __name__=='__main__':opening()
