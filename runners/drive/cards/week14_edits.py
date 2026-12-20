"""Changes within a verified author stream.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null there is no excess return
beyond the observed share of operations in the middle third. Under the alternative
the last third contains a higher share of the original style than the middle third.
Failure direction: duplicate posts make the estimated return share too high.
A missing follow-up makes the return share too low. Guard against a false
positive by requiring a fresh post and a strictly ordered change. Guard
against a false negative by separating censored windows from inactivity.
Verdict bands per arm, exhaustive: fail invalid inputs, count unsupported
windows, otherwise report only observed conditional changes.
"""
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
import numpy as np
from .week14 import REPO, DESIGN, read, report, require, rng
from .week14_common import interval
from . import week14_casino as base
from runners.stage9 import scholawrite as sw

FIVE = REPO/'results/phase_2_4_stage_15/raw/drive-week5-20261107/GO3-collection-five-sites-continuation-2'
COL = FIVE/'output/COLLECTION.json'
COL_SHA = 'f99c0142b3be22e68f4753e524612d9480c4b664c94a7468876d62e73cfe920b'
SC = REPO/'results/scholawrite/dataset/all_sorted'
SHARDS = {'data-00000-of-00002.arrow':'2f2272834a6ceb902b9af3ac611c29bdb36517c1fc309eaae10f53013a8e7f5e',
          'data-00001-of-00002.arrow':'3279a612dae86e69fc2a48157424b8f22f391621d5fc1d283f17f404e4d5f1e5'}
LANDMARK = date(2022,1,1)


def sources():
    require(read(FIVE/'COMPLETE.json')['outputs']['output/COLLECTION.json']==COL_SHA, 'Collection')
    items = read(COL)['sources']
    require({v['site'] for v in items}=={'academia','english','philosophy','worldbuilding','writers'}
            and len(items)==5,'Sites')
    for v in items:
        path = Path(v['projection'])
        require(path.resolve().is_relative_to(FIVE.parent) and path.name=='edits.parquet','Projection scope')
        yield v, path


def inputs(u):
    p = {DESIGN/'REVISIONS.md':None, REPO/'tools/week14_revisions.py':None,
         REPO/'tools/week14_reserve.py':None, REPO/'tools/week14_sunday.py':None,
         Path(base.__file__):None, Path(base.c.__file__):None}
    root = base.c.root()/'open'
    if u=='OVERLAY-schola-edits':
        p.update({SC/name:pin for name,pin in SHARDS.items()})
        p.update({Path(sw.__file__):None, SC/'dataset_info.json':None,
                  root/'repository-scholawrite/REPORTING_R48.md':None})
    else:
        p.update({COL:COL_SHA, FIVE/'COMPLETE.json':None,root/'repository-stackexchange/REPORTING_R48.md':None,
                  REPO/'corpora/store/external/week5/license.txt':'d36393108ad6b64f97a7b17dd873fe670ace6aa948975ef546a744481678e545'})
        for v,path in sources():
            p[path] = v['projection_sha256']
            p[path.parent/'SOURCE.json'] = v['source_sha256']
            p[path.parents[1]/'COMPLETE.json'] = v['complete_sha256']
    return p


