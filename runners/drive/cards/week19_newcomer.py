"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Secondary exposure feasibility. W only. No ratings, post content, tags,
votes or subsequent behaviour scored. Test timestamp granularity and whether
early and late responses can both occur in the observed panel."""
from . import week19_stack as base
from .week19_run import need,sha,read,freeze,now,atomic,LOCAL
from .week19_reconcile import local
from collections import Counter,defaultdict
from pathlib import Path
import py7zr
from py7zr.io import BytesIOFactory

FILES=base.FILES+['week19_stack.py','week19_reconcile.py']
PEAK=5
HUMAN=False
DAY=86400000
def review(args):
    need(args==['stack'],'Scope')
    return dict(parent=local('spill-layout-stack')['terminal'],fields=base.review(args),
                rule='Site A participation before first observed Site B question or answer. No ranking of tied events. Treat calendar-day votes as knowable only on following days. First 4 and 10 through 20 each require a later post. Do not infer feedback availability from final score.')
def pairs(seq):
    result=[0,0]
    for j in [0,1,2,3]+list(range(9,20)):
        if j+1>=len(seq):break
        if ((j>0 and seq[j-1]==seq[j]) or seq[j]==seq[j+1] or
            (j+2<len(seq) and seq[j+1]==seq[j+2])):continue
        if seq[j]//DAY<seq[j+1]//DAY:result[int(j>3)]+=1
    return result
def fixture():
    return (pairs([0,0,DAY,DAY])==[0,0] and pairs([0,DAY-1,DAY])==[1,0]
            and pairs([i*DAY for i in range(21)])==[4,11])
def site(source):
    a=Path(source['path']).name
    cols=['Users.xml','Posts.xml','Votes.xml']
    meta=read(base.path(base.manifests('stack')[1]))['archives']
    m,=[v for v in meta if v['archive']==a]
    size={v['name']:v['bytes'] for v in m['files'] if v['name'] in cols}
    need(len(size)==3 and max(size.values())<500000000,'XML lengths')
    data=BytesIOFactory(max(size.values())+1)
    with py7zr.SevenZipFile(base.pinned(source),mode='r',mp=False)as ar:ar.extract(targets=cols,factory=data)
    def walk(x):return base.rows(data,x,size)
    accounts={x['Id']:int(x['AccountId'])for x in walk(cols[0]) if int(x['Id'])>0 and int(x.get('AccountId') or 0)>0}
    times=defaultdict(list)
    for x in walk(cols[1]):
        u=accounts.get(x.get('OwnerUserId'))
        if u and x.get('PostTypeId') in ('1','2'):times[u].append(base.millis(x['CreationDate']))
    # Check only whether timestamps have non-zero time of day, never tally sign.
    available=day=missing=0
    for x in walk(cols[2]):
        if x.get('VoteTypeId') not in ('2','3'):continue
        if not x.get('CreationDate'):missing+=1;continue
        available+=1
        if base.millis(x['CreationDate'])%DAY==0:day+=1
    need(available>0 and times,'Source order')
    return times,dict(date_only=day==available,missing=missing>0)
def execute(d,rec):
    streams=defaultdict(list)
    tracks=[]
    files={Path(v['path']).name.split('.')[0]:v for v in base.selected('stack')}
    for j,name in enumerate(base.SITES):
        times,v=site(files[name])
        tracks.append(v)
        for who,entries in times.items():
            entries.sort()
            streams[who].append((entries[0],len(entries),*pairs(entries)))
        del times
        atomic(d/'STEP.json',dict(at=now(),source='stack',completed=j+1))
    hist=Counter()
    for spans in streams.values():
        first=min(q[0] for q in spans)
        early=late=0
        for t,n,a,b in spans:
            if t>first:early+=a;late+=b
        hist[(early,late)]+=1
    freeze(d/'STRUCTURE.json',dict(history='Full intersection audit needed before human scoring',
           time=tracks,prior_only=[[*key,n]for key,n in sorted(hist.items())],eligible=False))
    return dict(structure=sha(d/'STRUCTURE.json'),human_fold=False,release=False)
