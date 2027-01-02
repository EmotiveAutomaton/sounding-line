"""Regenerate the Week 22 reports from released pooled figures alone, without source access."""
from pathlib import Path
import hashlib
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from week22_qualification import BASE, DESIGN, OUT, REG, read, require, render as early

TABLE=BASE/'RELEASED.json'
LINKS=('[Pooled table](../../../results/phase_2_4_stage_15/WEEK22/RELEASED.json) · '
       '[Checks](../../../results/phase_2_4_stage_15/WEEK22/RESERVE_VERIFIED.json) · '
       '[Generator](../../../tools/week22_reports.py) · [Decision contract](../../design/stage-15/week22/DESIGN.md).')
TERMS='Class P. ESCS (CC0 1.0) and Sun (no stated licence, tests only). Aggregate research results only.'
CONTROL='The two source checks used up to 100 calls per null, at most 180 combined, and at least 1,850 recoveries in 2,000 panels.'
BOOT='Brackets give 95% intervals from 2,000 whole-person draws.'
NAMES={'bri':'ESCS','sun':'Sun'}
CITES={'c1':'C1 (Zenodo 16779024, CC BY 4.0)','urai':'Urai (Figshare 4300043, CC BY 4.0)',
       'crema':'CREMA-D (ODbL 1.0 and DbCL 1.0)','c3b':'SUBESCO (CC BY 4.0)',
       'ravdess':'RAVDESS speech (CC BY-NC-SA 4.0, noncommercial research)'}
VOICE='FEELINGS-ACOUSTIC-SOCIAL'
MODEL='MODEL-5PLUS5'

def digits(v):
    return f'{v:.6g}'

def interval(r):
    a,b,c=r
    require(b<=c)
    return f'{digits(a)} [{digits(b)}, {digits(c)}]'

def table(headers,rows):
    return '\n\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in
                      [headers,['---']*len(headers),*rows])+'\n'

def row(tag,q,pred,source,evidence,decision,verdict,limit,hold,headline):
    require(len(q.split())<=15)
    parts=[q+' '+pred,source,evidence,decision+'. '+verdict,limit,hold,LINKS]
    return 'W22-'+tag,parts,dict(question=q,summary=headline,limit=limit,disposition=decision,bar=pred)