def distinct(rows):
    times = Counter(t for t,*_ in rows)
    seen = set()
    for t,post,style,band in sorted(rows):
        if times[t]==1 and post not in seen:
            seen.add(post)
            yield (int(t[:4]),(int(t[5:7])-1)//3,band),style


def change(rows):
    n = len(rows)
    if n<9:
        return
    a,b,c = rows[:n//3],rows[n//3:2*n//3],rows[2*n//3:]
    def avg(values):
        return sum(v for _,v in values)/len(values)
    direction = 1 if avg(a)>.5 and avg(b)<.5 else -1 if avg(a)<.5 and avg(b)>.5 else 0
    if not direction:
        return
    yield direction, False, direction*(avg(c)-avg(b))
    left,right = defaultdict(list),defaultdict(list)
    for k,v in b:
        left[k].append(v)
    for k,v in c:
        right[k].append(v)
    keys = sorted(left.keys() & right.keys())
    if keys:
        yield direction, True, float(direction*np.mean([np.mean(right[k])-np.mean(left[k]) for k in keys]))


def operation(before,after):
    if before==after:
        return 'same'
    if len(before)==len(after):
        return 'replace'
    short,long = sorted([before,after],key=len)
    start = next((j for j,v in enumerate(short) if long[j]!=v),len(short))
    if short[start:]!=long[start+len(long)-len(short):]:
        return 'replace'
    return 'insert' if len(after)>len(before) else 'delete'


def window(t):
    return (date.fromisoformat(t[:10])-LANDMARK).days


def fixture(u):
    r = [('2020-01-01','a',1,2),('2020-01-02','a',0,2),('2020-01-03','b',1,2),('2020-01-03','c',1,2)]
    require(len(list(distinct(r)))==1,'Tie or duplicate')
    require(list(change([(1,1)]*3+[(1,0)]*3+[(1,1)]*3))==[(1,False,1),(1,True,1)],'Return')
    require(not list(change([(1,1)]*12)),'Constant')
    require([operation('abc',t) for t in ('abc','axbc','ac','yx')] == ['same','insert','delete','replace'],'Envelope')
    require(window('2022-01-01')==0 and window('2021-12-31')==-1,'Date boundary')
    a={'author':1,'project':1,'timestamp':10,'after text':'a'}
    b={'author':1,'project':1,'timestamp':11,'before text':'a'}
    require(sw.boundary(a,b) is None and sw.boundary(a,dict(b,project=2)) and sw.boundary(a,dict(b,timestamp=10)),'Scope')
    return dict(continuity=True, unique=True, order=True, fixed_day=True)


def schola(u):
    import pyarrow as pa
    streams = defaultdict(list)
    labels = Counter()
    for name in SHARDS:
        with pa.memory_map(str(SC/name),'r') as f:
            for batch in pa.ipc.open_stream(f):
                for row in batch.to_pylist():
                    sw.validate(row)
                    labels[row['label']] += 1
                    streams[row['project'],row['author']].append(row)
    require(dict(labels)==sw.SOURCE_COUNTS and len(streams)==12 and len({p for p,a in streams})==5,'Release')
    total = Counter()
    for stream in streams.values():
        stream.sort(key=lambda r:r['timestamp'])
        times = Counter(r['timestamp'] for r in stream)
        for r in stream:
            r['timestamp_count'] = times[r['timestamp']]
            r['op'] = operation(r['before text'], r['after text'])
            total[r['op']] += 1
        for a,b,c in zip(stream,stream[1:],stream[2:]):
            if sw.boundary(a,b) or sw.boundary(b,c):
                total['broken'] += 1
                continue
            total['continuous'] += 1
            if {a['op'],b['op']}=={'insert','delete'}:
                total[a['op']+' trials'] += 1
                total[a['op']+' returns'] += int(c['op']==a['op'])
    require(total['broken']+total['continuous']==61504-2*len(streams),'Triple inventory')
    rows = [['Released edits',61504,'edits'],['Project scoped author streams',len(streams),'streams'],
            ['Projects',5,'projects'],['Continuous triples',total['continuous'],'triples'],
            ['Excluded triples',total['broken'],'triples']]
    for k in ('insert','delete','replace','same'):
        rows.append([k+' envelopes',total[k],'edits'])
    for k in ('insert','delete'):
        n = total[k+' trials']
        rows.append([k+' first',n,'triples'])
        if n:
            rows.append([k+' return',total[k+' returns']/n,'fraction'])
    return report('Does the first operation recur after the opposite change in continuous editor views?',
        'Minnesota NLP ScholaWrite. Use all sorted released changes within each project and author. Aggregate research use only.',
        'Require unique increasing timestamps, gaps up to 30 minutes and exact continuity of the visible text. Use one contiguous insertion or deletion and retain replacements as possible third actions.',
        rows,'Overlapping triples in five projects. No population interval. Filtering, partial views and automatic edits prevent a manual-effort or retention interpretation.')


def surface(s):
    return ''.join(c for c in s.lower() if c.isalnum())


def contrast(left,right,key):
    gen = rng(key)
    def draw(v):
        return np.concatenate([gen.choice(v,(100,len(v))).mean(1) for _ in range(20)])
    return list(map(float,np.quantile(draw(right)-draw(left),[.025,.975])))


def run(u,d):
    if u=='OVERLAY-schola-edits':
        return schola(u)
    import pyarrow.parquet as pq
    edits = u=='OVERLAY-stack-edits'
    require(edits or u=='MEANING-edit-clock','Scope')
    rows, sizes, cis = [], {}, {}
    compared = defaultdict(list)
    full = authors = bodies = persons = usable = eligible = 0
    for v,path in sources():
        site = v['site']
        table = pq.ParquetFile(path)
        require(table.metadata.num_rows == v['rows'],'Coverage')
        require(set(table.schema_arrow.names)=={'editor','post','stamp','site','type','reason','self_edit',
                                                 'owner_known','before','after'},'Recheck available clocks')
        streams = defaultdict(list)
        everyone = set()
        day_min, day_max = 10**6,-10**6
        cols = ['editor','post','stamp','site','type']+(['before','after'] if edits else [])
        for batch in table.iter_batches(batch_size=1024,columns=cols,use_threads=False):
            for r in batch.to_pylist():
                who = r['editor']
                require(who and r['post'] and r['site']==site,'Scope')
                everyone.add(who)
                if r['type']!=5:
                    continue
                if edits:
                    style = int(surface(r['before'])==surface(r['after']))
                    streams[who].append((r['stamp'],r['post'],style,max(1,len(r['before'])).bit_length()-1))
                else:
                    day = window(r['stamp'])
                    day_min,day_max = min(day_min,day),max(day_max,day)
                    streams[who].append(day)
        full += v['rows']
        authors += len(everyone)
        persons += len(streams)
        bodies += sum(map(len,streams.values()))
        if edits:
            for seq in streams.values():
                unique = list(distinct(seq))
                usable += len(unique)
                eligible += int(len(unique)>=9)
                for direction,m,value in change(unique):
                    compared[direction,m].append(value)
        else:
            require(day_min<=-90,'Baseline not observed')
            baseline = [(seq,sum(-90<=i<0 for i in seq)) for seq in streams.values()]
            cohort = [(seq,n) for seq,n in baseline if n]
            rows.extend([[site+' baseline',len(cohort),'editors'],[site+' multiple',sum(n>1 for _,n in cohort),'editors']])
            for start,end in ((0,30),(0,90),(334,365)):
                key = site+' day '+str(end)
                if day_max<end-1:
                    rows.append([key+' censored',len(cohort),'editors'])
                    continue
                a,b = [],[]
                for seq,n in cohort:
                    (b if n>1 else a).append(int(any(start<=i<end for i in seq)))
                if min(len(a),len(b))>=11:
                    rows.extend([[key+' single',float(np.mean(a)),'fraction'],[key+' multiple',float(np.mean(b)),'fraction'],
                                 [key,float(np.mean(b)-np.mean(a)),'fraction difference']])
                    sizes[key]=len(a)+len(b)
                    cis[key]=contrast(a,b,u+key)
    rows = [['All retained edits',full,'edits'],['All site editor identities',authors,'site editors'],
            ['Type five revisions',bodies,'edits'],['Type five editors',persons,'site editors']]+rows
    sample = 'Stack Exchange contributors on Academia, English, Philosophy, Worldbuilding and Writers. GO3 projections. CC BY-SA according to revision. Only aggregate measures.'
    if edits:
        rows.extend([['Difference from proposed edits',bodies-407198,'edits'],
                     ['Difference from proposed editors',persons-46575,'site editors'],
                     ['Distinct posts after tie exclusion',usable,'editor and post pairs'],['Nine or more posts',eligible,'site editors']])
        for sign in (1,-1):
            for matched in (False,True):
                name = ('Surface first' if sign==1 else 'Content first')+(' matched' if matched else ' all')
                values = compared[sign,matched]
                rows.append([name+' support',len(values),'site editors'])
                if len(values)>=11:
                    rows.append([name,float(np.mean(values)),'fraction difference'])
                    sizes[name] = len(values)
                    cis[name] = interval(values,u+name)
        return report('Does the early editing pattern recur on other posts after a change in the middle third?',sample,
            'Keep unique editor timestamps and first body change per post. Classify unchanged lowercased alphanumeric sequences as surface edits. Require nine posts and opposite strict majorities in the first two thirds. Compare final and middle shares oriented toward the early majority. Match calendar quarter and log length band within editor and average common strata equally. Resample 2,000 site-editor panels.',
            rows,'Selection on the middle third can produce a rebound. Sites can share people. Edited posts do not enumerate all available opportunities. This measures neither effort nor semantic preservation.',
            sizes=sizes,intervals=cis)
    rows.extend([['Acceptance clock present',0,'indicator'],['Creation clock present',0,'indicator'],['Prior award field present',0,'indicator']])
    return report('How often do editors return after a fixed date, by prior activity on each site?', sample,
        'Audit available fields. At 1 January 2022 UTC compare multiple versus single body edits over the preceding 90 days. Count a new body edit on days 1 through 30, 1 through 90 and 335 through 365. Require site follow-up and resample 2,000 editor panels separately within each group.',
        rows,'The projection lacks pre-edit acceptance, creation and award histories. The contrast is a volume reference. Site coverage does not establish individual observation, a low expected reward or motivation.',
        sizes=sizes,intervals=cis)
