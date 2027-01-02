"""W20 R1 • reconcile the NR-W1 workstation allocation and Spark complement.

DESIGN CHECK (2026-12-31)
Lessons read: LESSONS §§3–5 and CONTROLS §6.
Gates, null/alternative/direction:
Dropping null calls inflates support. Losing a plant can conceal recovery.
Under either law require exactly one native cost and result per owner,
every arm in index order and parity across the two decision functions.
Verdict bands per arm, exhaustive:
At all three depths require both nulls <=5% each and <=9% combined,
leakage <.10 and both ordered alternatives >=92.5% in the middle.
A failed depth holds. Partial or changed records stop reconciliation.
"""
import hashlib
import math
from pathlib import Path
from . import week20_reserve_handoff as old, week21_acoustic_local as local
from . import week21_acoustic_split_queue as remote
from .week20_run import sha, read, freeze, need, HERE, LOCAL
from .week21_acoustic_local import nr, DEPTH, KEY, WORLD, ROOT, TAGS, shards

FILES = local.FILES + ['week21_acoustic_local.py', 'week21_acoustic_split_queue.py',
                       'week21_run.py', '../../../tests/test_week20_nr_split.py']
HUMAN, PEAK = False, 1
RUNNER = HERE/'week21_acoustic_split_queue.py'
RUNNER_SHA = '91f126fcbe7f9b1c6b3a1d74f22d73b55f7bcafefb9d70498cd2f32b2ac23f20'
PLAN = '8359dc04083d7c7f9808394321372b344c19e6e29bbb36b0188a97b333f29c1c'


def complement(t, prefix):
    """Filter a newly authenticated full proposal. Never infer a held sibling."""
    need(t['jobs'] == [k for k in DEPTH.SOURCES if k in t['prefixes']]
         and set(t['jobs']) == set(t['prefixes']) and KEY in t['jobs']
         and t['prefixes'][KEY] == prefix and prefix['eligible'] is True
         and all(v['eligible'] is True for v in t['prefixes'].values()), 'Split coverage')
    jobs = [k for k in t['jobs'] if k != KEY]
    return dict(t, jobs=jobs, prefixes={k:t['prefixes'][k] for k in jobs})


def plan_check():
    local.verify_allocation()
    need(sha(ROOT/'PLAN.json') == PLAN and sha(RUNNER) == RUNNER_SHA
         and read(ROOT/'PLAN.json') == local.blueprint(local.eligibility()),
         'Reviewed workstation allocation changed')


def proposal():
    plan_check()
    full = nr.proposal()  # original five exits, W readbacks and all qualified primaries
    return complement(full, local.parent())


def prepare_spark():
    """Local packaging only. Recheck hosts, admission and package on B separately."""
    t = proposal()
    if not t['jobs']:
        need(not (nr.WORK/'TICKET.json').exists() and not nr.CONTROL.exists(),
             'Unexpected Spark plan')
        return []
    need(not (nr.WORK/'control').exists(), 'Depth output already present')
    freeze(nr.WORK/'TICKET.json', t)
    nr.CONTROL.mkdir(exist_ok=True)
    freeze(nr.CONTROL/'PLAN.json', remote.plan(sha(nr.WORK/'TICKET.json'), RUNNER_SHA))
    checked_plan(t)
    return t['jobs']


def checked_plan(t):
    need(read(nr.WORK/'TICKET.json') == t and t['jobs'] and KEY not in t['jobs']
         and read(nr.CONTROL/'PLAN.json') ==
         remote.plan(sha(nr.WORK/'TICKET.json'), RUNNER_SHA), 'B plan differs')
    return sha(nr.CONTROL/'PLAN.json')


