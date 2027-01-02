"""Regenerate the operational W17 roster without claiming a publication."""
from collections import Counter
from datetime import datetime,timezone,timedelta
from pathlib import Path
import json
import argparse

from runners.drive.cards import week17 as w
from runners.drive.cards.week15 import require,digest
from runners.stage14.common import REPO, filehash, read, now, atomic
from runners.stage9.process_identity import is_same_live_process

DEST=REPO/'docs/exchange/WEEK17_RETURN.md'
COVER=REPO/'.agent-state/work-coverage.json'
HISTORY=w.STATE/'coverage-pre-entry.json'


def inspect(k,w=w):
    name='W17-'+k
    dirs=[v for v in w.RAW.glob(name+'*') if v.name==name or v.name.removeprefix(name+'-repair').isdigit()]
    if not dirs:
        return 'build','Awaiting implementation or inputs'
    last=max(dirs,key=lambda p:len(p.name)*100+int(p.name[-1] if p.name[-1].isdigit() else '0'))
    if (last/'COMPLETE.json').exists():
        d=w.completed(k)
        require(d==last and all(filehash(d/n)==h for n,h in read(d/'CHECKS.json')['files'].items()),'Checkpoint mismatch')
        return 'file',d.name
    if (last/'FAILED.json').exists():
        require(filehash(last/'COST.json')==read(last/'FAILED.json')['cost_sha256'],'Missing cost')
        if k=='DERIVE-2-cal' and last.name==name and (last/'INTERRUPTED.json').exists():
            from runners.drive.cards import week17_restore as op
            from tools.week17_restore_pairs import stable
            paths = [w.RAW/u for u in op.PARTS]
            if all((p/'RESERVATION.json').exists() for p in paths):
                blocks = {read(p/'RESERVATION.json')['block'] for p in paths}
                if len(blocks)==1:
                    folder = w.STATE/'blocks'/blocks.pop()
                    state = stable(folder/'STATUS.json')
                    plan = read(folder/'PLAN.json')
                    if (plan.get('join')==name and plan['owner']==state['native']
                            and is_same_live_process(plan['owner']) and not (folder/'BLOCK_DONE.json').exists()
                            and not any((p/'FAILED.json').exists() for p in paths)):
                        live = sum((p/'CHILD.json').exists() and
                                   is_same_live_process(read(p/'CHILD.json')['native']) for p in paths)
                        completed = sum((p/'COMPLETE.json').exists() for p in paths)
                        if live or completed==len(paths):
                            return 'running',f'Continuation · {live} active, {completed} complete of five parts'
                        return 'waiting','Continuation admitted, awaiting a shared slot'
        return 'recover',last.name
    if (last/'CHILD.json').exists() and is_same_live_process(read(last/'CHILD.json')['native']):
        return 'running',last.name
    r=read(last/'RESERVATION.json')
    path=w.STATE/'blocks'/r['block']/'STATUS.json'
    if path.exists() and is_same_live_process(read(path)['native']) and read(path)['states'][name] in ('ready','running'):
        return 'waiting','Admitted in block '+r['block']
    return 'recover','Check reservation '+last.name


def publication(k, completed=None):
    """Match published markers against the actual terminal, table, report and aggregate record."""
    import re
    stamp=w.STATE/'published'/(k+'.json')
    if not stamp.is_file():
        return None
    p=read(stamp)
    if not re.fullmatch(r'[a-f0-9]{40}',p.get('revision','')):
        return None
    unit='W17-'+k
    receipt=w.PUB/(k+'.json')
    report=DEST.parent/'r48'/(unit+'.md')
    table=report.with_suffix('.csv')
    if not all(f.is_file() for f in (receipt,report,table)):
        return None
    terminal=filehash((w.completed(k) if completed is None else completed)/'COMPLETE.json')
    record=read(receipt)
    if (p['terminal']==terminal==record['terminal_sha256'] and p['record']==filehash(receipt)
            and p['report']==filehash(report) and p['table']==filehash(table)==record['table_sha256']):
        return p['revision']
    return None


def shape_status(lines,new,review):
    """Three accounting receipts feed one separately reported sensitivity check."""
    if not (w.RAW/'W17-PERSON-1-shape-part0'/'RESERVATION.json').is_file():
        return
    from types import SimpleNamespace
    from runners.drive.cards import week17_shape as shape
    local=SimpleNamespace(RAW=w.RAW,STATE=w.STATE,completed=lambda k:shape.terminal('W17-'+k))
    parts=[inspect(u[4:],local)[0] for u in shape.PARTS]
    joined,detail=inspect(shape.UNIT[4:],local)
    running=parts.count('running')
    done=parts.count('file')
    if joined=='file':
        path=shape.terminal(shape.UNIT)
        if publication(shape.UNIT[4:],path):
            joined,detail='closed','[GitHub verified](r48/'+shape.UNIT+'.md)'
        else:
            detail='Verified locally, joined report pending'
    elif joined=='build':
        if any(s in ('build','recover') for s in parts):
            joined,detail='recover','Inspect the incomplete partition and cost record'
        else:
            joined='running' if running else 'waiting'
            detail=f'{running} partitions running, {done} verified. Join all three before filing.'
            if done==3:
                block=read(w.RAW/shape.PARTS[0]/'RESERVATION.json')['block']
                if not is_same_live_process(read(w.STATE/'blocks'/block/'PLAN.json')['owner']):
                    joined,detail='recover','Check the reducer after all three partitions finished'
    new.append(dict(host='local',card=shape.UNIT,state=joined,evidence=detail,review_by=review,
                    admitted=joined=='waiting'))
    lines.extend(['','## Additional Stage 2 calibration','',
        f'[{shape.UNIT}](../design/stage-15/week17/PERSON_SHAPE.md) · {detail}',
        'The diary size check counts once outside the sheet and addendum. '
        'It leaves the six protected comparisons unchanged.'])


