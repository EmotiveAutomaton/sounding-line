"""R48 filings and original receipt validation for Week 12."""
import csv,io,sys,json
from pathlib import Path
from datetime import datetime as DT,timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import read,filehash
from runners.drive.cards import week12 as w
from tools import r48_reports as rr
from tools.week11_reports import proof,save,field,STATE,RAW

PUBLIC=RAW.parent.parent/'WEEK12'
LABELS={'e1':'Interaction share excluding people who reported only interactions',
        'e1all':'Interaction share including all reporters','e2':'Friend or acquaintance share',
        'e3':'Distinct roles','e4':'Criticism share','e5':'Work share','e6':'Helping share',
        'answered':'Answered forms','contacts':'Interaction reports'}


def descriptions(key,a,rows):
    def add(label,val,n,unit='people',iv=None,obs='',kind='descriptive'):
        if val is not None:
            rows.append(field(label,val,n,*(iv or ('','')),unit=unit,obs=obs,kind=kind))
    decision = a['decision']
    pred = a.get('seen','') or 'A check of coverage or implementation. No claim about people is tested.'
    source = 'OpenESM interaction diaries, first wave. See the prior [field inventory](W11-AQ10-bind.md).'
    sample = 'Respondents contribute their own answers. Each line gives its eligible sample.'
    if key in w.EXPLORATORY:
        question={'X23-extra-gates':'Exploratory. Which requirements prevent the simulated detectors from qualifying?',
                  'EXPO-extra-mix':'Exploratory. Does the role association persist across broader groups?',
                  'EXPO-extra-days':'Exploratory. Does giving each day equal weight change the interaction association?',
                  'EXPO-extra-roles':'Exploratory. Does role variety still differ after equalizing opportunities?',
                  'X21-extra-within':'Exploratory. Does anger differ when the same respondent reports both kinds of return?'}[key]
        sample,source,method=a['sample'],a['source'],a['method']
        if key=='X23-extra-gates':
            counts={v['label']:v['val'] for v in a['quantities']}
            basis=' '.join(f"The {k} detector reached 80% detection in {counts[k+' / Detected learning at 0.1']} of 40 layouts and exceeded the false-call limit for a single jump in {counts[k+' / Fail jump']}." for k in ('exposure','rise','repair'))
            if not any(v for k,v in counts.items() if 'Additional passes' in k):
                basis+=' Removing any one requirement alone admitted no additional layout.'
        else:
            basis=a['basis']
        for item in a['quantities']:
            add(**item)
    elif key=='X23-time':
        question='How much CPU time does the diary grid need?'
        sample='One simulated diary per length at full density and the original population.'
        method='Timed the middle learning rate, including layout generation and all three detectors. Scale linearly in people and reports.'
        add('Projected CPU hours at 200 per cell',a['projected_hours_200'],280,'cells')
        for days,value in a['seconds'].items():
            add(days+' days, measured CPU seconds',value,a['people'],'simulated people')
            add(days+' days, projected CPU seconds',a['projected_seconds'][days],56,'cells')
        basis=f"The measured forecast allows {a['draws']} diaries in every cell. No length exceeds the unit cap."
    elif key=='X23-anchor':
        question='Does the original diary replay survive the layout check?'
        sample='The original 0057 layout, then donors sampled with their own number of days.'
        method='Replay U12 in the original order and stream, then resample whole days within donors. Each cell reports passes among twenty diaries. The review threshold is a change of more than six.'
        for k,v in a['comparisons'].items():
            for leg,x in v.items():
                add(k+' / '+leg,x,20,'simulated diaries')
        for days,x in sorted(a['days'].items(),key=lambda t:int(t[0])):
            add(days+' observed days, people',x,a['people'])
        assert decision=='matched' and not a['faults']
        basis='All 21 pass counts agree exactly on the original layout. No resampled count crossed the review threshold.'
    elif key=='HARD-list':
        question='Which earlier estimates require an independent replay?'
        source='The UNUL audit and [AQ14 registered comparisons](../WEEK11_AQ14.md).'
        sample='Each separately reported component of a kept row, plus each met comparison.'
        method='Reconcile the original review and completion hashes. Check local availability of the frozen inputs. Separate repeated days from single plays. The corrected inventory removes three first-play estimates from the time split.'
        for k,v in a['counts'].items():
            add(k+' eligible',v,len(a['rows']),'estimates')
        for r in a['rows']:
            add(r['key']+' / '+r['call']+' / missing files',r['missing_files'],r['input_files'],'files')
        basis=f"{len(a['rows'])} estimates in {a['reports']} reports. [Source, call and applicable checks](../WEEK12_HARD.md)."
    elif key=='CW-bind':
        question='How many co-writing prompts change after correcting accepted text?'
        source='CoAuthor, the original MAKER main targets and the October selected-option audit.'
        sample='The same 234 targets in each arm, excluding the pilot.'
        method='Rebuild the canonical option positions. Verify the original rendered histories inside each archived prompt and keep donor selection fixed. Scale the original two-lane forecast to three arms, with its load time, reserve and historical price.'
        for k,arm in [('H1','Same session'),('H2','Earlier sessions'),('H3','Other writer')]:
            add(k+' '+arm+', prompts changed',a['changed'][k],a['targets'],'targets')
        prices=a['prices']
        for k,v in prices.items():
            if not isinstance(v,str):
                add(k.replace('_',' '),v,prices['prompts'],'prompts')
        add('Raw logs present',a['held'],a['held'],'sessions')
        add('Corrected label inventory',a['menus'],a['menus'],'menus')
        basis=f"The local {prices['local_candidate']} family is a possible substitute. No inference ran and no money was spent. Corrected labels stay outside this repository."
    elif key=='EXPO-bind':
        question='Which encounters and ratings can be counted for each respondent?'
        method='Count both forms on the answered clock. Require ten reports overall and ten interactions for interaction measures. Use partner slot one. Quartiles here describe the measure across people, including all eligible reporters for interaction share.'
        for k,x in a['diaries'].items():
            add(k+' people with no non-interaction form',x['no_other_form'],x['people'])
            for m,c in x['measures'].items():
                for q,v in zip([25,50,75],c['quartiles']):
                    add(k+' '+LABELS['e1all' if m=='e1' else m]+' percentile '+str(q),v,c['people'])
        basis='All six measures are available in 0057. The second diary has no helping item. The principal interaction-share comparison excludes those who never filed the other form.'
    elif key=='X21-bind':
        question='How often does a warm encounter follow an angry, criticised one?'
        method='Require criticism above the minimum and anger at least one point above the personal mean. Count the next interaction within 24 hours by answer time. Require minimum criticism and respect of four or more, separately replacing respect with comfort in 0057. Group by the first role at the index interaction.'
        for k,x in a['diaries'].items():
            add(k+' index interactions',x['index']['reports'],x['index']['people'])
            add(k+' adjacent pairs',x['pairs']['pairs'],x['pairs']['people'])
            add(k+' pairs missing role',x['missing_role'],x['pairs']['people'])
            for cue,groups in x['warmth'].items():
                for group,g in groups.items():
                    label=' '.join([k,cue,group])
                    add(label+' people with both kinds',g['both'],x['pairs']['people'])
                    for side in ['same','other']:
                        z=g[side]
                        add(label+' '+side+' pairs',z['pairs'],z['people'])
                        add(label+' '+side+' median minutes',z['median_minutes'],z['people'],obs=z['pairs'])
        basis='No partner-only comparison reaches the required 80 people with both kinds. The pooled description remains eligible.'
    elif key=='EXPO-cal':
        question='Which planted exposure slopes can the diary recover?'
        method='On each eligible layout shuffle Extraversion, plant three standardized effects on the same twenty sets of draws and compare with the 95th percentile of 200 absolute shuffled slopes.'
        for m,r in a['calibrations'].items():
            for v,x in zip(a['sizes'],r['passes']):
                add(LABELS[m]+f' passes at {v}',x,20,'plants',obs=r['people'],kind='control')
            add(LABELS[m]+' smallest recovered slope',r['detectable'],r['people'],kind='control')
        basis='Recovery rose on all seven layouts. The first size found at least 16 times in 20 for the principal interaction share was 0.10.'
    elif key.startswith('EXPO-'):
        question={'one':'Does Extraversion go with a larger interaction share?',
                  'any':'Do more trait associations clear their bands than expected by chance?',
                  'table':'Which traits vary with reported contacts and ratings?',
                  '0056':'Which contacts and ratings vary with negative emotionality in the second diary?'}[key[5:]]
        method='Standardized slopes control log answered reports and, for role count, log interactions. Intervals use 2,000 person draws. Bands use 200 absolute trait shuffles. The principal interaction share excludes people reporting only interactions.'
        if key=='EXPO-any':
            pred+=' The number beyond the bands must exceed the joint 95th percentile. All five scores move together.'
            method+=' Count twenty comparisons on each joint reassignment. The all-reporter count is a sensitivity check.'
            for k,v in [('without','Principal'),('with','Including interaction-only reporters')]:
                add(v+' count outside bands',a[k]['over'],20,'comparisons')
                add(v+' 95th percentile',a[k]['cut'],200,'joint shuffles',kind='control')
                for j,n in enumerate(a[k]['distribution']):
                    add(v+' joint draws with '+str(j)+' exceedances',n,200,'shuffles',kind='control')
            basis=f"The principal count was {a['without']['over']} with a joint threshold of {a['without']['cut']:g}. There is no registered negative reading."
        elif key=='EXPO-one':
            pred+=' The standardized slope for Extraversion should be positive beyond the shuffle band with its interval above zero.'
            basis='The first line uses only people who filed both forms. The second population includes interaction-only reporters. The calibrated detectable slope is 0.10.'
        else:
            basis='This table describes the reported settings and ratings. It carries no new reading.'
        for r in a['rows']:
            label=r['trait']+' / '+LABELS[r['measure']]
            add(label,r['slope'],r['people'],iv=r['interval'])
            add(label+' band',r['band'],r['people'],kind='control')
    elif key in ('X21-table','X21-0056'):
        question='Does anger differ at the next warm encounter with the same role?'
        sample=('Diary 0056.' if key.endswith('0056') else 'Diary 0057.')+' Next interaction within 24 hours of elevated anger and criticism.'
        method='Same role less another role, adjusting for earlier anger, next respect and log minutes. Reverse time on the same pairs. The 95% intervals use 2,000 whole-person draws. Warmth requires minimum criticism and at least four on the stated cue.'
        for cue,g in a['fits'].items():
            if g.get('held'):
                add(cue+' both kinds, below floor of 80',g['paired_people'],g['paired_people'])
            else:
                for label,x in g.items():
                    add(cue+' '+label,x.get('estimate'),x['people'],iv=x.get('interval'),obs=x['pairs'])
        basis='Only pooled role comparisons qualified. Reverse estimates use the same reports. The design cannot establish repair by a particular person.'
    elif key=='X23-map':
        question='How long must a simulated diary run to distinguish learning from other changes?'
        answers=a['rows']
        lengths=a['lengths']
        assert lengths==[14,30,56,120,365] and len(answers)==168
        source='OpenESM 0057 simulated layouts. Raw counts by duration in days are '+', '.join(
            f'[{d}](W12-X23-grid-{d}.md)' for d in lengths)+'.'
        sample='Five lengths, four sample sizes and two reporting rates. Each of 280 cells contains 200 simulated diaries.'
        method=('Require at least 160 detections in the learning cell and at most 20 in each control. '
                'Change uses fixed and trait controls. Learning adds a jump and a bad patch. '
                'The narrower repair comparison uses only the trait control. '
                'Read the five checks in order of increasing duration. Unsound means recovery fell at a step or stayed flat across all three learning rates. '
                'Unclean means recovery rose but a control failed. Only qualifying lengths count toward the shortest duration.')
        valid=sum(r['shortest'].isdigit() for r in answers)
        add('Comparisons with a qualifying length',valid,len(answers),'comparisons')
        for rule in ('change','learning','trait_only'):
            subset=[r for r in answers if r['rule']==rule]
            add(rule+' with a qualifying length',sum(r['shortest'].isdigit() for r in subset),len(subset),'comparisons')
        layouts={}
        for r in answers:
            states=r['checks']
            assert len(states)==len(lengths)
            k=(r['people'],r['rate'],r['detector'])
            flags=tuple(s!='unsound' for s in states)
            assert layouts.setdefault(k,flags)==flags
            label=(f"{k[0]} people, rate {k[1]}, {k[2]}, learning {r['learning']}, {r['rule']}. "
                   f"Shortest = {r['shortest']}. "+', '.join(states)+'. Qualifying lengths')
            add(label,states.count('qualifies'),len(lengths),'lengths')
        assert len(layouts)==24
        rising=sum(sum(flags) for flags in layouts.values())
        add('Recovery rises',rising,120,'detector layouts',kind='control')
        for name,contrast in a['collection'].items():
            options=('starting design','more days','more people') if name.endswith('_add') else ('starting design','fewer days','fewer reports')
            for arm,count in zip(options,contrast['qualified'],strict=True):
                add(name+' / '+arm+' qualifies',count,contrast['total'],'matched designs')
        more=a['collection']['learning_add']
        less=a['collection']['learning_cut']
        base,days,people=more['qualified']
        full,short,thin=less['qualified']
        basis=(f"{valid} of {len(answers)} comparisons had a qualifying length. Recovery rose in {rising} of 120 detector layouts. "
               "For the data collection team, the following counts use the full learning rule and the paired durations 14 to 30, 30 to 56 and 56 to 120 days. "
               f"Roughly doubling the days qualified {days} of {more['total']} designs, compared with {people} for doubling the sample from 150 to 300 and {base} at baseline. "
               f"Halving reports left {thin} of {less['total']} designs eligible against {short} for roughly halving the days and {full} before either cut.")
        if not valid:
            basis+=' Neither expansion produced a usable design, so the two cuts cannot be ranked by lost qualifications.'
    elif key.startswith('X23-grid-'):
        question='How often does each detector fire at '+str(a['length'])+' days?'
        method='Sample people and whole days with replacement. Retain all reports or thin them by half. Use the U12 maker and three frozen directional interval tests on separate four-index streams.'
        sample='Made diaries only. Each estimate counts detections among the stated number of independent generated diaries.'
        for cell in a['cells']:
            for k,v in cell['passes'].items():
                add(f"{cell['people']} people, rate {cell['rate']}, {cell['world']}, {k}",v,cell['draws'],'simulated diaries')
        by={}
        for cell in a['cells']:
            for detector,x in cell['passes'].items():
                by.setdefault((cell['people'],cell['rate'],detector),{})[cell['world']]=x
        assert len(by)==24 and all(len(s)==7 for s in by.values())
        for (people,rate,detector),v in by.items():
            low,mid,high=(v[x] for x in ('0.02','0.05','0.1'))
            sound=int(low<=mid<=high and low<high)
            add(f'{people} people, rate {rate}, {detector}, recovery rises',sound,1,'layout',kind='control')
        basis='Recovery rises (1) when counts never decrease from .02 to .05 to .10 and the last exceeds the first. A zero excludes this detector at this length, size and report rate. The map compares lengths after the final cell.'
    elif key.startswith('HARD-'):
        question='Does the independent check preserve the earlier estimate or sign?'
        if key=='HARD-table':
            question='Which estimates differ on replay or change sign in a split?'
        source = a['source']
        sample = a['sample']
        method = a['method']
        basis = a['basis']
        for item in a['quantities']:
            add(**item)
    else:
        raise ValueError(key)
    return dict(question=question,prediction=pred,source=source,sample=sample,method=method,basis=basis,
                limit=a['limit'],verdict=decision,status='aggregate report',
                headline=rows[1 if key.startswith('HARD-') and key!='HARD-list' else 0]['quantity'],
                reader_block=[sample,basis,a['limit']],withheld='All registered aggregate results are reported. Individual records remain private.')