def lanes():
    """Validate measured Windows children. Slice timings are not extra charges."""
    plan_check()
    stamps = read(ROOT/'REVIEWS.json')
    need(set(stamps) == set(TAGS), 'Review scope')
    rows, costs, ends, owners = [], [], {}, set()
    for i, tag in enumerate(TAGS):
        d = local.op.names(tag)
        rec, value = read(d/'REVIEW.json'), read(d/'RESULT.json')
        rev = sha(d/'REVIEW.json')
        end, usage = read(d/'BLOCK_DONE.json'), read(d/'EXECUTE_JOB_USAGE.json')
        st, worker, boss = (read(d/f) for f in ('START.json','NATIVE.json','OWNER.json'))
        pools = read(d/'POOLS.json')
        native = worker['native']
        ident = native['pid'], native['created_ticks']
        need(ident not in owners and min(ident) > 0 and worker['owner'] == st['native'] == boss['native']
             and worker['threads'] == 1 and worker['gpu'] is False
             and st['card'] == 'W21-'+tag and st['at'] <= worker['at'] <= end['at']
             and rev == st['review'] == boss['review'] == worker['review'] == end['review'] == stamps[tag]
             and end['tag'] == rec['tag'] == tag and rec['module']=='acoustic_local'
             and rec['args']==[str(i)] and rec['parameters']==local.review(rec['args'])
             and rec['pins']==read(ROOT/'PLAN.json')['sources'] and rec['fixture'] is True
             and end['result']==sha(d/'RESULT.json') and end['usage']==sha(d/'EXECUTE_JOB_USAGE.json')
             and end['human_fold'] is end['release'] is value['release'] is value['human_fold'] is False
             and value['plan']==PLAN and value['source']==KEY and str(local.JOBS[i][1]) in value['ranges']
             and not any((d/f).exists() for f in ('FAILED.json','SUPERVISOR_FAILED.json'))
             and usage['includes_all_descendants_and_exited_processes'] is True and usage['exit_code']==0
             and 0 < usage['cpu_seconds'] < math.inf, 'Worker identity, scope or cost')
        owners.add(ident)
        costs.append(usage['cpu_seconds'])
        ends[tag] = sha(d/'BLOCK_DONE.json')
        owner = dict(tag=tag, native=sha(d/'NATIVE.json'), plan=PLAN, review=rev)
        need(all(pools[k]==v for k,v in owner.items()) and pools['pools']
             and all(n==1 for _,n in pools['pools']), 'Pool width')
        for label, pin in value['ranges'].items():
            need(label in {str(j[1]) for j in local.JOBS}, 'Unexpected range')
            folder = ROOT/'ranges'/label
            start = read(folder/'START.json')
            result = read(folder/'SLICE.json')
            item = result['result']
            need(start['job'] == [KEY,int(label),int(label)+20]
                 and [item['source'],item['start'],item['stop']] == start['job']
                 and all(start[k]==v for k,v in owner.items())
                 and worker['at'] <= start['at'] <= result['at'] <= end['at']
                 and result['start']==sha(folder/'START.json') and pin==sha(folder/'SLICE.json')
                 and 0 < result['worker_cpu'] <= usage['cpu_seconds'], 'Slice provenance')
            rows.append(item)
    shards.complete(rows,[KEY])
    need({p.name for p in (ROOT/'ranges').iterdir()}=={str(i) for _,i,_ in local.JOBS},
         'Extra range')
    return rows, math.fsum(costs), ends


def spark(k, t):
    """Reconstruct the native Spark source exit, all slice exits and inclusive cost."""
    pin = checked_plan(t)
    root = nr.WORK/'control'
    intro, end = read(root/'START.json'), read(root/'BLOCK_DONE.json')
    need(k != KEY and k in t['jobs'] and intro['jobs']==t['jobs']
         and intro['plan']==end['plan']==pin and not (root/KEY).exists()
         and intro['ticket']==sha(nr.WORK/'TICKET.json') and not (root/'HOLD.json').exists(),
         'Spark ownership')
    old.remote_block('geometry-r1', t['jobs'])
    d = root/k
    start, last, status = (read(d/f) for f in ('START.json','PROGRESS.json','EXIT.json'))
    rows, costs, stamps = remote.entries(shards,root,k,pin)
    need(start['job']==[k,2000,2000] and start['plan']==pin and last['completed']==2000
         and remote.same(start['native'],last['worker']) and remote.same(last['worker'],status['native'])
         and status['start']==sha(d/'START.json') and status['progress']==sha(d/'PROGRESS.json')
         and status['result']==sha(d/'RESULT.json') and status['slices']==sha(d/'SLICES.json')
         and read(d/'SLICES.json')==dict(plan=pin,cpu_seconds=costs,receipts=stamps)
         and intro['at'] <= start['at'] <= last['at'] <= status['at'] <= end['at']
         and status['reduction_cpu']>0 and status['cpu_seconds']==costs+status['reduction_cpu']<math.inf
         and not (d/'FAILED.json').exists(), 'Reduction proof')
    return rows, status['cpu_seconds'], sha(d/'EXIT.json')