def pages(r,controls):
    model,extra,stats,arms=r['model'],r['companions'],r['parity'],r['descriptions']
    depth=r['depth']
    cases=[]
    for key,label in NAMES.items():
        x=model[key]
        stat=interval([x[t] for t in ('estimate','lower','upper')])
        cases.append([label,x['people'],stat,x['rank'],digits(x['peak']),digits(x['p'])])
        require(x['rank']==1 and x['lower']>0 and x['peak']>2.8)
    p=digits(stats['probabilities'][0])
    adj=digits(stats['adjusted'][0])
    require(stats['adjusted'][0]<.05 and stats['architecture']=='withheld')
    headline=' and '.join(f'{a} (n={n}) {t}' for a,n,t,*_ in cases)+f'. Holm p={adj}.'
    yield row(MODEL,'Do distinctions within broad personality traits predict different outcomes across folds?',
        'The registered split in conscientiousness, openness and neuroticism should beat polarity-matched alternatives in two cohorts, including ESCS or LIFE.',
        TERMS+' ESCS used 94 trait items and 12 behavior groups from 95 acts. Sun used two samples and seven well-being measures. The counts below are contributors.',
        'The score measures how consistently differences between paired aspects covary with outcomes across five folds. Zero means no consistent pattern. Positive favors the split. Each true split competes with 99 shuffles preserving key direction. The cutoff is rank 1 or 2, peak absolute z above 2.80 and a positive lower bound. '+BOOT+' These are basic intervals with within-fold resampling.'+
        table(['Cohort','People','Score [95% interval]','Rank of 100','Peak absolute z','Directional p'],cases),
        'Met for Step 1',f'Both splits ranked first. The joint p was {p} and Holm p was {adj} across five fixed leads. The four-way comparison stays withheld.',
        'A reproducible association does not select an architecture or demonstrate a causal mechanism.',
        'An authenticated LIFE frame and criterion coding, qualified informant and timer checks, and a calibrated head-to-head comparison are missing. No domain winners are assigned. The ESCS estimates use the signed blind key. Earlier unsigned calculations are excluded.',headline)
    rows=[]
    angles=[]
    for k,name in NAMES.items():
        item=extra[k]
        rows.append([name,item['people'],*map(interval,item['transfer'])])
        a=item['angle']
        require(a['identified'] and all(y[1]>0 for y in item['transfer']))
        angles.append([name,a['people'],interval(a['angle'])])
    yield row('EXT-POLARITY-TRANSFER','Does a relationship learned on one key direction transfer to the other?',
        'Both directions should be positive on identical within-cohort support.',TERMS+' Three domains. Each estimate uses both item directions in training and evaluation on separate folds.',
        'Held-out standardized cross-products weighted by the training correlations. Zero means no directional transfer. '+BOOT+
        table(['Cohort','People','Forward to reverse','Reverse to forward'],rows),
        'Descriptive','Both directions are positive in each sample.',
        'Repeated self-report and related item content may contribute to the association.',
        'C2b requires an eligible parent test. The SAPA frame needs disclosure clearance.',
        ' '.join(f'{k} (n={n}) {v} and {w}.' for k,n,v,w in rows))
    yield row('EXT-CIRCUMPLEX-ANGLE','Do social trait axes rotate toward independent outcome anchors?',
        'Estimate a proper rotation only with positive determinant and smaller singular value above 0.10.',
        TERMS+' Extraversion and agreeableness were aligned to leadership and active help in ESCS, autonomy and relations in Sun.',
        'Signed radians, with resampled angles unwrapped around the estimate. Zero is no rotation. '+BOOT+
        table(['Cohort','People','Angle [95% interval]'],angles),
        'Descriptive','Both orientations passed the identification check and both intervals lie above zero.',
        'Different anchors prevent a common-angle conclusion.',
        'LIFE and peer orientations require verified linkage and qualified controls.',
        ' '.join(f'{k} (n={n}) {v} radians.' for k,n,v in angles))
    for k in ('c1','urai'):
        b=arms[k]
        scale=('Placebo was coded +1 and atomoxetine −1. Linearly redundant nuisance columns were removed.' if k=='c1'
               else 'The exposure is the negative hyperbolic tangent of baseline pupil size.')
        a,z,g,h=map(interval,b['candidate'])
        yield row('NE-MEANING-LEAK-'+k,'Does lower exposure predict stronger choice carryover after both wins and errors?',
            'Win repetition and error reversal should both increase, improving held prediction over each rival.',
            f"Class P. {CITES[k]}. {b['people']} people, {b['trials']:,} usable trials with eight preceding lags. "+scale,
            f'Signed win interaction {a}, error reversal {z}. Reductions in held squared loss were {g} against the scale-only model and {h} against the loss-only model. Positive favors the prediction. Five whole-person folds. '+BOOT,
            'Descriptive',('Only the win interval lies above zero.' if k=='c1' else 'Both interaction intervals include zero.')+' Both prediction gains include zero.',
            'Binary choices cannot establish independent variance changes, subjective meaning or neurotransmitter levels.',
            'The complete lead requires separate dispersion and diary measurements with verified time order.',
            f"Win {a}, error {z} (n={b['people']}).")
    for key in ('crema-spoken','c3b-spoken','ravdess-rest','ravdess-positive'):
        k,t=key.split('-')
        b=arms[key]
        n=b['people']
        vals=b['candidate']
        if t=='spoken':
            q='Is acted disgust quieter than neutral speech?'
            pred='Disgust should have flat or lower energy and be quieter than anger, fear and happiness.'
            verdict='Disgust exceeded neutral energy. '+('It was quieter than all three other emotions.' if k=='crema' else 'Anger was louder, while fear and happiness were quieter.')
            unit='Energy differences use within-speaker standard deviations of clip RMS in dB. Balanced accuracy compares disgust and neutral across held actors, with chance at 0.5.'
        elif t=='rest':
            q='Does calm speech lie above neutral and below active speech in energy?'
            pred='Both contrasts should be positive.'
            verdict='Calm was quieter than neutral. The mean across happy, angry and fearful speech exceeded calm.'
            unit='Contrasts are in within-speaker standard deviations of clip RMS in dB.'
        else:
            q='Is normal-intensity happy speech closer to calm than strong happy speech?'
            pred='Both neutral-referenced cosine and held-speaker accuracy gaps should be positive.'
            verdict='Both gaps favored greater proximity at normal intensity.'
            unit='Cosine gap is normal minus strong similarity to calm after subtracting neutral. Accuracy gap is strong minus normal balanced accuracy against calm.'
        yield row(VOICE+'-'+key,q,pred,f"Class P. {CITES[k]}. {n} actors, {b['clips']:,} clips. Each speaker has all required labels.",
            unit+' '+BOOT+' '+'. '.join(f'{name} {interval(v)}' for name,v in zip(b['names'],vals))+'.',
            'Descriptive',verdict,'Acted speech does not establish felt emotion or the behavior of wordless bursts.',
            'The complete acoustic comparison requires the missing matched burst reference. Audio, identity and individual measurements stay on W.',
            f"{b['names'][0].capitalize()} {interval(vals[0])}, {b['names'][1]} {interval(vals[1])} (n={n}).")
    checks=[]
    for k,info in depth.items():
        spec=controls['attempts'][k]
        require(info['panels']==2000 and info['segments'][0]==spec['counts'])
        checks.append([k,', '.join(spec['names']),', '.join(map(str,info['total'])),
                       ', '.join('pass' if info[s] else 'hold' for s in ('passed','second_layout','third_layout') if s in info)])
    failures=[k for k,o in depth.items() if not o['passed']]
    require(set(failures)=={'os-life','os-tzjgat'} and not depth['ow-boundary']['third_layout'])
    yield row('R1','Do the instruments retain their operating characteristics in deeper synthetic checks?',
        'Null calls should remain low and the middle dose should remain detectable.',
        'Constructed data on W. Each of 22 prefixes combines the initial 200 panels with 1,800 new panels per world. There are no participants in the simulations.',
        CONTROL+' The following totals use the same order as the world labels. The boundary series has three separate decisions. The full table retains the original and three continuation segments. These are exhaustive counts for fixed seeds.'+
        table(['Prefix','Worlds','Calls per 2,000','Gate'],checks),
        'Mixed','LIFE and TZJGAT failed both null limits. The third boundary layout fell short of recovery. The two retained human aspect comparisons passed their own controls.',
        'The voice dropout check preserves support in each selected actor and category.',
        'Depth does not admit an unavailable population. The two failing synthetic checks remain held.',
        '20 of 22 first gates passed at depth. LIFE had 618 and 612 false calls, TZJGAT 226 and 224 per 2,000.')
    atlas=r['atlas']
    rows=[]
    for name,line in zip(atlas['rows'],atlas['pearson']):
        rows.extend([name,field.replace('_',' '),interval(v)] for field,v in zip(atlas['columns'],line))
    require(len(rows)==120)
    n=atlas['people']
    yield row('R2','How do ten personality aspects relate to twelve groups of everyday acts?',
        'Map every association with a common contributor set and no cell selection.',
        f'Class P. ESCS, CC0 1.0. The same {n} people contributed to all 120 combinations. Both key directions were applied before averaging each behavioral scale.',
        'Pearson correlations. Positive values mean higher trait scores accompany higher signed frequencies. Zero means no linear association. '+BOOT+
        table(['Aspect','Behavior group','Correlation [95% interval]'],rows),
        'Descriptive','The independent implementation reproduced all 120 correlations and limits on the complete profile.',
        'The intervals are pointwise. The atlas cannot choose among four causal accounts.',
        'LIFE strata require an authenticated key and contributor history. Timers require recovery on a qualified control.',
        f'{rows[0][0].capitalize()} and {rows[0][1]} {rows[0][2]} (n={n}). All 120 shown in registration order.')
    rows=[]
    for key in ['crema-spoken','c3b-spoken','ravdess-positive']:
        a=arms[key]
        for group in ('timing-energy','spectrum'):
            for j,v in enumerate(r['grid']['layout-'+key][group]):
                label=a['names'][j]
                if 'spoken' in key and j!=1:
                    label+=(' in RMS' if group=='timing-energy' else ' in band tilt')
                rows.append([key,a['people'],a['clips'],group,label,interval(v)])
    yield row('R3','Do voice comparisons survive changes in acoustic features and intensity coverage?',
        'Timing and energy may tell a different story from spectral features.',
        'Class P. '+'. '.join(CITES[x] for x in ('crema','c3b','ravdess'))+'. Each subset keeps the same actor panel shown below.',
        'Spoken contrasts use the standardized first feature of each subset. Spectral tilt is distinct from loudness. Accuracy uses all features in that subset. For happy speech the gaps use the same definitions as the positive-expression report. '+BOOT+
        table(['Cohort','Actors','Clips','Features','Comparison','Estimate [95% interval]'],rows),
        'Partial','The spectrum separates the happy intensities on both measures. The timing and energy cosine interval includes zero.',
        'These are sensitivity descriptions. Selecting a feature subset after seeing the results would bias inference.',
        'No complete shared-carrier and actor partition at any of the three CREMA levels. SUBESCO lacks intensity labels. The matched burst control, diary timing and floor measurements remain unqualified.',
        'Happy cosine gap with spectral features '+interval(r['grid']['layout-ravdess-positive']['spectrum'][0])+' (24 actors).')
    yield row('R4','Can an independent reader reproduce every admitted primary result?',
        'Require absolute discrepancy below one trillionth, identical support and matching sham ranks.',
        TERMS+' '+' · '.join(CITES.values())+'. The eight rebuilds reuse the same people. They add no independent observations.',
        'Each comparison used 2,000 draws. Both trait comparisons used 99 shuffles. These are numerical discrepancies, with no sampling interval.'+
        table(['Comparison','People','Largest absolute difference'],[[k,model[k]['people'] if k in model else arms[k]['people'],digits(v)] for k,v in stats['replays'].items()]),
        'Verified','The signed ESCS reader and independent correlation calculation also reproduced the complete atlas. The earlier readers agreed while both ignored 25 reverse-coded acts. All affected results were replaced before release.',
        'Computational agreement cannot validate the meaning of a scale.',
        'No unsigned candidate enters this report. Individual rows and participant draws remain on W.',
        f"All eight comparisons passed. Largest discrepancy {digits(stats['maximum_error'])}.")
    yield row('CHECK22','Which lead passes the registered five-test adjustment?',
        'Require Holm probability at most 0.05. Keep unavailable tests in their original positions.',
        TERMS+' Five fixed positions. Only the first step of the aspect comparison supplied an eligible probability.',
        'Use the larger of four times the second cohort probability and twice the smaller of ESCS and LIFE, clipped at one. Holm uses all five positions. Ones for unavailable comparisons are placeholders. The inputs and intervals are in the [aspect report](W22-MODEL-5PLUS5.md).'+
        table(['Lead','Raw p','Holm p'],[[k,digits(x),digits(y)]for k,x,y in zip(stats['family'],stats['probabilities'],stats['adjusted'])]),
        'Verified','Independent closed testing and step-down Holm agreed. The first step cleared the family threshold.',
        'The other four full leads remain untested. Descriptions never substitute for their missing arms.',
        'The model comparison requires calibrated four-way predictions. Week 20 synthesis waits for its own verified close.',
        f'Step 1 passed at raw p={p}, Holm p={adj}. Four unavailable positions stayed at one.')


