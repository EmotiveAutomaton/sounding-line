"""Week 13 release. Only draw from checked, settled local terminals."""
from runners.drive.cards import week13 as w
from runners.stage14.common import read, filehash, REPO, freeze, now
from tools import week13_block as queue, week13_index as index, r48_reports as rr
from tools.week11_reports import save,field
import argparse, hashlib, io, csv, json, subprocess, time, re
from datetime import datetime,timezone
from pathlib import Path

REG='8ddc9ed92b0ac33a6030e6567214b0af73cb48e7'
TIMING = {
    'LEARN-tail': 'Removing the ambiguous days should reject displaced jumps but can lose real responses.',
    'LEARN-clock': 'Widening the timing allowance should reject more displaced jumps at the cost of sensitivity.',
    'LEARN-pair': 'A simultaneous comparison should cancel a shared disruption. An error in scale or timing could bring false calls back.',
}
EX=rr.EXCHANGE
NS=EX/'NS1/S'
RELEASE=EX/'WEEK13_RETURN.md'
OPS=w.PUB/'OPS_LOG.md'
BASE='results/phase_2_4_stage_15/WEEK13/'
HEADLINES={'CW-contract':'H3 changed','GAME-clock':'players','LOOK-bind':'random no reveal',
           'LOOK-replay':'random price then weight','SOURCE':'value of disclosure',
           'GAP-grid':'two cues jointly valuable','LEARN-anchor':'exposure false calls'}
QUESTIONS={
    'CW':'Correcting an insertion can alter the history available before the target. The archived pilot stays out.',
    'GAME':'An earlier rating might improve the next decision forecast after controlling for choices and outcomes.',
    'LOOK':'A value calculation might outperform cheapest then most important. Silence and incomplete attempts count.',
    'GAP':'The benefit of a look should depend on the lead even with the price held fixed.',
    'SOURCE':'An independent record can be worth its extra cost when rereading copies an earlier error.',
    'LEARN':'A change aligned with assigned information should separate some mimics that fool comparisons across halves.',
    'RELEASE':'Resolving a specific uncertainty could predict a private repair beyond total vigilance.',
    'CHECK':'The alternate reconstruction must match counts and agree at the registered precision.'}
ACTIONS={'CW':'Keep the original renderer and verify each matched option before scoring.',
         'GAME':'Check the forecast on a later play without using same-trial answers.',
         'LOOK':'Compare value with price on every trial, including no purchase.',
         'SOURCE':'Move independent evidence between locations without changing its reliability.',
         'GAP':'Vary the lead at fixed cost and effort.',
         'LEARN':'Require the event-aligned detector to reject the single-jump mimic.',
         'RELEASE':'Separate genuine release from continuing enforcement.',
         'CHECK':'Preserve a discrepancy and hold the affected reading.'}
def git(*args):return subprocess.check_output(['git',*args],cwd=REPO).decode().strip()
def scope(u):
    if u in ('LOOK-resolution','LOOK-bracket'):return 'synthetic'
    if u in ('CHECK-game','CHECK-look','CHECK-transfer'):return 'exposed'
    if u.startswith('CW') or u.startswith('GAME') or (u.startswith('LOOK') and u!='LOOK-made'):return 'exposed'
    return 'fixture' if u in ('SOURCE','SOURCE-stress','GAP-grid','CHECK','LOOK-made') else 'synthetic'

def verify(u):
    d=w.completed(u)
    x=w.result(u)
    c=read(d/'COMPLETE.json')
    r=read(d/'RESERVATION.json')
    cost=read(d/'COST.json')
    f=w.STATE/'reviews'/r['review']['review']
    w.require(c['verified'] and c['review']==filehash(f)==r['review']['hash'] and c['cost_sha256']==filehash(d/'COST.json')
              and cost['reservation_sha256']==filehash(d/'RESERVATION.json') and
              read(d/'EXECUTE_JOB_USAGE.json')['exit_code']==0 and read(f)['unit']==u,'Receipt mismatch')
    paths=read(f)['pins']
    w.require(paths[str(w.SHEET)]==w.SHEET_HASH,'Review authority')
    public=dict(unit=u,attempt=d.name,completed=c['at'],terminal_sha256=filehash(d/'COMPLETE.json'),
                result_sha256=c['result_sha256'],review_sha256=c['review'],cost_cpu_seconds=cost['cpu_seconds'],
                scope=scope(u),aggregate=x,operator_pins={Path(k).name:v for k,v in paths.items()
                     if Path(k).name.startswith('week13')},design=paths[str(w.DESIGN/'DESIGN.md')])
    if u not in w.INITIAL:
        public['additional_design_pins']={Path(k).name:v for k,v in paths.items()
                    if Path(k).name in ('CHECKS.md','RESOLUTION.md','LOOK_BRACKET.md','RANK5.md','TRANSFER_CHECK.md','TAIL_CLOCK.md','PAIRED_CLOCK.md')}
    return public