def reader_status(lines,new,review):
    """Four implementation checks support one comparison. They are not study rows."""
    from types import SimpleNamespace
    from runners.drive.cards import week17_readers as readers
    from tools.week17_readers import terminal
    if not any((w.RAW/u/'RESERVATION.json').is_file() for u in readers.UNITS):
        return
    local=SimpleNamespace(RAW=w.RAW,STATE=w.STATE,completed=lambda k:terminal('W17-'+k))
    counts=Counter()
    for u in readers.UNITS:
        status,detail=inspect(u[4:],local)
        if status=='file' and (w.STATE/'reader-checks'/'filed'/(u+'.json')).is_file():
            proof=read(w.STATE/'reader-checks'/'filed'/(u+'.json'))
            require(proof['terminal']==filehash(terminal(u)/'COMPLETE.json'),'Different reader receipt')
            status='closed'
        counts[status]+=1
        new.append(dict(host='local',card=u,state=status,evidence=detail,review_by=review,
                        admitted=status=='waiting'))
    lines.extend(['','## Speech reader qualification','',
        '[Four source checks](../design/stage-15/week17/SOCIAL_READERS.md) support SOCIAL-1. '
        f'{counts["waiting"]} queued, {counts["running"]} running, {counts["file"]} awaiting review, '
        f'{counts["closed"]} recorded and {counts["build"]+counts["recover"]} needing work. '
        'They do not open a human test fold or change the study count.'])


def addendum(lines,new,review):
    from runners.drive.cards import week17_addendum as ld
    status={k:inspect(k,ld) for k in ld.BASE}
    n=sum(v[0]=='file' for v in status.values())
    lines+=['','## Addendum (LD..LE)','',
        f'{n} of {len(status)} records verified locally ({n/len(status):.1%}). '
        'These comparisons use a separate two-test correction. The earlier six positions stay fixed. '
        'A dash means no checked human estimate is available. Controls refer only to constructed data.','',
        '| Unit | Family | Status | Estimate and 95% interval | Independent check or dependency |',
        '|---|---|---|---|---|']
    for k,(state,detail) in status.items():
        need=[p for p in ld.parents(k) if status[p][0]!='file']
        card='W17-'+k
        group='Nonfungibility'
        label=dict(running='Running',waiting='Queued',recover='Inspect attempt',file='Verified locally',build='Build')[state]
        if state=='build' and need:
            label='Waiting'
            detail='Needs '+', '.join('W17-'+v for v in need)
            state='waiting'
        if state=='file':
            d=ld.completed(k)
            result=read(d/'RESULT.json')
            if k in ld.BINDS:
                label='Bound locally'
            if k in ld.CALS:
                label='Calibration passed' if result['decision']['passed'] else 'Calibration failed'
            if k in ld.LEADS and result.get('held'):
                label='Descriptive arms only'
            elif k==ld.OTHER and result.get('held'):
                label='Source hold'
            elif k==ld.HOLM:
                label='Separate positions verified'
            elif k in ld.PAIRS and k.startswith('CHECK17-'):
                label='Descriptive rebuild verified'
            path=ld.STATE/'published'/(k+'.json')
            if path.exists() and read(path)['terminal']==filehash(d/'COMPLETE.json'):
                label+=' · GitHub verified'
                state='closed'
            report='r48/'+card+'.md'
            detail=f'[Report]({report})' if (DEST.parent/report).exists() else 'Report pending'
        if k in ld.LEADS:
            detail='W17-CHECK17-'+k+' · '+detail
        if k==ld.OTHER:
            group='Unconditional replay'
        lines.append(f'| {card} | {group} | {label} | — | {detail} |')
        new.append(dict(host='local',card=card,state=state,evidence=detail,review_by=review,
                        admitted=state=='waiting' and status[k][0]=='waiting'))
    if n==len(status):
        lines+=['','Both additional leads retain their positions without a protected estimate. '
                'Recovery failed on constructed data. The independent checks cover the permitted descriptions. '
                'The unconditional replay passed the prior controls but lacks game-end times or verified attack and page links.']
    lines+=['','[Addendum](../design/stage-15/week17/ADDENDUM_2026-12-23.md) · [Source and control audit](../design/stage-15/week17/LD_LE_PREFLIGHT.md)']
    return n,len(status)


