"""Regenerate the operational W17 roster without claiming a publication."""
from collections import Counter
from datetime import datetime,timezone,timedelta
from pathlib import Path
import json
import argparse

from runners.drive.cards import week17 as w
from runners.drive.cards.week15 import require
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
            return 'Interval review required'
        return 'Independent review required'
    if a['status']=='held':
        return 'Calibration hold, position retained'
    if a['status']=='unsupported':
        return 'Primary unsupported, descriptions under review'
    return 'Pair matched, awaiting disclosure and Holm'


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
      f'{counts["running"]} running, {counts["waiting"]} admitted and {len(queued)-closure_count} queued for paired analysis and {closure_count} queued for control-only review. '
      'GitHub verification is a separate requirement. No protected Week 17 result is claimed.','',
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
            if k in w.PAIRS and read(w.completed(k)/'RESULT.json')['primary']['status']=='held':
                word='Closed locally on failed calibration'
            e='Local report · publication pending' if (DEST.parent/'r48'/('W17-'+k+'.md')).is_file() else 'Verified · report pending'
        lead=k.removeprefix('CHECK17-')
        if s=='file' and lead in pair_notes and pair_notes[lead]!='Calibration hold, position retained':
            word=pair_notes[lead] or 'Local terminal, awaiting partner'
            e='Protected report pending'
            if lead=='DERIVE-1' and word=='Interval review required':
                e+=' · [Fit diagnostic](../design/stage-15/week17/VOICE_FIT_AUDIT.md)'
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
    published=sum(item['state']=='closed' for item in new)
    shape_status(lines,new,review)
    reader_status(lines,new,review)
    lines.insert(3,f'Including the addendum, {done+n}/{len(active)+total} records have a local terminal ({(done+n)/(len(active)+total):.1%}). GitHub verification covers {published} reports. The following summary covers KL through KQ.')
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