def register(u,rec):
    x=rec['aggregate']
    tag='W13-'+u
    card=u.split('-')[0]
    title=x['question']
    rows=[]
    for label,estimate,unit in x['rows']:
        inter=x.get('intervals',{}).get(label,('',''))
        size=x.get('sizes',{}).get(label,'')
        if not size:
            m=re.search(r'(?:of |^)(\d+)\b',unit)
            if m:size=int(m[1])
        if u in ('LOOK-resolution','LOOK-bracket') and unit==f'of {size} sets':
            unit='sets'
        kind='descriptive'
        if u in TIMING:
            kind='control'
        if u in ('LOOK-transfer','CHECK-transfer','SOURCE-stress','LEARN-shifts'):
            if size and unit.startswith(f'of {size} '):
                unit=unit.split(' ',2)[2]
            if u=='LOOK-transfer' and size and unit=='nats per decision':
                unit='problems' if label.endswith(' task check') else 'people'
            if u=='LOOK-transfer' and unit=='fraction':
                unit='exchanges'
            if u=='SOURCE-stress' and unit=='payoff per decision':
                size,unit=(6 if label.startswith('copy ') else 24),'cells'
            if u=='LEARN-shifts' or 'control' in label or u=='CHECK-transfer':
                kind='control'
        rows.append(field(label,estimate,size,*inter,unit=unit,kind=kind))
    w.require(len(rows)==len(set(r['quantity'] for r in rows)),'Duplicate measures')
    dest=w.PUB/(u+'.json')
    save(dest,rec)
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    (rr.OUT/(tag+'.csv')).write_bytes(buf.getvalue().encode())
    source='[Source and design](../../design/stage-15/week13/DESIGN.md).'
    if u not in w.INITIAL:source+=' [Additional checks](../../design/stage-15/week13/CHECKS.md).'
    if u in ('LOOK-equivalence','LOOK-resolution'):source+=' [Resolution design](../../design/stage-15/week13/RESOLUTION.md).'
    if u=='LOOK-bracket':source+=' [Exploratory design](../../design/stage-15/week13/LOOK_BRACKET.md).'
    if u in ('SOURCE-stress','LEARN-shifts','LOOK-transfer'):
        source+=' [Diagnostic design](../../design/stage-15/week13/RANK5.md).'
    if u in ('LOOK-resolution','LOOK-bracket'):
        source+=' Only generated choices and aggregate quantities can be released here. The fixed opportunities come from the already examined random-price panel.'
    if u=='CHECK-transfer':source+=' [Control verification](../../design/stage-15/week13/TRANSFER_CHECK.md).'
    if card=='LOOK' and u!='LOOK-made' or u in ('CHECK-look','CHECK-transfer'):
        source+=' [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0).'
    header=x.get('headline',HEADLINES.get(u,rows[0]['quantity']))
    w.require(any(r['quantity']==header for r in rows),'Missing headline')
    method=x['method']+f" [Operator](../../../runners/drive/cards/week13_{w.UNITS[u][0]}.py)."
    if u=='GAME-fit':
        method+=' **Correction to the operator description.** The main fit used each player’s own offers. The diagnostic exchange retained the direct offer predictors but moved the interaction with the donor offer along with the rating. Its control count cannot qualify the increment. See CHECK-game for the exchange with the original offer held fixed.'
    basis=x.get('basis',{'exposed':'The source was already inspected. This comparison carries no fresh confirmation.',
            'fixture':'This is a calculation on known inputs.','synthetic':'This tests recovery under the stated generator.'}[scope(u)])
    prediction=QUESTIONS[card]
    if u in TIMING:
        prediction=TIMING[u]
        source+=' [Timing design](../../design/stage-15/week13/TAIL_CLOCK.md).'
        if u=='LEARN-pair':
            source+=' [Paired design](../../design/stage-15/week13/PAIRED_CLOCK.md).'
        basis=timing_summary(u,x)
    if u=='LOOK-resolution':
        prediction='Recovery should increase with the planted gain. Each rival must stay at or below 20 false calls in 200. The target requires 160 recoveries, or 180 under the strict rule.'
        method+=' Positive gains mean lower loss with the added value term. The joint rule requires a positive lower bound and an estimate strictly above the margin. The intervals on counts are exact 95% binomial limits scaled to 200 sets. See the [numerical recovery log](../../../results/phase_2_4_stage_15/WEEK13/OPS_LOG.md).'
        if x['complete']:
            values={k:v for k,v,_ in x['rows']}
            w.require(values['useful audit clears']==123 and values['useful recovery gate']==values['strict recovery gate']==0,'Unexpected audit')
            basis='The lower bound was positive in 200 of 200 sets at .005 nats. Only 123 cleared the margin as well. This misses both recovery requirements. Each of three controls had zero false calls in 200. At .010 nats all 200 cleared both tests. The measurement cannot rule out a useful gain at .005.'
    if u=='LOOK-bracket':
        prediction='Reliability should rise at the four intermediate gains. The first qualifying level must keep every stronger tested level above the same recovery floor.'
        if x['complete'] and x['valid']:
            values={k:v for k,v,_ in x['rows']}
            w.require([values[str(n)+' first tested gain'] for n in (160,180)]==[.0055,.006],'Bracket changed')
            basis='The first tested gain to reach 160 recoveries was .00550 nats per decision. The first to reach 180 was .00600. The three control groups each gave zero false calls in 200. The original .005 result still falls short.'
    if u=='SOURCE-stress':
        prediction='Treating a copy as independent can waste a purchase even if the archive remains equally accurate. Regret must vanish at independence.'
        method+=' Loss is expected payoff per decision. A source change means that the two policies make different first choices.'
    if u=='LEARN-shifts':
        prediction='A permanent jump exactly at the event should disappear under the detector. A jump displaced by one or two days may resemble a transient.'
    if u=='LOOK-transfer':
        prediction='If the value of another look generalizes, it should reduce loss on random prices after training on the other two layouts with travel costs included.'
        method+=' Each loss and gain is in nats per decision. Size counts people for the main comparison and its halves, and problems for each task check. Control rates are fractions of 200 exchanges.'
        if 'controls' in x:
            w.require(x['controls']==dict(random=200,greedy=0,extreme=0),'Unexpected exchange counts')
            basis='All 200 exchanges cleared the test on random prices. The limit was 20. This voids the primary comparison. Neither secondary layout had a positive control. Their estimates are descriptive only.'
    if u=='CHECK-transfer':
        prediction='An independent reconstruction using the same saved fits should match the original gains and reproduce the control failure.'
        if x['rows'][0][1]==3:
            basis='All three layouts matched the recorded scores, support and control counts. The random-price control gains ranged from .00523 to .00637 nats per decision, above the .005 threshold throughout.'
    return dict(week=13,question=title,short=' '.join(title.split()[:15]),record=dest.relative_to(REPO).as_posix(),
        prediction=prediction,source=source,sample=x['sample'],method=method,verdict=x['reading'].lower(),
        basis=basis,limit=x['limit'],headline=header,status='Aggregate release',
        withheld='Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.',
        **{'class':'P'})

