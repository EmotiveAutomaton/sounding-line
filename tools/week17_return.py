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


def inspect(k):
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
        return 'recover',last.name
    if (last/'CHILD.json').exists() and is_same_live_process(read(last/'CHILD.json')['native']):
        return 'running',last.name
    r=read(last/'RESERVATION.json')
    path=w.STATE/'blocks'/r['block']/'STATUS.json'
    if path.exists() and is_same_live_process(read(path)['native']) and read(path)['states'][name] in ('ready','running'):
        return 'waiting','Admitted in block '+r['block']
    return 'recover','Check reservation '+last.name


def refresh(coverage=False):
    handoff=w.poll()
    active=list(w.BASE)
    if (w.STATE/'A4-projection.json').exists():
        proof=read(w.STATE/'A4-projection.json')
        require(proof['operator']==filehash(REPO/'tools/week17_a4.py') and 'emogator-wav-projection' in handoff['slugs'],'Review A4')
        active.insert(active.index(w.RESERVE[0]),'DERIVE-emogator')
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
                    queued[unit]=dict(supervisor=path.stem,pending=doc['pending'])
    info=dict(at=at,states=states,handoff=handoff,dry=False,prospective=queued)
    atomic(w.STATE/'stage-status.json',info)
    label=dict(file='Verified locally, filing pending',recover='Inspect attempt',running='Running',
               waiting='Admitted',build='Build')
    lines=['# Week 17 · Stage 15 · KL through KQ','',
      'The roster remains open. No dry time has been recorded. Updated '+at+'.','',
      f'{n}/{len(active)} registered records verified locally ({n/len(active):.1%}). '
      f'{counts["running"]} running, {counts["waiting"]} admitted and {len(queued)} queued behind prerequisites. '
      'GitHub verification is a separate requirement. No Week 17 claim is released here.','',
      '[Registration](../design/stage-15/week17/DESIGN.md) · [Preflight review](../design/stage-15/week17/GPT_PREFLIGHT_REVIEW.md) · [Operations](../../results/phase_2_4_stage_15/WEEK17/OPS_LOG.md)','',
      '## Protected comparisons','',
      'Each comparison keeps its original place in the six-test Holm correction. A dash means no checked estimate is available.','',
      '| Order | Question | Lead | Independent implementation | 95% interval | Holm |',
      '|---:|---|---|---|---|---|']
    for i,(k,question) in enumerate(zip(w.LEADS,[
       'Does voice improve prediction beyond the words?',
       'Do hesitations help understanding and cost standing in different contexts?',
       'Does play reduce immediate Meaning while carrying forward other changes?',
       'Do aspects improve on broad traits?',
       'Can relief in one domain substitute for relief in another?',
       'Does feedback change the next decision under uncertainty?']),1):
        status='Pending'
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
            word='Tested on invented data, queued'
            e='Awaiting '+', '.join('W17-'+tag for tag in queued[k]['pending'])
            s='waiting'
        if s=='file':
            word='Bound locally' if k in w.BINDS else 'Verified locally'
            if k in w.CALS:
                gate=read(w.completed(k)/'RESULT.json')['decision']
                word='Calibration passed locally' if gate['passed'] else 'Calibration failed locally'
            e='Local report · publication pending' if (DEST.parent/'r48'/('W17-'+k+'.md')).is_file() else 'Verified · report pending'
        if s=='file' and (DEST.parent/'r48'/('W17-'+k+'.md')).is_file():
            e='[Local report](r48/W17-'+k+'.md) · publication pending'
        check=('W17-CHECK17-'+k+' · ' if k in w.LEADS else '')+e
        lines.append(f'| W17-{k} | {k.split("-")[0]} | {word} | — | {check} |')
        new.append(dict(host='local',card='W17-'+k,state=s,evidence=e,review_by=review))
    lines+=['','## Calibration timing','',
        'Each row is a complete synthetic bank. The first column of numbers measures the first panel of the first world in CPU seconds. The forecast adds 200 times the pilot of each world. The last column is measured CPU time including verification. These times do not stop any job.','',
        '| Bank | First panel | Forecast seconds | Actual seconds |','|---|---:|---:|---:|']
    for k in w.CALS:
        if states[k][0]!='file':
            continue
        d=w.completed(k)
        rows=read(d/'RESULT.json')['rows']
        values=[rows[0]['timing'],sum(t['forecast'] for t in rows),read(d/'COST.json')['cpu_seconds']]
        lines.append('| W17-'+k+' | '+' | '.join(f'{v:.4f}' for v in values)+' |')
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
