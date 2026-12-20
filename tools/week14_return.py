"""Week 14 release. Only draw from checked, settled local terminals."""
from runners.drive.cards import week14 as w
from runners.stage14.common import read, filehash, REPO, freeze, now
from tools import week14_block as admission, week14_selection as queue, week14_index as index, r48_reports as rr
from tools.week11_reports import save,field
from tools.week14_worlds import EXTRA as OVERLAY_WINDOWS
import argparse, hashlib, io, csv, json, subprocess, time, re
from datetime import datetime,timezone
from pathlib import Path

RELEASE=rr.EXCHANGE/'WEEK14_RETURN.md'
SIMULATIONS=queue.WORLDS + queue.STRESS
NS=rr.EXCHANGE/'NS1/S/dec19c/01-bind'
def scope(u):
    if u in queue.POLICY or u in SIMULATIONS:return 'synthetic'
    if u in ('BIND','CLOCK'):return 'fixture'
    if u in ('OVERLAY-stationary','OVERLAY-common','OVERLAY-planted','OVERLAY-lapse'):return 'synthetic'
    return 'exposed'
def git(*args):return subprocess.check_output(['git',*args],cwd=REPO).decode().strip()
def verify_panels(u, d, paths, aggregate, parent):
    """Rebuild the registered summary only after the bank has a final receipt."""
    import math
    paired = u in queue.CALIBRATIONS
    pin = w.digest(paths)
    expected = {f'panel-{j:03}.json' for j in range(200)}
    w.require({p.name for p in d.glob('panel-*.json')} == expected, 'Panel inventory')
    progress = read(d/'progress-panels.json')
    w.require(progress['finished'] == progress['total'] == 200, 'Partial bank')
    values = []
    for j, name in enumerate(sorted(expected)):
        rec = read(d/name)
        v = rec['values']
        w.require(rec['id'] == j and rec['pin'] == pin and rec['digest'] == w.digest(v),
                  'Panel identity or digest')
        w.require(len(v) == (4 if paired else 5) and all(math.isfinite(x) for x in v)
                  and v[1] <= v[2], 'Panel values')
        values.append(v)
    players = parent['sizes']['Own gain']
    passed = [v for v in values if v[0] > .005 and v[1] > 0]
    counts = {'Positive screens':len(passed), 'Complete refits':len(values)}
    if paired:
        counts['Generated players per panel'] = players
        counts['Also beats donor'] = sum(v[3] > 0 for v in passed)
    else:
        original = dict((k, x) for k, x, _ in parent['rows'])['Own gain']
        counts['Players'] = players
        counts['At least observed gain'] = sum(v[0] >= original for v in values)
        if u == 'OVERLAY-exchange':
            moved = values[0][4]
            w.require(0 < moved <= players and all(v[4] == moved for v in values), 'Exchange count')
            counts['Exchanged players'] = moved
        else:
            w.require(all(v[4] == 0 for v in values), 'Unexpected exchange')
    rows = {k:x for k,x,_ in aggregate['rows']}
    w.require(len(rows) == len(aggregate['rows']) == len(counts) + (0 if paired else 2)
              and all(rows.get(k) == n for k,n in counts.items()), 'Bank counts')
    if not paired:
        for key, col in [('Mean gain',0), ('Mean donor advantage of own term',3)]:
            mean = math.fsum(v[col] for v in values)/len(values)
            w.require(math.isclose(rows[key],mean,abs_tol=1e-14,rel_tol=1e-12), 'Bank mean')

def verify(u):
    d=queue.completed(u)
    x=queue.result(u)
    c=read(d/'COMPLETE.json')
    r=read(d/'RESERVATION.json')
    cost=read(d/'COST.json')
    f=w.STATE/'reviews'/r['review']['review']
    w.require(c['verified'] and c['review']==filehash(f)==r['review']['hash'] and c['cost_sha256']==filehash(d/'COST.json')
              and cost['reservation_sha256']==filehash(d/'RESERVATION.json') and
              read(d/'EXECUTE_JOB_USAGE.json')['exit_code']==0 and read(f)['unit']==u,'Receipt mismatch')
    paths=read(f)['pins']
    w.require(paths[str(w.SHEET)]==w.SHEET_HASH,'Review authority')
    if queue.units[u][0] in ('stationary','recovery_controls'):
        verify_panels(u,d,paths,x,w.result('OVERLAY-game'))
    if u in SIMULATIONS:
        from runners.drive.cards import week14_worlds as worlds
        pin=w.digest([u,paths])
        bank=[worlds.checked(read(d/f'world-{i:03}.json'),pin,i) for i in range(worlds.N)]
        w.require(len(list(d.glob('world-*.json')))==worlds.N+1 and read(d/'world-progress.json')['done']==worlds.N and
                  worlds.summary(bank)==(x['rows'],x['sizes'],x['intervals']),'Incomplete world bank')
    public=dict(unit=u,attempt=d.name,completed=c['at'],terminal_sha256=filehash(d/'COMPLETE.json'),
                result_sha256=c['result_sha256'],review_sha256=c['review'],cost_cpu_seconds=cost['cpu_seconds'],
                scope=scope(u),aggregate=x,operator_pins={Path(k).name:v for k,v in paths.items()
                     if Path(k).name.startswith('week14')},design=paths[str(w.DESIGN/'DESIGN.md')])

    public['additional_design_pins']={Path(k).name:v for k,v in paths.items() if Path(k).parent==w.DESIGN}
    w.require(all(n==1 for _,n in read(d/'THREADS.json')['pools']),'Threads')
    return public