def exchange(records,specs,stamp):
    NS.mkdir(parents=True,exist_ok=True)
    text=['# Sounding Line · NS1.1','',f'[Registration](../../../design/stage-15/week13/DESIGN.md) · [Current return](../../WEEK13_RETURN.md) · [Manifest](manifest.json)',
          '', 'Each line names a single reviewed aggregate and links to its complete table. No receipt from either recipient is assumed. Synthetic calculations describe their generated worlds.','',
          'The writer reader joins the verified original option to a unique menu position. An edit keeps that option. Never select by the logged index. A dismissal has no inserted alternative. Use only history resolved by opening and preserve the earlier-session and donor assignments.',
          '', 'The SOURCE harness randomizes which location carries the independent record. In the binary benchmark the regimes have equal probability. The trial bank also contains intermediate copying probabilities. Show the regime only in the informed arm. Keep the safe fallback, pay for at most one more look and score the final choice. Change appearance alone in sham trials.',
          '', '[Measurement protocol](../../../design/stage-15/week13/PROTOCOL.md) · [Generated trial bank](../../../../results/phase_2_4_stage_15/WEEK13/SOURCE.json) · [Editor visibility and cessation codebook](../../../../results/phase_2_4_stage_15/WEEK13/RELEASE-identify.json). The model receives only the visible stimulus. Keep maximizers, utilities and hidden generator labels separate until scoring.',
          '', '| Recipient | Payload | Reports |','|---|---|---:|']
    for peer in ('T','G'):
        out=[]
        for u,r in records.items():
            x=r['aggregate']
            card=u.split('-')[0]
            sp=specs['W13-'+u]
            q,value,unit=next(row for row in x['rows'] if row[0]==sp['headline'])
            n=x.get('sizes',{}).get(q)
            action=ACTIONS[card]
            if u in TIMING:
                action='Establish the timing and scale of a separate comparison measure independently before testing on people.'
            if u=='LEARN-shifts':
                n=7
                action='Check timing uncertainty against permanent changes before interpreting event-aligned detection.'
            if u=='LOOK-transfer':
                action='Keep transfer to an unseen price layout separate from confirmation in a new sample.'
            if u=='SOURCE-stress':
                action='Keep marginal accuracy and dependence between sources separate.'
            if u=='CHECK-transfer':
                action='Treat the primary transfer comparison as void even if its arithmetic is reproduced.'
            if u in ('LOOK-resolution','LOOK-bracket'):
                if q.endswith(' audit clears'):n=int(unit.split()[1])
                action='Keep conditional simulation sensitivity separate from evidence on human choices.'
            out.append(dict(schema='NS1.1',to=peer,id='W13-'+u,revision=1,supersedes=None,
                consumer=card,scope=scope(u),status=x['reading'],population=x['sample'],cutoff=x.get('cutoff','visible prefix or generated trial'),
                outcome=x['question'],metric=q,unit=unit,direction=x.get('direction','descriptive'),estimate=value,
                interval=x.get('intervals',{}).get(q),n=n,
                reason='Detailed denominators, deterministic checks and available intervals are in the report.',
                rival=x.get('rival',{'SOURCE':'independence policy' if u=='SOURCE-stress' else 'best fixed source','LOOK':'price then weight','CW':'archived history',
                    'RELEASE':'vigilance alone','GAME':'offer and past actions','GAP':'price','LEARN':'abrupt jump','CHECK':'original operator'}[card]),
                limit=x['limit'],action=action,report='../../r48/W13-'+u+'.md',**{'from':'S'}))
        p=NS/f'to-{peer}.jsonl'
        data=''.join(json.dumps(t,allow_nan=False,ensure_ascii=False)+'\n' for t in out)
        if p.is_file():
            prior=[json.loads(line) for line in p.read_text(encoding='utf8').splitlines()]
            w.require(all(row in out for row in prior),'New revision required')
        p.write_text(data,encoding='utf8',newline='\n')
        text.append(f'| {peer} | [{p.name}]({p.name}) | {len(out)} |')
    (NS/'INDEX.md').write_text('\n'.join(text)+'\n',encoding='utf8',newline='\n')
    files=[NS/'INDEX.md',NS/'to-T.jsonl',NS/'to-G.jsonl']
    save(NS/'manifest.json',dict(schema='NS1.1',sender='S',utc=stamp,registration_commit=REG,
        source_pins=dict(sheet=w.SHEET_HASH,look='39e360b5002babf22454031666249507873aec64b9a736e359c2c72fd16f9532',
                         game='6b64993bf3335eaa819bf9ecd896b0a405267ae4691b38795a0e0077653cd221'),
        operator_pins={u:r['operator_pins'] for u,r in records.items()},release_class='P aggregate and generated examples',
        split='root 0, SHA-256 domain-separated streams v1',files={p.name:dict(bytes=p.stat().st_size,sha256=filehash(p)) for p in files}))

