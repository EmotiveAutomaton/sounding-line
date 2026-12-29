"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Independent opening matcher, component traversal and least-squares check."""
from .week19_run import need,read,sha,LOCAL,now,atomic
from .week19_reply_results import review as primary,FILES as base
from . import week19_reply_frame as fr
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from zipfile import ZipFile
from collections import defaultdict
import json,hashlib,math,numpy as np
HUMAN=True
PEAK=3
FILES=base+['week19_reply_results.py']
def review(args):
    return dict(inputs=primary(args),check='sparse graph and least squares')
def match(rows):
    ranking=[]
    for j,(_,mb,flag,_)in enumerate(rows):
        if flag!=-1:continue
        for i,(a,ma,z,_) in enumerate(rows):
            if z!=1 or rows[j][0]==a:continue
            dx=abs(math.log(ma/mb))
            if dx<=.5:ranking.append((dx,i,j))
    used=set()
    for _,i,j in sorted(ranking):
        if not used.intersection([i,j]):
            used.update([i,j]);yield (i,j)
def fixture():
    return list(match([('a',10,1,None),('a',10,-1,None),('b',12,-1,None),('c',19,1,None)]))==[(0,2)]
def measure(n,links,lens,y,progress):
    op,p,q=links.T
    edges=coo_matrix((np.ones(2*len(op)),(np.r_[op,op],np.r_[p,q])),shape=(n,n))
    total,groups=connected_components(edges,directed=False)
    ordered=[]
    for comp in groups[op]:
        if comp not in ordered:ordered.append(comp)
    count=np.bincount(groups)[ordered]
    mapping=np.array([ordered.index(g)for g in groups[op]])
    gap=np.log(lens[:,1])-np.log(lens[:,0])
    dif=y[:,0]-y[:,1]
    if ((gap-gap.mean())**2).sum()>1.e-12:
        slope=np.linalg.lstsq(np.stack([gap,np.ones_like(gap)],axis=1),dif,rcond=None)[0][0]
        dif=dif-slope*gap
    p=np.bincount(mapping,dif/np.bincount(op)[op])
    seed=int.from_bytes(hashlib.sha256(b'W19-v1/reply/components').digest()[:16],'big')
    random=np.random.default_rng(seed);draws=[]
    probs=[1/total]*len(count)+[(total-len(count))/total]
    for i in range(2000):
        w=random.multinomial(total,probs)
        draws.append(np.dot(w[:-1],p)/(np.dot(w[:-1],count)+w[-1]))
        if i%200==199:progress(i+1)
    return [float(p.sum()/n),*np.quantile(draws,[.025,.975]).tolist()]
def execute(d,rec):
    f=fr.src.one('cmv','winning-args-corpus.zip')
    st=read(LOCAL/'r3-frame/STRUCTURE.json')
    need(sha(f)==fr.ARCHIVE and fr.frame(f,lambda _:None)==st and st['ready'],'Census')
    people={};rows=defaultdict(list)
    with ZipFile(f)as z:
        posts=json.loads(z.read('winning-args-corpus/conversations.json'))
        with z.open('winning-args-corpus/utterances.jsonl')as stream:
            for row in map(json.loads,filter(bytes.strip,stream)):
                name=str(row.get('user') or '').strip().casefold()
                body=row.get('text')
                if not isinstance(body,str) or body.strip().casefold()in fr.BAD or name in fr.OMIT:continue
                who=people.setdefault(name,len(people))
                root=row['root']
                if root!=row['reply-to'] or row['user']==posts[root]['op-userID']:continue
                info=row['meta']
                if info.get('edited') or info.get('success') is None:continue
                need(info['success']in (0,1),'Label')
                lines=body.splitlines()
                own=' '.join(line for line in lines if not line.lstrip().startswith('>'))
                analytical=any(line.lstrip().startswith('>')for line in lines) or fr.LOGIC.search(own)
                rejection=fr.REJECT.search(own)
                sig=(int(bool(rejection)) if analytical else -int(bool(rejection or fr.DISMISS.search(own))))
                rows[root].append((who,sum(1 for _ in fr.TOKEN.finditer(own)),sig,int(info['success'])))
    links=[];lens=[];answers=[]
    for k,items in rows.items():
        op=people.get(str(posts[k]['op-userID'] or '').strip().casefold())
        if op is None:continue
        for i,j in match(items):
            a,b=items[i],items[j]
            if op==a[0] or op==b[0]:continue
            links.append((op,a[0],b[0]));lens.append([a[1],b[1]]);answers.append((a[-1],b[-1]))
    need(len(people)==st['universe'] and len(links)==st['pairs'] and
         hashlib.sha256(json.dumps(lens).encode()).hexdigest()==st['geometry'],'Match geometry')
    summary=measure(len(people),np.array(links),np.array(lens),np.array(answers,dtype=float),
                    lambda i:atomic(d/'STEP.json',dict(at=now(),completed=i)))
    return dict(n=len(people),summary=summary,target='universe',human_fold=True,release=False)
