"""Week 15 aggregate release, support dispositions and exact remote confirmation."""
import argparse,csv,hashlib,io,json,subprocess,time
from datetime import datetime,timezone
from pathlib import Path
from runners.drive.cards import week15 as w
from runners.stage14.common import read,freeze,atomic,REPO,now,filehash
from tools import week15_follow as q,week15_index as index,r48_reports as rr
from tools.week11_reports import field,save

from tools.week15_follow import register as register_replays
NAMED=tuple(w.UNITS)[:64]
REPLAYS=register_replays()
w.require(len(NAMED)==64 and len(set(REPLAYS)|set(NAMED))==192,'Scope changed')
RELEASE=rr.EXCHANGE/'WEEK15_RETURN.md'
NS=rr.EXCHANGE/'NS1/S/dec21a/01-bind'
OPS=w.PUB/'OPS_LOG.md'
def git(*args):
    return subprocess.check_output(['git',*args],cwd=REPO).decode('utf8').strip()

def verify(u):
    d=w.completed(u)
    x=w.result(u)
    t=read(d/'COMPLETE.json')
    r=read(d/'RESERVATION.json')
    c=read(d/'COST.json')
    p=w.STATE/'reviews'/r['review']['review']
    review=read(p)
    job=read(d/'EXECUTE_JOB_USAGE.json')
    if r.get('edition')=='B':
        slot=read(d/'START.json')
        w.require(slot['reservation_sha256']==filehash(d/'RESERVATION.json') and slot['review']==r['review']
                  and slot['unit']==u and slot['threads']==1 and slot['cap'] is slot['deadline'] is None
                  and review['pins'][str(q.SHEET)]==q.SHA and review['pins'][str(q.REGISTER)]==filehash(q.REGISTER)
                  and review['edition']=='B' and r['cap'] is r['deadline'] is None,
                  'Issue B admission mismatch')
    w.require(t['review']==filehash(p)==r['review']['hash'] and c['reservation_sha256']==filehash(d/'RESERVATION.json')
        and job['exit_code']==0 and 0<=job['cpu_seconds']==c['cpu_seconds'] and
        r['unit']==review['unit']==u and review['attempt']==d.name and review['pins'][str(w.SHEET)]==w.SHA
        and r['campaign']=='W15' and r['threads']==1 and datetime.fromisoformat(t['at'])>=datetime.fromisoformat(r['at']),
        'Invalid receipt '+u)
    w.require(all(n==1 for _,n in read(d/'THREADS.json')['pools']),'Threads')
    if u in ('PARETO-mediator-cal','CALLOUT-stack-cal','PARETO-separate-null','ARROW-place-cal','PREEMPT-cal','ARROW-lag-cal'):
        z=read(d/'PANELS.json')
        w.require(z['done']==z['total'] and z['done']>=200,'Unfinished bank')
    if u=='ARROW-tally':
        w.require(read(d/'PANELS.json')['done']==200 and len(list(d.glob('panel-*.json')))==200,'Incomplete tally')
        bank=[]
        for i in range(200):
            panel=read(d/f'panel-{i:03}.json')
            w.require(panel['index']==i and panel['review']==t['review'] and len(panel['counts'])==14
                      and all(type(n) is int and n>=0 for n in panel['counts']),'Invalid tally checkpoint')
            bank.append(sum(panel['counts']))
        values={k:v for k,v,_ in x['rows']}
        ordered=sorted(bank)
        w.require(values['At least observed']==sum(n>=values['Observed outside zero'] for n in bank)
                  and abs(values['Null mean']-sum(bank)/200)<1e-9
                  and abs(values['Null 95th percentile']-(ordered[189]*.95+ordered[190]*.05))<1e-9,
                  'Tally does not reproduce from checkpoints')
    if u=='PARETO-mediator-cal':
        w.require(len(list(d.glob('panel-*.json')))==800,'Missing panels')
    if u in REPLAYS:
        w.require(x.get('gate') in ('open','closed') and x['reference']==filehash(rr.OUT/('W14-'+u[3:]+'.csv')),'Stale reference')
        if w.UNITS[u][0]=='r4_worlds':
            w.require(read(d/'PANELS.json')['done']==200 and len(list(d.glob('world-*.json')))==200,'Incomplete world search')
            for i in range(200):
                z=read(d/f'world-{i:03}.json')
                w.require(z['world']['index']==i and z['review']==t['review'] and z['unit']==u and
                    z['digest']==hashlib.sha256(json.dumps(z['world'],sort_keys=True).encode()).hexdigest(),'Invalid checkpoint')
    if u.startswith('R4-LOOK-policy'):
        w.require(read(d/'PANELS.json')['done']==20,'Policy bank')
        for i in range(20):
            z=read(d/f'panel-{i:02}.json')
            w.require(z['pins']==w.digest(review['pins']) and z['checksum']==w.digest(z['stats']),'Policy receipt')
    scope=('synthetic' if u=='PARETO-ask' else 'replay' if u.startswith(('CHECK15','R4-')) or u=='PARETO-anchor' else 'support' if u=='BIND' or u.endswith('-bind')
           else 'synthetic' if u.endswith(('-cal','-null')) else 'exposed')
    return dict(unit=u,attempt=d.name,completed=t['at'],terminal_sha256=filehash(d/'COMPLETE.json'),
         result_sha256=t['result_sha256'],review_sha256=t['review'],cost_cpu_seconds=c['cpu_seconds'],scope=scope,
         aggregate=x,operator_pins={Path(k).name:v for k,v in review['pins'].items() if Path(k).name.startswith('week15')},
         design_pins={Path(k).name:v for k,v in review['pins'].items() if Path(k).parent==w.DESIGN})