def comparison_table(records):
    lines=['## What the comparisons can tell us','',
          'At the opening of a trial, all five options tie. The exact value of one look is 0.687609 times the displayed weight minus the remaining price. The direct model already contains both terms. The extra column could change a penalty, but it gave the model no new information in any of 2,500 random-price openings. The identity broke at all 1,287 first nonzero leads. [S15-W13-LOOK-equivalence](r48/W13-LOOK-equivalence.md)',
          '', 'The strongest inexpensive opening comparison estimated entry separately from the cell to buy. Its loss was 1.36363 nats per decision, against 1.36948 for the exact-value model. The interval for the difference includes zero. Among the 1,535 trials with a reveal, cheapest then highest weight earned 42.59% tie-split credit. That number excludes the 965 trials without a reveal. [S15-W13-LOOK-start](r48/W13-LOOK-start.md) · [S15-W13-LOOK-replay](r48/W13-LOOK-replay.md)',
          '', 'The next informative trial holds price, effort, position and weight fixed and changes only the lead. Compare buying, switching and stopping at the first unequal state. In the phone game most of the small joint gain came from timing. No forecast on this exposed panel establishes what a player inspected. [Measurement protocol](../design/stage-15/week13/PROTOCOL.md)',
          '', 'Positive gain favors the added term. The table gives nats per held decision and person-cluster 95% intervals. The useful gain is .005. These comparisons are descriptive.',
          '', '| Report | Comparison | Gain | Interval |','|---|---|---:|---:|']
    for u,label,metric in [('LOOK-start','First action vs direct history','random paid gain over history'),
            ('LOOK-start','First action vs separate entry model','random paid gain over hurdle'),
            ('LOOK-next','All paid states vs direct history','random paid gain over history'),
            ('LOOK-stop','Termination vs direct history','random paid gain over history'),
            ('LOOK-horizons','Two reveals vs one at entry','random two reveal gain'),
            ('GAME-fit','Earlier ratings for choice','choice gain'),
            ('GAME-joint','Earlier ratings for time','lognormal timing gain'),
            ('GAME-joint','Earlier ratings for choice and time','lognormal joint gain')]:
        x=records[u]['aggregate']
        value=next(v for k,v,_ in x['rows'] if k==metric)
        lo,hi=x['intervals'][metric]
        lines.append(f'| [S15-W13-{u}](r48/W13-{u}.md) | {label} | {value:.7f} | [{lo:.7f}, {hi:.7f}] |')
    return lines+['', 'The [independent purchase replay](r48/W13-CHECK-look.md) matched all three leading estimates at three decimals. Only matched trajectories entered the exchange. The [event-width](r48/W13-LEARN-width.md) and [calendar](r48/W13-LEARN-lengths.md) simulations found no layout clearing every distinct rival at the required recovery. In the [editor simulation](r48/W13-RELEASE-transfer.md), distinguishing destinations reduced loss from 0.59222 to 0.58143 versus check counts alone. Identical editors required abstention. The [writer comparison](r48/W13-CW-probe.md) used one local ranker on every history, with a separate pilot. The frontier model was never called.',
       '']

