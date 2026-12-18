"""Pin a block once, register its outputs, and publish an inventory from actual receipts."""
import argparse
from datetime import datetime,timedelta,timezone
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import codex_watch as watch
from codex_common import atomic_json
from tools import week11_queue as queue
from runners.stage14.common import atomic,freeze,read,filehash

def item(unit,filler,number=1):
    rev=queue.STATE/'reviews'/(unit+'.json')
    q=read(rev)
    needs=list(q.get('requires',[]))
    lane='Spark' if 'tables' in q else 'local'
    row=dict(unit=unit,card=q['card'],lane=lane,filler=filler,needs=needs,
             review=rev.relative_to(ROOT).as_posix(),review_sha256=filehash(rev),cap_cpu_seconds=q['cap'])
    row['command']=queue.command(row)
    if lane=='Spark':
        outputs=['SUBMITTED.json','EXIT.json',*['gated-return/'+v for v in q['tables']]]
    elif 'execute' in q['operations'] and 'verify' in q['operations']:
        outputs=['execute_SUMMARY.json','verify_SUMMARY.json','LOCAL_REVIEW.json']
    else:
        outputs=['execute_SUMMARY.json','LOCAL_REVIEW.json']
    row.update(directory=(queue.gear.ROOT/unit).relative_to(ROOT).as_posix(),
               expected_on_success=outputs+['COST.json','COMPLETE.json'],
               on_stop=['FAILED.json or PAUSED.json','COST.json'],
               stop='Enforce native CPU cap, shared resource floors and campaign drain. Record failed prerequisites as held. One bounded retry at the next block.',
               report=None)
    return row


def pin(number,names,fillers):
    folder=queue.STATE/f'block-{number}'
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/'plan.json'
    if path.exists():
        plan=read(path)
        if [i['unit'] for i in plan['units']]!=names+fillers:
            raise ValueError('Existing block roster differs')
        queue.validate(plan)
    else:
        armed=datetime.now(timezone.utc)
        deadline=armed+timedelta(hours=6)
        for boundary in (queue.gear.CLOSING_TABLE,):
            if armed<boundary:
                deadline=min(deadline,boundary)
        deadline=min(deadline,queue.gear.FINAL)
        plan=dict(block=number,armed=armed.isoformat(),deadline=deadline.isoformat(),
                  units=[item(u,False,number) for u in names]+[item(u,True,number) for u in fillers])
        if any(i['card'] in queue.gear.ROUND44_CARDS for i in plan['units']):
            plan['named_filler'] = 'UNUL'
            plan['filler_dependency'] = 'Oldest eligible audit first, at original source size.'
        elif any(i['card'] in queue.gear.TOPUP_CARDS or i['card']=='IS27' for i in plan['units']):
            plan['named_filler']='TAUD'
            plan['filler_dependency']=('See the listed audit reviews.' if any(u.startswith('TAUD-') for u in names+fillers)
                else 'TAUD-class requires the exact Round 43 results-table edition before an audit can start.')
        queue.validate(plan)
        freeze(path,plan)
    active=queue.STATE/'active.json'
    previous=read(active)['block'] if active.exists() else 0
    if number<previous or number>previous+1:
        raise ValueError('Expected the next consecutive block')
    if previous and number > previous:
        # Keep the outgoing marker available until its inventory is recorded.
        # A return rendered after the handoff can only describe the new block.
        snapshot()
    # Delete only the previous, identified block's transient signal. Its original
    # is retained in its own block directory.
    for name in ('BLOCK_DONE','INTERRUPT'):
        signal=queue.STATE/(name+'.json')
        if signal.is_file() and read(signal)['block']<number:
            old=read(signal)
            archive=queue.STATE/('block-'+str(int(old['block'])))/(name+'.json')
            freeze(archive,old)
            if name=='BLOCK_DONE':
                # A handoff can beat the watcher's next scan. Register the
                # original, verified marker under its normal path before
                # moving on. The watcher deduplicates by path and digest.
                if old!=read(archive) or read(signal)!=old:
                    raise ValueError('Outgoing marker changed during handoff')
                key=signal.relative_to(ROOT).as_posix()
                with watch.database(watch.STATE) as db:
                    watch.add_event(db,key,watch.digest(signal),datetime.now(timezone.utc).timestamp())
            signal.unlink()
    cfg=read(watch.STATE/'watch.json')
    if not cfg.get('block_mode'):
        raise ValueError('The live watcher is outside block mode')
    signal_dir=queue.STATE.relative_to(ROOT).as_posix()
    expected=set(cfg['paths'])
    expected.update(signal_dir+'/'+marker+'.json' for marker in ('BLOCK_DONE','INTERRUPT'))
    calendar=(queue.gear.ROOT.parent/'drive-calendar-20261209-week11').relative_to(ROOT).as_posix()
    clocks={calendar+'/'+name+'.json' for name in ('CLOSING_TABLE_DUE','FINAL_START_FREEZE','DRAIN_DUE','FINAL_ADDENDUM_DUE')}
    expected.update(clocks)
    cfg['urgent_paths']=sorted(set(cfg.get('urgent_paths',())) | {signal_dir+'/BLOCK_DONE.json'} | clocks)
    cfg['interrupt_paths']=sorted(set(cfg.get('interrupt_paths',())) | {signal_dir+'/INTERRUPT.json'})
    for i in plan['units']:
        expected.update(i['directory']+'/'+marker+'.json' for marker in queue.DATA_MARKERS)
    cfg['paths']=sorted(expected)
    atomic_json(watch.STATE/'watch.json',cfg)
    atomic(active,dict(block=number,sha256=filehash(path)))
    return plan


