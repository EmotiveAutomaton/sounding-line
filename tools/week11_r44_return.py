"""Week 11 first and current Round 44 inventories. Count each distinct unit once."""
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(ROOT))
from runners.stage14.common import read,filehash
from runners.drive.cards import week11_income_gear as g
from tools import week11_reports as r, week11_queue as q, week11_block as b, r48_reports as rr
import codex_watch as watch


def summary(unit):
    return read(g.ROOT/unit/'execute_SUMMARY.json')


def names():
    main=[]
    def add(prefix,line):
        main.extend(prefix+'-'+suffix for suffix in line.split())
    add('U10','qualify clock')
    add('U11','bind bind-0056 cal-E cal-N-anxious cal-A cal-C cal-N-anxious-0056 E N-anxious N-bad A C N-anxious-0056 N-bad-0056')
    for suffix in ['','-0056']:
        for name in summary('U11-bind'+suffix)['cells']['outcomes']:
            main.append('U11-table'+suffix+'-'+name.replace('_','-'))
    add('U11-facets','Extraversion Agreeableness Conscientiousness Neuroticism Openness')
    add('U11','levels replay halves band')
    add('U31','bind cal-belonging cal-competence cal-body belonging competence body doubt instruments table-activity table-company table-cross year-2010 year-2012 year-2013 year-2021 null-belonging null-competence null-body grid replay')
    add('U21','bind cal-work cal-home work home rank-work rank-home 0056-work 0056-home table-work table-home replay')
    add('U13','build cal table')
    add('U24c','0057 0056')
    add('U12','clock build cal c')
    add('U27','bind build cal')
    add('U32','bind')
    add('U14b','bind')
    add('U28','before after mirror')
    add('UBST','bind')
    for item in sorted(summary('TAUD-class')['rows'],key=lambda x:x['day']):
        path=rr.OUT/('W11-TAUD-'+item['study']+'.md')
        if path.exists() and '**Verdict — could not say.' in path.read_text(encoding='utf8'):
            main.append('UNUL-'+item['study'])
    conditional={'U12-a':'U12-cal','U12-b':'U12-cal','U13-0057':'U13-cal','U13-0056':'U13-cal',
                 'U14b-cal':'U14b-bind','U27-0057':'U27-cal','U27-0056':'U27-cal',
                 'U27-prompts':'U27-cal','U32-needs':'U32-bind'}
    conditional.update({'UBST-'+k:'UBST-bind' for k in 'stim2 stim3 run2 run3 match2 match3 log'.split()})
    if len(set(main))!=159 or len(conditional)!=16 or set(main)&set(conditional):
        raise ValueError(Counter(u.split('-')[0] for u in main))
    return main,conditional


def ready_history(now,folder):
    changes=defaultdict(list)
    for review in (q.STATE/'reviews').glob('U*.json'):
        m=read(review)
        dates=[datetime.fromtimestamp(review.stat().st_mtime,timezone.utc)]
        deps=[g.ROOT/k/'COMPLETE.json' for k in m['requires']]
        if not all(d.exists() for d in deps):
            continue
        dates.extend(datetime.fromisoformat(read(p)['at']) for p in deps)
        u=m['unit']
        if (q.STATE/'reviews'/(u+'-stream.json')).is_file():
            continue
        stop=next((datetime.fromisoformat(read(p)['at']) for p in
                   [g.ROOT/u/'RESERVATION.json',folder/(u+'.hold.json')] if p.exists()),None)
        start=max(dates)
        changes[min(start,stop) if stop else start].append((u,True))
        if stop:
            changes[stop].append((u,False))
    ready=set()
    since=now
    for moment,events in sorted(changes.items()):
        if moment>now:
            continue
        had=bool(ready)
        for name,opening in events:
            (ready.add if opening else ready.discard)(name)
        if had!=bool(ready):
            since=moment
    return sorted(ready),since


