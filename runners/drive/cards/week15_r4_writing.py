"""R4 independent reconstruction from a pinned source.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, misordered records
can mimic a difference. Under the alternative, fixed masks, support,
sign and three decimals survive an independent implementation.
The failure direction of reusing predictions is false agreement.
Verdict bands per arm, exhaustive: quarantine a discrepancy, stop on
missing inputs, otherwise verify the technical comparison only.
"""

from .week15_r4_common import check,gen,interval,sources,compare,FOLDER,ROOT,read
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
import numpy as np
from pathlib import Path
from datetime import date
from collections import defaultdict,Counter

OPTIONS=['accept','edit','dismiss','ignore']
MENU='37398e735edeca45f23717f92cb19854082fe3ed028d277ac59235eb3bea76a3'
CAT='f99c0142b3be22e68f4753e524612d9480c4b664c94a7468876d62e73cfe920b'
EDIT={'5c0182a02a6c20538f460f36c1bffb207e4c58082f6c6889d20d3f0a5b876196',
      '667e19af492f97774531218d51e9bbed9e051106da91a8a8c0c23f2455094154',
      '39477c735d48a5c381e2db56e9e53498b6e3980538979a76b5e0e4959240d0b2',
      '5b806be3f512ae3df95cbe65f08f4b95f023c5551ee92d8aaf5e7f6dc5fe2796',
      'deaa595d097869c1747a4cae83eb4e27f4d36577598368089871ce304860f96b'}

def files(u):
    reviews=ROOT/'.agent-state/drive-20261219/week14/reviews'
    menu='writing' in u
    name='OVERLAY-writing-spaced' if menu else 'OVERLAY-stack-edits'
    prior,=reviews.glob(name+'-*.json')
    wanted={MENU} if menu else EDIT|{CAT}
    files={Path(k):h for k,h in read(prior)['pins'].items() if h in wanted}
    check(set(files.values())==wanted and len(files)==len(wanted),'Edition')
    return files

def inputs(u):
    return {**sources(u,__file__),**files(u),FOLDER/'REPLAY_WRITING.md':None,ROOT/'tools/week15_follow.py':None}

def earlier(rows,stamp):
    records=sorted((r['resolved_at'],i,OPTIONS.index(r['handling'])) for i,r in enumerate(rows)
                   if r['resolved_at']<stamp)
    return [sum(z[2]==j for z in records) for j in range(4)]+[int(bool(records) and records[-1][2]==j) for j in range(4)]

def separated(rows,a,b):
    result=[]
    for row in rows:
        check(row[b]>=row[a],'Invalid resolution')
        if not result or row[a]>result[-1][b]:result.append(row)
    return result

