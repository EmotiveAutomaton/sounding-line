"""Round 43 status, including conditional and closed units and archive dependencies."""
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from runners.stage14.common import read, filehash
from runners.drive.cards import week11_income_gear as gear
from tools import week11_reports as base, week11_queue as queue

STATE=base.STATE
RAW=base.RAW
REPAIRS={'T21-bind','T31-bind','T42-bind','T43-bind','T91-bind','TAUD-S15-W6-WLG1-20261121'}
FAMILIES=[
 ('T20','T20-qualify'),
 ('T21','T21-bind T21-cal-0057 T21-cal-0056 T21-0057 T21-0056 T21-strata-0057 T21-feelings-list-0057 T21-feelings-list-0056 T21-feelings-0057 T21-feelings-0056'),
 ('T31','T31-bind T31-cal T31-stress T31-care-child T31-care-adult T31-v2 T31-who'),
 ('T42','T42-bind T42-cal T42-0057 T42-grain'),
 ('T23','T23-lattice-bind T23-facets-bind T23-drift-0057 T23-drift-0056 T23-dial-0057'),
 ('T81','T81-bind-0056 T81-cal-0057 T81-0057 T81-feelings-0057 T81-0056'),
 ('T51','T51-bind T51-forms-cal T51-kernel T51-forms'),
 ('T71–T75','T71-bind T72-cal T72 T73-cal T73 T74 T75'),
 ('T52','T52-list'),
 ('T91','T91-bind T91-cal-0057 T91-cal-0056 T91-rank-0057 T91-rank-0056 T91-cond-0057'),
 ('T22','T22-0057 T22-0056'),('T43','T43-bind'),('T92','T92-export T92-meter'),('TAUD','TAUD-class')]
EXTERNAL={
 'T32':'Archive. A held source must contain both future thinking and meaning for the same respondent.',
 'T33':'Archive. Identify the two diaries carrying a separately scored meaning report.',
 'R4 laughter types':'Closed at source binding. The available annotations mark speakers and boundaries, without a laughter-type label.',
 'Gated editing corpus (61,504 edits)':'ToMpathy. The longer local source-specific reader pass follows its listed jobs.',
 'Co-writing pause and rejection markers':'Archive. The marker definitions and a pleasantness word list are missing.',
 'Question-site persistence':'Archive. The held parse lacks reputation, acceptance and view counts.',
 'Settling-point simulations':'Theory and Research / curator. The proposed worlds require a simulation-repository sheet.',
 'STR2 second diary, KIN1, 2.1, 3.2, SHP5, SAD1b, NKY1b, WWR1 and FAD3':'The archive, providers and curator retain the individual source and admission dependencies named in the Round 42 roster.'}


def t(s):return datetime.fromisoformat(s)


def summary(u):
    p=RAW/(u+'-repair1' if u in REPAIRS else u)/'execute_SUMMARY.json'
    return read(p) if p.is_file() else {}


def queue_history(asof,folder):
    # A reviewed, unstarted unit becomes ready at its last dependency. A
    # working job is already served and is not itself evidence of a ready list.
    changes=defaultdict(list)
    reviews=STATE/'reviews'
    listed_local={i['unit'] for i in read(folder/'plan.json')['units'] if i['lane']=='local'}
    paths=set(reviews.glob('T*.json')) | {reviews/(u+'.json') for u in listed_local}
    for p in paths:
        q=read(p)
        if q['card'] not in gear.TOPUP_CARDS and q['unit'] not in listed_local:continue
        u=q['unit'];points=[datetime.fromtimestamp(p.stat().st_mtime,timezone.utc)]
        if not all((RAW/k/'COMPLETE.json').is_file() for k in q['requires']):continue
        points.extend(t(read(RAW/k/'COMPLETE.json')['at']) for k in q['requires'])
        start=max(points);stop=None
        res=RAW/u/'RESERVATION.json'
        if res.is_file():stop=t(read(res)['at'])
        hold=folder/(u+'.hold.json')
        if hold.is_file():
            end=t(read(hold)['at'])
            stop=min(stop,end) if stop else end
        # A replay of an already-qualified review may refresh filesystem time.
        # Immutable native admission is evidence it could start by that time.
        if stop and stop<start:start=stop
        changes[start].append((u,1))
        if stop:changes[stop].append((u,-1))
    ready=set();since=t('2026-12-12T10:42:00+00:00')
    for instant,items in sorted(changes.items()):
        if instant>asof:break
        previous=bool(ready)
        for u,delta in sorted(items,key=lambda x:-x[1]):
            if delta==1:ready.add(u)
            else:ready.discard(u)
        if bool(ready)!=previous:since=instant
    return sorted(ready),since


