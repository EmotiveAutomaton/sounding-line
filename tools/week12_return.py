"""Week 12 opening and current inventories from immutable reviews and native receipts."""
from datetime import datetime as DT,timezone
from pathlib import Path
import sys
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'tools'))
from runners.stage14.common import read,filehash
from runners.drive.cards import week12 as w
from tools import week11_block as block,week11_queue as q,r48_reports as rr
from tools.week12_filing import PUBLIC,RAW,STATE,save
import codex_watch as watch


def roster():
    yield from w.START
    yield 'X23-anchor'
    yield from ('X23-grid-'+str(i) for i in (14,30,56,120,365))
    yield from w.FOLLOW
    data=read(PUBLIC/'HARD-list.json')['aggregate']
    for branch in ('replay','halves','early'):
        for fit in data['rows']:
            if fit[branch]:
                yield 'HARD-'+fit['key']+'-'+branch
    yield 'HARD-table'
    yield 'X23-map'
    yield from w.EXPLORATORY


def collect(verified):
    snap=block.snapshot()
    gear=1 if (STATE/'LOCAL_GEAR1.json').is_file() else 2
    now=DT.now(timezone.utc)
    actual={}
    armed={}
    needs={}
    for num,v in sorted(snap['blocks'].items(),key=lambda item:int(item[0])):
        if int(num)<152:continue
        for i in v['units']:
            if not i['unit'].startswith(w.PREFIX):continue
            armed.setdefault(i['unit'],DT.fromisoformat(v['armed']))
            needs.setdefault(i['unit'],i['needs'])
            actual[w.name(i['unit'])]=i
    # Count wait conservatively from the immutable review, including any time
    # spent between validation and arming, until the metered reservation.
    periods=[]
    charges=0.
    retired={}
    for handoff in STATE.glob('block-*/pitch-admission-handoff.json'):
        record=read(handoff)
        for unit,digest in record['logs'].items():
            if filehash(handoff.parent/(unit+'.log'))!=digest or (RAW/unit/'RESERVATION.json').exists():
                raise ValueError('An archived pre-admission attempt changed')
            retired[unit]=DT.fromisoformat(record['at'])
    for unit,start in armed.items():
        folder=RAW/unit
        reviewed=DT.fromtimestamp((STATE/'reviews'/(unit+'.json')).stat().st_mtime,timezone.utc)
        if (folder/'COST.json').is_file():
            charges+=read(folder/'COST.json')['charged_cpu_seconds']
        stop=DT.fromisoformat(read(folder/'RESERVATION.json')['at']) if (folder/'RESERVATION.json').exists() else now
        prior=[RAW/dep/'COMPLETE.json' for dep in needs[unit] if dep.startswith(w.PREFIX)]
        if any(not p.exists() for p in prior):
            continue
        ready=max([min(reviewed,start)]+[DT.fromtimestamp(p.stat().st_mtime,timezone.utc) for p in prior])
        periods.append((ready,retired.get(unit,stop)))
    since=end=None
    gaps=[]
    for start,stop in sorted(periods):
        if end is None or start>end:
            if end is not None:gaps.append((end,start))
            since=start
        end=max(stop,end) if end is not None else stop
    dry=end<now
    if dry:since=end
    fault=sum(max(0,(b-a).total_seconds()) for a,b in periods)/3600
    terminal={}
    for k in roster():
        a=actual.get(k)
        status='blocked'
        note='Sounding Line is building the independent replay from the original inputs.'
        if k in w.EXPLORATORY:note='Sounding Line is building and validating this follow-up.'
        elif k=='HARD-table':note='Sounding Line awaits the replay and split dispositions.'
        elif k=='X23-map':note='Sounding Line awaits the five complete lengths.'
        elif k.endswith(('-halves','-early')):note='Sounding Line will run this after the replay queue.'
        if a:
            unit=a['unit']
            phase=a['state']
            if phase=='complete':
                if not (PUBLIC/(k+'.json')).is_file():
                    note='Sounding Line is verifying the terminal and preparing its report.'
                elif k not in verified:note='Sounding Line is verifying publication of the filed report.'
                else:
                    status='landed'
                    note='[Report and figures](r48/W12-'+k+'.md)'
            elif phase=='running':
                status='running'
                note=f'Workstation in Gear {gear}.'
            elif phase=='starting':
                status='runnable'
                note='The dispatcher is checking the inputs and the shared memory reserve. No confirmed worker yet.'
            elif phase=='queued':
                status='runnable'
                pending=[w.name(dep) for dep in a['needs'] if dep.startswith(w.PREFIX) and not q.successful(dep)]
                if pending:
                    status='blocked'
                    note='Sounding Line is serializing the archive check behind '+', '.join(pending)+'.'
                else:
                    reason=q.headroom(read(STATE/'reviews'/(unit+'.json')))
                    note='Reviewed and queued. '+('The workstation admission check is waiting on '+reason+'.' if reason else 'Eligible at the next dispatcher check.')
            else:note='Sounding Line is reconciling '+phase+'.'
        terminal[k]=dict(status=status,note=note)
    count=Counter(v['status'] for v in terminal.values())
    nowtext=now.strftime('%d %B %H:%M UTC')
    first='The ready list has been '+('empty' if dry else 'nonempty')+' since '+since.strftime('%d %B at %H:%M:%S UTC')+'.'
    extra=sum(terminal[k]['status']=='landed' for k in w.EXPLORATORY)
    total=len(w.EXPLORATORY)
    first+=f" {count['landed']-extra} of {len(terminal)-total} original units and {extra} of {total} exploratory follow-ups ({100*extra/total:.1f}%) landed as of {nowtext}."
    lines=[first,'','# Week 12 · Round 45','',
           'The Week 11 closing table takes priority at 04:00 UTC on December 19. The earlier reports remain [on file](WEEK11_RETURN.md). All earlier inventoried studies have reports.','',
           f'The original sheet opened in Gear 2. The workstation now uses Gear {gear} on the existing shared CPU budget. Spark has no assigned job on this sheet. No sealed or paid call was made. [Original design](../design/stage-15/week12/DESIGN.md) · [Exploratory follow-ups](../design/stage-15/week12/FOLLOWUPS_2026-12-18.md).','',
           'The [HARD inventory](WEEK12_HARD.md) expands 32 reports into 42 separate estimates. It schedules 42 replays, 42 splits by people and 19 time splits. MD1 and both ADP1 estimates use first plays only. Their initial time flags were corrected before replay. The two pooled tables count as units.','',
           f"**Dispatch fault accounting.** {fault:.4f} slot-hours is the conservative upper bound on ready work waiting beside a free slot. It includes every second from review to reservation, including dispatcher polling and waits for the shared memory floor. The floor still applies with a nominally free slot. Settled Week 12 use totals {charges:,.2f} CPU-seconds. Open reservations are separate.",'',
           'Each row is one report. A pending independent implementation belongs to Sounding Line. The order follows section 5.','',
           '| Unit | State | Evidence or next action |','|---|---|---|']
    if 'HARD-table' in verified:
        lines[4:4]=['[Independent checks for all 42 estimates](WEEK12_HARD_TABLE.md) · [Diary simulation map](r48/W12-X23-map.md)','']
    lines.extend(f"| W12-{k} | {v['status']} | {v['note']} |" for k,v in terminal.items() if k not in w.EXPLORATORY)
    lines+=['','## Exploratory follow-ups','','The ten-report comparison prompted a [fifth check of role categories](../design/stage-15/week12/ROLE_MIX_2026-12-18.md).','',
            '| Unit | State | Evidence or next action |','|---|---|---|']
    lines.extend(f"| W12-{k} | {terminal[k]['status']} | {terminal[k]['note']} |" for k in w.EXPLORATORY)
    if gaps:
        lines+=['','## Earlier gaps in the ready list','',
                'A gap begins when the last waiting job takes its reservation. Running jobs continue. It ends at the next completed admission review.','',
                '| Empty from (UTC) | Ready again (UTC) |','|---|---|']
        lines.extend(f'| {a:%Y-%m-%d %H:%M:%S} | {b:%Y-%m-%d %H:%M:%S} |' for a,b in gaps)
    lines+=['','The original same-person repair test still needs partner identities from the data collection thread. The co-writing rerun needs a separate curator decision. Earlier source requests and the unregistered first-meeting comparison do not count as open Week 12 units.']
    state=dict(as_of=now.isoformat(),block=read(STATE/'active.json')['block'],sheet_sha256=filehash(w.SHEET),
               roster_dry=dry,roster_dry_at=since.isoformat() if dry else None,ready_state_since=since.isoformat(),
               ready_gaps=[[a.isoformat(),b.isoformat()] for a,b in gaps],
               idle_fault_hours_upper_bound=fault,settled_cpu_seconds=charges,units=terminal,counts=dict(count),
               local_gear=gear,original_landed=count['landed']-extra,followups_landed=extra,followups_total=total)
    save(PUBLIC/'CURRENT.json',state)
    for label in ('RETURN','FIRST'):
        out=rr.EXCHANGE/('WEEK12_'+label+'.md')
        if label=='FIRST' and (out.exists() or not verified):continue
        out.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    print(first,dict(count),fault)


if __name__=='__main__':
    import subprocess
    verified=set()
    for p in PUBLIC.glob('*.json'):
        if p.stem=='CURRENT':continue
        paths=[p,*[rr.OUT/('W12-'+p.stem+suffix) for suffix in ('.md','.csv')]]
        if all(subprocess.run(['git','diff','--quiet','origin/main','--',str(t)],cwd=ROOT).returncode==0 and
               subprocess.run(['git','ls-files','--error-unmatch',str(t)],cwd=ROOT,stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL).returncode==0 for t in paths):
            verified.add(p.stem)
    collect(verified)