def sensitivity_table(records):
    if 'LOOK-resolution' not in records:return []
    x=records['LOOK-resolution']['aggregate']
    if not x['complete']:return []
    v={k:z for k,z,_ in x['rows']}
    rows=['## How small a gain can the comparison pick up?','',
        'A positive estimate and evidence that a gain is large enough answer different questions. At the useful size, the lower bound exceeded zero every time. The point estimate also had to exceed .005 nats. It did so in 123 of 200 simulations, short of the required 160. A miss at this size cannot rule out a useful advantage. [S15-W13-LOOK-resolution](r48/W13-LOOK-resolution.md)','',
        'Each row uses 200 fresh sets of simulated decisions at the same 14,561 opportunities. The last column gives an exact 95% binomial interval for the percentage clearing both tests.','',
        '| Generating rule or planted gain | Lower bound above zero | Both tests passed | Joint rate and interval |',
        '|---|---:|---:|---:|']
    for arm,label in [('direct','Direct history'),('motor','Linear motor cost'),('nonlinear motor','Nonlinear motor cost'),
                      ('half','.0025 nats'),('useful','.005 nats'),('twice','.010 nats')]:
        key=arm+' audit clears'
        lo,hi=x['intervals'][key]
        rows.append(f"| {label} | {v[arm+' audit positive lower bound']} | {v[key]} | {v[key]/2:.1f}% ({lo/2:.1f}–{hi/2:.1f}%) |")
    rows+=['','The experiment fixes the observed opportunities and generates choices. It cannot tell us why a person bought information.']
    if 'LOOK-bracket' in records:
        b=records['LOOK-bracket']['aggregate']
        if b['complete'] and b['valid']:
            values={k:z for k,z,_ in b['rows']}
            rows+=['','The [separate sensitivity check](r48/W13-LOOK-bracket.md) used 1,400 fresh sets after 140 excluded pilots. Each of three control groups had zero false calls in 200. At all four gains every lower bound exceeded zero. The point estimate also had to exceed .005 nats. The intervals below describe simulation uncertainty.','',
                   '| Added gain in nats per decision | Both tests passed | Rate and exact 95% interval |',
                   '|---:|---:|---:|']
            for gain in ('0.00525','0.00550','0.00600','0.00750'):
                k='gain-'+gain+' audit clears'
                lo,hi=b['intervals'][k]
                rows.append(f'| {gain} | {values[k]}/200 | {values[k]/2:.1f}% ({lo/2:.1f}–{hi/2:.1f}%) |')
            rows+=['','The first tested level with at least 160 recoveries there and at every larger level was .00550. For 180 it was .00600. These are tested points. The earlier miss at .005 stands.']
    return rows

def timing_summary(u,x):
    value={k:v for k,v,_ in x['rows']}
    if u=='LEARN-tail':
        a,b=(value[f'1678 people 0.75 coverage {m} audit plant 0.05 day +0']
             for m in ('original','guard 2'))
        return (f'At 1,678 people the original detected {a} of 200 useful responses but failed five rival checks. '
                f'Allowing for jumps up to two days away kept every rival under the limit and detected {b} of 200. '
                'Neither sample size reached the required 160 with this adjustment.')
    if u=='LEARN-clock':
        minimum=max(c['useful_min'] for layout in x['layouts'] for c in layout['cells'])
        return (f'Across the three onset times, the best worst-case recovery was {minimum} of 200. '
                'Two-day and four-day adjustments protected against jumps within their respective ranges. '
                'Every layout confused a temporary plateau with a decay. None met all requirements.')
    return ' '.join(
        f"At {n} people the matched comparison detected {value[f'{n} matched audit 0.05']} of 200 useful responses. "
        + 'The largest false counts per 200 for matched, weakened and delayed comparisons were '
        + ', '.join(str(max(v for k,v in value.items() if k.startswith(f'{n} {m} audit ')
                            and not k.split()[-1].startswith('0.'))) for m in ('matched','attenuated','late'))
        + ' respectively.' for n in (300,1678))