def roster(asof,plan,published):
    folder=STATE/('block-'+str(plan['block']))
    items={i['unit']:i for i in plan['units']}
    ready,since=queue_history(asof,folder)
    def filed(u):
        path=base.ROOT/'docs/exchange/r48'/('W11-'+u+'.md')
        return path.is_file() and published.get(u)==filehash(path)
    def source_link(u):
        return '[W11-'+u+'](r48/W11-'+u+'.md)'
    def closure(parent,why):
        if filed(parent):return 'landed',why+' '+source_link(parent)
        return 'blocked','Sounding Line filing. '+why+' The binding or parent report awaits remote verification.'
    def status(u):
        if filed(u):return 'landed',source_link(u)
        actual='T81-feelings-0057-order1' if u=='T81-feelings-0057' else (u+'-repair1' if u in REPAIRS else u)
        if u in ('TAUD-S15-W6-LD3-0057-20261120','TAUD-S15-W6-LB1-0060-20261120','TAUD-S15-W7-LGH3-ICSI-CONTEXT') and (STATE/'reviews'/(u+'-repair1.json')).is_file():actual=u+'-repair1'
        if u=='TAUD-SL-B2' and (STATE/'reviews/TAUD-SL-B2-reader1.json').is_file():
            actual='TAUD-SL-B2-reader1'
        if u=='TAUD-CRV1-pitch' and (STATE/'reviews'/(u+'-bind.json')).is_file():
            actual=u+'-bind'
        if u in ('TAUD-GAT1','TAUD-CRV1-timing','TAUD-S15-W8-GAT3-DN','TAUD-W9-SPD1-keyed','TAUD-W10-LEK1-game') and (STATE/'reviews'/(u+'-bind-fit.json')).is_file():
            actual=u+'-bind-fit'
        if u=='TAUD-W10-OWN1-all-heldback-b2' and (STATE/'reviews'/(u+'-bind-positions.json')).is_file() and not (STATE/'reviews'/(u+'.json')).is_file():
            actual=u+'-bind-positions'
            if (RAW/actual/'COMPLETE.json').is_file():
                return 'blocked','Sounding Line. The held-back choice keys are bound to encounter position and session counts. The adjusted refit awaits qualification.'
        if u=='TAUD-S15-W8-ACC1-R48' and (STATE/'reviews'/(u+'-bind-shuffles.json')).is_file():
            shuffle=u+'-bind-shuffles'
            if not (RAW/shuffle/'COMPLETE.json').is_file():
                actual=shuffle
            elif not (STATE/'reviews'/(u+'.json')).is_file():
                return 'blocked','Sounding Line. The 200 within-player shuffles are complete. The source-sized no-acceleration simulation is still required.'
        if u.startswith('T52-') and u[-4:].isdigit():
            prefix,source=u.rsplit('-',1)
            retry=prefix+'-calendar1-'+source
            if (STATE/'reviews'/(retry+'.json')).is_file():actual=retry
        if (RAW/actual/'COMPLETE.json').is_file():
            return 'blocked','Sounding Line filing. Native completion verified. '+(source_link(u) if (base.ROOT/'docs/exchange/r48'/('W11-'+u+'.md')).exists() else 'Report in preparation.')
        if actual in items:
            state=queue.lifecycle(items[actual],folder)
            if state in ('running','starting'):return 'running','Counted local worker in Block '+str(plan['block'])+'.'
            if state in ('failed','held','orphan','paused'):return 'blocked','Sounding Line recovery. '+state+' on the active plan.'
        if actual in ready:return 'runnable','Reviewed local source and fixture. Awaits dispatch under the shared resource floors.'
        review=STATE/'reviews'/(actual+'.json')
        if review.is_file():
            dep=[d for d in read(review)['requires'] if not (RAW/d/'COMPLETE.json').is_file()]
            return 'blocked','Sounding Line. Required native completion: '+', '.join(dep)+'.' if dep else 'Sounding Line. Inspect the native attempt or its held disposition.'
        if u=='T92-meter':return 'blocked','ToMpathy verified the 616-event blind input. G62 awaits an available workstation GPU run. Its keyed eight-field return opens the meter.'
        if u=='T51-kernel':return 'blocked','Archive. Only the original first study is verified. A second ordered roster is required.'
        if u=='TAUD-CRV1-pitch':
            return 'blocked',('Sounding Line binding. The protocol fixes infant speech second and adult speech fourth. '
                              'The archive confirmed the absence of actual take order, full session duration and take count.')
        if u=='TAUD-S15-W8-LKG2-R48':
            return 'blocked',('Only the pooled standing gap was released. The archive found neither the score-deal '
                              'table nor the within-person comparison (DC-20261214-TAUD-LKG2). A newly released '
                              'aggregate would reopen this row. The top-up has no sealed call.')
        if u=='TAUD-SL-CA5':return 'blocked','Sounding Line source intake. The original local run retained group summaries and item-wise deals. The whole-profile audit needs already-adjusted, paired half-profiles. The top-up permits gender data only in T75.'
        if u=='T51-forms':
            if summary('T51-forms-cal').get('opens') is False:return closure('T51-forms-cal','Both sets of twenty planted worlds lacked paired plays.')
            return 'blocked','Sounding Line. Each planted form must be recovered in at least 16 of 20 worlds by T51-forms-cal.'
        if u=='T81-0056':return closure('T81-bind-0056','The baseline lacks the required Extraversion and Agreeableness pair.')
        if u.startswith('T23-') and u[-4:] in ('0039','0064','0072','0060','0062'):
            return closure('T23-lattice-bind',summary('T23-lattice-bind')['cells'][u[-4:]]['decision'])
        if u.startswith('T81-feelings'):return 'blocked','Sounding Line. Requires the trait calibration and surviving T21 feelings panels.'
        if u.startswith('T21-cal-') and u not in ('T21-cal-0057','T21-cal-0056'):
            return 'blocked','Sounding Line. The corresponding feelings unit must list eligible fields before its own calibration.'
        if u.startswith('T52-') and '-cal-' not in u:return 'blocked','Sounding Line. Requires its own source-count kernel calibration and reviewed fit.'
        if u.startswith('T91-rank-'):return 'blocked','Sounding Line. Requires a rank calibration and frozen feature/feeling order for this diary.'
        if u=='T72' or u=='T73':return 'blocked','Sounding Line. Requires '+u+'-cal and the reviewed empirical implementation.'
        if u=='T75':return 'blocked','Sounding Line. Requires the T72–T74 group fits and the 11-person reporting check.'
        return 'blocked','Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture.'
    rows=[]
    for fam,text in FAMILIES:
        units=text.split()
        if fam=='T23':units += [f'T23-{variant}-{k}' for k in ('0039','0064','0072','0060','0062') for variant in ('cal','drift')]
        if fam=='T52':units += [f'T52-{prefix}{k}' for k,v in summary('T52-list').get('cells',{}).items() if v.get('people_with_window',0)>0 for prefix in ('cal-','')]
        for u in units:
            state,why=status(u);rows.append((fam,u,state,why))
        if fam=='T21':
            for k,tab in summary('T91-bind').get('cells',{}).items():
                for feeling,value in tab['floors'].items():
                    share=value.get('at_one') if isinstance(value,dict) else value
                    if share is not None and share<.5:
                        u=f'T21-cal-{k}-'+feeling.replace('_','-')
                        state,why=status(u);rows.append((fam,u,state,why))
        if fam=='TAUD':
            d=summary('TAUD-class')
            for row in d.get('rows',[]):
                u='TAUD-'+row['study'];r=row['status']
                if row['study']=='SL-D29' and base.PUBLIC.joinpath('TAUD-class.json').is_file():
                    checked=read(base.PUBLIC/'TAUD-class.json').get('aggregate',{}).get('later_control_reviews',{}).get('SL-D29')
                    if checked:
                        state,why=closure('TAUD-class',checked['reason'])
                        rows.append(('TAUD · '+row['form'],u,state,why))
                        continue
                if r in ('sealed; listed only','complete controls; skip'):state,why=closure('TAUD-class',r+'. '+row['control_evidence'])
                elif r=='reader required':state,why='blocked','ToMpathy. The reader must supply pleasantness for this specific source.'
                elif r=='existing group tables only':
                    state='blocked'
                    why={
                        'S15-W6-SC2-CANDOR-20261120':'Archive. The released SC2 tables contain the paired slopes and their bootstrap intervals. The audit needs a release with 200 between-person shuffles.',
                        'CAD2':'Archive. The CAD2 release contains the original coefficients and two controls. The audit needs a released refit that adds session length, word position and count.'
                    }.get(row['study'],'Sounding Line. Check the released group tables for the registered control.')
                else:state,why=status(u)
                rows.append(('TAUD · '+row['form'],u,state,why))
    for u,why in EXTERNAL.items():
        rows.append(('Carried',u,'landed' if u.startswith('R4 ') else 'blocked',why))
    return rows,ready,since