def register(key,attempt):
    d,rec = proof(key,attempt)
    t = read(d/'COMPLETE.json')
    a = read(d/'execute_SUMMARY.json')
    rev = STATE/'reviews'/(attempt+'.json')
    assert t['unit']==a['unit']==attempt and t['review_sha256']==filehash(rev)
    assert read(d/'LOCAL_REVIEW.json')==read(rev)
    assert rec['cost_cpu_seconds']==read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds']<=read(rev)['cap']
    assert not read(d/'RESERVATION.json')['sealed']
    rows = []
    s = descriptions(key,a,rows)
    assert len(s['question'].split())<=15
    rec.update(aggregate=a,review_sha256=filehash(rev),started=read(d/'RESERVATION.json')['at'])
    if key=='HARD-list':
        _,prior=proof(key,w.PREFIX+key)
        rec['superseded_inventory']=dict(**prior,reason='First-play projections ADP1 and MD1 have no earlier and later days. Rechecked eligibility before any fits.')
        table=['# HARD source and fit inventory','',
            'Each line is one estimate. Replays use the input files held at the census. Each column names a separate unit. Split eligibility is subject to verification of the person and date keys.','',
            '| Estimate | Source | Original call | Input files held | Replay | People halves | Earlier and later |',
            '|---|---|---|---:|---|---|---|']
        for v in a['rows']:
            old=v['report']
            table.append(f"| [{v['key']}](r48/W11-{old}.md) | {v['source']} | {v['call']} | {v['input_files']-v['missing_files']} of {v['input_files']} | "+
                         ' | '.join('yes' if v[k] else 'no' for k in ('replay','halves','early'))+' |')
        (rr.EXCHANGE/'WEEK12_HARD.md').write_text('\n'.join(table)+'\n',encoding='utf8',newline='\n')
    elif key=='HARD-table':
        if attempt == w.PREFIX+'HARD-table-retry1':
            prior = RAW/(w.PREFIX+'HARD-table')
            failure = read(prior/'FAILED.json')
            cost = read(prior/'COST.json')
            assert failure['unit']==prior.name and "has no attribute 'check'" in failure['reason']
            assert not (prior/'COMPLETE.json').exists()
            assert cost['reservation_sha256']==filehash(prior/'RESERVATION.json')
            assert read(prior/'execute_SUMMARY.json')['rows']==a['rows']
            rec['failed_attempt']=dict(attempt=prior.name,block=183,terminal_sha256=filehash(prior/'FAILED.json'),
                block_sha256=filehash(STATE/'block-183/done-record.json'),cost_cpu_seconds=cost['charged_cpu_seconds'],
                reason='The table runner omitted the standard output validator. The corrected attempt passed it with identical rows.')
        table=['# Week 12 · Independent checks','',
               '[Summary and totals](r48/W12-HARD-table.md) · [Source inventory](WEEK12_HARD.md) · [Week 12 return](WEEK12_RETURN.md)','',
               'Each estimate links to its original report. Each check links to the refit and its numbers. Replay differences and sign changes come first.',
               '',a['method']+' '+a['limit'],'',
               'The time-use comparisons by year remain separate. See [2010](r48/W11-U31-year-2010.md), [2012](r48/W11-U31-year-2012.md), [2013](r48/W11-U31-year-2013.md) and [2021](r48/W11-U31-year-2021.md).','',
               '| Estimate | Comparison | Replay | Split by person | Earlier and later days |',
               '|---|---|---|---|---|']
        for v in a['rows']:
            name=v['key']
            cells=[f"[{name}](r48/W11-{v['report']}.md)",v['call'].replace('|','\\|')]
            for leg in ('replay','halves','early'):
                word=v[leg]
                cells.append(word if word=='not applicable' else f'[{word}](r48/W12-HARD-{name}-{leg}.md)')
            table.append('| '+' | '.join(cells)+' |')
        (rr.EXCHANGE/'WEEK12_HARD_TABLE.md').write_text('\n'.join(table)+'\n',encoding='utf8',newline='\n')
    dest=PUBLIC/(key+'.json')
    save(dest,rec)
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    tag = 'W12-'+key
    (rr.OUT/(tag+'.csv')).write_bytes(buf.getvalue().encode())
    return dict(week=12,record=dest.relative_to(ROOT).as_posix(),short=s['question'],**{'class':'P'},**s)


def pending():
    recs = {}
    for path in RAW.glob(w.PREFIX+'*/COMPLETE.json'):
        k=w.name(path.parent.name)
        if k=='HARD-list' and '-retry' not in path.parent.name:
            continue
        recs[k]=path.parent.name
    return recs


if __name__=='__main__':
    specs = read(rr.SPECS)
    available = pending()
    for k,attempt in sorted(available.items()):
        if 'W12-'+k not in specs:
            specs['W12-'+k] = register(k,attempt)
            print('Filed',k)
    save(rr.SPECS,specs)
    rr.build()