PRED={
'BIND':'The cue can improve a forecast but cannot authorize a reversal.',
'CLOCK':'A noisy shared estimate alone produces apparent directional return.',
'OVERLAY-game':'An interaction with the player’s earlier preference may reduce held choice loss beyond recent choices and offers.',
'CHECK14-game':'A second roster grouping should reproduce the exact exposure counts.',
'PARAGON-discover':'A third direction may reduce simultaneous rating error beyond two directions.',
'PARAGON-transfer':'The first rank comparison may recur within the other diary. This refit does not test transport.',
'PARAGON-acts':'Reported context could predict the next form beyond prompt order and past frequency.',
'PARAGON-stability':'Nonlinear low-dimensional responses could create apparently stable additional axes.',
'REPAIR-paired0057':'Some adjacent answers may have overlapping prompt clocks.',
'REPAIR-role':'The respect slope could depend on whether the earlier role recurs.',
'LOOK-postlead':'The discrete reveal score may improve log loss after the first positive lead.',
'LOOK-switch':'The score may predict later decisions under joint exclusion of people and tasks.',
'SPOTLIGHT-coauthor':'Some previous menu resolutions may still be unavailable when the next menu opens.',
'DYAD-casino':'Early mentions may beat a prior on a different dialogue.',
'BST2009':'The observed points should form 95 triples but cannot supply absent paths.'}

PRED[queue.COMMON]='The frozen 0057 context forecast should improve on the frozen marginal in 0056 by more than .005 nats per observed item.'

PRED[queue.AUDIT]='An independent reconstruction should match the exact denominators, signs and three-decimal estimates and interval limits from the common diary comparison.'
PRED['OVERLAY-exchange']='Exchanging matched early histories should rarely clear both the 0.005-nat margin and positive lower bound.'
for k in SIMULATIONS:
    PRED[k]='Stable additional directions should be infrequent in one- and two-index worlds. Three well-separated profiles may support a second direction.'
for k in queue.CROSSOVER:
    PRED[k]='Matched contexts may give opposite differences for two of the four feelings. Concurrent pleasantness may also create a crossing.'
for k in queue.GEOMETRY:
    PRED[k]='A training-only map may improve held log probability by more than .005 nats per item over the marginal on new people in new situations.'
for k in queue.TIMING:
    PRED[k]='A graded trace or a precision term may add more than .005 nats per report beyond prior exposure and response.'
for k in queue.CALENDARS:
    PRED[k]='The eight-day windows and participant counts should match the earlier T52 calendar after incomplete pairs and day gaps are handled separately.'
for comparison in queue.POLICY:
    PRED[comparison]='A fitted low-cost policy should rarely produce a one-look gain above .005 nats per action with a positive lower bound.'
for comparison in queue.LOOK_TWO:
    PRED[comparison]='Allowing a second purchase contingent on the first answer may improve on one-look value by more than .005 nats per held action.'
for comparison in queue.LOOK_FLEX:
    PRED[comparison]='On held legal actions the residual one-look value may cut mean log loss by more than .005 nats relative to the flexible visible-state rival.'
for clock in queue.REBUILDS:
    PRED[clock]='The independent model should match player, decision and exposure counts, signs and rounded losses on the same clock.'
for clock in queue.SCALED:
    PRED[clock]=('The sham sign should give no private timing advantage.' if '-sham-' in clock else
                 'The lead is a falsification check only.' if clock.endswith('lead') else
                 'The immediate gain should exceed the recovery gain after scaling to the two prize outcomes.')

for clock in OVERLAY_WINDOWS:
    PRED[clock]=('Future feedback cannot support a real forecast. A similar gain weakens a time-specific account.' if clock.endswith('lead') else 'Private gain should be larger immediately after feedback than during recovery.')

for u in queue.CHECKS:
    PRED[u]='Independent construction and IRLS should recover identical support, direction and loss rounded to three decimals.'

PRED['OVERLAY-planted']='The screen should detect an imposed personal return beyond a matched donor.'
PRED['OVERLAY-lapse']='An impersonal lapse should rarely cross the private-return screen.'