def diary_followup(lines, new, review):
    """Keep the local follow-up and verifier separate from both protected families."""
    units = ('NONFUNG-3b-esm', 'CHECK17-NONFUNG-3b-esm')
    if not any((w.RAW / ('W17-' + k) / 'RESERVATION.json').exists() for k in units):
        return 0, 0
    lines.extend(['', '## Paired interactions in two diaries', '',
                  'The [registration](../design/stage-15/week17/NONFUNG_3B_ESM.md) keeps the original '
                  'negative pairs. The 0056 positive contrast uses ordinary respect as its reference. '
                  'The literal mirror is unavailable there. Both protected families remain unchanged.', ''])
    count = 0
    for k in units:
        unit = 'W17-' + k
        d = w.RAW / unit
        label = 'Awaiting verification'
        state = 'file' if (d / 'COMPLETE.json').exists() else 'build'
        record = w.PUB / (k + '.json')
        if state == 'file' and record.exists():
            evidence = read(record)
            require(filehash(d / 'COMPLETE.json') == evidence['terminal_sha256'] and
                    evidence['paired_replay'], 'Paired diary evidence drift')
            count += 1
            if publication(k, d):
                state = 'closed'
            label = 'Independent replay agreed' if k.startswith('CHECK') else 'Direct contrasts, descriptive'
            if not k.startswith('CHECK') and not evidence['calibration_passed']:
                label += '. Confirmatory calibration failed'
            label += ' · [Report](r48/' + unit + '.md)'
            if state == 'closed':
                label += ' · GitHub verified'
        lines.append('- ' + unit + ' · ' + label)
        new.append(dict(host='local', card=unit, state=state, evidence=label, review_by=review))
    return count, len(units)


def pair_note(lead, states):
    """Separate a successful program exit from an eligible inference."""
    keys=(lead,'CHECK17-'+lead)
    if any(states.get(key,('build',))[0]!='file' for key in keys):
        return None
    from runners.drive.cards import week17_gate as guard, week17_check_holm as correction
    a,b=[read(guard.authenticated(key)[0]/'RESULT.json')['primary'] for key in keys]
    try:
        correction.pair(lead,a,b)
    except ValueError as exc:
        if str(exc)=='Collapsed or incomplete bootstrap':
            if lead=='DERIVE-1' and states.get(w.HOLM,('build',))[0]=='file':
                rows=read(guard.authenticated(w.HOLM)[0]/'RESULT.json')['rows']
                item,=[row for row in rows if row['lead']==lead]
                require(item['status']=='unsupported' and item['tail']==1,'Voice interval audit')
                return 'Interval withheld, position retained'
            return 'Interval review required'
        return 'Independent review required'
    if a['status']=='held':
        return 'Calibration hold, position retained'
    if lead in ('SOCIAL-2','NONFUNG-1') and all((w.PUB/(key+'.json')).is_file() for key in keys):
        if lead=='NONFUNG-1':
            return 'Primary unsupported, descriptive estimates withheld'
        return 'Combined result withheld, concurrent description only'
    if a['status']=='unsupported':
        if lead=='SOCIAL-1':
            return 'Fewer than four eligible sources, position retained'
        return 'Primary unsupported, descriptions under review'
    if states.get(w.HOLM,('build',))[0]=='file':
        return 'Pair and correction checked, disclosure pending'
    return 'Pair matched, awaiting disclosure and Holm'