def overlay(asof,plan,state,published,previous_text):
    moment=t(asof);rows,ready,since=roster(moment,plan,published)
    flag=not ready
    line=f'The local ready list has been {"empty" if flag else "nonempty"} since {since:%Y-%m-%d %H:%M} UTC.'
    if ready:line+=f' {len(ready)} qualified unit'+('s await' if len(ready)!=1 else ' awaits')+' a start.'
    else:line+=' Running units are counted separately below.'
    total = len(state['units']) + len(rows)
    landed = sum(item['state'] == 'landed' for item in state['units']) + sum(status == 'landed' for _,_,status,_ in rows)
    package_progress = (f'Of the {total} main-roster entries on the December 9 sheet and its December 12 top-up, '
                        f'{landed} are filed or formally closed ({100*landed/total:.1f}%). '
                        'The December 9 conditional checklist is tracked separately. Each audit counts once across its attempts.')
    own=next(u for u in ('SET5S-0057-resume2','SET5S-0057-resume1','SET5S-0057') if (STATE/'reviews'/(u+'.json')).is_file())
    if (RAW/own/'COMPLETE.json').is_file():
        diary='complete'
    elif (RAW/own/'FAILED.json').is_file():
        diary='stopped'
    elif (RAW/own/'RESERVATION.json').is_file():
        diary='running' if queue.is_same_live_process(read(RAW/own/'RESERVATION.json')['native']) else 'awaiting owner reconciliation'
    else:
        diary='qualified and awaiting admission'
    limits=defaultdict(list)
    for u in ready:
        gate=queue.headroom(read(STATE/'reviews'/(u+'.json')))
        limits[gate or 'awaiting dispatcher'].append(u)
    room=queue.gear.resource_snapshot()
    seats=len(queue.gear.resources.lease_paths())
    pending='; '.join(f'{reason}: {len(names)}' for reason,names in sorted(limits.items()))
    admission=(f'{seats} shared reservations were active. Available memory was {room["ram_available_GiB"]:.1f} GiB and commit headroom was {room["commit_headroom_GiB"]:.1f} GiB.'
               +(' At this snapshot the ready units were '+pending+'.' if pending else ''))
    lines=[line,'',f'# Week 11 · Round 43, Block {plan["block"]}','',
        package_progress,'',
        f'The December 12 top-up and December 9 sheet share a ceiling of 3,700,000 CPU-seconds and up to eight local CPU slots. The workstation is in Gear {state["host_gears"]["workstation"]}. The original diary shuffle is '+diary+'. The closing table is due December 19 at 04:00 UTC.','',
        '| Pinned addition | SHA-256 |','|---|---|',
        f'| [Line 2.7 amendment](../design/stage-15/week11/LINE_2_7_2026-12-13.md) | `{gear.INCOME_SHA256}` |',
        f'| [Top-up](../design/stage-15/week11/TOPUP_2026-12-12.md) | `{gear.TOPUP_SHA256}` |',
        f'| [Preflight bundle](../design/stage-15/week11/PREFLIGHT_2026-12-12_SL.zip) | `{gear.TOPUP_BUNDLE_SHA256}` |','',
        'T20 passed five selftests. The held, rank, sort and weights simulators each reproduced their entire reference table exactly. [Qualification](r48/W11-T20-qualify.md).','',
        '## Unit roster','',f'Snapshot {moment:%Y-%m-%d %H:%M} UTC. Runnable means a reviewed, unstarted unit with its prerequisites met. Landed denotes a verified report or a branch closed by its cited report. Owners and outstanding checks appear on blocked lines.','',admission,'',
        '| Row | Unit | State | Evidence or owner |','|---|---|---|---|']
    lines+=['| '+' | '.join(str(v).replace('|',' / ') for v in row)+' |' for row in rows]
    lines+=['','The audit ordering, measurements and control decisions for all 74 studies are in the [classification report](r48/W11-TAUD-class.md). The worksheet behind it stays local.','',
            'The watcher returns at block completion, a registered interrupt, or the six-hour deadline. Next block deadline '+t(plan['deadline']).strftime('%Y-%m-%d %H:%M UTC')+'.','']
    snapshot='\n'.join(lines)
    state.update(income_amendment=gear.INCOME_SHA256,topup_sheet=gear.TOPUP_SHA256,topup_bundle=gear.TOPUP_BUNDLE_SHA256,roster_dry=flag,
                 roster_dry_at=since.isoformat() if flag else None,ready_state_since=since.isoformat(),
                 ready_units=ready,admission=dict(active_reservations=seats,limits=dict(limits),resources=room),
                 topup_units=[dict(row=a,unit=b,state=c,evidence=d) for a,b,c,d in rows])
    # Keep the original sheet's unit-by-unit return, without its superseded
    # opening status. The Round 42 title distinguishes it from the live roster.
    old=previous_text.split('\n',1)[1].replace('GPU use and demographic columns are outside this sheet.','The Round 42 studies use CPUs. T75 alone may read gender. The December 13 amendment permits baseline age solely for the historical disclosure check.')
    return snapshot+'\n## December 9 sheet and carried work\n'+old, state
