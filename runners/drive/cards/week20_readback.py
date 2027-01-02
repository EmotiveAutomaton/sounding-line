"""W20 CHECK20, independent implementation.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null of equivalent implementations differences vanish. Under
the alternative a scale, lag, coding or identity error yields a mismatch,
in either direction. Reversing coding can create false support. A misplaced
trial or incomplete sample can erase support or leak an adjacent choice.
Verdict bands per arm, exhaustive:
Require source, prior membership, bootstrap count and score dimensions to
agree exactly, and absolute numeric discrepancies strictly below 1e-8.
Any disagreement holds the row. Non-finite or partial draws are invalid.
"""
from pathlib import Path
import math
from .week20_source import need, sha, read, DESIGN, LOCAL, completed, BASE
from . import week20_geometry as geo
FILES = BASE + ['week20_geometry.py','week20_spark.py','week20_dices.py',
                '../../../docs/design/stage-15/week20/GEOMETRY.md']
HUMAN = False
PEAK = 1
SPARK = LOCAL.parent/'spark'
DIGESTS = {'geometry02':'683256310ba96fda535b746a375c1303cd44d06228f2b97984ec40105f4130da',
           'dices01':'957a7bb3571107d4ed08d7db8d50ee104ec813bd6cf3ada116a854d4463e0515'}


def ticket(name):
    need(name in DIGESTS, 'Batch')
    p = SPARK/name/'TICKET.json'
    need(sha(p)==DIGESTS[name], 'Unregistered delivery')
    t = read(p)
    batch = 'dices' if name=='dices01' else 'geometry'
    need(t['attempt']==name and t['bind']==sha(DESIGN/'BIND_VERIFIED.json')
         and t['batch']==batch and t['gear']==2 and t['threads']==1 and not t['gpu']
         and t['panels']==200 and t['outcomes'] is False, 'Contract')
    need(t['jobs']==(['dices'] if batch=='dices' else ['c3','c3b','ravdess','crema','a2']),
         'Invalid host assignment')
    need(set(t['files'])=={'week20_spark.py','week20_'+batch+'.py'}, 'Whitelist')
    for f,h in t['files'].items():
        need(sha(Path(__file__).parent/f)==h,'Source drift')
    if batch=='geometry':
        need(completed('geo-enumeration')['tested'] and
             read(LOCAL/'geo-enumeration/REVIEW.json')['pins']['runners/drive/cards/week20_geometry.py']
             ==t['files']['week20_geometry.py'], 'Geometry fixture')
    return t


def check(calls, leakage=None):
    width = 5 if leakage is None else 8
    need(len(calls)==200 and all(len(row)==width and
        all(type(x) is int and x in (0,1) for x in row) for row in calls),'Coverage')
    counts = list(map(sum,zip(*calls)))
    ok = counts[0]<=10 and counts[1]<=10 and sum(counts[:2])<=18
    for i in range(2,width,3):
        a,b,c = counts[i:i+3]
        ok = ok and a<=b<=c and b>=(170 if width==5 else 185)
    if width==8:
        need(math.isfinite(leakage) and 0<=leakage<=1+1.e-8,'Cosine')
        ok = ok and leakage < .10
    return counts,ok


def recount_source(name,k):
    t = ticket(name)
    need(k in t['jobs'],'Unknown job')
    # Read only a mirrored source directory after native exit. Waiting for
    # siblings would unnecessarily delay a separately qualified cohort.
    b = SPARK/name/'control'
    p = b/k
    v = read(b/'START.json')
    need(v['ticket']==DIGESTS[name] and v['jobs']==t['jobs'], 'Wrong launch')
    need(not (p/'FAILED.json').exists(),'Failure')
    exit0=read(p/'EXIT.json')
    start=read(p/'START.json')
    progress=read(p/'PROGRESS.json')
    for key in ('pid','start_ticks'):
        need(start['native'][key]==progress['worker'][key],'Reused process')
    need(start['native']['pid']>0 and start['native']['start_ticks']>0 and
         v['at']<=start['at']<=exit0['at'] and progress['at']<=exit0['at'] and
         progress['completed']==200 and progress['worker']['threads']==1 and
         exit0['exit']==0 and math.isfinite(exit0['cpu_seconds']) and exit0['cpu_seconds']>0
         and sha(p/'RESULT.json')==exit0['result'],'Native evidence')
    r=read(p/'RESULT.json')
    need(r['source']==k and r['panels']==200 and not r['human_fold'] and not r['release'],'Scope')
    if k=='dices':
        counts,ok=check(r['proof'])
        leak=None
    else:
        need(r['methods']==list(geo.METHODS) and r['ranks']==list(geo.RANKS)
             and r['grid']==list(geo.DOSES),'Grid drift')
        calls=[];leak=0.
        for i in range(200):
            row=[]
            for j in range(8):
                a=read(p/f'panel{i:04d}.{j}.json')
                need((a['source'],a['index'],a['arm'],a['code'])==
                     (k,i,j,t['files']['week20_geometry.py']), 'World order')
                q=a['stats']
                need(all(math.isfinite(q[m]) for m in ('leakage','stable','void','corner','tail'))
                     and 0<=q['leakage']<=1+1e-8 and (j==0 or q['leakage']==0)
                     and 0<=q['corner']<=1+1e-8 and 0<q['tail']<=1
                     and 0<=q['stable']<=20 and (q['deblur'] is None if k=='a2'
                         else math.isfinite(q['deblur'])), 'Incomplete control')
                row.append(q['call'])
                leak=max(leak,q['leakage'])
            calls.append(row)
        counts,ok=check(calls,leak)
        need(counts==r['counts'] and leak==r['leakage'], 'Tallies')
    need(ok is r['eligible'],'Decision')
    return dict(source=k,counts=counts,panels=200,leakage=leak,eligible=ok,
                ticket=DIGESTS[name],result=exit0['result'],exit=sha(p/'EXIT.json'),
                cpu_seconds=exit0['cpu_seconds'],release=False,human_fold=False)


def fixture():
    def test(v):return [[int(x>i) for x in v] for i in range(200)]
    a=test([10,8,130,185,192,90,185,199])
    need(check(a,.099)[1] and not check(a,.1)[1],'Leak threshold')
    need(not check(test([10,9,175,185,189,180,188,196]),0.)[1],'Combined')
    need(not check(test([10,8,175,185,189,180,184,196]),0.)[1],'Second world')
    need(check(test([9,9,160,170,191]))[1] and not check(test([9,9,170,169,191]))[1],'Rater')
    for bad in [a[:-1],a[:-1]+[[0]*7],a[:-1]+[[2]*8]]:
        try:check(bad,0.)
        except ValueError:continue
        raise ValueError('Missing panel')
    return True


def review(args):
    if args==['check']:
        for name in DIGESTS:ticket(name)
        return DIGESTS
    name,k=args
    v=recount_source(name,k)
    return dict(batch=v['ticket'],source=k,native=v['exit'],result=v['result'])


def execute(d,rec):
    if rec['args']==['check']:
        return dict(tickets={name:ticket(name)['files'] for name in DIGESTS},
                    release=False,human_fold=False,scope='local fixtures only')
    return recount_source(*rec['args'])