def component_status(lines):
    """Count preparation work by native assignment, independently of study progress."""
    from runners.drive.cards import week17_joint_records as auth
    from runners.stage9.process_identity import is_same_live_process
    groups=[
        ('DERIVE-2','Actor folds','burst','BURST'),
        ('DERIVE-2','Rater controls','distributions','RATER_DISTRIBUTIONS'),
        ('DERIVE-2','Retained ballot controls','questionnaire','MARKED'),
        ('DERIVE-2','Shared room controls','group_series','ROOM_CONTROLS'),
        ('DERIVE-2','Room clocks and acoustic grid','dialogue_series','ROOM_CLOCKS'),
        ('DERIVE-2','Whole-meeting forecasts','room_forecast','ROOM_FORECASTS'),
        ('DERIVE-2','Held-out raters','sequence_join','RATER_FORECAST'),
        ('DERIVE-2','Paired speech','vocal','VOCAL'),
        ('DERIVE-2','Film and viewer clocks','film','FILM'),
        ('DERIVE-2','Held films and raters','dialog_temporal','CROSSFILM'),
        ('DERIVE-2','Stimulus timing','episode','STIMULUS'),
        ('DERIVE-2','Disjoint viewer forecasts','diffusion','TRANSFER'),
        ('DERIVE-2','Partner turns','annomi','DIALOGUE_FORECAST'),
        ('DERIVE-2','Five-turn controls','turn_lag','FIVE_TURNS'),
        ('DERIVE-2','Five-turn forecasts','turn_endpoint','LAG_FORECASTS'),
        ('DERIVE-2','Linked dyad controls','dyad_control','DYAD_CLOCKS'),
        ('DERIVE-2','Paired acoustic measurements','dyad_clock','DYAD_MEASURE'),
        ('DERIVE-2','Paired acoustic forecasts','dyad_forecast','DYAD_MEASURE'),
        ('DERIVE-2','Words and voice controls','modal_control','DYAD_MODAL'),
        ('DERIVE-2','Timed words','modal_words','DYAD_MODAL'),
        ('DERIVE-2','Words and voice forecasts','modal_signal','DYAD_MODAL'),
        ('DERIVE-2','Meeting words and voice controls','room_modal','ROOM_MODAL'),
        ('DERIVE-2','Meeting word clocks','room_words','ROOM_WORDS'),
        ('DERIVE-2','Meeting words and voice forecasts','room_signal','ROOM_WORDS'),
        ('DERIVE-2','Call prosody controls','call_control','CALL_CONTROLS'),
        ('DERIVE-2','Call clock alignment','call_clock','CALL_CLOCK'),
        ('DERIVE-2','Paired call forecasts','call_signal','CALL_SIGNAL'),
        ('DERIVE-2','Call measurement support','call_support','CALL_SUPPORT'),
        ('DERIVE-2','Observed call controls','observed_bank','CALL_OBSERVED'),
        ('DERIVE-emogator','R47 preparation for A4 and C1','intake_bank','R47_COMPARISONS'),
        ('PERSON-4','Event dates and respondent roles','family_event','FAMILY_EVENT'),
        ('DERIVE-2','Linked speech and diary contrasts','meeting_board','SECOND_COMPARISONS'),
        ('DERIVE-candor','Ordered speech source','candor_text','CANDOR_TEXT'),
        ('DERIVE-2','Paired archive contrasts','comparisons','COMPARISONS'),
        ('DERIVE-candor','Full-call acoustic support','derive_table','CALL_VOICE'),
        ('SOCIAL-3','Video turn support','video_support','VIDEO_SUPPORT'),
        ('SOCIAL-3','Video reply comparison','social_video','SOCIAL_VIDEO'),
        ('PERSON-4','Three-wave dictionary','family_source','FAMILY_SOURCE'),
        ('DERIVE-2','Observed call sensitivity','observed_fit','CALL_OBSERVED_FIT'),
        ('DERIVE-2','Short diary controls','diary_temporal','EPISODE_SHORT'),
        ('DERIVE-2','Diary forecasts','panel_series','DIARY_SERIES'),
        ('SOCIAL-3','Discussion sites','forums','FORUMS'),
        ('SOCIAL-3','Room recordings','discussion','DISCUSSION'),
        ('SOCIAL-3','Forum and phone clocks','dialogue_sources','CONVERSATION_CLOCKS'),
        ('SOCIAL-4','Support dialogues','conversation','CONVERSATION'),
        ('SOCIAL-4','Couple panels','support_pairs','SUPPORT_PAIRS'),
        ('PERSON-3','Community norms','language','LANGUAGE')]
    import importlib
    rows=[]
    total=Counter()
    families={}
    for k,name,source,doc in groups:
        path=REPO/'runners/drive/cards'/('week17_'+source+'.py')
        if not path.exists():
            continue
        op=importlib.import_module('runners.drive.cards.week17_'+source)
        counts=Counter()
        for u in op.UNITS:
            attempts=sorted([d for d in w.RAW.glob(u+'*') if d.name==u or
                             d.name.removeprefix(u+'-repair').isdigit()],key=lambda d:len(d.name))
            if not attempts:
                counts['new']+=1
                continue
            d=attempts[-1]
            if (d/'COMPLETE.json').exists():
                if d.name==u:
                    auth.engineering(u)
                else:
                    c=read(d/'COMPLETE.json')
                    require(c['unit']==u and c['verified'] and all(
                        filehash(d/(k.upper()+'.json'))==c[k+'_sha256']
                        for k in ['cost','result','checks']),'Component receipt')
                counts['done']+=1
                continue
            if (d/'FAILED.json').exists():
                counts['inspect']+=1
                continue
            block=w.STATE/'blocks'/read(d/'RESERVATION.json')['block']
            if (d/'CHILD.json').exists() and is_same_live_process(read(d/'CHILD.json')['native']):
                counts['live']+=1
            elif not (block/'BLOCK_DONE.json').exists() and is_same_live_process(read(block/'PLAN.json')['owner']):
                counts['reserved']+=1
            else:
                counts['inspect']+=1
        total.update(counts)
        families.setdefault(k,Counter()).update(counts)
        row=' | '.join(str(counts[s]) for s in ('done','live','reserved','new','inspect'))
        rows.append(f'| W17-{k} | [{name}](../design/stage-15/week17/{doc}.md) | {row} |')
    if rows:
        lines.extend(['','## Companion work in progress','',
            'These local partitions share the worker pool. They add no studies to the denominator. A reservation becomes running only after native identity verification. Finished partitions still require their parent analysis and publication.','',
            '| Parent | Component | Completed | Running | Reserved | To start | Inspect |',
            '|---|---|---:|---:|---:|---:|---:|',*rows])
        private=w.RAW/'W17-DERIVE-2-call4-forecast'
        if (private/'COMPLETE.json').is_file():
            check=auth.engineering(private.name)
            flag,=read(check/'RESULT.json')['rows']
            if flag.get('support') is False:
                lines.extend(['','The paired call forecast stopped before fitting. The completed partition records the [measurement check](../design/stage-15/week17/CALL_SIGNAL.md). The original timing and measurement rules stay fixed.'])
        lines.insert(3,f'Preparation jobs alone had {total["live"]} live workers, {total["reserved"]} reserved jobs, {total["done"]} completed jobs and {total["inspect"]} needing inspection. The [component table](#companion-work-in-progress) shows the breakdown. These jobs count only through their parent record.')
    return families