def render():
    main,branches=names()
    snap=b.snapshot()
    active=read(q.STATE/'active.json')['block']
    local_gear=1 if (q.STATE/'LOCAL_GEAR1.json').is_file() else 2
    folder=q.STATE/('block-'+str(active))
    plan=read(folder/'plan.json')
    now=datetime.now(timezone.utc)
    ready,since=ready_history(now,folder)
    prepared=q.STATE/f'prepared-block-{active+1}.json'
    waiting=[]
    if prepared.is_file() and not any(not i['filler'] for i in plan['units']):
        following=read(prepared)
        if following['block']!=active+1:
            raise ValueError('Wrong successor')
        q.validate(following)
        waiting=[item['unit'] for item in following['units']]
    admission=defaultdict(list)
    for unit in ready:
        admission[q.headroom(read(q.STATE/'reviews'/(unit+'.json'))) or 'awaiting dispatcher'].append(unit)
    room=g.resource_snapshot()
    leases=len(g.resources.lease_paths())
    published=read(q.STATE/'PUBLISHED.json')['reports']
    old=read(q.PUBLIC/'CURRENT.json')
    state=read(folder/'local-status.json')['states']
    opened=['U14b-cal'] if summary('U14b-bind')['decision']=='fields bound' else []
    closed={}
    for parent in ('U13-cal','U12-cal','U27-cal'):
        if not (g.ROOT/parent/'COMPLETE.json').exists():
            continue
        response=summary(parent)
        if parent=='U13-cal':
            decisions={'U13-'+k:z['eligible'] for k,z in response['cells'].items()}
        elif parent=='U12-cal':
            decisions={'U12-a':bool(response['selected']),'U12-b':response['gates']['repair']['eligible']}
        else:
            decisions={'U27-'+k:any(v['eligible'] for v in z.values()) for k,z in response['cells'].items()}
            decisions['U27-prompts']=decisions['U27-0057']
        for name,passed in decisions.items():
            if passed:
                opened.append(name)
            else:
                closed[name]=parent
    included=set(main+opened)
    attempts={u:u+suffix for u in main for suffix in ('-repair1','-stream')
              if u.startswith('UNUL-') and (q.STATE/'reviews'/(u+suffix+'.json')).is_file()}
    if (q.STATE/'reviews/U11-replay-repair1.json').is_file():
        attempts['U11-replay']='U11-replay-repair1'
    rows=[]
    for u in main+list(branches):
        f=rr.OUT/('W11-'+u+'.md')
        actual=attempts.get(u,u)
        raw=g.ROOT/actual
        cal='-cal' in u
        minutes='unmeasured' if cal else '—'
        if (raw/'COMPLETE.json').exists():
            if f.is_file() and published.get(u)==filehash(f):
                st,why='landed','[Verified report](r48/'+f.name+')'
            else:
                st,why='blocked','Sounding Line · complete locally, awaiting publication verification'
            if cal:
                z=summary(u)
                minutes=('%.2f'%z['minutes'] if 'minutes' in z else
                         'void' if z['decision']=='void' else '%.2f'%((datetime.fromisoformat(read(raw/'COMPLETE.json')['at'])-datetime.fromisoformat(read(raw/'RESERVATION.json')['at'])).total_seconds()/60))
        elif (raw/'FAILED.json').exists() or (raw/'PAUSED.json').exists():
            st,why='blocked','Sounding Line · reconcile the stopped attempt'
        elif state.get(actual) in ('running','starting') and (raw/'RESERVATION.json').exists() and q.is_same_live_process(read(raw/'RESERVATION.json')['native']):
            st,why='running','Workstation CPU, Block '+str(active)
        elif actual in ready:
            st,why='runnable','Workstation · qualified, awaiting admission'
            if actual in waiting:
                why=f'Workstation · qualified for Block {active+1}, start at first eligible slot'
        elif u in branches and u not in opened:
            st='blocked'
            if u in closed:
                why='Sounding Line · closed at '+closed[u]+', control or sensitivity requirement unmet'
            elif u.startswith('UBST-'):
                why='Archive · closed at binding, figures 2 and 3 unavailable'
            elif u=='U32-needs':
                why='Archive · closed at binding, no joint public roster'
            else:
                why='Sounding Line · conditional on '+branches[u]
        else:
            st='blocked'
            review=q.STATE/'reviews'/(actual+'.json')
            why='Sounding Line · '
            if review.is_file():
                needs=[k for k in read(review)['requires'] if not q.successful(k)]
                why+=('awaiting '+', '.join(needs)) if needs else 'admission check'
            elif u.startswith('UNUL-'):
                why+='source-specific null in oldest-first order'
            elif u=='U31-grid':
                why='Sounding Line · prepare threshold and omission checks. Archive lacks documented diary days for the weekend split.'
            else:
                why+='implementation and native qualification in sheet order'
        rows.append(dict(unit=u,state=st,evidence=why,minutes=minutes,included=u in included))
    filed=sum(e['state']=='landed' and e['included'] for e in rows)
    done=sum((g.ROOT/attempts.get(u,u)/'COMPLETE.json').is_file() for u in included)
    first='The ready list has been '+('nonempty' if ready else 'empty')+' since '+since.strftime('%Y-%m-%d %H:%M UTC')+'.'
    transcript=read(q.PUBLIC/'U10-qualify.json')['aggregate']['transcript']
    lines=[first,'','# Week 11 · Round 44 · Block '+str(active),'',now.strftime('Measured %Y-%m-%d %H:%M UTC.')+
           ' December 15 sheet and addendum only. '+str(filed)+' of '+str(len(included))+' units filed ('+f'{100*filed/len(included):.1f}%). '+
           str(done)+' have finished locally, including filed units. The base list has 159 units including the mirror. Of 16 conditional units, '+str(len(opened))+' opened ('+', '.join(opened)+'). The others stay outside the denominator.',
           '', f'The workstation runs in Gear {local_gear}. Spark stays in Gear 2. The December 15 work is local CPU only. No sealed or paid call was made. The December 9 and 12 work remains under its prior terms. [Prior inventory](WEEK11_R43_AT_R44_OPEN.md).',
           '', 'The prompt numbers cannot order this diary. Ordering by answer time reproduced the previous unrestricted adjacent-pair count. Every sequence uses that clock. The archive confirmed that the held materials lack the two experiment figures and proof that one survey asked all required questions in the same interview.',
           '', 'Block 102 includes the 14 verified opening starts and its first null. The metered opening studies started as each review cleared, before the combined plan was pinned. The queue readers recognized the receipts without rerunning them.',
           '', ('[U12 calibration](r48/W11-U12-cal.md) tested both forms against the bad patch and the other controls. Neither form qualified. The repair test also stayed closed. The separate one-step forecast is descriptive.' if {'U12-a','U12-b'} <= closed.keys() else 'The U12 pilot includes the fifth cell. The learning comparison requires twenty diaries per cell and the ordered two-form rule.'),
           '', 'The ready list counts reviewed work with completed prerequisites, excluding running studies. '+str(len(ready))+' ready, including '+str(len(admission.get('memory',[])))+' held by the shared memory reserve. Later rows enter in sheet order. Calibration times below are measured minutes. A dash marks other units. A void calibration stopped at the baseline screen before a simulation could be timed.',
           '', '## Source pins','']
    if all((q.PUBLIC/(u+'.json')).exists() for u in ('U31-grid','UNUL-SL-SP1','UNUL-SL-SP2')):
        lines[-2:-2]=['The [time-use grid](r48/W11-U31-grid.md) covers 18 instrument checks. The four-year release lacks a documented diary day for the weekday comparison. Missing or ambiguous respondent codes prevented full-sample controls for [SP1](r48/W11-UNUL-SL-SP1.md) and [SP2](r48/W11-UNUL-SL-SP2.md). The SP2 subset is descriptive.', '']
    audit_order=[u for u in main if u.startswith('UNUL-')]
    looks={}
    for size in (20,50):
        group=audit_order[:size]
        if len(group)!=size or not all((q.PUBLIC/(u+'.json')).exists() for u in group):
            break
        crossed=3*sum(read(q.PUBLIC/(u+'.json'))['aggregate']['decision']=='gone' for u in group)>size
        looks[str(size)]=crossed
        lines[-2:-2]=[f'The first {size} historical controls '+('crossed' if crossed else 'did not cross')+
                     ' the threshold for moving the remaining controls ahead of unstarted rows. This check sets queue priority only.', '']
    if active>=126:
        lines[-2:-2]=['**Historical checks.** All 56 have passed qualification. The LB1 retry keeps the '
                      'original sample and records missing intervals as inconclusive. WLG1 reads the same '
                      'input in smaller pieces. In Block 125 the shared lock timed out after both workers '
                      'exited successfully. We checked the source hashes, receipts, outputs and measured '
                      'CPU charges before settling them. Nine other jobs reached the lock before reserving '
                      'a slot. Block 126 retained their original reviews.','']
    if active>=127:
        lines[-2:-2]=['Block 127 retained the SET2 worker and repeated OWN1 with the visitor adapter '
                      'included in its code hashes. Both OWN1 passes share the original allowance and '
                      'count once. The ready list briefly reopened for the replay.','']
    if done==len(included) and not ready:
        lines[-2:-2]=[f'All {len(audit_order)} historical checks and {done-len(audit_order)} other eligible units '
                      'have finished locally. The [last phone-game check](r48/W11-UNUL-W9-SET2-phone-recovered-FM.md) '
                      'uses the original returning players. Those with at least four plays are a subset. '
                      'The Week 11 closing table remains due December 19 at 04:00 UTC.','']
    if active>=119:
        lines[-2:-2]=['**Scheduling correction.** IN11 was ready at 04:28 UTC on December 16. '
                      'Block 119 opened at 08:42 UTC and IN11 reserved a slot at 08:43 UTC. '
                      'The 4.25-hour delay came from treating a wake deadline as a start gate. '
                      'Successors now advance as soon as admission permits.','']
    if waiting and any(u in waiting for u in ready) and all(q.successful(i['unit']) for i in plan['units']):
        delay=(now-since).total_seconds()/3600
        lines[-2:-2]=[f'Block {active} is exhausted. Open the qualified Block {active+1} immediately '
                      f'if admission permits. A unit has been ready for {delay:.3f} hours.','']
    for path,sha in g.ROUND44_PINS.items():
        if filehash(path)!=sha:
            raise ValueError(path)
        lines.append('- ['+path.name+'](../design/stage-15/week11/'+path.name+') · '+sha)
    lines+=['','## Qualification on constructed data','', '~~~text']
    for k in ('selftests','all','calls'):
        lines+=transcript[k]
    lines+=['~~~','','## Unit inventory','','| Unit | State | Calibration minutes | Evidence or owner |','|---|---|---:|---|']
    for item in rows:
        if item['unit']=='U12-a':
            lines+=['','## Conditional units','','| Unit | State | Calibration minutes | Evidence or owner |','|---|---|---:|---|']
        lines.append('| {unit} | {state} | {minutes} | {evidence} |'.format(**item))
    if 'U11-replay' in attempts:
        lines+=['','The first U11 replay stopped during indexing before fitting. It used 2.15625 CPU-seconds. The corrected attempt uses positional indices and the same rows and model. Both attempts count once.']
    lines+=['','## External dependencies and scope','','These seven lines carry no execution time in the current package.','',
            '| Line | State | Owner and condition |','|---|---|---|',
            '| Public needs panel | Blocked | Archive · documentation that all required measures came from one interview |',
            '| Learning beyond the diary | Blocked | Archive · a personal forecast paired with the eventual outcome. The held game gives the displayed loss and its realization only. |',
            '| Co-writing comparison | Blocked | Curator and engine reader · authorization for both projects and a reading of the sessions |',
            '| Recreation beyond the binding | Blocked | Archive · original figures or decoded stimuli for Experiments 2 and 3 |',
            '| First meetings, empirical comparison | Blocked | Outside the commission, which covers only the binding and simulation |',
            '| December 9 and 12 carryovers | Blocked where unresolved | [Prior inventory and owners](WEEK11_R43_AT_R44_OPEN.md) |',
            '| Friendship form, daily-stress agreement and hormone data | Blocked | Curator · outside this repository’s authority |',
            '', '[Scope and conditions](../design/stage-15/week11/SHEET_2026-12-15.md#4-opens-when). The closing table remains due December 19 at 04:00 UTC.','']
    prior=q.RETURN.with_name('WEEK11_R43_AT_R44_OPEN.md')
    if not prior.exists():
        prior.write_bytes(q.RETURN.read_bytes())
    supplement={}
    if active>=128:
        from tools.week11_interrupt import inventory
        extra,supplement=inventory(ready,published)
        lines[6:6]=['',*extra]
    if active>=135:
        from tools.week11_ih_reports import inventory as ih_inventory
        ih_lines,ih_state=ih_inventory(ready,published)
        lines[6:6]=['',*ih_lines]
        supplement.update(ih_state)
    if active>=139:
        from tools.week11_ij_inventory import inventory as current_inventory
        current_lines,current_state=current_inventory(ready,published)
        lines[6:6]=['',*current_lines]
        supplement.update(current_state)
        if active>=151:
            from tools.week11_ij_reports import EXTRA
            fresh=[]
            detail=['## Additional checks of the AQ14 cutoffs','',
                    'These simulations use new draws and keep the original cutoffs. Neither changes the sheet denominator or a study reading. [Design](../design/stage-15/week11/AQ14_FRESH_NULLS.md).','',
                    '| Unit | Parent | State | CPU seconds |','|---|---|---|---:|']
            for tag in EXTRA:
                report=q.RETURN.parent/'r48'/('W11-'+tag+'.md')
                item=q.PUBLIC/(tag+'.json')
                done_here=q.successful('U10-'+tag) and item.exists() and report.exists()
                state='landed' if done_here and published.get(tag)==filehash(report) else 'complete locally' if done_here else 'awaiting report'
                cost=read(item)['cost_cpu_seconds'] if done_here else None
                parent='AQ13-cal-0056' if tag.startswith('AQ13-') else 'AQ7-cal'
                link=f'[{tag}](r48/{report.name})' if done_here else tag
                detail.append(f'| {link} | {parent} | {state} | '+(f'{cost:.2f}' if done_here else 'Pending')+' |')
                fresh.append(dict(unit=tag,parent=parent,state=state,cpu_seconds=cost))
            supplement['ij_fresh']=fresh
            if all(item['cpu_seconds'] is not None for item in fresh):
                checks={item['unit']:read(q.PUBLIC/(item['unit']+'.json'))['aggregate']['cells'] for item in fresh}
                diary,game=checks['AQ13-extra-nulls'],checks['AQ7-extra-nulls']
                detail+=['', f"Of {diary['draws']} simulated diaries, {diary['anger']} crossed the anger cutoff and {diary['joint']} crossed the joint cutoff before interval checks. Of {game['draws']} simulated games, {game['hits']} passed the full rule. Each condition had 20 draws, so these checks cannot rule out rare errors. Neither control required a higher allowance. Reopen this branch if a new mechanism or an independent source changes the calibration question."]
            position=7+len(current_lines)
            lines[position:position]=['',*detail,'']
        lines+=['','## AQ14 · Tally','']
        if (q.PUBLIC/'AQ14-tally.json').exists():
            from tools.week11_ij_reports import tally_text
            data=read(q.PUBLIC/'AQ14-tally.json')
            assert filehash(q.RETURN.with_name('WEEK11_AQ14.md'))==data['table_sha256']
            supplement['ij_tally']={k:v for k,v in data['aggregate']['cells'].items() if k!='readings'}
            lines+=['[All readings and calibration limits](WEEK11_AQ14.md) · [Tally report](r48/W11-AQ14-tally.md)','',
                    tally_text(supplement['ij_tally']),'','The studies share people and diaries. Comparing the totals does not test either account.','']
        else:
            lines+=['The tally waits for all preceding readings and support decisions. No comparison of accounts is available yet.','']
    text='\n'.join(lines)
    q.RETURN.write_text(text,encoding='utf8',newline='\n')
    old.update(as_of=now.isoformat(),block=active,rows=g.ROW_LIMITS,host_gears={'workstation':local_gear,'Spark':2},
               settled_cpu_seconds=sum(snap['charged_cpu_seconds_by_row'].values()),ready_attempts=ready,
               ready_units=[u.removesuffix('-stream').removesuffix('-repair1') for u in ready],
               ready_state_since=since.isoformat(),roster_dry=not ready,roster_dry_at=None if ready else since.isoformat(),
               admission=dict(active_reservations=leases,limits=admission,resources={k:v for k,v in room.items() if 'GiB' in k}),
               idle_slot_hours=round((snap['nominal_slot_minutes_since_open']-snap['week11_slot_minutes_since_open'])/60,2),
               next_block_deadline=plan['deadline'],next_owner_deadline=datetime.fromtimestamp(watch.status()['wake_plan']['due'],timezone.utc).isoformat(),
               round44_pins={p.name:h for p,h in g.ROUND44_PINS.items()},round44_units=rows,
               round44_priority_checks=looks,round44_progress=dict(filed=filed,completed=done,eligible=len(included)))
    old.update(supplement)
    r.save(q.PUBLIC/'CURRENT.json',old)
    print(first,old['round44_progress'],Counter(e['state'] for e in rows),old['next_owner_deadline'])


if __name__=='__main__':
    render()