def diagnostic_table(records):
    lines=['## What changes under the remaining checks?','']
    for u in ('SOURCE-stress','LEARN-shifts','LOOK-transfer'):
        if u not in records:continue
        x=records[u]['aggregate']
        link=f'[S15-W13-{u}](r48/W13-{u}.md)'
        if u=='SOURCE-stress':
            lines+=[x['basis']+' At independence the loss is zero. These are model payoffs under the stated mixture. '+link,'']
        elif u=='LEARN-shifts':
            lines+=['At both sample sizes, a permanent change one or two days away from the event exceeded the false-call limit in every tested direction. The gradual ramp did too. Even one day of misalignment matters. The larger sample recovered 182 of 200 useful transients, yet failed the rival checks. These generated diaries cannot distinguish learning from a nearby jump. '+link,'']
        elif 'controls' in x:
            v={k:z for k,z,_ in x['rows']}
            lines+=['The transfer check withheld each price layout along with the participant and problem folds. The direct comparison includes squared travel distance. A positive number means that adding bounded value reduced loss. The exposed trials permit a description only. '+link,'',
                    '| Held layout | Gain in nats per decision and 95% interval | Exchanged decisions | Control passes in 200 | Status |',
                    '|---|---:|---:|---:|---|']
            for arm,k in x['controls'].items():
                key=arm+' value gain'
                lo,hi=x['intervals'][key]
                n=x['exchanged'][arm]
                status='Description' if x['clear'][arm] else 'Void'
                lines.append(f"| {arm} | {v[key]:.6f} [{lo:.6f}, {hi:.6f}] | {n} of {v[arm+' decisions']} | {k if k is not None else 'No exchange'} | {status} |")
            lines+=['']
        else:lines+=[x['limit']+' '+link,'']
    if 'CHECK-transfer' in records:
        a=records['CHECK-transfer']['aggregate']
        lines+=['The random-price comparison is void. All 200 control exchanges cleared the test, above the permitted 20. The [independent calculation](r48/W13-CHECK-transfer.md) reproduced the original scores and control counts for all three layouts. It verifies the arithmetic and leaves the result void.','']
    if all(u in records for u in TIMING):
        lines+=['## Can a second measure distinguish a brief response from a lasting change?', '',
                'Three exploratory simulations followed the first 37 units. Each required at least 160 detections in 200 useful cases and at most 20 false calls in 200 for each rival. The stricter recovery requirement was 180.', '']
        for u in TIMING:
            lines+=[f'[{u}](r48/W13-{u}.md) '+timing_summary(u,records[u]['aggregate']), '']
        lines+=['A comparison can help only if it tracks the disruption closely and misses the response of interest. A reporting effect confined to the first measure remains indistinguishable. These generated cases leave the original human question open.', '']
    return lines if len(lines)>2 else []

def recovery_receipt():
    """Verify the failed job and its separate repair without reading partial estimates."""
    u='LOOK-resolution'
    d=w.RAW/u
    retry=w.RAW/(u+'-repair1')
    block=w.STATE/'blocks'/'1797639746351701000'
    done=read(block/'BLOCK_DONE.json')
    result=read(d/'FAILED.json')
    old=read(d/'RESERVATION.json')
    cost=read(d/'COST.json')
    usage=read(d/'EXECUTE_JOB_USAGE.json')
    w.require(done['block']==block.name and done['plan']==filehash(block/'PLAN.json')
              and read(block/'PLAN.json')['items']==[old['review']]
              and done['states']==read(block/'STATUS.json')['states']=={u:'failed'}
              and not (d/'COMPLETE.json').exists() and not (d/'RESULT.json').exists()
              and result['review']==old['review']['hash'] and result['unit']==u
              and usage['exit_code']==1 and usage['includes_all_descendants_and_exited_processes']
              and usage['cpu_seconds']==cost['cpu_seconds']==536.21875,'Inconsistent initial failure')
    newer=read(retry/'RESERVATION.json')
    review=w.STATE/'reviews'/newer['review']['review']
    proof=read(review)
    w.require(newer['unit']==proof['unit']==u and newer['review']['hash']==filehash(review)
              and proof['attempt']==retry.name and proof['fixture']['certified_newton']
              and proof['cap']==old['cap']==newer['cap'] and newer['at']>done['at'],
              'Invalid repair review')
    stamp,shards=w.mod(u).certified_prefix(u,old,proof['pins'])
    w.require(all(filehash(retry/name)==sha for name,sha in shards.items()),'Invalid recovered prefix')
    if (retry/'COMPLETE.json').is_file():
        diag=read(retry/'NUMERICS.json')
        w.require(diag['prior']==stamp and diag['active']==w.digest(proof['pins'])
                  and diag['prefix']==w.digest(shards) and diag['recovered']==len(shards)
                  and all(0<=x['residual']<=1.e-8 for x in diag['repairs']),'Uncertified fallback')
    return dict(failed=filehash(d/'FAILED.json'),original=result['review'],
                block=filehash(block/'BLOCK_DONE.json'),cost=result['cost_sha256'],
                prefix=w.digest(shards),repair=filehash(review))

