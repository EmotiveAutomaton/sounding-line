"""Seven support screens. No fit or outcome comparison.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, no history gives zero eligible matches.
Under the alternative, an available disjoint prefix raises the eligible count by one.
Failure direction: counting a future event makes the count too high. The direction it guards against is an upward bias in apparent support. An ineligible match would spuriously increase the rate. Check the sign of the error in both directions, higher and lower, using a one-unit change.
Guard against a false positive by requiring a fresh post and a strictly ordered change.
Guard against a false negative by separating censored windows from inactivity.
Require strict temporal order, unique links and negative cases with ties.
Verdict bands per arm, exhaustive: stop on changed pins, close at the
registered count threshold, otherwise support only. See LESSONS 2-5
and CONTROLS 1. Presence alone cannot establish interpretation.
"""
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import gzip, hashlib, json, os
from .week15 import (REPO, STATE, BIND, read, digest, require, freeze, report, filehash)
from . import week14_edits as edit, week14_spans as spans, week14_casino as casino
from . import week14_diary as diary, week14_look as look, week11_r44_diary as traits

ih=diary.ih
P, S, M, A, E, C, H=BIND
SITES='Stack Exchange, five previously projected public revision histories. Site-specific author identifiers.'
LIMIT='A field and its coverage establish availability only. No inference about attention, intent or endorsement.'
BUILDER=Path(__file__).with_name('week5_go3_source_checkpointed.py')

def inputs(u):
    if u=='BIND':
        pins={}
        for k in BIND:
            pins.update(inputs(k))
        pins.update(edit.inputs('OVERLAY-schola-edits'))
        pins.update(traits.pins('U11-bind-0056'))
        return pins
    require(u in BIND,'Not a support screen')
    if u==P:
        return {**casino.inputs(u),Path(casino.__file__):None}
    if u in (S,C):
        return {**edit.inputs(u),Path(edit.__file__):None,BUILDER:None,
                BUILDER.with_name('week5_go_revisions.py'):None}
    if u==M:
        return {**spans.inputs('SPOTLIGHT-manual'),**spans.inputs('OVERLAY-writing-spaced'),
                Path(spans.__file__):None,REPO/'runners/stage14_midweek/data.py':None}
    if u==H:
        return {**look.inputs(u),Path(look.__file__):None}
    return {**diary.inputs(u),**traits.pins('U11-bind'),Path(diary.__file__):None,Path(traits.__file__):None}