PRED={
'BIND':'Each registered source should resolve to a pinned local input.',
'PARETO-bind':'The number of distinct groups should fall within five percent of 846 if the local grouping is adequate.',
'CALLOUT-stack-bind':'At least 80 editors must supply four matched pairs and five later edits in each regime. Otherwise check the smaller design.',
'CALLOUT-menu-bind':'At least half of the menus must have a usable five-word prefix.',
'CALLOUT-horizon-bind':'The random price reconstruction should recover 14,561 decisions.',
'COOL-bind':'The re-acceptance description needs 150 exact reverts by 80 owners.',
'ARROW-bind':'Persistence needs 80 people with at least ten consecutive-day pairs.',
'PREEMPT-bind':'Require 150 pairs from 80 people in each selected contrast cell.',
'PARETO-anchor':'The four-record gain should reproduce 0.188058 to three decimal places.',
'PARETO-ceiling':'Even division gives 36 points on average. The feasible optimum bounds the room to improve.',
'PARETO-mediator':'The pre-offer reader must beat even division by two percent before testing a two percent gain over actual agreements.',
'PARETO-separate':'A lower confidence bound above .005 nats per target role supports transfer under the specified grouping.',
'PARETO-mediator-cal':'The control should pass at most 10 null panels and at least 160 high-reliability panels, with rising captured share.',
'ARROW-place-cal':'Every required route must be detected in 160 of 200 diaries, with at most 20 false calls per screen.',
'ARROW-tally':'Compare the count of intervals that exclude zero across 14 feelings, six cues and five traits with the same count after jointly shuffling trait scores. No directional prediction was registered.',
'CALLOUT-stack-cal':'Both increases in personal variation should be recovered more often at larger sizes and at least 160 times at doubling.',
'CALLOUT-stack':'The two diagonal gains may differ in either direction. The practical threshold is .005 nats per edit.',
'PARETO-separate-null':'Permuted mentions should pass the gain threshold in fewer than 21 panels.',
'CALLOUT-stack-null':'Mixing regime labels preserves personal history but removes its regime assignment.'}