def menus(u):
    path,=files(u)
    rows=read(path)
    people=defaultdict(list)
    stats=defaultdict(lambda:defaultdict(list))
    totals=Counter()
    ids=set()
    x=[];y=[];writers=[]
    def add(person,run,key):
        totals[key]+=len(run)
        for j in range(2,len(run)):
            a,b,c=run[j-2:j+1]
            if a['resolved_at']>=b['open_at'] or b['resolved_at']>=c['open_at']:continue
            codes=[OPTIONS.index(r['handling'])<2 for r in (a,b,c)]
            if codes[0]==codes[1]:continue
            hit=int(codes[0]==codes[2])
            stats[key][person].append(hit)
            if len({(len(r['menu']),len(r['document'])//500) for r in [a,b,c]})==1:
                stats[key+' matched'][person].append(hit)
    for s in rows:
        panel=s['rows']
        person=s['writer']
        people[person].append(s)
        for j,r in enumerate(panel):
            check(r['key'] not in ids and r['writer']==person and r['session']==s['session'],'Session join')
            check(not j or (r['open_at']>=panel[j-1]['open_at'] and r['ordinal']>panel[j-1]['ordinal']),'Order')
            ids.add(r['key'])
            opts=r['menu']
            x.append([j,len(r['document']),len(opts),sum(map(len,opts)),sum(v in '.,?!' for a in opts for v in a),
                     *earlier(panel[:j],r['open_at'])])
            y.append(OPTIONS.index(r['handling']))
            writers.append(person)
        add(person,separated(panel,'open_at','resolved_at'),'Within')
    check((len(ids),len(people))==(16855,61),'Menu census')
    estimates={}
    if u.endswith('spaced'):
        for person,seq in people.items():
            freq=Counter(s['timestamp'] for s in seq)
            ordered=sorted([s for s in seq if freq[s['timestamp']]==1],key=lambda s:s['timestamp'])
            add(person,[s['rows'][0] for s in separated(ordered,'timestamp','end_at')],'Across')
        counts={'Original menus':len(ids),'Spaced menus':totals['Within'],'Bypassed menus':len(ids)-totals['Within'],
                'Distinct session openings':totals['Across']}
        for tag in ('Within','Within matched','Across','Across matched'):
            a=np.array([np.mean(g) for g in stats[tag].values()])
            counts[tag+' writers']=len(a)
            counts[tag+' eligible']=sum(map(len,stats[tag].values()))
            if len(a)>=11:estimates[tag+' return']=(a.mean(),interval(a,u[3:]+tag),len(a))
        method='Select strictly disjoint openings within and between sessions, preserving only unique session times across sessions. Average returns after a reversal by writer and match on option count and draft length.'
    else:
        x=np.asarray(x);y=np.asarray(y)
        p=np.unique(writers,return_inverse=True)[1]
        counts={'Menus':len(y),'Sessions':len(rows),'Writers':len(people),'Cold starts':(x[:,5:9].sum(1)==0).sum()}
        for rep in [1,2]:
            fold=gen(u[3:]+str(rep)).permutation(len(people))[p]%5
            scores=np.full((2,len(y)),np.nan)
            for k in range(5):
                out=fold==k
                for j,size in enumerate([5,13]):
                    scale=StandardScaler().fit(x[~out,:size])
                    design=scale.transform(x[:,:size])
                    fit=LogisticRegression(max_iter=1500).fit(design[~out],y[~out])
                    check(len(fit.classes_)==4 and fit.n_iter_.max()<1500,'Development')
                    logp=fit.predict_log_proba(design[out])
                    scores[j,out]=-logp[np.arange(len(logp)),y[out]]
            check(np.isfinite(scores).all(),'Loss')
            if rep==1:
                gain=np.bincount(p,weights=scores[0]-scores[1])/np.bincount(p)
                estimates['Resolved history gain']=(gain.mean(),interval(gain,u[3:]),len(gain))
        method='Exclude any resolution at or after the opening. Compare the visible terms with a four-class model adding earlier handling counts and last response in two five-fold writer splits. Resample the first split.'
    return compare(u,'CoAuthor. Source-pinned session projection for 61 writers.',method+' Use 2,000 writer draws.',estimates,counts,'Uptake need not imply endorsement.')

def surface(v):
    return ''.join(c for c in v.lower() if c.isalnum())

def segments(rows):
    times=Counter(v[0] for v in rows);unique={}
    for t,post,category,band in sorted(rows):
        if times[t]!=1 or post in unique:continue
        unique[post]=((int(t[:4]),(int(t[5:7])-1)//3,band),category)
    return list(unique.values())

def reversal(seq):
    size=len(seq)
    if size<9:return
    regions=[seq[:size//3],seq[size//3:2*size//3],seq[2*size//3:]]
    a,b,c=[np.mean([v for _,v in panel]) for panel in regions]
    if (a-.5)*(b-.5)>=0:return
    name='Surface first' if a>.5 else 'Content first'
    sign=1 if a>.5 else -1
    yield name+' all',sign*(c-b)
    group=defaultdict(lambda:[[],[]])
    for i,q in enumerate(regions[1:]):
        for key,v in q:group[key][i].append(v)
    overlap=[np.mean(y)-np.mean(x) for x,y in group.values() if x and y]
    if overlap:yield name+' matched',sign*np.mean(overlap)

def revisions(u):
    from pyarrow.parquet import ParquetFile
    pins=files(u)
    source,=[k for k,v in pins.items() if v==CAT]
    counts=Counter()
    compare_by=defaultdict(list)
    estimates={}
    style=u.endswith('stack-edits')
    for spec in read(source)['sources']:
        p=Path(spec['projection'])
        check(p in pins and pins[p] in EDIT,'Source')
        users=set();history=defaultdict(list)
        data=ParquetFile(p)
        check(data.metadata.num_rows==spec['rows'],'Census')
        fields=['editor','stamp','post','site','type']+(['before','after'] if style else [])
        counts['All retained edits']+=spec['rows']
        for batch in data.iter_batches(columns=fields,use_threads=False,batch_size=1024):
            for r in batch.to_pylist():
                check(r['site']==spec['site'] and r['editor'] and r['post'],'Invalid grouping')
                users.add(r['editor'])
                if r['type']!=5:continue
                counts['Type five revisions']+=1
                if style:
                    a=r['before']
                    event=(r['stamp'],r['post'],int(surface(a)==surface(r['after'])),max(1,len(a)).bit_length()-1)
                else:event=(date.fromisoformat(r['stamp'][:10])-date(2022,1,1)).days
                history[r['editor']].append(event)
        counts['Type five editors']+=len(history)
        counts['All site editor identities']+=len(users)
        if style:
            for events in history.values():
                posts=segments(events)
                counts['Distinct posts after tie exclusion']+=len(posts)
                counts['Nine or more posts']+=int(len(posts)>=9)
                for label,score in reversal(posts):compare_by[label].append(score)
        else:
            high=max(max(v) for v in history.values())
            site=spec['site']
            roster=[(seq,sum(-90<=day<0 for day in seq)) for seq in history.values()]
            cohort=[(seq,n) for seq,n in roster if n>0]
            counts[site+' baseline']=len(cohort)
            counts[site+' multiple']=sum(n>1 for _,n in cohort)
            for start,stop in [(0,30),(0,90),(334,365)]:
                if high<stop-1:continue
                label=site+' day '+str(stop)
                one,many=[],[]
                for seq,n in cohort:
                    (one if n==1 else many).append(int(any(start<=d<stop for d in seq)))
                if min(len(one),len(many))<11:continue
                rng=gen(u[3:]+label)
                def draw(x):
                    return np.concatenate([rng.choice(x,(100,len(x))).mean(1) for _ in range(20)])
                delta=draw(many)-draw(one)
                estimates[label]=(np.mean(many)-np.mean(one),np.quantile(delta,[.025,.975]),len(cohort))
    if style:
        for name,x in compare_by.items():
            counts[name+' support']=len(x)
            if len(x)>=11:estimates[name]=(np.mean(x),interval(x,u[3:]+name),len(x))
        how='Take the first untied body revision per post and split each history in thirds. After opposite majorities measure the return to the first style, also within calendar quarter and length band.'
    else:how='Use the 90 days before January 2022 for volume. Estimate later return through days 30, 90 and 365, respecting site observation end and drawing separately within volume groups.'
    return compare(u,'Five Stack Exchange sites. Revision projections under CC BY-SA according to revision. Site-scoped identifiers.',
        how+' Use 2,000 editor resamples.',estimates,counts,'These logs cannot recover the reason for an edit or identify unchosen opportunities.')

def fixture(u):
    if 'writing' in u:
        prior=[dict(handling=name,resolved_at=j) for j,name in enumerate(OPTIONS)]
        check(earlier(prior,2)==[1,1,0,0,0,1,0,0],'Tied opening')
        check(len(separated([dict(a=i,b=i+1) for i in range(4)],'a','b'))==2,'No overlap')
    else:
        check(surface('Hello?')==surface(' hello '),'Surface')
        check(dict(reversal([(0,v) for v in [1,1,1,0,0,0,1,1,1]]))['Surface first matched']==1,'Return')
        check(not segments([('t','a',1,0),('t','b',0,1)]),'Editor tie')
    return dict(strict=True,history=True)

def run(u,d):
    return menus(u) if 'writing' in u else revisions(u)
