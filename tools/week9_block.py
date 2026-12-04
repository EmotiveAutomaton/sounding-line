"""Pin a block once, register its outputs, and publish an inventory from actual receipts."""
import argparse
from datetime import datetime,timedelta,timezone
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import codex_watch as watch
from codex_common import atomic_json
from tools import week9_queue as queue
from runners.stage14.common import atomic,freeze,read,filehash

FIRST=['SET1-operator-replay','BND1-band-replay','FAD1-tworates-replay',
       'SHP1-three-survey-field-check-v2','TRT1-invented-five-rounds','TRT1-original-five-rounds',
       'BND1-dating','FAD1-diary-0057','FAD1-diary-0056',
       *['FAD2-diary-'+member for member in ('0072','0062','0063','0039','0064')],
       'ADP2-phone','SET2-phone','SET9-dating']
FILLERS=['SET1-extend-'+part for part in ('slopes','settings','slopes-ext','settings-ext')]


def item(unit,filler,number=1):
    rev=queue.STATE/'reviews'/(unit+'.json')
    q=read(rev)
    needs=list(q.get('requires',[]))
    if filler and unit in FILLERS:
        needs=['SET1-operator-replay' if number==1 else 'SET1-operator-replay-libraries']
    lane='Spark' if 'tables' in q else 'local'
    row=dict(unit=unit,card=q['card'],lane=lane,filler=filler,needs=needs,
             review=rev.relative_to(ROOT).as_posix(),review_sha256=filehash(rev),cap_cpu_seconds=q['cap'])
    row['command']=queue.command(row)
    if lane=='Spark':
        outputs=['SUBMITTED.json','EXIT.json',*['gated-return/'+v for v in q['tables']]]
    elif 'execute' in q['operations'] and 'verify' in q['operations']:
        outputs=['execute_SUMMARY.json','verify_SUMMARY.json','LOCAL_REVIEW.json']
    else:
        outputs=['REPLAY.json','LOCAL_REVIEW.json']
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
        if armed<queue.gear.CLOSING_TABLE:
            deadline=min(deadline,queue.gear.CLOSING_TABLE)
        deadline=min(deadline,queue.gear.FINAL)
        plan=dict(block=number,armed=armed.isoformat(),deadline=deadline.isoformat(),
                  units=[item(u,False,number) for u in names]+[item(u,True,number) for u in fillers])
        queue.validate(plan)
        freeze(path,plan)
    active=queue.STATE/'active.json'
    previous=read(active)['block'] if active.exists() else 0
    if number<previous or number>previous+1:
        raise ValueError('Expected the next consecutive block')
    # Delete only the previous, identified block's transient signal. Its original
    # is retained in its own block directory.
    for name in ('BLOCK_DONE','INTERRUPT'):
        signal=queue.STATE/(name+'.json')
        if signal.is_file() and read(signal)['block']<number:
            old=read(signal)
            freeze(queue.STATE/('block-'+str(int(old['block'])))/(name+'.json'),old)
            signal.unlink()
    cfg=read(watch.STATE/'watch.json')
    if not cfg.get('block_mode'):
        raise ValueError('The live watcher is outside block mode')
    expected=set(cfg['paths'])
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
        report=ROOT/'docs/exchange/r48'/('W9-'+i['unit']+'.md')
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
    data['blocks'][str(plan['block'])]=plan|dict(plan_sha256=active['sha256'],held=blocked,sealed=sealed)
    _,_,calls=queue.gear.balance()
    data.update(as_of=observed.isoformat(),charged_cpu_seconds_by_row=settlement,
        measured_local_cpu_seconds_by_row=confirmed,open_reservations_cpu_seconds=pending,
        ceiling=queue.gear.CEILING,sealed_calls_used=calls,sealed_calls_available=queue.gear.SEALED_LIMIT-calls,
        nominal_slot_minutes_since_open=8*(observed-queue.gear.OPEN).total_seconds()/60,
        week9_slot_minutes_since_open=slot_seconds/60,
        rates=dict(prior_week8_rows_per_hour=[21/10.97,14/12.97],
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
        if args.number!=1 and (args.units is None or args.fillers is None):
            parser.error('Later blocks require an explicit listed and filler roster')
        plan=pin(args.number,FIRST if args.units is None else args.units,FILLERS if args.fillers is None else args.fillers)
        print('Block',plan['block'],'units',len(plan['units']),'deadline',plan['deadline'])
    else:
        print('Block inventory updated',snapshot()['as_of'])