def register(u,r):
    x=r['aggregate']
    key='W15-'+u
    rows=[]
    for label,v,unit in x['rows']:
        lo,hi=x.get('intervals',{}).get(label,('',''))
        rows.append(field(label,v,x.get('sizes',{}).get(label,''),lo,hi,unit=unit,
            kind='support' if r['scope']=='support' else 'descriptive' if r['scope']=='exposed' else 'control'))
    w.require(len(rows)==len({v['quantity'] for v in rows}),'Repeated label')
    dest=w.PUB/(u+'.json')
    save(dest,r)
    stream=io.StringIO()
    writer=csv.DictWriter(stream,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    (rr.OUT/(key+'.csv')).write_bytes(stream.getvalue().encode())
    title=x['question']
    basis={'replay':'The reconstruction agreed on the checked quantities.',
           'support':'These counts determine eligibility only.',
           'synthetic':'The registered control ran on the stated layout.',
           'exposed':'Previously inspected observations. The return keeps the protected tests together.'}[r['scope']]
    label='OPENED'
    warrant='DESCRIPTIVE ONLY'
    if x.get('gate')=='closed':
        basis='The required screen failed. Hold the dependent interpretation.'
        label='STALLED'
        warrant='INSTRUMENT FAILED'
    if u in REPLAYS and x['gate']=='closed':
        basis='Independent reconstruction differs from the original. Both records are retained and the comparison is held for diagnosis.'
        warrant='DESCRIPTIVE ONLY'
    if u=='PREEMPT-tempo' and not any('matched' in label for label,_,_ in x['rows']):
        basis='No matched control group reached eleven writers. Only the two unmatched descriptions can be released.'
    if u=='COOL-bind':
        basis='Only 84 exact prompted reverts by 78 owners qualified. Close COOL-reaccept.'
    if u=='ARROW-place-cal':
        basis='The general slope plant was recognized in only 3 of 200 diaries. The required minimum was 160. Withhold the observed route table.'
    if u=='PARETO-mediator' and not x['lead']['control']:
        basis='The pre-offer proposal did not clear the even-split control. The protected comparison is void.'
        warrant='VOID'
        label='STALLED'
    if u=='ARROW-tally':
        vals={k:v for k,v,_ in x['rows']}
        w.require(vals['Terms']==420 and vals['Observed outside zero']==sum(v for _,v,_ in x['rows'][6:]),'Interaction count')
        basis=(f"{vals['Observed outside zero']} of 420 intervals excluded zero. "
               f"{vals['At least observed']} of 200 joint shuffles reached at least that count. This is a descriptive comparison.")
    if u=='CALLOUT-stack':
        basis='The interval includes zero. The paired comparison cannot settle which regime predicts better.'
    return dict(week=15,question=title,short=' '.join(title.split()[:15]),record=dest.relative_to(REPO).as_posix(),
          prediction=PRED.get(u,'Independent reconstruction must preserve the denominator, sign and three-place estimates.' if u.startswith(('CHECK','R4-')) else 'The registered comparison is described on its eligible panel.'),
          source='[Registered design](../../design/stage-15/week15/SHEET_2026-12-21_B.md).',sample=x['sample'],method=x['method'],verdict='description',
          basis=basis+' Pursuit '+label+'. Warrant '+warrant+'.',limit=x['limit'],headline=x.get('headline',rows[0]['quantity']),status='Aggregate release',
          withheld='Only aggregates across the eligible contributors are released. Source records, text, grouping keys and fitted weights stay local.',
          **{'class':'P'})

def exchange(recs):
    if (NS/'manifest.json').exists():
        for name,z in read(NS/'manifest.json')['files'].items():
            w.require(filehash(NS/name)==z['sha256'],'Exchange changed')
        return
    NS.mkdir(parents=True,exist_ok=True)
    text=['# Week 15 opening exchange','',
          'The [binding reports](../../../../WEEK15_RETURN.md) describe source coverage. The game assigns priorities. The five sites record changes to text. Neither establishes intent.',
          '','G receives the achievable sum and the captured share by cutoff. T receives the marker denominators and edit gains. Later comparisons travel in the closing exchange. Neither reader owes a reply.']
    (NS/'INDEX.md').write_text('\n'.join(text)+'\n',encoding='utf8',newline='\n')
    def stream(peer,items):
        out=[]
        for u,keep,unit,pop in items:
            x=recs[u]['aggregate']
            for k,v,m in x['rows']:
                if k not in keep:continue
                j=dict(schema='NS1.2',id='W15-'+u+'-'+k.replace(' ','-'),revision=1,supersedes=None,consumer=u,
                   scope='exposed',status='description',population=pop,cutoff=unit,outcome=x['question'],
                   metric=k,unit=m,direction='descriptive',estimate=v,interval=x.get('intervals',{}).get(k),
                   n=x.get('sizes',{}).get(k),reason='Aggregate exchange',rival='See the registered comparison',
                   limit=x['limit'],action='No response required',report='../../../../r48/W15-'+u+'.md',
                   target=k,horizon='Observed source window',availability=unit,gain_sign='Rival loss minus personal loss, or proposed minus reference utility',
                   cost={'charged':True},to=peer,**{'from':'S'})
                out.append(json.dumps(j,ensure_ascii=False,allow_nan=False))
        w.require(out,'Empty exchange')
        (NS/('to-'+peer+'.jsonl')).write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    stream('G',[('PARETO-ceiling',[k+' sum' for k in ['Agreement','Even split','Nash','Proportional','Maximum sum']],'agreement','1005 agreed dialogues'),
         ('PARETO-mediator',[k+' captured' for k in ['4','6','8','10','pre-offer']],'public prefix','1005 agreed dialogues')])
    stream('T',[('CALLOUT-stack-bind',['Eligible with k=4 and m=5'],'nearest match within quarter and length band','five sites'),
        ('CALLOUT-menu-bind',['Menus','Complete pause and revision flags'],'five completed typed words before opening','CoAuthor menus'),
        ('CALLOUT-stack',[a+' to '+b+' gain' for a in ['routine','prompted'] for b in ['routine','prompted']],'four matched pairs, later posts only','111 eligible site editors')])
    files={p.name:dict(bytes=p.stat().st_size,sha256=filehash(p),lines=len(p.read_bytes().splitlines())) for p in NS.iterdir()}
    freeze(NS/'manifest.json',dict(schema='NS1.2',sender='S',release_class='P aggregates',seed=0,utc=now(),
        registration_commit=q.REG['head'],split='Week 15 first release',source=recs['BIND']['design_pins'],
        operators={k:v for r in recs.values() for k,v in r['operator_pins'].items()},files=files))

def closed(recs):
    z={}
    if 'COOL-bind' in recs and not recs['COOL-bind']['aggregate']['supported']:
        z['COOL-reaccept']='84 exact prompted reverts by 78 owners. Requires 150 and 80.'
    if 'ARROW-place-cal' in recs and recs['ARROW-place-cal']['aggregate']['gate']=='closed':
        z['ARROW-place']='General slope recovery 3/200, below 160/200.'
        z['CHECK15-place']='No observed route table after the failed calibration.'
    return z

def write(p,lines):
    p.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')

def branches(recs):
    z=closed(recs)
    a=recs['ARROW-lag-base']['aggregate']
    v=recs['ARROW-lag-cal']['aggregate']
    p=recs['PREEMPT-cal']['aggregate']
    w.require(a['usable']==0 and v['gate']=='closed' and p['gate']=='closed','Re-evaluate dependent contrasts')
    z['ARROW-lag']='Zero of four forward coefficients cleared five standard errors in 15,232 pairs. No lagged arrow to moderate. No planted size reached the sensitivity criterion.'
    z['CHECK15-lag']='Zero of three target estimates eligible for a second implementation.'
    z['PREEMPT-diary']='The largest plant was recovered in 21 of 200 diaries. At least 160 were required.'
    z['CHECK15-preempt']='Zero observed lead contrasts opened after the recovery screen.'
    for name in ('ARROW-lag','PREEMPT-diary'):
        for half in 'AB':z[name+'-half-'+half]='Zero eligible parent contrasts. A half-sample sign would bypass the failed screen.'
    return z

def protected(recs):
    def values(u):
        return {k:v for k,v,_ in recs[u]['aggregate']['rows']}
    med=recs['PARETO-mediator']['aggregate']['lead']
    stack=recs['CALLOUT-stack']['aggregate']
    lag=values('ARROW-lag-cal')
    pre=values('PREEMPT-cal')
    w.require(not med['control'] and med['gap']<0,'Mediator eligibility changed')
    rows=[]
    def show(v,b):
        return f'{v:.5f} [{b[0]:.5f}, {b[1]:.5f}]'
    rows.append(['Pre-offer mediator minus agreement',show(med['gap'],med['interval'])+' points',
        '0/200 null controls, 200/200 strong plants',1.,'Void. Even-split control failed.','Existing payoffs, new proposal','STALLED','VOID'])
    k='Diagonal difference'
    rows.append(['Prompted minus routine',show(values('CALLOUT-stack')[k],stack['intervals'][k])+' nats per edit',
        str(stack['tail'])+'/200 as low',(stack['tail']+1)/201,'Could not say','Existing histories, new comparison','OPENED','DESCRIPTIVE ONLY'])
    for trait,arrow in [('Extraversion','success and pride'),('Agreeableness','exclusion and loneliness'),('Neuroticism','anxiety')]:
        rows.append([trait+' and '+arrow,'Held at base screen',str(lag[trait+' LAG100'])+'/200 at full size',1.,
            'Could not say','Existing diary, new lag','STALLED','INSTRUMENT FAILED'])
    rows.append(['Preemption','Held at recovery screen',str(pre['Term 0.4 detected'])+'/200 at 0.4 SD',1.,'Could not say',
                 'Existing diary, new contrast','STALLED','INSTRUMENT FAILED'])
    # Holm step-down. Ineligible contrasts consume their places with p=1.
    adj=0.
    for j,row in enumerate(sorted(rows,key=lambda r:r[3])):
        p=row[3]
        alpha=.05/(len(rows)-j)
        adj=max(adj,min(1.,(len(rows)-j)*p))
        row[3]=f'{j+1}. {p:.5f} vs {alpha:.5f}, adjusted {adj:.5f}'
        w.require(adj>.05,'Review Holm decision')
    return ['','## Six protected contrasts','',
        'All six reuse inspected sources. Keep ineligible tests at one. Order the tails from smallest to largest and compare each to 0.05 divided by the number left. The first tail, 26/201, exceeds 0.05/6, so no test clears the family threshold. Later thresholds are printed for audit. The two observed comparisons have independent [bargaining](r48/W15-CHECK15-mediator.md) and [revision](r48/W15-CHECK15-stack.md) checks. A held comparison has no observed estimate or interval.',
        '', '| Test | Estimate [95% interval] | Bank | Holm step, tail and threshold | Reading | Exposure | Pursuit | Warrant |','|---|---|---|---|---|---|---|---|',
        *['| '+' | '.join(v)+' |' for v in rows],'',
        'The [lag screen](r48/W15-ARROW-lag-base.md) admitted none of four arrows. The [sensitivity map](r48/W15-ARROW-lag-cal.md) found no detectable size at this layout. It cannot identify a sufficient diary length from one observed layout. The [sixteen-cell table](r48/W15-PREEMPT-table.md) remains descriptive.']

def repairs():
    failed=[]
    for p in sorted(w.RAW.glob('*/FAILED.json')):
        t=read(p)
        u=t['unit']
        cost=read(p.parent/'COST.json')
        w.require(t['cost_sha256']==filehash(p.parent/'COST.json') and t['review']==read(p.parent/'RESERVATION.json')['review']['hash'],'Failed receipt')
        reasons={'CALLOUT-revert':'Use the site label in the owner key.','COOL-edits':'Use the site label in the owner key.',
            'ARROW-tally':'Pass the row axis by keyword to the questionnaire check.',
            'R4-PARAGON-overlap-centers-0057':(
                'Windows denied replacement of the progress file. All 128 saved worlds passed '
                'the input, index and checksum checks. Reuse them and compute the remaining 72.'),
            'CALLOUT-horizon':'Read 9,989 continuing decisions from the bind. The original constant was off by one.'}
        reason='Isolate the historical hash function from device settings. The profile check stopped the first attempt before analysis.' if '-half-' in u else reasons.get(u,'See operator review.')
        if u.startswith('R4-DYAD'):reason='The supervisor lacked its resource import after the child exited. Reconcile metered use under lock and run a new attempt.'
        if p.parent.name in ('R4-REPAIR-certainty-0056','R4-REPAIR-certainty-0057','R4-REPAIR-reactivation-0056'):
            reason=('Engineering. Pandas rejected a list of respondent IDs before fitting. '
                    'Pass an object array and verify first-seen order and repeated IDs before retrying with the same folds and seeds.')
        repair=w.RAW/(u+'-repair1')
        if w.completed(u):
            status='Complete'
        elif (repair/'FAILED.json').is_file():
            status='Held'
        elif (repair/'START.json').is_file() or (repair/'PROGRESS.json').is_file():
            status='Running'
        elif (repair/'RESERVATION.json').is_file():
            status='Queued'
        else:
            status='Held'
        charge=f"{cost['cpu_seconds']:.4f}"
        if cost.get('incident')=='outage-20261221':
            w.require(t.get('environmental') and cost.get('lower_bound') and not cost['native_exit_meter'],'Outage receipt')
            charge='≥ '+charge if cost['cpu_seconds'] else 'Unknown'
            reason=(f"Power interruption. Reuse {cost['checkpoint_count']} validated simulations. "
                    f"Quarantined {cost['quarantined']} zero-filled files.")
        failed.append(f"| {p.parent.name} | {charge} | {filehash(p)} | {reason} | {status} |")
    return ['','## Failed attempts and recoveries','',
        'Every failed attempt retains its own cost and terminal. A repair uses a separate review and directory.','',
        '| Attempt | CPU seconds | Terminal SHA-256 | Fix | Repair |','|---|---:|---|---|---|',*failed]

def interruption_note():
    rows=[read(p) for p in w.RAW.glob('*/COST.json')]
    rows=[z for z in rows if z.get('incident')=='outage-20261221']
    if not rows:return []
    retained=sum(z['checkpoint_count'] for z in rows)
    damaged=sum(z['quarantined'] for z in rows)
    known=sum(z['cpu_seconds'] for z in rows)
    w.require((len(rows),retained,damaged)==(5,434,12),'Check outage inventory')
    return ['','## December 21 power interruption','',
        'The last surviving worker update was at 13:31:35 Pacific. Windows restarted at 18:18:15. '
        'The exact shutdown time is unknown. All 130 completed runs passed receipt checks. '
        'The five interrupted attempts resumed under separate reviews at 18:30:49 to 18:30:53 Pacific. '
        'All 434 intact checkpoints matched the originals after transfer. Three zero-filled checkpoints '
        'were regenerated from the original inputs and seeds. Nine zero-filled progress files were also '
        'quarantined. The original files and interruption receipts remain local. These are continuations '
        'of the same five units. They add no comparisons.','',
        f'The interrupted workers had used at least {known:.4f} CPU seconds. Four retained a CPU sample. '
        'One retained none. No exit meter survived for these workers or their supervisors. '
        'The totals include the surviving lower bounds and separate charges for the new attempts. '
        'Power loss left the remaining CPU use unknown. The idle estimate counts the full interval '
        'from reboot through each new slot claim as potential idle time.']

def running_replays():
    states={}
    for folder in sorted((w.STATE/'blocks').iterdir()):
        if not (folder/'STATUS.json').is_file():continue
        status=read(folder/'STATUS.json')['states']
        for u,s in status.items():
            if u in REPLAYS:states[u]=s
    return states

def replay_lines(recs,active,ready):
    table=[]
    s=running_replays()
    for u in REPLAYS:
        if u in recs:
            state='Landed with this release'
            check='Matched' if recs[u]['aggregate']['gate']=='open' else 'Discrepancy held'
            proof=f'[{check}](r48/W15-{u}.md)'
        elif w.completed(u):
            state='Blocked'
            proof='Sounding Line · Completed after this snapshot. Validate and file with the next return.'
        elif s.get(u)=='running':
            active.append(u)
            state='Running'
            proof='Workstation · Independent refit'
        elif s.get(u)=='ready':
            ready.append(u)
            state='Runnable'
            proof='Workstation · Reviewed and waiting for a shared slot'
        else:
            state='Blocked'
            proof='Sounding Line · Independent source reconstruction and native qualification' if s.get(u) is None else 'Sounding Line · Reconcile '+s[u]
        table.append('| W15-'+u+' | '+state+' | '+proof+' |')
    return table

def slot_bound(periods,capacity):
    """Sum only ready-worker overlaps with unclaimed slots, in slot hours."""
    changes=[]
    for queued,claim,exit_time in periods:
        w.require(queued<=claim<=exit_time,'Noncausal slot timeline')
        changes.extend(((queued,1,0),(claim,-1,1),(exit_time,0,-1)))
    waiting=busy=seconds=0
    prev=None
    for stamp,queue_delta,busy_delta in sorted(changes):
        if prev is not None:
            seconds+=(stamp-prev)*min(waiting,max(0,capacity-busy))
        waiting+=queue_delta
        busy+=busy_delta
        prev=stamp
    return seconds/3600

def idle_bound(end):
    # Use the earliest review when a reservation migrated before starting.
    plans={}
    def instant(z):return datetime.fromisoformat(z['at']).timestamp()
    for path in sorted((w.STATE/'blocks').glob('*/PLAN.json')):
        plan=read(path)
        for item in plan['items']:
            plans.setdefault(item['attempt'],instant(plan))
    periods=[]
    for attempt,queued in plans.items():
        root=w.RAW/attempt
        reserv=root/'RESERVATION.json'
        if queued>end or not reserv.exists():continue
        start=root/'START.json' if read(reserv).get('edition')=='B' else reserv
        cost=root/'COST.json'
        claim=min(end,instant(read(start))) if start.exists() else end
        # For an interrupted lease, count possible idle time from boot, not
        # from the later manual settlement or an invented process exit.
        receipt=read(cost) if cost.exists() else {}
        finish=min(end,instant(receipt)) if receipt else end
        if receipt.get('incident')=='outage-20261221':
            finish=min(finish,datetime.fromisoformat(receipt['boot_utc']).timestamp())
        periods.append((queued,claim,finish))
    return slot_bound(periods,q.REG['max_workers'])

def roster(recs):
    stamp=now()
    end=datetime.fromisoformat(stamp).timestamp()
    closed_rows=branches(recs)
    r4=[r for r in csv.DictReader((w.DESIGN/'R4.csv').open(encoding='utf8')) if not r['prior_refit']]
    rs=[u for u in NAMED if u not in w.MAIN]
    ready=[]
    active=[]
    table=[]
    for u in NAMED:
        if u in recs:
            proof=f'[Report](r48/W15-{u}.md)'
            state='Landed with this release'
        elif u in closed_rows:
            state='Landed by closure'
            proof=closed_rows[u]
        elif any((p/'RESERVATION.json').exists() and not (p/'FAILED.json').exists() for p in (w.RAW/u,w.RAW/(u+'-repair1'))):
            active.append(u)
            state='Running'
            proof='Workstation. Native receipt pending.'
        else:
            parents=w.UNITS[u][-1]
            need=[v for v in parents if v not in recs]
            state='Blocked'
            if u in rs:
                proof='Sounding Line · Reserve order after the main work'
            elif need:
                proof='Sounding Line · Requires '+', '.join(need)
            elif not (Path(w.__file__).with_name('week15_'+w.UNITS[u][0]+'.py')).exists():
                proof='Sounding Line · Build and qualify the registered runner'
            else:
                proof='Sounding Line · Native admission and live capacity'
                ready.append(u)
                state='Runnable'
        table.append(f'| W15-{u} | {state} | {proof} |')
    main=sum(u in recs or u in closed_rows for u in w.MAIN)
    replay_table=replay_lines(recs,active,ready)
    alln=len(NAMED)+len(r4)
    total=len(recs)+len(closed_rows)
    dry_since=None
    if total==alln:
        from tools import week15_exchange as exchange_close
        previous=w.STATE/'CURRENT.json'
        prior=read(previous) if previous.is_file() else {}
        # The final reserve worker can finish before the filing process starts.
        dry_since=prior.get('dry_since') or max((rec['completed'] for rec in recs.values()),key=datetime.fromisoformat)
        manifest=exchange_close.OUT/'manifest.json'
        if manifest.is_file():dry_since=read(manifest)['utc']
        exchange_close.file_close(dry_since,tuple(NAMED)+tuple(REPLAYS),recs,closed_rows,REPLAYS,q.REG['head'])
    elapsed=(end-q.REG['start_epoch'])/3600
    cost,checks=q.usage()
    notices={}
    for p in w.RAW.glob('*/FORECAST.json'):
        r=read(p)
        notices[read(p.parent/'RESERVATION.json')['unit']]=f"Measured {r['cpu']:.1f} CPU seconds. This exceeded ten times the {r['forecast']:.1f} second projection. {r['reason']}"
    for v in (table,replay_table):
        for i,line in enumerate(v):
            unit=line.split('|')[1].strip().removeprefix('W15-')
            if unit in notices:v[i]=line[:-1]+' '+notices[unit]+' |'
    lines=['# Week 15 · Bargaining, marked choices and diary timing','',
       'Issue B · '+str(len(ready))+' qualified units waiting and '+str(len(active))+' active at the filing snapshot. '+('The ready list and reserve are empty as of '+dry_since+'.' if total==alln else 'Reserve work remains.'),
       '',f'{stamp} · [Registration](../design/stage-15/week15/SHEET_2026-12-21_B.md) · [Native charges](../../results/phase_2_4_stage_15/WEEK15/OPS_LOG.md) · [Opening exchange](NS1/S/dec21a/01-bind/INDEX.md)',
       '',f'**{main}/{len(w.MAIN)} main units ({100*main/len(w.MAIN):.1f}%)** with this release. Including {len(rs)} named reserve runs and {len(r4)} independent replays gives **{total}/{alln} ({100*total/alln:.1f}%)**. These counts include {len(closed_rows)} formal closures. Only a verified remote report counts as a published result.',
       '', '## Unit status','', '| Unit | State | Evidence or owner and next action |','|---|---|---|',*table,
       '', '### R4 independent replays','',
       'The [interval inventory](../design/stage-15/week15/R4.csv) identifies 143 Week 14 reports with an interval excluding zero. Fifteen had independent clock refits. Count-only checks leave the fitted comparison outstanding. Every remaining replay requires separate code. Keep discrepancies in the table until diagnosed.','',
       '| Unit | State | Owner and opening condition |','|---|---|---|']
    lines.extend(replay_table)
    lines+=protected(recs)
    lines+=['','## Bargaining ceiling','',
        'The 1,005 agreed games have an even-split reference of 36 points. The disagreement point is 5 per seat. The numbers are offline payoffs, with no evidence of acceptance. [Intervals and calculations](r48/W15-PARETO-ceiling.md).',
        '', '| Allocation | A | B | Sum | Product above disagreement | Frontier distance | Undominated share |','|---|---:|---:|---:|---:|---:|---:|']
    vals={k:v for k,v,_ in recs['PARETO-ceiling']['aggregate']['rows']}
    for name in ['Agreement','Even split','Nash','Proportional','Maximum sum']:
        lines.append('| '+name+' | '+' | '.join(f'{vals[name+" "+col]:.4f}' for col in ['role A','role B','sum','product','distance','undominated'])+' |')
    lines+=['','## Trait routes','',
      'The [constructed diary check](r48/W15-ARROW-place-cal.md) caught the planted general slope in only 3 of 200 worlds. The threshold was 160. The exposure, slope and level shares for all five traits remain unestimated.',
      '', '| Trait | Exposure | Slope | Level |','|---|---|---|---|']
    lines+=['| '+t+' | Held | Held | Held |' for t in ['Extraversion','Agreeableness','Neuroticism','Conscientiousness','Openness']]
    lines+=['','## Closed units','']+['- **'+k+'**. '+v for k,v in closed_rows.items()]
    lines+=['','## Capacity and next work','',
       f'T0 was 12:20:18 UTC on December 21. The first {len(recs)} completed runs took {elapsed:.2f} elapsed hours including implementation, or {len(recs)/elapsed:.1f} units per hour. Settled attempts and recorded overhead total {cost:.2f} CPU-seconds, including {checks:.2f} for checks and independent replays. Live workers are metered separately until exit. The [issue B registration](../design/stage-15/week15/REGISTRATION_B.md) sets no closing time, stop ladder or CPU ceiling. No GPU or other host is assigned.',
       '', 'The joint tally refits 70 models in each of 200 shuffles. The first three reserve tiers are settled. All 128 independent replays have passed their constructed checks. Their scope includes 70 simulated searches, bargaining, diary transfers, choice models, game histories and writing. A disagreement with the frozen table requires diagnosis even after the audit is filed.',
       '', 'The [external dependencies](../design/stage-15/week15/SHEET_2026-12-21_B.md#4-opens-when) remain separate from the registered roster. The five CPU workers share slots with other projects.',
       '', ('[Closing exchange](NS1/S/dec21a/02-close/INDEX.md) · The reserve is complete.' if dry_since else
            'File each protected contrast with its control and independent check. The closing exchange follows the last recorded disposition and the end of the ordered reserve.')]
    if 'ARROW-tally' in recs:
        lines.extend(['','The [joint trait tally](r48/W15-ARROW-tally.md) covers fourteen fitted tables and 200 joint shuffles. It is a description outside the six protected contrasts.'])
    incident=interruption_note()
    if incident:
        lines.extend(['','The power interruption left gaps in the CPU meters. Both totals are lower bounds. '
                     'See the [recovery record](../../results/phase_2_4_stage_15/WEEK15/OPS_LOG.md#december-21-power-interruption).'])
    write(RELEASE,lines)
    ops=['# Week 15 operating record','',stamp+' · Opening registration 12:20:18 UTC on December 21. Issue B supersedes the first registration, independently of Week 14. No time or CPU limit. The first 65 unstarted simulation checks moved under new reservations. The completed bindings and existing workers keep their original receipts. Queued reservations are separate from CPU starts. One thread per worker, maximum five under the live Gear 2 controls. No GPU.',
        '', '## Completed attempts','', '| Unit | Native completion UTC | CPU seconds | Review SHA-256 |','|---|---|---:|---|']
    for u,r in recs.items():
        ops.append(f"| {u} | {r['completed']} | {r['cost_cpu_seconds']:.4f} | {r['review_sha256']} |")
    ops+=incident+repairs()
    ops+=['','## Admission latency','',
        'Each entry starts at the native plan timestamp. The time for attempted admissions includes rechecking identity and pins. The conservative upper bound charges all pre-claim waiting, including capacity waits, as potential idle time.',
        '', '| Unit | Plan to claim, seconds |','|---|---:|']
    upper=0
    for block in sorted((w.STATE/'blocks').glob('*/PLAN.json')):
        plan=read(block)
        for item in plan['items']:
            p=w.RAW/item['attempt']/'RESERVATION.json'
            if not p.exists():continue
            if read(p).get('edition')=='B':
                if read(p)['block']!=block.parent.name:continue
                p=p.parent/'START.json'
                if not p.is_file():continue
            delta=(datetime.fromisoformat(read(p)['at'])-datetime.fromisoformat(plan['at'])).total_seconds()
            upper+=delta
            ops.append(f"| {item['attempt']} | {delta:.3f} |")
    idle=idle_bound(end)
    ops.extend(['',f'Plan-to-claim waiting sums to {upper/3600:.5f} hours across started attempts. The upper bound on eligible idle time is **{idle:.5f} slot hours**. Count each free slot only once while a reviewed worker waits. Include checks at launch, handover delays and possible peer or memory holds as potential faults. Exclude time when all five slots are claimed. No free slot was deliberately held for a wake. Time before qualification is build time. The interruption test preserved the valid checkpoint and rejected changed bytes.'])
    write(OPS,ops)
    atomic(w.STATE/'CURRENT.json',dict(at=stamp,ready=ready,running=active,verified_local=list(recs),closures=closed_rows,
        main=len(w.MAIN),main_resolved=main,total=alln,roster_dry=total==alln,dry_since=dry_since,r4=[r['week14'] for r in r4],pending_publication=True))
    print('Local',len(recs),'closed',len(closed_rows),'total',alln)

def build():
    recs={u:verify(u) for u in w.UNITS if w.completed(u)}
    for name,needed in [('PARETO-mediator','CHECK15-mediator'),('CALLOUT-stack','CHECK15-stack'),('PARETO-ceiling','CHECK15-ceiling'),('PARETO-separate','CHECK15-separate'),('ARROW-lag','CHECK15-lag'),('PREEMPT-diary','CHECK15-preempt')]:
        if name in recs:
            w.require(needed in recs and recs[needed]['aggregate']['gate']=='open','Independent check missing '+name)
    specs=read(rr.SPECS)
    for u,rec in recs.items():
        tag='W15-'+u
        if tag in specs:
            w.require(read(REPO/specs[tag]['record'])==rec,'Changed terminal')
        else:specs[tag]=register(u,rec)
    save(rr.SPECS,specs)
    rr.build()
    index.build()
    exchange(recs)
    roster(recs)

def confirm():
    head=git('ls-remote','origin','refs/heads/main').split()[0]
    w.require(head==git('rev-parse','HEAD')==git('rev-parse','origin/main'),'Remote head changed')
    status=read(w.STATE/'CURRENT.json')
    paths=[rr.SPECS,rr.DIGEST,RELEASE,*NS.glob('*'),OPS,w.PUB/'METHODS.md',w.SHEET,q.SHEET,w.DESIGN/'REGISTRATION_B.md',w.DESIGN/'R4.csv']
    if status['roster_dry']:
        from tools import week15_exchange as exchange_close
        payload=exchange_close.closing_bytes(status['dry_since'],status['closures'],q.REG['head'])
        for name,data in payload.items():
            path=exchange_close.OUT/name
            w.require(path.read_bytes()==data,'Closing exchange changed')
            paths.append(path)
    for u in status['verified_local']:
        p=w.PUB/(u+'.json')
        w.require(verify(u)==read(p),'Changed aggregate')
        paths.extend([p,rr.OUT/('W15-'+u+'.md'),rr.OUT/('W15-'+u+'.csv')])
    names=sorted(p.relative_to(REPO).as_posix() for p in paths)
    ids={l.split('\t')[1]:l.split()[2] for l in git('ls-tree','-r',head,'--',*names).splitlines()}
    hashes=git('hash-object',*names).splitlines()
    w.require(len(hashes)==len(names) and all(ids.get(f)==v for f,v in zip(names,hashes)),'Publication byte mismatch')
    freeze(w.STATE/'published'/(head+'.json'),dict(commit=head,files=ids,units=status['verified_local']))
    atomic(w.STATE/'CURRENT.json',dict(status,publication=head,pending_publication=False))
    print(head,len(status['verified_local']),'verified reports',len(names),'files')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--confirm',action='store_true')
    try:
        if p.parse_args().confirm:confirm()
        else:build()
    finally:
        freeze(w.STATE/'overhead'/f'{time.time_ns()}.json',dict(check=True,kind='filing',at=now(),cpu_seconds=time.process_time()))