def register(u,rec):
    x=rec['aggregate']
    tag='W14-'+u
    rows=[]
    for label,val,unit in x['rows']:
        lo,hi=x.get('intervals',{}).get(label,('',''))
        if u in queue.POLICY and unit=='nats per decision':
            w.require(x['sizes'][label]==20,'Policy panel denominator')
            unit='panels'
        rows.append(field(label,val,x.get('sizes',{}).get(label,''),lo,hi,unit=unit,
                          kind='control' if scope(u)!='exposed' or u.startswith('CHECK') else 'descriptive'))
    w.require(len(rows)==len(set(r['quantity'] for r in rows)),'Repeated label')
    dest=w.PUB/(u+'.json')
    save(dest,rec)
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    (rr.OUT/(tag+'.csv')).write_bytes(buf.getvalue().encode())
    title=x['question']
    src='[Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md).'
    body=x['method']+f" [Operator](../../../runners/drive/cards/week14_{w.UNITS[u][0]}.py)."
    basis='Exact bookkeeping only.' if scope(u)=='fixture' else 'Coverage or exploratory comparison only. No confirmatory conclusion.'
    if u == 'OVERLAY-stationary':
        basis=('This simulation measures false positives under stable player preferences. '
               'A count of 21 or more in 200 panels blocks the corresponding interpretation. '
               'Matching a small observed gain is a separate comparison.')
        src+=' [Stationary control](../../design/stage-15/week14/SHEET_2026-12-19.md).'
    if u == 'OVERLAY-common':
        src+=' [Common shift](../../design/stage-15/week14/RIVALS.md).'
        body='After an adverse gamble, lower the log odds of gambling on the next trial by 0.6 for every simulated player. Retain the original schedule and the stationary fitted preferences. '+body
        basis='A shared response has no private retrieval term. Hold the affected interpretation if 21 or more of 200 panels pass. Matching the observed gain alone does not meet the screen.'
    if u == 'OVERLAY-scaled-lead':
        basis='This diagnostic uses the next trial, unavailable at the time of choice. Keep the paired sham and all five windows together before interpretation.'
    if u in queue.CALIBRATIONS:
        src+=' [Paired simulation design](../../design/stage-15/week14/RECOVERY_CONTROLS.md).'
        body+=' Each panel uses the same returning-player schedules. Rebuild the choices, refit the models and compare the gain with a matched player’s history. Resample fitted losses by player 2,000 times per panel.'
        basis=('A fair coin replaces the early policy in the lapse component. This counts false positives in generated choices. Detection of a real signal requires a separate test.' if u == 'OVERLAY-lapse' else
               'This is a sensitivity check with a known signal in generated choices. Report the recovery count and donor comparison without a new threshold. Neither count tests human behavior.')
    if u == 'OVERLAY-exchange':
        src+=' [Exchange rule](../../design/stage-15/week14/RIVALS.md).'
        basis='Hold interpretation if at least 21 of the 200 exchanges pass the positive screen. Matching an observed gain near zero is a separate comparison. Matched self-selected histories need not be exchangeable.'
    if u == queue.AUDIT:
        src+=' [Independent diary reconstruction](../../design/stage-15/week14/CHECK_COMMON.md).'
        basis=('Technical agreement on the same diaries. No new cohort.' if [r[1] for r in x['rows'][:3]]==[6,11,10] else 'Discrepancy. Hold for review.')
    if u in queue.CALENDARS:
        src+=' [Daily item dictionaries and T52 calendar checks](../../design/stage-15/week14/DAILY_CLOCKS.md).'
        basis='Exact agreement with the earlier calendar is a prerequisite for a daily fit. It supplies no event timing or evidence of recovery.'
    if u in queue.EXTRA:
        src+=' [Common support and adverse observation](../../design/stage-15/week14/SELECTION.md).'
    if u in SIMULATIONS:
        src+=' [Generated comparison](../../design/stage-15/week14/WORLDS.md).'
        basis='Generated responses on the original opportunity grid. Over ten flags in a rank bank of 200 prevents interpretation. Passing one bank is insufficient.'
    elif u in queue.CROSSOVER:
        basis='Simultaneous within-person contrast only. Conditioning on a consequence can create opposite differences. Replication and nonlinear rivals are outstanding.'
    elif u in queue.DEPTH:
        src+=' [Reserve comparisons](../../design/stage-15/week14/RESERVE.md).'
        if u in queue.TIMING:
            src+=' [Prior cues](../../design/stage-15/week14/TRACES.md).'
            basis='Within-day associations only. Timing, selection and a stable response style can explain an apparent increment. No validated threshold or resolution marker.'
        else:
            basis='Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.'
            body+=' Size indexes the number of components. The ordinal arm uses a reduced-rank map. The other arms use hard centers, convex archetypes, sparse nonnegative factors or soft centers as named in the title.'
    if u in queue.POLICY:
        src+=' [Regenerated searches](../../design/stage-15/week14/LOOK_POLICY.md).'
        body+=' Losses and gains are in nats per decision. Size counts simulated panels. Each uses the same 2,500 exposed task schedules. Action includes stopping. Switch is conditional on continuation.'
        basis='Generated targets on exposed task schedules. Compare the fixed and regenerated panels under the same fitted generator. No permutation claim or human reading.'
    if u in queue.LOOK_TWO:
        src+=' [Optional second disclosure](../../design/stage-15/week14/LOOK_TWO.md).'
        basis='The rival has the same nonlinear cues and the exact one-look value. Compare legal actions including stop before interpreting switches. The path is selected and previously examined. No new process claim.'
    if u in queue.LOOK_FLEX:
        src+=' [Visible-state controls](../../design/stage-15/week14/LOOK_FLEX.md).'
        basis='Exploratory on previously examined choices. The legal-action score includes stop. Switching is conditional on continuation. A deterministic screen value supplies no exchangeable perturbation. The original transfer remains void.'
    if u in queue.REBUILDS:
        src+=' [Independent timing reconstruction](../../design/stage-15/week14/CHECK_SCALED.md).'
        basis='Technical agreement on the same players only.' if all(v==1 for _,v,_ in x['rows'][:2]) else 'Discrepancy. Hold for review.'
    if u == queue.COMMON:
        basis='Exploratory transfer between two previously examined diaries. The frozen forecast uses no target information. The recalibrated comparison uses local training frequencies. Simultaneous ratings and possible participant overlap limit interpretation.'
        src+=' [Common fields and frozen forecasts](../../design/stage-15/week14/COMMON_FIELDS.md).'
    if u in queue.SCALED:
        src+=' [Offer-scaled and sham clocks](../../design/stage-15/week14/SCALED_CLOCKS.md).'
    if u in queue.CHECKS:
        basis='Agreement verifies an implementation on the same observations. It cannot establish a mechanism.' if all(r[1]==1 for r in x['rows'][:2]) else 'Discrepancy. Hold for review.'
        src+=' [Independent protocol](../../design/stage-15/week14/CHECK_WINDOWS.md).'
    return dict(week=14,question=title,short=' '.join(title.split()[:15]),record=dest.relative_to(REPO).as_posix(),
        prediction=PRED.get(u,'A rival without private retrieval should rarely clear the complete predictive screen.'),source=src,sample=x['sample'],method=body,verdict='description',
        basis=basis,limit=x['limit'],headline=x.get('headline',rows[0]['quantity']),status='Aggregate release',
        withheld='No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.',
        **{'class':'P'})