def recount(k, prefix, tail, rows):
    """Independent canonical scan including original 200 plus both tail sections."""
    need({p.name for p in tail.glob('panel*')} ==
         {f'panel{i:04d}.{j}.json' for i in range(200,2000) for j in range(8)}, 'Tail census')
    merged = shards.merge(DEPTH,k,prefix,tail,rows)
    calls, leaks, roots, decisions = [], [], {}, {}
    lo = 0
    for n in DEPTH.DEPTHS:
        d = local.BASE/k if lo==0 else tail
        dig = hashlib.sha256()
        for i in range(lo,n):
            call = []
            for j in range(8):
                p = d/f'panel{i:04d}.{j}.json'
                dig.update(bytes.fromhex(sha(p)))
                v = DEPTH.world(read(p),k,i,j)
                call.append(v['call'])
                if j==0:
                    leaks.append(v['leakage'])
            calls.append(call)
        roots[str(n)] = dig.hexdigest()
        decisions[str(n)] = nr.legacy.recount(calls,leaks)
        lo = n
    expected = dict(source=k,depths=decisions,roots=roots,parent=prefix,panels=2000,
                    eligible=all(x['eligible'] for x in decisions.values()),release=False,human_fold=False)
    need(merged==expected and prefix['worlds']==roots['200'], 'Decision or stream drift')
    return expected


def audit(k):
    if k==KEY:
        rows,cost,stamp = lanes()
        prefix = local.parent()
        tail = WORLD
    else:
        t = proposal()
        rows,cost,stamp = spark(k,t)
        prefix = t['prefixes'][k]
        tail = nr.WORK/'control'/k
    result = recount(k,prefix,tail,rows)
    if k!=KEY:
        need(result==read(tail/'RESULT.json'), 'Spark result changed')
    return dict(result, verified=True, cpu_seconds=cost, producers=stamp, host='W' if k==KEY else 'B')


def review(args):
    mode, = args
    need(mode in (*DEPTH.SOURCES, 'full'), 'Mode')
    plan_check()
    if mode==KEY:
        return dict(plan=PLAN, workers=lanes()[2])
    t = proposal()
    if mode!='full':
        return dict(plan=checked_plan(t), exit=spark(mode,t)[2])
    need(not (nr.WORK/'TICKET.json').exists() if not t['jobs'] else bool(checked_plan(t)), 'B dispatch')
    return dict(plan=PLAN, parent=old.remote_block('geometry02', DEPTH.SOURCES),
                original=old.receipt('reserve-local-check')[1],
                depth={k:old.receipt('depth-'+k)[1] for k in [KEY]+t['jobs']},
                remaining=old.remote_block('geometry-r1',t['jobs']) if t['jobs'] else None)


def execute(d, rec):
    mode, = rec['args']
    if mode!='full':
        return audit(mode)
    rows = old.local()
    need(old.receipt('reserve-local-check')[0] ==
         dict(verified=True,complete=False,sources=rows,waiting=list(DEPTH.SOURCES),
              human_fold=False,release=False), 'Original W scope')
    for k in DEPTH.SOURCES:
        v,stamp = old.receipt('readback-'+k)
        need(v == nr.legacy.parent.recount_source('geometry02',k), 'Readback')
        row = rows[k] = dict(verified=True,eligible=False,calibration=stamp,depths=[200])
        if v['eligible']:
            name = 'depth-'+k
            result,proof = old.receipt(name)
            r = read(LOCAL/name/'REVIEW.json')
            need(r['module']=='nr_split' and r['args']==[k] and result==audit(k)
                 and result['depths']['200']==DEPTH.decide(v['counts'],v['leakage'],200),
                 'Depth mismatch')
            row.update(recount=proof, depths=old.DEPTHS, eligible=result['eligible'],
                       parent=old.candidate('acoustic-'+k,k))
        old.tick(d,'authenticated decisions',len(rows))
    need(rec['parameters']==review(rec['args']), 'Inputs changed during handoff')
    return old.packet(rows)


def fixture():
    p = dict(eligible=True)
    t = dict(jobs=[KEY,'crema'],prefixes={KEY:p,'crema':p})
    return (nr.legacy.fixture() and old.fixture() and shards.fixture()
            and complement(t,p)['jobs']==['crema']
            and not complement(dict(jobs=[KEY],prefixes={KEY:p}),p)['jobs'])


if __name__=='__main__':
    import sys
    need(sys.argv[1:]==['prepare-spark'] and fixture(), 'Operation')
    print(prepare_spark())
