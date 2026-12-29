"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Only admitted pairs. Failed attempts and incomplete history never authorize scoring."""
from . import week19_reply_cal as cal
from .week19_run import need,read,sha,LOCAL,STAGE,now,atomic,freeze
from .week19_kernel import rng
from .week19_reconcile import local
from .week19_history import release_check
from collections import defaultdict
from zipfile import ZipFile
import numpy as np
import json,hashlib
HUMAN=True
PEAK=3
FILES=cal.FILES+['week19_reply_cal.py','week19_reserve_checks.py','week19_openers.py','week19_edge.py']
def review(args):
    from .week19_reserve_checks import verified
    need(args==['cmv'],'CMV only')
    record=verified('r3-bank','reply_cal',args,cal.SPEC)
    terminal,meta=cal.verify_frame()
    need(record['passed'] and meta['ready'],'Eligibility')
    return dict(frame=terminal,gate=record,source=cal.frame.ARCHIVE)
def fixture():
    x=cal.encode([(j,j+15,j+30)for j in range(15)],[(3,3)]*15,45)
    a=np.tile([1.,0.],(15,1))
    return bool(np.allclose(cal.contributions(x,a),np.ones(15)) and cal.fixture())
def measure(x,y,progress):
    sums=cal.contributions(x,y)
    count=x['size'];n=x['n']
    v=n-sum(count)
    m=len(count)+v
    need(m>=len(count)>=11,'Floor')
    rand=rng('reply','components')
    prob=[1./m]*len(count)+[float(v)/m]
    draws=[]
    for i in range(20):
        b=rand.multinomial(m,prob,size=100)
        draws.extend((b[:,:-1]@sums)/(b[:,:-1]@count+b[:,-1]))
        progress((i+1)*100)
    return [float(sum(sums)/n),*np.percentile(draws,[2.5,97.5]).tolist()]
def execute(d,rec):
    base=cal.frame
    f=base.src.one('cmv','winning-args-corpus.zip')
    st=read(LOCAL/'r3-frame/STRUCTURE.json')
    need(sha(f)==rec['parameters']['source'] and base.frame(f,lambda _:None)==st and st['ready'],'Rebind')
    rows=defaultdict(list);names=set()
    with ZipFile(f)as z:
        header=json.loads(z.read('winning-args-corpus/conversations.json'))
        with z.open('winning-args-corpus/utterances.jsonl')as stream:
            for line in stream:
                if not line.strip():continue
                r=json.loads(line)
                a=str(r['user']or '').strip().casefold()
                text=r['text'];k=r['root']
                if a in base.OMIT or not isinstance(text,str) or text.strip().casefold()in base.BAD:continue
                names.add(a)
                if r['reply-to']!=k or r['meta'].get('edited')or header[k]['op-userID']==r['user']:continue
                v=r['meta'].get('success')
                if v is None:continue
                need(v in (0,1),'Winner labels')
                style,t=base.features(text)
                rows[k].append((a,t,style,v))
    vals=[];triples=[];dates=[]
    for k,replies in rows.items():
        op=str(header[k]['op-userID']or '').strip().casefold()
        if op not in names:continue
        for i,j in base.pair([a[:3]for a in replies]):
            a,b=replies[i],replies[j]
            if op in (a[0],b[0]):continue
            triples.append((op,a[0],b[0]));dates.append((a[1],b[1]));vals.append((a[3],b[3]))
    need(len(names)==st['universe'] and len(vals)==st['pairs'] and
         hashlib.sha256(json.dumps(dates).encode()).hexdigest()==st['geometry'],'Selection')
    x=cal.encode(triples,dates,len(names))
    need(len(x['size'])==st['groups'],'Grouping')
    a=measure(x,np.asarray(vals,float),lambda i:atomic(d/'STEP.json',dict(at=now(),completed=i)))
    return dict(summary=a,n=len(names),target='universe',human_fold=True,release=False)

def collect():
    from .week19_release import rc,b
    records={}
    for tag,m in [('r3-primary','reply_results'),('r3-check','reply_verify')]:
        root=LOCAL/tag
        t=rc.local(tag)
        need(read(root/'REVIEW.json')['module']==m and read(root/'REVIEW.json')['args']==['cmv'],'Source')
        records[tag]=t['terminal']
    p,q=[read(LOCAL/tag/'RESULT.json')for tag in records]
    n=read(LOCAL/'r3-frame/STRUCTURE.json')['universe']
    need(all(d['human_fold'] and d['n']==n and not d['release'] and d['target']=='universe' for d in (p,q)),'Universe')
    a,c=np.array(p['summary']),np.array(q['summary'])
    need(a.shape==c.shape==(3,) and np.isfinite([a,c]).all() and max(abs(a-c))<1e-8 and
         np.array_equal(np.sign(a),np.sign(c)) and a[1]<=a[2] and c[1]<=c[2],'Independent replay')
    def release(u,prior):
        need(b.gate.strict(u,prior,[u]),'Account partitions')
        v=dict(n=n,estimate=float(a[0]),lower=float(a[1]),upper=float(a[2]))
        with b.gate.support() as (_,other,forms):
            tab=[(1,'summary',[other.Entry(v,u)])]
            first=forms.choose(dict(fine=[],coarse=[],summary=tab),u,prior)
            check,_=other.decide(tab,u,prior)
            need(first==check and first.get('summary')==[v],'Membership parity')
        return v
    path=cal.frame.src.one('cmv','winning-args-corpus.zip')
    frm=cal.frame
    people=set();prior=set();later=set()
    first=defaultdict(int);rows=defaultdict(list);uncertain=set();seen=set()
    with ZipFile(path)as z:
        header=json.loads(z.read('winning-args-corpus/conversations.json'))
        with z.open('winning-args-corpus/utterances.jsonl') as stream:
            for j,raw in enumerate(stream):
                if not raw.strip():continue
                v=json.loads(raw);k=v['root'];txt=v.get('text')
                name=str(v.get('user')or '').strip().casefold()
                if (k,v['id'])in seen:uncertain.add(k)
                seen.add((k,v['id']))
                actor=name if name not in frm.BAD and isinstance(txt,str) and txt.strip().casefold() not in frm.BAD else ''
                if actor:people.add(actor)
                if v['reply-to']is None:
                    first[k]+=1;continue
                if v['reply-to']==k and v['meta'].get('success')is not None and not v['meta'].get('edited') and (
                    v['user']!=header[k]['op-userID'] and name and name not in {'[deleted]','[removed]','deleted','unknown'}
                    and isinstance(txt,str) and txt.strip().lower() not in {'','[deleted]','[removed]'}):
                    prior.add(name)
                try:stamp=float(v.get('timestamp'))
                except (TypeError,ValueError):stamp=0.
                if not 946684800<=stamp<=1798156800:
                    uncertain.add(k);continue
                rows[k].append((round(1000*stamp),j,actor,bool(actor and frm.TOKEN.search(txt.casefold()))))
    people-=frm.OMIT
    for k,group in rows.items():
        if k in uncertain or first[k]!=1 or len(group)<6:continue
        windows,members=frm.windows(sorted(group))
        if windows>=2:later.update(members)
    need(len(people)==n and len(prior)==3589 and len(later)==32255 and (prior|later)<=people,'Old groups')
    return dict(row=release(frozenset(people),(frozenset(prior),frozenset(later))),terminals=records)