def snapshot():
    active=read(queue.STATE/'active.json')
    folder=queue.STATE/f"block-{active['block']}"
    path=folder/'plan.json'
    if filehash(path)!=active['sha256']:
        raise ValueError('Block plan changed')
    plan=read(path)
    settlement={k:0. for k in sorted(queue.gear.CARDS)}
    confirmed={k:0. for k in settlement}
    pending={}
    observed=datetime.now(timezone.utc)
    slot_seconds=0.
    for ref in queue.gear.ROOT.glob('*/RESERVATION.json'):
        r=read(ref)
        cp=ref.with_name('COST.json')
        if cp.exists():
            cost=read(cp)
            if cost['reservation_sha256']!=filehash(ref):
                raise ValueError('Cost identifies a different reservation')
            settlement[r['card']]+=cost['charged_cpu_seconds']
            if not r['sealed']:
                confirmed[r['card']]+=cost['charged_cpu_seconds']
            end=datetime.fromisoformat(cost['at'])
        else:
            pending[ref.parent.name]=r['reserved_cpu_seconds']
            end=observed
        slot_seconds+=max(0,(min(end,observed)-datetime.fromisoformat(r['at'])).total_seconds())
    blocked={};sealed=[]
    for i in plan['units']:
        state=queue.lifecycle(i,folder)
        i['state']=state
        program=Path(i['command'][0])
        if program.is_absolute() and program.is_relative_to(ROOT):
            i['command'][0]=program.relative_to(ROOT).as_posix()
        out=queue.gear.ROOT/i['unit']
        report_unit=i['unit']
        if report_unit.startswith('U'):
            report_unit=report_unit.removesuffix('-repair1').removesuffix('-stream')
        if report_unit.startswith(('U28-AQ2-', 'U31-AQ3-')):
            report_unit=report_unit.split('-',1)[1]
        if report_unit.startswith('U10-AQ'):
            report_unit=report_unit.split('-',1)[1].split('-retry')[0]
        tag = (report_unit.removeprefix('U10-').split('-retry')[0]
               if report_unit.startswith('U10-W12-') else 'W11-'+report_unit)
        report=ROOT/'docs/exchange/r48'/(tag+'.md')
        i['expected_report']=report.relative_to(ROOT).as_posix()
        if report.is_file():
            i['report']=report.relative_to(ROOT).as_posix()
        if state=='held':
            blocked[i['unit']]=read(folder/(i['unit']+'.hold.json'))['reason']
        if i['lane']=='Spark':
            end=read(out/'EXIT.json') if (out/'EXIT.json').exists() else {}
            aggregate=read(out/'COMPLETE.json')['aggregates'] if (out/'COMPLETE.json').exists() else {}
            native=folder/(i['unit']+'.exit.json')
            sealed.append(dict(unit=i['unit'],state=state,elapsed_seconds=end.get('elapsed_seconds'),
                               launcher_exit=end.get('code'),native_exit=read(native)['native'] if native.exists()
                               else (0 if end.get('code')==0 else None),released=sorted(aggregate)))
    book=queue.DESIGN/'BLOCK_STATE.json'
    data=read(book) if book.exists() else {'campaign':queue.gear.CAMPAIGN,'blocks':{}}
    entry=plan|dict(plan_sha256=active['sha256'],held=blocked,sealed=sealed)
    done=folder/'done-record.json'
    if done.is_file():
        marker=folder/'BLOCK_DONE.json'
        if not marker.is_file():
            marker=queue.STATE/'BLOCK_DONE.json'
        if marker.is_file() and filehash(marker)==filehash(done):
            closed=read(done)
            listed={i['unit']:i['state'] for i in plan['units'] if not i['filler']}
            original=closed.get('states',{})
            if closed.get('block')!=plan['block'] or original.keys()!=listed.keys():
                raise ValueError('Completed block roster differs from the listed units')
            for unit,state in listed.items():
                if original[unit]==state:
                    continue
                # Retain the original marker. A successful job can be settled
                # after its owner times out acquiring the shared ledger lock.
                proof=folder/(unit+'.reconciled.json')
                out=queue.gear.ROOT/unit
                if (original[unit],state)!=('held','complete') or not proof.is_file():
                    raise ValueError('Completed block states differ from the listed terminal receipts')
                audit=read(proof)
                terminal=read(out/'COMPLETE.json')
                review=next(i['review_sha256'] for i in plan['units'] if i['unit']==unit)
                if not (closed['at']<=audit['at']<=terminal['at'] and terminal['verified']
                        and read(folder/(unit+'.hold.json'))['at']<=closed['at']
                        and audit['log_sha256']==filehash(folder/(unit+'.log'))
                        and audit['job_sha256']==filehash(out/'EXECUTE_JOB_USAGE.json')
                        and audit['cost_sha256']==filehash(out/'COST.json')
                        and audit['review_sha256']==review==terminal['review_sha256']
                        and audit['result']==terminal['results']
                        and all(filehash(out/k)==v for k,v in terminal['results'].items())):
                    raise ValueError('Reconciliation proof differs from the completed job')
                entry.setdefault('reconciled_after_close',{})[unit]=dict(
                    state_at_close=original[unit],proof_sha256=filehash(proof),
                    terminal_sha256=filehash(out/'COMPLETE.json'),at=terminal['at'])
            entry.update(completed_utc=closed['at'],block_done_sha256=filehash(marker))
            for i in plan['units']:
                recovery=entry.get('reconciled_after_close',{}).get(i['unit'])
                i['state_observed_at']=recovery['at'] if recovery else (observed.isoformat() if i['filler'] else closed['at'])
    data['blocks'][str(plan['block'])]=entry
    _,_,calls=queue.gear.balance()
    data.update(as_of=observed.isoformat(),charged_cpu_seconds_by_row=settlement,
        measured_local_cpu_seconds_by_row=confirmed,open_reservations_cpu_seconds=pending,
        ceiling=queue.gear.CEILING,sealed_calls_used=calls,sealed_calls_available=queue.gear.SEALED_LIMIT-calls,
        first_armed_utc=read(queue.STATE/'block-1/plan.json')['armed'],
        nominal_slot_minutes_since_open=8*(observed-datetime.fromisoformat(read(queue.STATE/'block-1/plan.json')['armed'])).total_seconds()/60,
        week11_slot_minutes_since_open=slot_seconds/60,
        rates=dict(prior_round40_units_per_hour=[95/12,139/36.3],
            basis='Observed row throughput includes operator work. CPU reservations are upper bounds. Filler runtime is unmeasured.'))
    atomic_json(book,data)
    return data


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['pin','snapshot'])
    parser.add_argument('--number',type=int,default=1)
    parser.add_argument('--units',nargs='*')
    parser.add_argument('--fillers',nargs='*')
    args=parser.parse_args()
    if args.action=='pin':
        if args.units is None or args.fillers is None:
            parser.error('Later blocks require an explicit listed and filler roster')
        plan=pin(args.number,args.units,args.fillers)
        print('Block',plan['block'],'units',len(plan['units']),'deadline',plan['deadline'])
    else:
        print('Block inventory updated',snapshot()['as_of'])