def build():
    records={u:verify(u) for u in w.UNITS if w.completed(u)}
    specs=read(rr.SPECS)
    for u,r in records.items():
        key='W13-'+u
        if key in specs:
            w.require(read(REPO/specs[key]['record'])==r,'Changed landing')
        else:specs[key]=register(u,r)
    save(rr.SPECS,specs)
    rr.build()
    index.build()
    stamp=now()
    exchange(records,specs,stamp)
    rows=[]
    status={}
    queued={}
    for folder in sorted((w.STATE/'blocks').glob('*')):
        if (folder/'STATUS.json').is_file():
            states=read(folder/'STATUS.json')['states']
            status.update(states)
            for k,v in states.items():
                if v=='ready':queued[k]=datetime.fromisoformat(read(folder/'PLAN.json')['at']).timestamp()
    used=0.
    reserved=0.
    for u,(_,peak,cap,forecast,parents) in w.UNITS.items():
        attempts=[]
        for d in (w.RAW/u,w.RAW/(u+'-repair1')):
            if not (d/'RESERVATION.json').exists():continue
            if (d/'COST.json').is_file():
                cost=read(d/'COST.json')['cpu_seconds']
                used+=cost
                attempts.append(('failed' if (d/'FAILED.json').is_file() else 'complete')+f' {cost:.4f}')
            else:
                reserved+=cap
                attempts.append('reserved '+str(cap))
        state=status.get(u,'building')
        if u in records:
            state='[report](r48/W13-'+u+'.md)'
        elif any(x not in records for x in parents):state='needs '+', '.join(x for x in parents if x not in records)
        elif state=='building' and not queue.eligible_quick(u):state='fixture review'
        rows.append(f"| {u} | {state} | {', '.join(attempts) or '—'} | {forecast} | {cap} |")
    ready=[u for u,v in status.items() if v=='ready' and u not in records]
    running=[u for u,v in status.items() if v=='running' and u not in records]
    waiting=max([max(0,time.time()-queued[u]) for u in ready]+[0])/3600
    initial=sum(u in records for u in w.INITIAL)
    latest=max([r['completed'] for r in records.values()],default=stamp)
    hrs=(queue.FINAL-time.time())/3600
    close='[filed and verified](WEEK11_CLOSING_TABLE.md)' if queue.closed() else 'due at its original 04:00 UTC event'
    since=max((read(d/'RESERVATION.json')['at'] for d in w.RAW.iterdir()
               if (d/'RESERVATION.json').is_file()),default=latest)
    recovery=[]
    if (w.RAW/'LOOK-resolution-repair1'/'RESERVATION.json').is_file():
        proof=recovery_receipt()
        w.require(all(v in OPS.read_text(encoding='utf8') for v in proof.values()),'Missing recovery record')
        recovery=['','**Conditional audit.** One numerical fit failed to converge. The first attempt used 536.21875 CPU-seconds. The [recovery log](../../results/phase_2_4_stage_15/WEEK13/OPS_LOG.md) verifies 415 completed sets carried forward once. A separate review added a fallback for failed fits with the same objective and gradient tolerance.']
    line=(f'{len(ready)} reviewed units waiting and {len(running)} running.' if ready else
          f'The ready list has been empty since {since[:19]} UTC with {len(running)} running.' if running else
          f'The ready list has been empty since {since[:19]} UTC. The last job finished at {latest[:19]} UTC.')
    lines=[f'{line} Oldest eligible wait at most {waiting:.3f} hours. {hrs:.2f} hours to the Sunday return. Week 11 closing table {close}.',
          '', '# Week 13 · What is worth finding out?','',
          '**Correction.** The original LOOK binder refused clicks on already revealed cells. The task logs those clicks before testing whether to charge. The repaired reader preserves those attempts, verifies paid clicks against the recorded price and matches the ordered reveals and final earnings. Both charges remain in the ledger.',
          '', '**Control correction.** The first GAME-fit permutation moved the interaction with the donor’s offer. Its control count is diagnostic only. [S15-W13-CHECK-game](r48/W13-CHECK-game.md) kept the recipient’s offer and posting schedule fixed. The independently fitted choice, timing and joint gains matched at three decimals. None of 200 exchanges cleared the rule for any of the three. The old likelihoods and charges are preserved.',
          '', '**Execution corrections.** Two LOOK fits reached the initial iteration limit. A longer optimization of the same penalized objective converged on the same folds. Two waiting plans closed with work marked ready, and a third lost the single slot. The dispatcher had tested unit names instead of states. All four affected jobs finished under a new review. The gap from the last competing finish to the next admission was 173 seconds (0.0481 slot-hours), charged here as an upper bound on the dispatch fault. Waiting plans contributed no study or CPU charge.',
          '', f'{initial} of {len(w.INITIAL)} initial units have checked local reports ({100*initial/len(w.INITIAL):.1f}%). The [separate checks](../design/stage-15/week13/CHECKS.md) and [resolution studies](../design/stage-15/week13/RESOLUTION.md) have {len(records)-initial} of {len(w.UNITS)-len(w.INITIAL)} reports. Overall {len(records)}/{len(w.UNITS)} ({100*len(records)/len(w.UNITS):.1f}%). Publication is verified separately. Records as of {stamp}.',
          '', 'The initial units are the small versions. Additional resolution and qualification remain separate. A complete initial roster does not imply that every measurement earned a reading. The experimental panels were already exposed. The learning windows use a generic simulator and the conditional time model uses recorded time units. A separate causal claim would require independently verified assignment.',
          *recovery,'',*comparison_table(records),*sensitivity_table(records),'',*diagnostic_table(records),'## Accounting and queue',
          '',f'CPU used {used:,.4f} seconds including failures. Reserved {reserved:,.0f} seconds. Ceiling {queue.LIMIT:,} seconds within the shared balance, with {queue.CHECK:,} protected for checks and return. No GPU time used or reserved. Workstation worker limit {queue.width()}. No device loan is required. The finite list falls short of three times remaining capacity. No unqualified new population, GPU loan or unapproved job counts as ready work.',
          '', 'Sounding Line owns all builds and release checks. Forecasts are seconds for whole units. Blocked work contributes no ready hours. The [bracket](../design/stage-15/week13/LOOK_BRACKET.md), [three further comparisons](../design/stage-15/week13/RANK5.md) and [verification](../design/stage-15/week13/TRANSFER_CHECK.md) have separate receipts. No allowance increased.',
          '', 'The registered queue is exhausted. The Sunday return remains open. A fresh human comparison needs an unexposed panel from the study owner. Timing the learning response requires an independently recorded event and a test that rejects nearby permanent changes. An additional pass through the same trials cannot meet either requirement.',
          '', '| Unit | State or release | Attempts and CPU seconds | Forecast | Cap |','|---|---|---|---:|---:|',*rows,
          '', '## Comparisons and limits','']
    for u,r in records.items():
        x=r['aggregate']
        sp=specs['W13-'+u]
        q,v,label=next(row for row in x['rows'] if row[0]==sp['headline'])
        lines.extend([f"**[{u}](r48/W13-{u}.md)** · {q} {v:.6g} {label}. {x['limit']}",''])
    lines+=['[Design](../design/stage-15/week13/DESIGN.md) · [Exchange](NS1/S/INDEX.md) · [All reports](HELD_RESULTS_DIGEST.md)',
            '', 'Run the synthetic fixtures with `python -m runners.drive.cards.week13 --fixture all` and the clock and recovery checks with `python -m tools.week13_block --plan --check-clock --check-resume`. The dispatcher takes the reviewed unit names after `--arm-reviewed`. After the genuine closing event file Week 11 with `python tools/week11_closing.py --file`. Once its publication is verified, `python -m tools.week13_closing --clear-closing` checks the event and published bytes before enabling up to five workstation workers. Rebuild the release with `python -m tools.week13_return`.']
    RELEASE.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    print('Prepared',len(records),'units',used,'CPU seconds')