BASE=w.PUB.relative_to(REPO).as_posix()
OPS=w.PUB/'OPS_LOG.md'

def payload(peer):
    obj=next(json.loads(s) for s in w.SHEET.read_text(encoding='utf8').splitlines() if s.startswith('{"schema":"NS1.2"'))
    obj['to']=peer
    return (json.dumps(obj,allow_nan=False,ensure_ascii=False,separators=(',',':'))+'\n').encode()

def check_stream(data,peer,expected,seen):
    w.require(peer in ('G','T') and data==payload(peer) and hashlib.sha256(data).hexdigest()==expected,'Invalid stream')
    x=json.loads(data)
    key=tuple(x[k] for k in ['from','to','id','revision'])
    w.require(x['to']==peer and x['report']=='INDEX.md' and seen.setdefault(key,data)==data,'Stream collision')

def exchange(records,specs,stamp):
    bind=records['BIND']
    gain=dict((k,v) for k,v,_ in bind['aggregate']['rows'])['Net gain at 65 percent']
    w.require(gain==json.loads(payload('G'))['estimate'],'Fixture mismatch')
    NS.mkdir(parents=True,exist_ok=True)
    m=NS/'manifest.json'
    if not m.exists():
        text="""# W14 · Source binding and REVISION-1

The cue costs 0.05. For balanced futures it improves expected accuracy by 0.15 at reliability 0.65. Net gain is 0.10. It provides information about a later reversal and cannot cancel a current instruction. [Enumeration](../../../../r48/W14-BIND.md).

[Cutoffs and exclusions](../../../../../design/stage-15/week14/FIELDS.md) apply before prediction. The phone game observes outcomes of chosen gambles only. Diary reports cannot date the start of a feeling. Search uses visible cells only. CaSiNo roles are local to a dialogue. A CoAuthor edit keeps its original option and an unresolved menu supplies no outcome. BST paths are missing. Neither stream contains fitted results or human records. No receipt or replay by another project is assumed.
"""
        files={'INDEX.md':text.encode(),**{'to-'+peer+'.jsonl':payload(peer) for peer in 'GT'}}
        for name,b in files.items():
            dest=NS/name
            if dest.exists():w.require(dest.read_bytes()==b,'Changed snapshot')
            else:dest.write_bytes(b)
        commit=git('log','-1','--format=%H','--','docs/design/stage-15/week14/SHEET_2026-12-19.md')
        w.require(len(commit)==40,'Missing registration')
        freeze(m,dict(schema='NS1.2',sender='S',utc=stamp,registration_commit=commit,
                      source=bind['additional_design_pins'],operators=bind['operator_pins'],release_class='P fixture',
                      seed=0,split='exact-enumeration-v1',files={k:dict(bytes=len(v),lines=len(v.splitlines()),
                      sha256=hashlib.sha256(v).hexdigest()) for k,v in files.items()}))
    listing=read(m)['files']
    w.require(set(listing)=={'INDEX.md','to-G.jsonl','to-T.jsonl'},'Invalid paths')
    seen={}
    for name,meta in listing.items():
        data=(NS/name).read_bytes()
        w.require(len(data)==meta['bytes'] and len(data.splitlines())==meta['lines'] and filehash(NS/name)==meta['sha256'],'Stale snapshot')
        if name.endswith('.jsonl'):
            for _ in range(2):check_stream(data,name[3],meta['sha256'],seen)
            try:check_stream(data+b'!',name[3],meta['sha256'],seen)
            except ValueError:pass
            else:raise ValueError('Accepted corrupt copy')
    w.require(len(seen)==2,'Bad replay count')
    parent=NS.parents[1]/'INDEX.md'
    if 'dec19c/01-bind/' not in parent.read_text(encoding='utf8'):
        parent.write_bytes(parent.read_bytes()+b'\n[Week 14 first binding and permission fixture](dec19c/01-bind/INDEX.md)\n')

def report_states(status, records, at):
    """Check the start window even for jobs behind a full set of workers.

    A dispatcher can stop scanning a plan at the first occupied slot. Never
    change the plan, reclassify a running job or count a hold as a completion.
    """
    result = dict(status)
    for unit, state in status.items():
        if unit not in records and state == 'ready' and admission.eligible(unit, at) == 'clock':
            result[unit] = 'held clock'
    return result