def recovered_grid(root, block, original, status):
    """Authenticate the one-use handoff without altering the original plan."""
    link = read(root/'RESUME.json')
    key = link['key']
    require(len(key) == 64 and all(c in '0123456789abcdef' for c in key), 'Recovery key')
    folder = w.STATE/'r1'/'recoveries'/key
    plan = read(folder/'PLAN.json')
    require(digest(plan) == key == status['recovery'] and plan['original'] == root.name
            and plan['block'] == block.name and plan['plan'] == filehash(block/'PLAN.json')
            and plan['approval'] == filehash(root/'APPROVED.json')
            and plan['owner'] == read(root/'WAITING.json')['native']
            and not is_same_live_process(plan['owner']) and not (folder/'HOLD.json').exists(),
            'Interrupted controller')
    require(link['waiting'] == filehash(folder/'WAITING.json') and
            link['approved'] == filehash(folder/'APPROVED.json'), 'Recovery receipts')
    wait = read(folder/'WAITING.json')
    require(wait['key'] == key and wait['native'] == status['native']
            and is_same_live_process(wait['native']), 'Missing recovery controller')
    approval = read(folder/'APPROVED.json')
    items = approval['items']
    require(digest(items) == approval['key'] and approval['original'] == plan['approval']
            and len(items) == len(original), 'Recovery roster')
    for old, item in zip(original, items, strict=True):
        u = old['unit']
        if u not in plan['partial']:
            require(old == item, 'Unexpected substitution')
            continue
        require(item['unit'] == u and item['attempt'] == u+'-repair1'
                and Path(item['review']).name == item['review'], 'Retry identity')
        receipt = read(w.RAW/u/'INTERRUPTED.json')
        ticket = w.STATE/'reviews'/item['review']
        reservation = read(w.RAW/item['attempt']/'RESERVATION.json')
        require(receipt['review'] == old['hash'] and receipt['prefix'] == plan['partial'][u]['prefix']
                and receipt['cost_sha256'] == filehash(w.RAW/u/'COST.json')
                and filehash(ticket) == item['hash'] and read(ticket)['parent_review'] == old['hash']
                and read(ticket)['recovery'] == reservation['recovery'] == key
                and reservation['review'] == item and reservation['block'] == block.name,
                'Retry lineage')
    return items


def reserve_progress():
    """Show an active R1 component batch without crediting a finished tier."""
    for base, marker, count in [(w.STATE/'r1'/'plans', 'APPROVED.json', 407),
                                (w.STATE/'successors', 'BANKS.json', 97)]:
        for flag in base.glob('*/'+marker):
            root = flag.parent
            if (root/'DONE.json').exists() or (root/'HOLD.json').exists():
                continue
            approved = read(flag)
            items = approved['items']
            if len(items) != count or not all(i['unit'].startswith('W17-R1-') for i in items):
                continue
            schedule = read(root/'PLAN.json')
            wait = read(root/'WAITING.json')
            if digest(schedule) != root.name or wait['key'] != root.name:
                return 'recover', 'Reserve plan identity changed'
            first = w.RAW/items[0]['attempt']/'RESERVATION.json'
            if not first.exists():
                continue
            block = w.STATE/'blocks'/read(first)['block']
            plan = read(block/'PLAN.json')
            if (plan['items'] != items or digest(items) != plan['approval']
                    or plan['approval'] != approved.get('digest', approved.get('key'))
                    or plan['owner'] != wait['native']):
                return 'recover', 'Inspect the reserve supervisor and plan'
            resumed = count == 407 and (root/'RESUME.json').exists()
            if not resumed and not is_same_live_process(plan['owner']):
                return 'recover', 'Inspect the reserve supervisor and plan'
            if not (block/'STATUS.json').exists():
                return 'waiting', 'Reserve admission in progress'
            status = read(block/'STATUS.json')
            if resumed:
                try:
                    items = recovered_grid(root, block, items, status)
                except (KeyError, TypeError, OSError, ValueError, RuntimeError, AssertionError):
                    return 'recover', 'Inspect the R1 recovery handoff'
            elif status['native'] != plan['owner']:
                return 'recover', 'Inspect the reserve block identity'
            if set(status['states']) != {i['unit'] for i in items}:
                return 'recover', 'Inspect the reserve block identity'
            tally = Counter()
            for item in items:
                folder = w.RAW/item['attempt']
                state = status['states'][item['unit']]
                if state in ('failed','held') or (folder/'FAILED.json').exists():
                    return 'recover', 'Inspect '+item['unit']
                if (folder/'COMPLETE.json').exists():
                    end = read(folder/'COMPLETE.json')
                    if not (end['verified'] and end['review'] == item['hash'] and end['unit'] == item['unit']):
                        return 'recover', 'Check the terminal for '+item['unit']
                    tally['finished'] += 1
                elif (folder/'CHILD.json').exists() and is_same_live_process(read(folder/'CHILD.json')['native']):
                    tally['running'] += 1
                elif state in ('ready','running'):
                    tally['reserved'] += 1
                else:
                    return 'recover', 'Inspect the reservation for '+item['unit']
            phase = 'reliability and resampling' if count == 407 else 'control continuation'
            return ('running' if tally['running'] else 'waiting',
                    f"R1 {phase} · {tally['finished']}/{count} finished, "
                    f"{tally['running']} native workers, {tally['reserved']} reserved. "
                    "The full tier also requires the addendum grid.")
    return None