def confirm():
    head=git('ls-remote','origin','refs/heads/main').split()[0]
    w.require(head==git('rev-parse','HEAD')==git('rev-parse','origin/main'),'Remote head mismatch')
    paths=[rr.SPECS,rr.DIGEST,RELEASE,*NS.glob('*')]
    if (w.RAW/'LOOK-resolution-repair1'/'RESERVATION.json').is_file():
        w.require(all(v in OPS.read_text(encoding='utf8') for v in recovery_receipt().values()),
                  'Missing verified recovery')
        paths.append(OPS)
    names=[]
    for p in w.PUB.glob('*.json'):
        u=p.stem
        names.append(u)
        w.require(verify(u)==read(p),'Receipt mismatch')
        paths.extend([p,rr.OUT/('W13-'+u+'.md'),rr.OUT/('W13-'+u+'.csv')])
    refs={p.relative_to(REPO).as_posix() for p in paths}
    found={line.split('\t',1)[1]:line.split()[2] for line in git('ls-tree','-r',head,'--','docs/exchange',BASE).splitlines() if '\t' in line}
    for f in sorted(refs):
        w.require(found[f]==git('hash-object','--path='+f,f),'GitHub publication mismatch '+f)
    freeze(w.STATE/'published'/(head+'.json'),dict(commit=head,files={f:found[f] for f in sorted(refs)},units=sorted(names)))
    print(head,len(names),'reports',len(refs),'verified files')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--confirm',action='store_true')
    if p.parse_args().confirm:confirm()
    else:build()