def key(v,salt):
    # Both whole pre-task sections, no assigned issue order, reasons or post-task ratings.
    sections=('demographics','personality')
    if not all(isinstance(v.get(k),dict) and v[k] for k in sections):
        return None
    data=json.dumps({k:v[k] for k in sections},sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    return hashlib.sha256(salt+data.encode()).digest()

def components(pairs):
    links=defaultdict(set)
    for a,b in pairs:
        links[a].add(b)
        links[b].add(a)
    largest=0
    unseen=set(links)
    while unseen:
        work=[unseen.pop()]
        size=0
        while work:
            size+=1
            new=links[work.pop()] & unseen
            unseen-=new
            work.extend(new)
        largest=max(largest,size)
    return largest

def bargain(d):
    data=read(casino.source())
    require(len(data)==len({s['dialogue_id'] for s in data})==1030,'Coverage')
    counts=Counter()
    pairs=[]
    labels={}
    salt=os.urandom(32)
    refusals=same=present=0
    for row in data:
        refusals+=sum(x['text']=='Reject-Deal' for x in row['chat_logs'])
        info=row['participant_info']
        require(len(info)==2,'Role count')
        group=[]
        for name,v in sorted(info.items()):
            counts.update(v.keys())
            token=key(v,salt)
            if token is not None:
                group.append(labels.setdefault(token,len(labels)))
                present+=1
            info[name]={'value2issue':v['value2issue'],'outcomes':{'points_scored':v['outcomes']['points_scored']}}
        if len(group)==2:
            pairs.append(group)
            same+=int(group[0]==group[1])
    # Later operators cannot see the pre-task fields. The only join is original row position.
    projection=[{k:r[k] for k in ('dialogue_id','chat_logs','participant_info')} for r in data]
    freeze(d/'LOCAL_GAME.json',projection)
    rows=[['Dialogues',len(data),'dialogues'],['Reject-Deal',refusals,'records'],
          ['Whole pre-task block present',present,'roles']]
    rows.extend(['Field '+k,n,'roles'] for k,n in sorted(counts.items()) if n>=11)
    state='absent'
    if len(pairs)==1030:
        freeze(d/'LOCAL_GROUPS.json',pairs)
        cnt=Counter(i for pair in pairs for i in set(pair))
        n=len(cnt)
        state='separates' if abs(n-846)<=.05*846 else 'merged' if n<846 else 'underlinked'
        rows+=[['Distinct grouping keys',n,'keys'],['Largest connected group',components(pairs),'keys'],
               ['Same-key dialogues',same/len(data),'share of all dialogues']]
        buckets=[('1',1,1),('2 to 5',2,5),('6 to 20',6,20),('21 or more',21,1030)]
        sizes=[sum(a<=v<=b for v in cnt.values()) for _,a,b in buckets]
        while len(sizes)>1 and min(sizes)<11:
            i=sizes.index(min(sizes))
            j=max(0,i-1)
            sizes[j:j+2]=[sum(sizes[j:j+2])]
            a,b=buckets[j:j+2]
            buckets[j:j+2]=[(a[0]+' and '+b[0],a[1],b[2])]
        rows.extend(['Keys with '+b[0]+' dialogues',v,'keys'] for b,v in zip(buckets,sizes))
    return report('Can repeated bargaining roles be kept apart?', 'Chawla and colleagues, CaSiNo. Both roles of every original dialogue.',
        'Count role field presence and explicit refusals. Compare the number of whole pre-task equality groups with 846 using a five percent band. Connect the two groups in each game. Pool sparse frequency bands. Grouping status is '+state+'.',
        rows,'Equality is a proxy for identity. No attribute comparisons or identity predictors are used.',key_status=state)

def diary_data():
    return ih.sequence('0057',ih.FEATURES+ih.aq2.FEELINGS+['motivated','pleasant'])

def daily(data):
    x=data.loc[data.interaction.eq(2)].dropna(subset=['motivated','pleasant'])
    t=x.groupby(['id','day'])[['motivated','pleasant']].mean().reset_index()
    return t,t.id.eq(t.id.shift()) & t.day.diff().eq(1)

def arrow():
    x=diary_data()
    scores=traits.scores('0057').dropna()
    f=x[x.interaction.eq(1)&x.id.isin(scores.index)]
    f=f[f.groupby('id').id.transform('size')>=10]
    pairs=ih.paired(f,['answered'])
    t,keep=daily(x[x.id.isin(scores.index)])
    counts=t.loc[keep].groupby('id').size()
    n=int((counts>=10).sum())
    rows=[['Complete questionnaires',len(scores),'people'],['At least ten interactions',int(f.id.nunique()),'people'],
          ['Interaction reports',len(f),'reports'],['Adjacent within day',len(pairs),'pairs'],
          ['Adjacent contributors',int(pairs.id.nunique()),'people'],['Consecutive days with motivated and pleasant',int(keep.sum()),'day pairs'],
          ['Consecutive-day contributors',len(counts),'people'],['Ten or more day pairs',n,'people']]
    return report('Which trait and timing comparisons are supported?',diary.di.SOURCE+' · 0057 only.',
        'Use complete trait scores. Count adjacent answered interactions among people with ten or more. Average complete no-interaction forms by person and day for persistence. Consecutive dates must differ by exactly one.',rows,LIMIT,supported=n>=80)

START=['int_enthusiastic','int_angry','int_anxious','int_sad']
ARR=['status_criticised','ignored and sidelined','status_respected','comfort']
def cells(f,version='0057'):
    arr=ARR if version=='0057' else ARR[:-1]
    f=f[f.interaction.eq(1)].copy()
    f[ARR[1]]=(f.status_ignored+f.status_sidelined)/2
    v=START+arr
    for k in v:
        f[k+' offset']=f[k]-f.groupby('id')[k].transform('mean')
    p=ih.paired(f,v+[k+' offset' for k in v])
    hits={k:(p['b_'+k+' offset']>=1)&(p['b_'+k]>p['a_'+k]) for k in arr}
    states={k:p['a_'+k+' offset']>=1 for k in START}
    return p,states,hits

def preempt():
    p,states,hits=cells(diary_data())
    rows=[]
    check=[]
    for k,s in states.items():
        choices=dict(hits)
        if k=='int_angry':
            choices['respected or comfort']=hits['status_respected']|hits['comfort']
        for j,h in choices.items():
            v=p.loc[s&h]
            n=len(v)
            people=int(v.id.nunique())
            ok=n>=150 and people>=80
            if (k,j) in [(START[0],ARR[0]),('int_angry','respected or comfort')]:
                check.append(ok)
            if people>=11:
                stem=k+' with '+j+(' eligible' if ok else ' excluded')
                rows.extend([[stem+' pairs',n,'pairs'],[stem+' contributors',people,'people']])
    return report('Which starts and arrivals have enough pairs?',diary.di.SOURCE+' · 0057 only.',
        'A start is one point above the personal mean or higher. An arrival must also rise since the preceding interaction. Require both 150 pairs and 80 people. Count either positive arrival once for the anger comparison.',rows,LIMIT,supported=all(check) and len(check)==2)

def words():
    idx=read(spans.INDEX)
    require(filehash(spans.INDEX)==spans.INDEX_SHA and len(idx)==1399,'P6 index')
    roster={v['session']:v for v in idx}
    for a in read(spans.menu.base.parent.cw.inputs()['sessions']):
        r=roster[a['session']]
        path=(spans.P6/'output'/r['file']).resolve()
        require(path.is_relative_to(spans.P6/'output/scores') and filehash(path)==r['sha256'],'P6 file')
        z=json.loads(gzip.decompress(path.read_bytes()))
        require(z['session']==a['session'] and z['writer']==a['writer']==r['writer'] and len(z['words'])==r['word_count'],'Session identity')
        yield a,sorted((w for w in z['words'] if w['is_word']),key=lambda w:(w['completed_ordinal'],w['index']))

def before(timeline,m):
    return [w for w in timeline if w['completed_ordinal']<m['ordinal'] and w['seconds']*1000<m['open_at']][-5:]

def menus():
    n=full=valid=0
    writers=set()
    for a,ww in words():
        for m in a['rows']:
            n+=1
            pre=before(ww,m)
            full+=len(pre)==5
            if len(pre)==5 and all(w['pause_seconds'] is not None and w['pause_seconds']>=0 and w['revised'] is not None for w in pre):
                valid+=1
                writers.add(a['writer'])
    require(n==16855,'Changed roster')
    return report('How many menus have a complete five-word history?', 'CoAuthor canonical projection and P6 production records.',
        'Verify each source session, writer and score shard. Select the last five typed words completed before the opening ordinal and started before open_at. Check pause_seconds and revised on all five.',
        [['Menus',n,'menus'],['Five words before opening',full,'menus'],['Complete pause and revision flags',valid,'menus'],['Contributing writers',len(writers),'writers']],
        'Revision flags can describe later changes. This join cannot supply a real-time signal.',gate='open' if valid*2>=n else 'closed')

def horizon():
    import numpy as np
    tasks=[t for t in look.L.setup() if t['layout']=='random']
    X,y,ok,p,task,meta=look.L.build(tasks,'paid',False)
    seen=(~ok[:,:25]).any(1)
    require(len(tasks)==2500 and len(y)==14561,'Planning roster')
    return report('Which planning opportunities follow a reveal?', 'Callaway experiment 5, random prices.',
        'Reconstruct paid decisions and the stop option using the original reveal mask. Count states with at least one resolved cell and count remaining paid choices separately.',
        [['Tasks',len(tasks),'tasks'],['Paid-decision opportunities',len(y),'states'],['After reveal',int(seen.sum()),'states'],
         ['After reveal excluding stops',int((seen&(y!=25)).sum()),'choices'],['Contributors',len(np.unique(p)),'people']],LIMIT)

def parsed(stamp):
    return datetime.fromisoformat(stamp.replace('Z','+00:00'))

def matches(entries,k,m):
    # ordered tuples (timestamp, post, regime, band, ...), 1 is prompted.
    fresh=defaultdict(list)
    for z in entries:
        if not z[2]:
            fresh[z[3]].append(z)
    idx=[]
    for z in entries:
        if z[2] and fresh[z[3]]:
            a=fresh[z[3]]
            j=min(range(len(a)),key=lambda j:(abs(a[j][0]-z[0]),a[j][0],a[j][1]))
            idx.extend([a.pop(j),z])
            if len(idx)==2*k:
                break
    if len(idx)!=2*k:
        return
    posts={z[1] for z in idx}
    t=max(z[0] for z in idx)
    later=[z for z in entries if z[0]>t and z[1] not in posts]
    if all(sum(z[2]==mode for z in later)>=m for mode in (0,1)):
        return idx,later

def histories(path,tally):
    import pyarrow.parquet as pq
    f=pq.ParquetFile(path)
    post=None
    group=[]
    for batch in f.iter_batches(batch_size=1024,use_threads=False):
        for r in batch.to_pylist():
            kind=int(r['type'])
            tally[kind,'records']+=1
            for col in ('before','after'):
                tally[kind,col]+=int(bool(r[col]))
            if post!=r['post']:
                if group:
                    yield group
                group=[]
                post=r['post']
            if kind==5:
                r['time']=parsed(r['stamp'])
                group.append(r)
    if group:
        yield group

def regime(group,i):
    if not i:
        return
    a,b=group[i-1:i+1]
    if not b['self_edit'] or not b['owner_known']:
        return
    seconds=(b['time']-a['time']).total_seconds()
    if seconds<=0 or (i>1 and group[i-2]['time']==a['time']) or (i+1<len(group) and group[i+1]['time']==b['time']):
        return
    if a['editor']==b['editor']:
        return 0
    if seconds<=2592000:
        return 1

def band(z):
    t=z['time']
    return t.year,(t.month-1)//3,max(1,len(z['before'])).bit_length()-1

def edits(u):
    tally=Counter()
    pooled=Counter()
    authors=set()
    restored=set()
    own=set()
    gapby={}
    grain=Counter()
    for site,path in edit.sources():
        streams=defaultdict(list)
        for group in histories(path,tally):
            last={}
            prior=defaultdict(set)
            for i,z in enumerate(group):
                who=z['editor']
                t=z['time']
                grain['fractional']+=int(t.microsecond!=0)
                mine=z['owner_known'] and z['self_edit']
                if who in last:
                    gap=(t-last[who]).total_seconds()
                    require(gap>=0,'Unordered post')
                    if gap>0 and (u==S or mine):
                        gapby[who]=min(gap,gapby.get(who,gap))
                last[who]=t
                if not mine:
                    continue
                own.add(who)
                pooled['owner edits']+=1
                mode=regime(group,i)
                if u==S and mode is not None:
                    streams[who].append((t,z['post'],mode,band(z)))
                if u==C:
                    if any(v<t for v in prior[who,z['after']]):
                        pooled['self-reversals']+=1
                    prior[who,z['before']].add(t)
                    if mode==1 and z['after']==group[i-1]['before']:
                        authors.add(who)
                        pooled['exact reverts']+=1
                        if any(v['editor']==who and v['time']>t and v['after']==group[i-1]['after'] for v in group[i+1:]):
                            restored.add(who)
                            pooled['restored']+=1
        for values in streams.values():
            values.sort()
            for k,m in ((2,3),(4,5),(8,5)):
                if matches(values,k,m):
                    pooled[k]+=1
    rows=[['Owner body edits',pooled['owner edits'],'edits'],['Owners',len(own),'site editors']]
    require(len(gapby)>=11,'Insufficient clocks')
    rows.append(['Shortest positive repeat gap',min(gapby.values()),'seconds'])
    if u==C:
        rows.extend([['Owner edits restoring an earlier before',pooled['self-reversals'],'edits'],
                     ['Exact prompted reverts',pooled['exact reverts'],'edits'],['Reverting owners',len(authors),'site editors']])
        if len(restored)>=11:
            rows.extend([['Later restorations of other text',pooled['restored'],'edits'],['Restoring owners',len(restored),'site editors']])
        return report('How often is an earlier text exactly restored?',SITES,
            'On body edits by known owners compare after with earlier before on the same post by the same owner. For exact prompted reverts look forward for a restoration of the other version. Require 150 exact reverts and 80 owners for follow-up.',
            rows,'Exact comparisons miss partial restorations. No private judgement can be read from these counts.'+(' Restoration cell withheld under the contributor rule.' if len(restored)<11 else ''),
            supported=pooled['exact reverts']>=150 and len(authors)>=80)
    for (kind,what),n in sorted(tally.items()):
        if n>=11:
            rows.append([f'Type {kind} {what}',n,'records' if what=='records' else 'filled fields'])
    for k,m in ((2,3),(4,5),(8,5)):
        if pooled[k]>=11:
            rows.append([f'Eligible with k={k} and m={m}',pooled[k],'site editors'])
    rows.append(['Fractional-second body timestamps',grain['fractional'],'records'])
    k=4 if pooled[4]>=80 else 2
    return report('Can owners be compared after another editor and after themselves?',SITES,
        'The builder sets owner_known when a post author is present and self_edit when that author is the editor. Use type 5, stamp in seconds with fractional precision, a 30-day prompt window, nearest unused own match by quarter and length band, then later edits on other posts in both regimes. Choose four if 80 qualify, then two.',
        rows,'The ten individually shortest gaps and sparse support cells are withheld under the contributor rule. A marker does not establish attention.',k=k,supported=pooled[k]>=80)

def fixture(u):
    a={'personality':{'a':1},'demographics':{'x':2}}
    require(key(a,b's')==key(dict(reversed(list(a.items()))),b's') and key(a,b's')!=key(a,b't') and key({},b's') is None,'Opaque grouping')
    require(components([[1,2],[2,3],[4,4]])==3,'Key linkage')
    a=[(j,str(j),j%2,1) for j in range(10)]
    require(matches(a,2,3) and not matches(a[:-1],2,3) and not matches([(i,'x',r,b) for i,_,r,b in a],2,3),'Post leakage')
    words0=[dict(completed_ordinal=i,seconds=i) for i in range(7)]
    require(before(words0,dict(ordinal=6,open_at=5000))==words0[:5],'Clock leak')
    ih.clock.fixture()
    look.fixture(u)
    return dict(constructed=True,strict_history=True,day_clock=True,group_only=True)

def run(u,d):
    if u=='BIND':
        x=read(STATE/'T0.json')
        src=inputs(u)
        from tools.week15_block import width
        pins=read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])['pins']
        require(all(str(p.resolve()) in pins for p in src),'Inventory missing')
        return report('What is registered for Week 15?', 'Local source inventory for the seven binding screens.',
            'Lock each upstream source and each importer to its SHA-256. Start '+x['start']+' UTC. Use the shared CPU slot bank.',
            [['Family binds',len(BIND),'screens'],['Distinct input files',len(src),'files'],['Active worker ceiling',width(),'workers'],
            ['CPU ceiling',x['ceiling'],'CPU-seconds'],['Protected for checking and return',x['protected'],'CPU-seconds']],
            'The manifest establishes input identity and resource limits only.')
    if u==P:return bargain(d)
    if u in (C,S):return edits(u)
    return {M:menus,H:horizon,E:preempt,A:arrow}[u]()