def refresh(coverage=False):
    handoff=w.poll()
    active=list(w.BASE)
    if (w.STATE/'A4-projection.json').exists():
        proof=read(w.STATE/'A4-projection.json')
        require(proof['operator']==filehash(REPO/'tools/week17_a4.py') and 'emogator-wav-projection' in handoff['slugs'],'Review A4')
        active.insert(active.index(w.RESERVE[0]),'DERIVE-emogator')
    if (w.STATE/'C1-projection.json').exists():
        import os
        from tools.week17_c1 import SLUG, REV
        proof=read(w.STATE/'C1-projection.json')
        root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
        request=root/'_handoffs/repo-requests'/w.REQUEST/'READY.json'
        require(filehash(request)==handoff['receipt'],'R47 changed during inspection')
        [entry]=[e for e in read(request)['entries'] if e['slug']==SLUG]
        require('DERIVE-cremad' in handoff['candidates'] and entry['ready'] and
                proof['operator']==filehash(REPO/'tools/week17_c1.py') and
                proof['source']==entry['revision']==REV and proof['entry']==entry['manifest']['sha256'] and
                proof['receipt']==entry['receipt']['sha256']==filehash(root/'open'/SLUG/'READY.json') and
                proof['terms']==filehash(root/'open'/SLUG/'REPORTING_R48.md') and
                (proof['clips'],proof['omitted'],proof['actors'],proof['rater_tokens'],proof['channels'])==
                (7404,38,91,2443,3),'Review C1')
        active.insert(active.index(w.RESERVE[0]),'DERIVE-cremad')
    states={k:inspect(k) for k in active}
    if states[w.RESERVE[0]][0]=='build' and (progress:=reserve_progress()):
        states[w.RESERVE[0]]=progress
    counts=Counter(a for a,b in states.values())
    at=now()
    n=counts['file']
    queued={}
    for path in (w.STATE/'stage3').glob('*-live.json'):
        doc=read(path)
        if doc.get('pending') and is_same_live_process(doc['native']):
            for unit in doc.get('keys',[]):
                if states[unit][0]=='build':
                    # A prospective supervisor may predate its own calibration.
                    # Reflect the terminal decision without changing its admission.
                    bank=unit.removeprefix('CHECK17-')+'-cal'
                    held=doc.get('hold_only',False)
                    if states.get(bank,('build',))[0]=='file':
                        held=held or not read(w.completed(bank)/'RESULT.json')['decision']['passed']
                    queued[unit]=dict(supervisor=path.stem,pending=doc['pending'],hold_only=held)
    info=dict(at=at,states=states,handoff=handoff,dry=False,prospective=queued)
    atomic(w.STATE/'stage-status.json',info)
    closure_count=sum(entry['hold_only'] for entry in queued.values())
    label=dict(file='Verified locally, filing pending',recover='Inspect attempt',running='Running',
               waiting='Admitted',build='Build')
    lines=['# Week 17 · Stage 15 · KL through KQ','',
      'The roster remains open. No dry time has been recorded. Updated '+at+'.','',
      f'{n}/{len(active)} registered records have local terminals ({n/len(active):.1%}). '
      f'Whole records in execution or admission total {counts["running"]+counts["waiting"]}. An additional {len(queued)-closure_count} await paired analysis and {closure_count} await control review. '
      'The [six-position correction](r48/W17-CHECK17-holm.md) is separate from permission to publish the individual estimates.','',
      '[Registration](../design/stage-15/week17/DESIGN.md) · [Preflight review](../design/stage-15/week17/GPT_PREFLIGHT_REVIEW.md) · [Operations](../../results/phase_2_4_stage_15/WEEK17/OPS_LOG.md)','',
      '## Protected comparisons','',
      'Each comparison keeps its original place in the six-test Holm correction. A dash means no checked estimate is available.','',
      '| Order | Question | Lead | Independent implementation | 95% interval | Holm |',
      '|---:|---|---|---|---|---|']
    pair_notes={k:pair_note(k,states) for k in w.LEADS}
    for i,(k,question) in enumerate(zip(w.LEADS,[
       'Does voice improve prediction beyond the words?',
       'Do hesitations help understanding and cost standing in different contexts?',
       'Does play reduce immediate Meaning while carrying forward other changes?',
       'Do aspects improve on broad traits?',
       'Can relief in one domain substitute for relief in another?',
       'Does feedback change the next decision under uncertainty?']),1):
        status=pair_notes[k] or 'Pending'
        if k in queued:
            status='Pair queued'
        if states[k+'-cal'][0]=='file' and not read(w.completed(k+'-cal')/'RESULT.json')['decision']['passed']:
            status='Calibration hold, position retained'
        lines.append(f'| {i} | {question} | W17-{k} | W17-CHECK17-{k} | — | {status} |')
    lines+=['','## Work roster','',
       'Each row is one required record, including checks, controls and descriptive extensions. Retry attempts count once. Sounding Line owns local execution. The final column names the verifier or the immediate dependency.','',
       '| Unit | Family | Status | Estimate and 95% interval | Check or dependency |','|---|---|---|---|---|']
    new=[]
    review=(datetime.now(timezone.utc)+timedelta(hours=6)).isoformat()
    for k,(s,e) in states.items():
        dependencies=[p for p in w.parents(k) if states[p][0]!='file']
        if s=='build' and dependencies:
            s='waiting'
            e='Needs W17-'+dependencies[0]+(' and '+str(len(dependencies)-1)+' more' if len(dependencies)>1 else '')
            word='Waiting'
            if k in w.STUDIES and states[k+'-cal'][0]=='file' and not read(w.completed(k+'-cal')/'RESULT.json')['decision']['passed']:
                word='Held by calibration'
                e='Review the registered fallback before use'
        else:
            word=label[s]
        if k in queued:
            word='Control-only verification queued' if queued[k]['hold_only'] else 'Tested on invented data, queued'
            e='Awaiting '+', '.join('W17-'+tag for tag in queued[k]['pending'])
            s='waiting'
        if k in ('PERSON-1','CHECK17-PERSON-1') and k in queued:
            e+=' · [Conditional trait pair](../design/stage-15/week17/PERSON_1.md)'
        if k in ('SOCIAL-1','CHECK17-SOCIAL-1') and k not in queued and s in ('waiting','build'):
            e+=' · [Source checks and timed words](../design/stage-15/week17/SOCIAL_1.md) · Sounding Line reader review'
        if k in ('NONFUNG-1','CHECK17-NONFUNG-1') and s=='waiting':
            e+=' · [Diary clocks and partner exclusion](../design/stage-15/week17/NONFUNG_KEYS.md)'
        if k=='DERIVE-cremad' and s=='waiting':
            e+=' · 7,404 paired clips of 7,442, 91 actors and 2,443 rater tokens. Local use only.'
        if s=='file':
            word='Bound locally' if k in w.BINDS else 'Verified locally'
            if k in w.CALS:
                gate=read(w.completed(k)/'RESULT.json')['decision']
                word='Calibration passed locally' if gate['passed'] else 'Calibration failed locally'
            if k in w.COMPANIONS or k in w.CONDITIONAL:
                outcome=read(w.completed(k)/'RESULT.json')
                if outcome.get('status')=='held':
                    if k=='PERSON-4' and outcome.get('rows',[{}])[0].get('scope')=='source timing':
                        word='Source hold, assessment dates unavailable'
                    elif k in w.STUDIES and not read(w.completed(k+'-cal')/'RESULT.json')['decision']['passed']:
                        word='Closed locally on failed calibration'
                    elif k in w.CONDITIONAL and outcome.get('limit','').startswith('Descriptive only. Controls'):
                        word='Local hold, see source and interval controls'
                    else:
                        word='Local hold pending support review'
            if k in w.PAIRS and read(w.completed(k)/'RESULT.json')['primary']['status']=='held':
                word='Closed locally on failed calibration'
            e='Local report · publication pending' if (DEST.parent/'r48'/('W17-'+k+'.md')).is_file() else 'Verified · report pending'
        lead=k.removeprefix('CHECK17-')
        if s=='file' and lead in pair_notes and pair_notes[lead]!='Calibration hold, position retained':
            word=pair_notes[lead] or 'Local terminal, awaiting partner'
            e='Protected report pending'
            if lead=='DERIVE-1' and word=='Interval review required':
                e+=' · [Fit diagnostic](../design/stage-15/week17/VOICE_FIT_AUDIT.md)'
        if s=='file' and k=='DERIVE-candor':
            word='Home-only comparison, figures withheld'
        if s=='file' and k=='DERIVE-emogator' and read(w.completed(k)/'RESULT.json')['status']=='held':
            word='Calibration hold, no human scoring'
        if s=='file' and (DEST.parent/'r48'/('W17-'+k+'.md')).is_file():
            e='[Local report](r48/W17-'+k+'.md) · publication pending'
        if s=='file' and (revision:=publication(k)):
            word=word.replace(' locally','')+' · GitHub verified'
            e=f'[Report](r48/W17-{k}.md) · [Verified revision](https://github.com/EmotiveAutomaton/sounding-line/commit/{revision})'
            s='closed'
        check=('W17-CHECK17-'+k+' · ' if k in w.LEADS else '')+e
        lines.append(f'| W17-{k} | {k.split("-")[0]} | {word} | — | {check} |')
        new.append(dict(host='local',card='W17-'+k,state=s,evidence=e,review_by=review,
                        admitted=s=='waiting' and states[k][0]=='waiting'))
    lines+=['','## Calibration timing','',
        'Each row is a complete synthetic bank. The first column of numbers measures the first panel of the first world in CPU seconds. The forecast adds 200 times the pilot of each world. The last column is measured CPU time including verification. These times do not stop any job.','',
        '| Bank | First panel | Forecast seconds | Actual seconds |','|---|---:|---:|---:|']
    for k in w.CALS:
        if states[k][0]!='file':
            continue
        d=w.completed(k)
        rows=read(d/'RESULT.json')['rows']
        values=[rows[0]['timing'],sum(t['forecast'] for t in rows),read(d/'COST.json')['cpu_seconds']]
        shown = [f'{v:.4f}' for v in values]
        if k=='DERIVE-2-cal' and d.name!='W17-'+k:
            from tools.week17_recovery_cost import breakdown
            shown[-1] = f"≥ {breakdown(d)['cpu_seconds']:.4f}"
        lines.append('| W17-'+k+' | '+' | '.join(shown)+' |')
    if (w.RAW/'W17-DERIVE-2-cal'/'INTERRUPTED.json').exists():
        lines+=['','[DERIVE-2 continuation](../design/stage-15/week17/DERIVE_RECOVERY.md) · The workstation restarted after 10,090 saved panels. The original charge is a lower bound. The total includes the five partitions and the join once verified.']
    lines+=['','## Conditional studies','',
       'The R47 intake lists '+str(len(handoff['slugs']))+' promoted sources. A source name triggers a review of its files, keys and terms. Conditional work joins the denominator on verified admission.','',
       '| Unit | Admission state | Dependency owner |','|---|---|---|']
    for k in w.CONDITIONAL:
        if k in active:
            continue
        decision='Check delivery' if k in handoff['candidates'] else 'Awaiting prerequisites'
        owner='Ghost Scale' if k.endswith('v39') else 'Data Collection'
        lines.append(f'| W17-{k} | {decision} | {owner} |')
        new.append(dict(host='local',card='W17-'+k,state='admit' if k in handoff['candidates'] else 'waiting',
                        evidence=owner+' · '+decision,review_by=review))
    done,total=addendum(lines,new,review)
    paired,extra=diary_followup(lines,new,review)
    done+=paired
    total+=extra
    published=sum(item['state']=='closed' for item in new)
    shape_status(lines,new,review)
    reader_status(lines,new,review)
    components=component_status(lines)
    for key,tally in components.items():
        if states[key][0]!='build':
            continue
        detail=(f'{tally["live"]} live, {tally["reserved"]} reserved, {tally["done"]} completed '
                f'and {tally["inspect"]} held across the built components. Additional preparation remains.')
        state='Running components' if tally['live'] else 'Reserved components' if tally['reserved'] else 'Build remaining sources'
        for i,line in enumerate(lines):
            if line.startswith('| W17-'+key+' |') and 'Awaiting implementation or inputs' in line:
                lines[i]=line.replace('| Build |','| '+state+' |').replace('Awaiting implementation or inputs',detail)
        for entry in new:
            if entry['card']=='W17-'+key and entry['state']=='build':
                entry['evidence']=detail
    live_studies=[k for k in active if states[k][0]=='running']
    lines.insert(3,'Active study records at this check numbered '+str(len(live_studies))+
                   (', including '+', '.join('W17-'+k for k in live_studies) if live_studies else '')+'.')
    for directory in sorted((w.STATE/'r1'/'plans').glob('*/PULSE.json'),reverse=True):
        root=directory.parent
        if any((root/name).exists() for name in ('DONE.json','HOLD.json')):
            continue
        native=read(root/'WAITING.json')
        if native.get('key')!=root.name or not is_same_live_process(native['native']):
            continue
        job=read(root/'PLAN.json')
        if digest(job)!=root.name:
            continue
        count=len(job['jobs'])
        if (root/'APPROVED.json').exists():
            detail=f'Reviewed {count} sensitivity jobs for admission. Only native executions count as running.'
        else:
            detail=f'{count} sensitivity jobs depend on the verified control worlds. No participant contrast is added.'
        lines.insert(4,'The [R1 follow-up](../design/stage-15/week17/R1_SENSITIVITY.md) has a live coordinator. '+detail)
        break
    for path in sorted((w.STATE/'successors').glob('*/PULSE.json'), reverse=True):
        if not (path.parent/'PLAN.json').is_file() or any((path.parent/n).exists() for n in ('DONE.json','HOLD.json')):
            continue
        plan=read(path.parent/'PLAN.json')
        if 'prefixes' not in plan or not is_same_live_process(read(path.parent/'WAITING.json')['native']):
            continue
        if (path.parent/'BANKS.json').exists():
            note='The [coordinator](../design/stage-15/week17/ADVANCE.md) verified both intake terminals. '+states[w.RESERVE[0]][1]
        elif not (path.parent/'INTAKE.json').exists():
            note='The [verified coordinator](../design/stage-15/week17/ADVANCE.md) is waiting for the last companion. Two intake decisions and 97 reserve worlds are conditional. They count only when executed and verified.'
        else:
            note='The [coordinator](../design/stage-15/week17/ADVANCE.md) has reached intake. Deep banks require both intake terminals and an unchanged handoff.'
        lines.insert(4,note)
        break
    lines.insert(3,f'Including the addenda, {done+n}/{len(active)+total} records have a local terminal ({(done+n)/(len(active)+total):.1%}). GitHub verification covers {published}/{len(active)+total} reports ({published/(len(active)+total):.1%}). The following summary covers KL through KQ.')
    DEST.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    if coverage:
        old=read(COVER)
        require(old['owner']==read(w.STATE/'T0.json')['owner'],'Different owner')
        if not HISTORY.exists():
            HISTORY.write_bytes(COVER.read_bytes())
        preserve=[x for x in old['work'] if x['state']!='closed' and not x['card'].startswith('W17-')]
        atomic(COVER,dict(old,campaign='W17',active=True,at=at,until=None,work=preserve+new))
    print(at,dict(counts),'intake',len(handoff['slugs']),handoff['candidates'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--coverage',action='store_true')
    refresh(parser.parse_args().coverage)