def build(check=False):
    audit=read(BASE/'RESERVE_VERIFIED.json')
    r=read(TABLE,audit['released_sha256'])
    require(audit['complete'] and audit['verified'] and r['registration']==REG and
            r['form']=='summary' and r['classes']==['P'] and all(n>=11 for g in r['sizes'].values() for n in g.values()))
    old,metadata,_=early()
    roster=read(BASE/'ROW_STATUS.json')
    records=[]
    for key,parts,info in pages(r,read(BASE/'STAGE0_VERIFIED.json')):
        require(key in roster['positions'] and key not in metadata and len(parts)==7)
        body='\n'.join([f'# {key} • {info["disposition"]}','']+[f'{n}. {s}' for n,s in enumerate(parts,1)])+'\n'
        p=OUT/(key+'.md')
        if not check and not p.exists():
            p.write_bytes(body.encode())
        require(p.read_bytes()==body.encode())
        metadata[key]={name:value for name,value in info.items() if name!='bar'}
        metadata[key].update(source=hashlib.sha256(body.encode()).hexdigest(),released_sha256=audit['released_sha256'])
        records.append(dict(id='S15-'+key,date=audit['at'][:10],question=info['question'],data=parts[1],
            estimate=info['summary'],bar=info['bar'],verdict=info['disposition'],limit=info['limit'],claims=[],
            family=key[4:]))
        old_state=roster['positions'][key][0]
        roster['positions'][key]=['closed' if old_state=='closed' else 'local',info['disposition']+'. '+info['summary']]
    require(len(metadata)==53 and len(records)==14 and len(roster['positions'])==54 and
            set(roster['positions'])-set(metadata)=={'W22-EXT-W20-SYNTH'})
    roster.update(local=len(metadata),at=audit['at'])
    if not check:
        for p,item in [('PREFLIGHT_REPORTS',metadata),('ROW_STATUS',roster)]:
            (BASE/(p+'.json')).write_text(json.dumps(item,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    require(metadata==read(BASE/'PREFLIGHT_REPORTS.json') and roster==read(BASE/'ROW_STATUS.json'))
    return records


if __name__=='__main__':
    print(len(build('--check' in sys.argv)),'additional reports verified')