def build():
    records={u:verify(u) for u in w.UNITS if queue.completed(u)}
    specs=read(rr.SPECS)
    for u,r in records.items():
        key='W14-'+u
        if key in specs:
            w.require(read(REPO/specs[key]['record'])==r,'Changed landing')
        else:specs[key]=register(u,r)
    save(rr.SPECS,specs)
    rr.build()
    index.build()
    stamp=now()
    exchange(records,specs,stamp)
    rows=[]
    local_profile=('Gear 1 limits new work to one job. Existing workers share two logical CPUs while they finish.'
                   if queue.width()==1 else 'Gear 2 permits up to five shared workstation CPU jobs.')
    status={}
    queued={}
    continuations={}
    first_review={}
    for folder in sorted((w.STATE/'blocks').glob('*')):
        if (folder/'STATUS.json').is_file():
            states=read(folder/'STATUS.json')['states']
            plan=read(folder/'PLAN.json')
            if (folder/'CONTINUATION.json').is_file():
                cont=read(folder/'CONTINUATION.json')['evidence']
                if len(plan['items'])==1:
                    continuations[plan['items'][0]['unit']]=cont['forecast']
            # Transferring the same review to a successor preserves its original wait.
            for item in plan['items']:
                k=item['unit']
                key=(k,item['hash'])
                first_review.setdefault(key,datetime.fromisoformat(plan['at']).timestamp())
                if k in states:
                    status[k]=states[k]
                    queued[k]=first_review[key]
    status=report_states(status, records, datetime.fromisoformat(stamp).timestamp())
    clock_held={u for u,v in status.items() if v=='held clock' and u not in records}
    used=0.
    reserved=0.
    for u,(_,peak,cap,forecast,parents) in w.UNITS.items():
        attempts=[]
        for d in (queue.root_for(u)/u,queue.root_for(u)/(u+'-repair1')):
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
            state='[report](r48/W14-'+u+'.md)'
        elif any(x not in records for x in parents):state='needs '+', '.join(x for x in parents if x not in records)
        elif state=='building' and not queue.eligible_quick(u):state='fixture review'
        if u in continuations:
            forecast=f"{forecast} full / {continuations[u]} remaining"
        rows.append(f"| {u} | {state} | {', '.join(attempts) or '—'} | {forecast} | {cap} |")
    ready=[u for u,v in status.items() if v=='ready' and u not in records]
    running=[u for u,v in status.items() if v=='running' and u not in records]
    waiting=max([max(0,time.time()-queued[u]) for u in ready]+[0])/3600
    initial=sum(u in records for u in w.INITIAL)
    line=(f"{len(ready)} reviewed unit{'s' if len(ready)!=1 else ''} waiting, longest queued {waiting:.2f} h." if ready else f'Ready list empty at {stamp[:19]} UTC. No eligible unit waiting.')
    if clock_held:
        line+=f' {len(clock_held)} outside the start window.'
    line+=f' {len(running)} running. {len(records)}/{len(w.UNITS)} registered units complete locally ({len(records)/len(w.UNITS):.1%}). {(queue.FINAL-time.time())/3600:.2f} hours to Sunday handoff.'
    def score(u,key):
        x=records[u]['aggregate']
        value=next(v for k,v,_ in x['rows'] if k==key)
        a,b=x['intervals'][key]
        return f'{value:.7f} [{a:.7f}, {b:.7f}]'
    def price(u):return f"{records[u]['cost_cpu_seconds']:.2f} CPU-seconds"
    timing=['## Timing after a gamble','',
        'The five clocks use the same 4,240 returning players and 359,227 decisions. Each row compares a direct model with the added personal interaction. Positive gain favors the added term. The lead uses information from the following trial and cannot be used in a real forecast. Intervals resample fitted player losses.','',
        '| Clock | Gain in nats per decision [95% interval] | Advantage over the donor [95% interval] | Successful attempt |',
        '|---|---:|---:|---:|']
    for u in OVERLAY_WINDOWS:
        if u in records:
            timing.append(f"| [{u}](r48/W14-{u}.md) | {score(u,'Own gain')} | {score(u,'Own advantage over donor')} | {price(u)} |")
    if all(u in records for u in OVERLAY_WINDOWS):
        timing.extend(['','All five estimates fall below the registered .005-nat margin. Keep the direct model on this panel. The signal may depend on the specific offer history or the decision to return. This comparison cannot establish whether an earlier routine survives. The [independent checks](../design/stage-15/week14/CHECK_WINDOWS.md) test implementation agreement on the same people. STALLED · DESCRIPTIVE ONLY.'])
    if all(u in records for u in queue.CHECKS):
        agreed=sum(all(row[1]==1 for row in records[u]['aggregate']['rows'][:2]) for u in queue.CHECKS)
        timing.extend(['',f'Independent reconstruction matched the denominators, signs and losses rounded to three decimals in {agreed} of five clocks. The two implementations use the same people. Hold any discrepancy for review. The [paired simulation controls](../design/stage-15/week14/RECOVERY_CONTROLS.md) test whether a return can be detected and whether a lapse can mimic it.'])
    if 'OVERLAY-stationary' in records:
        control={k:v for k,v,_ in records['OVERLAY-stationary']['aggregate']['rows']}
        total=control['Complete refits']
        passed=control['Positive screens']
        matched=control['At least observed gain']
        timing.extend(['','## Stable preferences as a control','',
            f"In the [stationary simulation](r48/W14-OVERLAY-stationary.md), {passed} of {total} panels cleared both the .005-nat threshold and the positive lower bound. In {matched} of {total} panels the simulated gain reached the observed gain, which was slightly negative. These counts answer different questions. A model can match the observed result without showing a useful advantage. Keep the direct forecast and assess the other controls separately."])
    if all(u in records for u in queue.CALIBRATIONS):
        timing.extend(['', '## Paired checks on generated choices', '',
            'After a low draw, a simulated player sometimes used the earlier choice rule again. In the paired simulation a fair coin took its place. Both used the same initial schedules and random seeds. Later choices could change which gambles occurred.', '',
            '| Simulation | Panels | Players per panel | Cleared the screen | Also beat the matched history | CPU-seconds |',
            '|---|---:|---:|---:|---:|---:|'])
        for unit, label in [('OVERLAY-planted', 'Earlier rule'), ('OVERLAY-lapse', 'Fair coin')]:
            rec = records[unit]
            counts = {k: v for k, v, _ in rec['aggregate']['rows']}
            timing.append(f"| [{label}](r48/W14-{unit}.md) | {counts['Complete refits']} | {counts['Generated players per panel']:,} | {counts['Positive screens']} | {counts['Also beats donor']} | {rec['cost_cpu_seconds']:.2f} |")
        timing.extend(['', 'The screen required a gain above 0.005 nats per choice and a positive lower interval bound. These checks measure sensitivity to the particular signal imposed here and false alarms under random lapses. They leave open whether the test could detect a weaker signal or distinguish why a person returned to a previous choice. [Design and limits](../design/stage-15/week14/RECOVERY_CONTROLS.md).'])
    if queue.COMMON in records:
        a=records[queue.COMMON]['aggregate']
        counts={k:v for k,v,_ in a['rows']}
        timing.extend(['', '## A forecast across diaries', '',
            f"Someone describes a social encounter. Do five ratings about how others treated them help predict their twelve feelings in that same report? We froze both forecasts on {counts['0057 retained people']:,} people in diary 0057 before loading the second diary. We compared them on {counts['0056 retained reports']:,} reports from {counts['0056 retained people']:,} people in 0056, giving each person equal weight.", '',
            f"Adding the social ratings reduced loss by {score(queue.COMMON,'Frozen context gain')} nats per item against the frozen frequency forecast. Adjusting the predictions with local training frequencies saved a further {score(queue.COMMON,'Recalibration gain')} nats per item. Only the first comparison uses no target information. The intervals resample people. {price(queue.COMMON)} for the successful attempt.", '',
            'The ratings were simultaneous. A common response style could help both forecasts, and the two studies may share participants. This exploratory comparison cannot establish an independent replication, a causal direction or a geometry of emotion. [All estimates and exclusions](r48/W14-PARAGON-common.md) · [Common fields](../design/stage-15/week14/COMMON_FIELDS.md).'])
    if queue.AUDIT in records:
        match=records[queue.AUDIT]['aggregate']['rows']
        status_text='Computational agreement only.' if [v for _,v,_ in match[:3]]==[6,11,10] else 'Quarantine the discrepancy.'
        timing.extend(['', f"The [independent tabulation](r48/W14-CHECK14-common.md) matched {match[0][1]}/6 counts, {match[1][1]}/11 signed estimates and {match[2][1]}/10 interval endpoints under the registered precision rule. {status_text} {price(queue.AUDIT)}."])
    if 'OVERLAY-exchange' in records:
        counts={k:v for k,v,_ in records['OVERLAY-exchange']['aggregate']['rows']}
        timing.extend(['', '## Swapping early histories', '',
            f"Keep later choices and offers in place, then give each of {counts['Exchanged players']:,} players a matched player’s early history. In {counts['At least observed gain']} of {counts['Complete refits']} refits the gain reached the observed gain, which was slightly negative. Only {counts['Positive screens']} cleared the practical margin with a positive lower bound. These are different tests. A history can match a weak forecast without making a useful one. The matching rule cannot make the histories interchangeable by design. [Exchange report](r48/W14-OVERLAY-exchange.md).",
            '', 'The first attempt cost 41,992.5625 CPU-seconds. The remaining six panels cost '+price('OVERLAY-exchange')+'. All 194 earlier panels were preserved.'])
    if all(k in records for k in queue.REBUILDS):
        agreed=sum(all(v==1 for _,v,_ in records[k]['aggregate']['rows'][:2]) for k in queue.REBUILDS)
        timing.extend(['', '## Independent verification of the ten clocks', '',
            f'We rebuilt the five offer-scaled comparisons and their five sham controls from the original plays. The independent implementation matched the three sample counts, signs and three-decimal loss comparisons in {agreed} of ten checks. It used {sum(records[k]["cost_cpu_seconds"] for k in queue.REBUILDS):.3f} CPU-seconds across 150 model folds. A mismatch holds its own comparison for inspection. This verifies computation on the same players. It adds no new cohort. [Check design](../design/stage-15/week14/CHECK_SCALED.md).'])
    for group, heading, question in [
        (queue.LOOK_FLEX, 'What one more clue buys', 'Could a searcher relying on price, importance, proximity and the current gap look as if she computed the expected payoff of a clue? The extra feature is the exact one-reveal value.'),
        (queue.LOOK_TWO, 'The option to look again', 'Would a first answer be worth buying because it could make a second purchase attractive? The rival already uses flexible visible cues and the one-reveal value. The added term prices the option to buy another clue after seeing the first answer.')]:
        if not all(k in records for k in group):
            continue
        timing.extend(['', '## '+heading, '', question, '',
            'These are human decisions in 2,500 previously examined random-price trials. For example, imagine a searcher facing a small lead with two partly paid clues. She can finish the cheaper one, switch, or stop. The first two columns of gains include stopping. The last two concern switching options among those who continue. Positive values favor the longer calculation. Intervals resample fitted losses by person or by problem, 2,000 times. All gains are in nats per decision.', '',
            '| View and held groups | Actions | Action by person | Action by problem | Switch by person | Switch by problem | CPU time |',
            '|---|---:|---:|---:|---:|---:|---:|'])
        for k in group:
            counts={h:v for h,v,_ in records[k]['aggregate']['rows']}
            cells=[score(k,metric+' by '+axis+' gain') for metric in ('Action','Switch given continuation') for axis in ('person','task')]
            timing.append(f"| [{k}](r48/W14-{k}.md) | {counts['Held actions']:,} | "+' | '.join(cells)+' | '+price(k)+' |')
        main=records[group[0]]['aggregate']
        metric='Action by person gain'
        observed=next(v for h,v,_ in main['rows'] if h==metric)
        screen=observed>.005 and main['intervals'][metric][0]>0
        reading=('The lead comparison clears the descriptive margin.' if screen else 'The lead comparison does not establish a useful gain above .005 nats with a positive lower bound.')
        timing.extend(['',reading+' It holds out both people and problems on all after-reveal decisions. The other views start immediately after a completed reveal or at the first positive lead. Selection into those views can change the comparison. Rebuild choices and stopping under cheaper policies before interpreting the difference. The older transfer test stays void. OPENED · DESCRIPTIVE ONLY.'])
    banks=[u for u in queue.POLICY if u in records]
    if banks:
        timing.extend(['','## Search decisions under a fitted rule','',
            'Imagine a simulated searcher who has paid for half a clue. A fitted rule can buy the rest, switch or stop without calculating the value of another look. In the path condition each decision changes the next screen. The fixed condition redraws the action on the screens the original players reached. The difference tests whether selection into a lead can create an apparent advantage.', '',
            'Each completed control uses 20 generated panels of 2,500 task schedules. Positive gain means that adding one-look value reduced loss in nats per action, including stops. Brackets show 95% intervals across panels. Counts show how often gain exceeded .005 with a positive lower bound within that panel. The linked tables also cover switches among those who continued.', '',
            '| Generator and condition | Decision point | Gain by person | Gain by problem | Passes by person | Passes by problem |',
            '|---|---|---:|---:|---:|---:|'])
        for u in banks:
            counts={h:v for h,v,_ in records[u]['aggregate']['rows']}
            w.require(counts['Completed panels']==20 and counts['Source trials per panel']==2500,'Incomplete search control')
            for view,label in [('revealed','After a reveal'),('leader','First lead')]:
                prefix=view+' action '
                gains=[score(u,prefix+axis+' gain') for axis in ('person','task')]
                passes=[str(counts[prefix+axis+' screens'])+'/20' for axis in ('person','task')]
                timing.append(f"| [{u}](r48/W14-{u}.md) | {label} | "+' | '.join(gains+passes)+' |')
        timing.extend(['',f'{len(banks)} of four controls complete. Any pass under the cheap rule shows a possible false alarm. Twenty draws cannot establish specificity. Compare matched conditions within each generator. The task schedules were previously examined and the decisions here are simulated. The earlier transfer remains void. PRELIMINARY · SIMULATION ONLY.',''])
    if any(u in records for u in queue.DEPTH):
        timing.extend(['','## Repeat cues and unfamiliar settings','',
            'Consider a person who reports criticism after several quiet encounters. The [profile comparison](../design/stage-15/week14/RESERVE.md) withholds both the person and the specific combination of five social cues. It asks whether a model of the other forms can anticipate this set of simultaneous ratings. A person-specific explanation or response style can still fit the same pattern.',
            '', 'The [history comparison](../design/stage-15/week14/TRACES.md) asks whether the same level of criticism means something different after a sequence of earlier reports. The current cue is already visible. Earlier exposure alone cannot establish a resolved expectation. Each link below gives the full curve or all supported time bands.',''])
        for key in queue.DEPTH:
            if key in records:
                timing.append(f"- [{key}](r48/W14-{key}.md) · {price(key)}.")
    run_worlds = [u for u in running if u in SIMULATIONS]
    wait_worlds = [u for u in ready if u in SIMULATIONS]
    timing.extend(['','## Reserve work','',
        f"The [generated controls](../design/stage-15/week14/WORLDS.md) and [observation stress comparisons](../design/stage-15/week14/SELECTION.md) include {len(SIMULATIONS)} individual banks of 200 searches, with {len(run_worlds)} running, {len(wait_worlds)} in live plans and {sum(u in records for u in SIMULATIONS)} complete. The roster is larger than the available window. A forecast does not reserve CPU time. Banks that miss admission stay outside the evidence.",''])
    if clock_held:
        timing.extend(['The start window closed for the following jobs before a slot opened. '
            'Admission requires a start before the freeze and room for twice the registered forecast plus 120 seconds before drain. '
            'These jobs remain unfinished. Recheck their original IDs in the next authorized window.', '',
            *[f'- {u}' for u in sorted(clock_held)], ''])
    report=f"""{line}

# Week 14 · Player timing return

Snapshot {stamp}. [Sheet](../design/stage-15/week14/SHEET_2026-12-19.md) · [Methods and evidence](../../results/phase_2_4_stage_15/WEEK14/METHODS.md) · [Operations](../../results/phase_2_4_stage_15/WEEK14/OPS_LOG.md) · [First exchange](NS1/S/dec19c/01-bind/INDEX.md)

[Full sheet coverage and reopening conditions](WEEK14_COVERAGE.md)

The opening wave accounts for {initial}/{len(w.INITIAL)} locally complete. The denominator above counts registered units once across retries. The full sheet uses named rows, which can require many such units. Local completion requires a verified receipt. Publication requires a separate remote check.

## Three decisions worth checking

**A player loses a gamble.** Does the next bet resemble that player’s early habits? Across 4,240 returning players, adding the personal interaction to a direct forecast changed held loss by {score('OVERLAY-game','Own gain')} nats per choice. Its advantage over the donor was {score('OVERLAY-game','Own advantage over donor')}. The subset where an informative gamble preceded disagreement included 814 players. Their choices cannot separate a change in willingness to take risks from retrieval of a past routine. Keep the cheaper predictor. The rival panels below test how often other explanations can match the observed gain. OPENED · DESCRIPTIVE ONLY. {price('OVERLAY-game')}.

**A searcher has a leader.** On 11,524 subsequent decisions, adding the value of a reveal gained {score('LOOK-switch','Participant gain')} nats per decision when averaging by person and {score('LOOK-switch','Task gain')} when averaging by task. The latter interval includes zero. The selected path to a lead and unequal task difficulty can both matter. Test the same rule on regenerated search paths before changing a search policy. OPENED · DESCRIPTIVE ONLY. {price('LOOK-switch')}.

**Two people bargain over supplies.** After four records, issue mentions helped predict the most valued item across 1,030 dialogues, including 570 roles with no mention. Calibrated counts gained {score('DYAD-casino','Calibrated mention gain')} nats per role over the training prior. A cheap count already carries information. The same person might also occur in several dialogues. Require verified person separation before inferring generalization to new negotiators. PROMISING · DESCRIPTIVE ONLY. {price('DYAD-casino')}.

Positive gain means lower loss than the rival. Brackets show fitted-sample resampling intervals. None of these first estimates establishes a mechanism or licenses a change to an assistant.

{chr(10).join(timing)}

## Admission and accounting

Started 2026-12-19 10:53:55 UTC. {local_profile} No GPU loan. Settled attempts used {used:.3f} CPU-seconds including all unsuccessful attempts. The exchange retry preserved 194 verified panels. Its forecast covers only the six missing panels. The original charge and the per-attempt limit remain in the table. Open reservations total {reserved:,}. Protect 135,000 of 900,000 for checking and respect the smaller shared allowance. The prior Sunday return remains due. Three rival banks and two paired controls each target 200 panels. The two added controls share seeds and fit predictions separately. Preserve the checkpoints even if a bank cannot finish.

| Registered unit | Status or report | Attempts in CPU-seconds | Planning seconds | Cap |
|---|---|---|---:|---:|
"""+'\n'.join(rows)+"""

## Coverage and reopening conditions

The table links each completed unit to the prediction, population, paired results, limitations, withholding rule, operator and numerical table. All human comparisons here use exposed sources. Full verification and new evidence have separate roles. The second eligibility count checks the roster only.

- OVERLAY. Keep the three rivals separate. Check the timing reconstruction before extending full play dynamics, donor opposition and within-player return after checking timing and offer paths. CoAuthor needs resolved histories. Stack and Schola need qualified histories and permitted event clocks.
- PARAGON. The first second-diary estimate is a separate refit. The transport reference freezes five social ratings and twelve outputs. Situation holdouts, response contrasts, ordinal competitors and time-use comparisons remain distinct. No promotion from simultaneous ratings.
- REPAIR. The first timing and role counts leave onset and identity uncertain. The [0039 and 0072 calendar checks](../design/stage-15/week14/DAILY_CLOCKS.md) follow the four search controls. Each requires the original T52 counts before a daily fit. Require a defensible reference clock before interpreting reactivation or certainty.
- LOOK and SPOTLIGHT. The [flexible comparisons](../design/stage-15/week14/LOOK_FLEX.md) covered all 105 folds. The [two-look comparison](../design/stage-15/week14/LOOK_TWO.md) adds the option of a second purchase. The [search controls](#search-decisions-under-a-fitted-rule) compare regenerated searches with fixed prefixes under two fitted policies. Separate menu availability from resolution and later retention. Verify a lawful attention measure before the monotropy branch.
- DYAD and MEANING. Check feasible allocations against the observed deal and carry disagreement forward. Require a verified opportunity to return before persistence or editing analyses. A dialogue role cannot identify repeat negotiators.
- HARD14 and CHECK14. BST lacks the original paths. Independent fitting, source reconstructions and disclosure checks remain separate from the roster count. Protect them before extending secondary grids.

At the original five-slot capacity the requested threefold buffer would require up to 360 worker-hours. It is not met. Do not count missing sources, proposed comparisons or unused ceilings as ready hours. The [five temporal contrasts](../design/stage-15/week14/WINDOWS.md) have completed. All five original timing checks have finished. The [ten independent scaled and sham checks](../design/stage-15/week14/CHECK_SCALED.md) are complete. The nine flexible LOOK comparisons took 393.344 CPU-seconds against 6,480 forecast. The nine two-look comparisons took 379.297 CPU-seconds against 3,240 forecast. The four [policy controls](../design/stage-15/week14/LOOK_POLICY.md) cover 80 generated panels. At launch they represented 7.89 forecast CPU-hours. The first 20-panel control used 2,943.766 CPU-seconds in 49.5 elapsed minutes. The median panel took 149.6 seconds. The other policies may run at different rates. The two daily checks add 180 forecast CPU-seconds. The threefold buffer remains short. The [paired simulation controls](../design/stage-15/week14/RECOVERY_CONTROLS.md) share schedules and have separate limits. The ten original [offer-scaled and sham checks](../design/stage-15/week14/SCALED_CLOCKS.md) are complete. The [common diary comparison](../design/stage-15/week14/COMMON_FIELDS.md) and its independent check are complete. The comparison fits the source before loading the second diary and reports local calibration separately. See the [Saturday operating check](../../results/phase_2_4_stage_15/WEEK14/OPS_LOG.md#saturday-throughput-and-reserve) for the measured rates and the shortfall. Additional sources still require qualification. Sunday starts close at 14:00 UTC, drain at 15:30, seal at 16:15 and handoff at 17:00. Tuesday remains a reserve horizon only.
"""
    RELEASE.write_bytes(report.encode())
    print(line)

def confirm():
    head=git('ls-remote','origin','refs/heads/main').split()[0]
    w.require(head==git('rev-parse','HEAD')==git('rev-parse','origin/main'),'Remote head mismatch')
    paths=[rr.SPECS,rr.DIGEST,RELEASE,*NS.glob('*')]
    paths.extend([OPS,NS.parents[1]/'INDEX.md'])
    names=[]
    for p in w.PUB.glob('*.json'):
        u=p.stem
        names.append(u)
        w.require(verify(u)==read(p),'Receipt mismatch')
        paths.extend([p,rr.OUT/('W14-'+u+'.md'),rr.OUT/('W14-'+u+'.csv')])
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
