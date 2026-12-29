"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Shape only, W. Link users within site before AccountId, including no-pair people."""
import itertools
import datetime as dt
from collections import defaultdict, Counter
from xml.etree.ElementTree import iterparse
from pathlib import Path
import py7zr
from py7zr.io import BytesIOFactory
from .week19_run import read,freeze,sha,now,need,atomic
from .week19_bind import selected,manifests,pinned,path
from .week19_cal import dependency
PEAK=6
HUMAN=False
FILES=['week19_run.py','week19_bind.py','week19_cal.py','week19_kernel.py']
SITES='academia interpersonal money parenting workplace'.split()
NAMES=['Users.xml','Posts.xml','Comments.xml','PostHistory.xml']
def review(args):
    need(args==['stack'],'Schema')
    return dict(source='stack',parent=dependency('spill-rebind','stack'),
                edition=py7zr.__version__,sites=SITES,
                study='Only dated closures can index exposure. Exclude final scores as event labels.')
def millis(iso):
    t=dt.datetime.fromisoformat(iso)
    need(t.tzinfo is None and not t.microsecond%1000,'Wall clock')
    diff=t-dt.datetime(1970,1,1)
    return (diff.days*86400+diff.seconds)*1000+diff.microseconds//1000
def windows(events):
    events.sort()
    # A is the last dated closure strictly before action B. Tied events are not ordered.
    found=Counter();a=None
    for t,group in itertools.groupby(events,key=lambda v:v[0]):
        row=list(group)
        if len(row)>1:
            if any(x[3]==0 for x in row):a=None
            continue
        _,site,thread,code=row[0]
        if not code:
            a=row[0];continue
        if a is None:continue
        delay=t-a[0]
        if 60000<=delay<=1800000 and (site,thread)!=a[1:3]:
            found[(int(site!=a[1]),0 if delay<300000 else 1 if delay<900000 else 2)]+=1
    return found
def fixture():
    t=millis('2026-02-12T00:00:00.571')
    need(t-millis('2026-02-11T23:59:00.571')==60000,'Precision')
    x=[(t,0,9,0),(t+60000,0,9,1),(t+60000-1,0,7,1),(t+60001,1,9,2),
       (t+1800000,0,7,1),(t+1800001,0,6,2)]
    need(windows(x)=={(1,0):1,(0,2):1},'Thread and lag')
    return not windows([(0,0,1,0),(0,0,2,0),(60000,0,3,2)])
def rows(factory,kind,expected):
    reader=factory.get(kind)
    need(reader.size()==expected[kind],'Member length')
    reader.seek(0)
    it=iterparse(reader,events=('start','end'))
    first,root=next(it)
    for event,node in it:
        if event=='end' and node.tag=='row':
            yield node.attrib
            node.clear()
            root.clear()
def site(source,siteidx,events,accounts):
    name=Path(source['path']).name
    schema=read(path(manifests('stack')[1]))['archives']
    spec,=[v for v in schema if v['archive']==name]
    expected={v['name']:v['bytes']for v in spec['files'] if v['name']in NAMES}
    need(set(expected)==set(NAMES)and max(expected.values())<500000000,'Member schema')
    bundle=BytesIOFactory(max(expected.values())+1)
    with py7zr.SevenZipFile(pinned(source),mode='r',mp=False)as ar:
        ar.extract(targets=NAMES,factory=bundle)
    users={};posts={};info=Counter()
    def user(key):return users.get(key)
    for x in rows(bundle,'Users.xml',expected):
        if int(x['Id'])<=0:continue
        acc=x.get('AccountId')
        if not acc or int(acc)<=0:
            info['missing_account']+=1;continue
        need(x['Id'] not in users,'Duplicate site user')
        users[x['Id']]=acc
        accounts[acc]|=1<<siteidx
    for x in rows(bundle,'Posts.xml',expected):
        if x['PostTypeId'] not in ('1','2'):continue
        thread=x.get('ParentId') if x['PostTypeId']=='2' else x['Id']
        if not thread:info['unrooted']+=1;continue
        u=user(x.get('OwnerUserId'))
        t=millis(x['CreationDate'])
        posts[x['Id']]=(thread,u,t)
        if u:events[u].append((t,siteidx,thread,1))
        else:info['unlinked_posts']+=1
    for x in rows(bundle,'Comments.xml',expected):
        u=user(x.get('UserId'))
        p=posts.get(x.get('PostId'))
        info['comment_times']+=1
        if not(u and p):info['unlinked_comments']+=1;continue
        events[u].append((millis(x['CreationDate']),siteidx,p[0],2))
    for x in rows(bundle,'PostHistory.xml',expected):
        if x.get('PostHistoryTypeId')!='10':continue
        p=posts.get(x.get('PostId'))
        if p and p[1]:
            t=millis(x['CreationDate'])
            if t<=p[2]:info['time_conflict']+=1;continue
            events[p[1]].append((t,siteidx,p[0],0))
            info['dated']+=1
        else:info['unlinked_closures']+=1
    need(info['dated'] and users and posts and info['comment_times'],'Linked timing coverage')
    return info
def execute(d,rec):
    files={Path(v['path']).name.split('.')[0]:v for v in selected('stack')}
    need(set(files)==set(SITES),'Five-site universe')
    events=defaultdict(list);accounts=defaultdict(int);flags=Counter()
    for j,name in enumerate(SITES):
        flags.update(site(files[name],j,events,accounts))
        atomic(d/'STEP.json',dict(at=now(),completed=j+1,source='stack'))
    counts=Counter()
    for k in accounts:
        w=windows(events.get(k,[]))
        counts[(int(accounts[k]).bit_count(),*(w[m,b] for m in range(2) for b in range(3)))]+=1
    freeze(d/'STRUCTURE.json',dict(flags=dict(flags),account_histogram=[[*x,n]for x,n in sorted(counts.items())],
              universe=len(accounts),timed_feedback='closures only',vote_history=False))
    return dict(structure=sha(d/'STRUCTURE.json'),human_fold=False,release=False)
