"""Independent participant-free replay of the local paired calibration.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, item and shared context variation can inflate recurrence.
A null count above ten or planted recovery below 170 at .25 holds the arm.
Under the alternative, sparse assignment or a reversed key can erase a planted
recurrence. Shared items must not count twice. A rival plant can mimic selectivity.
Verdict bands per arm, exhaustive:
A missing or invalid world or failed replay holds the measurement. Excess
null calls, nonmonotone recovery or insufficient power block qualification.
Cross-response withholds specificity even with detection. A clean bank is
synthetic instrument evidence only. Never authorize a human fold or release.
"""
from . import week20_pairs as first
from .week20_source import DESIGN, LOCAL, need, sha, read, freeze, completed, tick
from . import week20_run as runner
import csv
import numpy as np

FILES = first.FILES + ['week20_pairs.py']
HUMAN = False
PEAK = 1


def graph():
    # Independent adjacency traversal. The reference union labels are ordered by
    # largest item in each component. Never mix rater IDs into the adjacency.
    path = first.source()
    links,people,stems = {},set(),{}
    with path.open(encoding='utf-8-sig',newline='') as f:
        rows = csv.reader(f)
        names = next(rows)
        ia,ib,ic = [names.index(q+'_token') for q in ('rater','item','stem')]
        edges = []
        for record in rows:
            key,it,st = record[ia],record[ib],record[ic]
            need(key and it and st,'Missing design key')
            people.add(key)
            edges.append((key,it))
            links.setdefault(it,set()).add(st)
            stems.setdefault(st,set()).add(it)
    need(len(edges)==len(set(edges))==72103 and len(people)==172 and len(links)==990
         and len(stems)==987, 'Shape')
    whom = {x:i for i,x in enumerate(sorted(people))}
    which = {x:i for i,x in enumerate(sorted(links))}
    seen = set()
    groups = []
    for it in which:
        if it in seen:
            continue
        todo = [it]
        group = set()
        while todo:
            nxt = todo.pop()
            if nxt not in group:
                group.add(nxt)
                for st in links[nxt]:
                    todo.extend(stems[st]-group)
        groups.append(group)
        seen.update(group)
    block = {it:i for i,g in enumerate(sorted(groups,key=max)) for it in g}
    need(len(groups)==986 and len(block)==990, 'Component graph')
    r,b,c = np.array([(whom[x],which[y],block[y]) for x,y in edges]).T.copy()
    return r,b,c


class Replay:
    def __init__(self,r,item,group):
        self.r,self.b,self.c = r,item,group
        self.n,self.ng = int(r.max())+1,int(group.max())+1
        self.at = r*self.ng+group
        self.cnt = np.bincount(self.at,minlength=self.n*self.ng).reshape(self.n,self.ng)
        self.present = self.cnt>0
        self.size = self.present.sum(1)
        self.total = int(sum(int(d)*(int(d)-1) for d in self.size))
        self.m = np.bincount(item)[item]
        need(self.total>0 and self.m.min()>=3,'Support')

    def kernel(self,y,k):
        z = np.asarray(y==0,dtype=float) if k==1 else y
        # In the third channel count ordered peer products by positive/negative pairs.
        if k==2:
            pos = np.bincount(self.b,(z>0)*1.)[self.b]-(z>0)
            neg = np.bincount(self.b,(z<0)*1.)[self.b]-(z<0)
            score = (z*(pos-neg)*(self.m-2)-pos*(pos-1)-neg*(neg-1)+2*pos*neg)
            score /= (self.m-1)*(self.m-2)
        else:
            score = (self.m*z-np.bincount(self.b,z)[self.b])/(self.m-1)
        values = np.bincount(self.at,score,minlength=self.cnt.size).reshape(self.cnt.shape)
        values /= np.maximum(self.cnt,1)
        values -= self.present*(values.sum(0)/self.present.sum(0))
        return values

    def statistic(self,x,sign):
        ss = (x*x).sum(axis=1)
        s = x.sum(axis=1)
        raw = float(np.sum(s*s-ss))
        estimate = raw/self.total
        shift = estimate*(self.size-1)
        impact = (x*s[:,None]-x*x-self.present*shift[:,None])/self.total
        def moment(y):
            return (y*y).sum()/(1.-1./y.size)
        var = moment(impact.sum(1))+moment(impact.sum(0))-moment(impact[self.present])
        need(np.isfinite(var) and np.isfinite(raw),'Arithmetic')
        if var<=0:
            return [estimate,0.,1.,-1]
        se = float(np.sqrt(var))
        proj = sign.T@x.T
        simulated = ((proj*proj)-ss).sum(axis=1)
        p = (1+np.sum(np.abs(simulated)+1.e-10>=abs(raw)))/(1+len(simulated))
        return [estimate,se,float(p),int(estimate/se>1.96 and p<=.05)]

    def run(self,index,modes):
        rng = np.random.default_rng([20261230,index])
        noise = rng.standard_normal(self.r.size)
        stimulus = rng.standard_normal(int(self.b.max())+1)[self.b]
        simple = noise+.65*stimulus
        offset = .8*rng.standard_normal(self.ng)[self.c]
        personal = rng.standard_normal(self.n)[self.r]
        signs = np.random.default_rng([20261230,index,499]).choice([-1.,1.],size=(self.ng,499))
        out = np.empty((len(modes),7,4))
        for j,k in enumerate(modes):
            worlds = [(None,0.),(None,0.)]+[(k,d) for d in (.15,.25,.4)]
            worlds.extend((e,.25) for e in sorted({0,1,2}-{k}))
            for l,(cause,amount) in enumerate(worlds):
                latent = simple if l==0 else simple+offset
                width = .3
                if cause==0:
                    latent = latent+amount*personal
                elif cause==1:
                    width = .3*np.exp(personal*amount)
                elif cause==2:
                    latent = latent+amount*personal*stimulus
                response = (latent>=width).astype(float)-(latent<=-width)
                out[j,l] = self.statistic(self.kernel(response,k),signs)
        return out


def fixture():
    # One extra rater, two related items, true midpoint and both directions.
    r = np.r_[np.repeat(np.arange(10),8),10]
    item = np.r_[np.tile(np.arange(8),10),0]
    c = np.maximum(0,item-1)
    test = Replay(r,item,c)
    y = ((r*3+item*7+r*item)%5-2).clip(-1,1).astype(float)
    for k in range(3):
        z = test.kernel(y,k)
        d = {}
        for who,q,g,own in zip(r,item,c,y):
            ref = y[(item==q)&(r!=who)]
            if k==2:
                avg = np.mean([u*v for i,u in enumerate(ref) for j,v in enumerate(ref) if i!=j])
                val = own*ref.mean()-avg
            elif k==1:
                val = float(own==0)-np.mean(ref==0)
            else:
                val = own-ref.mean()
            d.setdefault((who,g),[]).append(val)
        for (who,g),obs in d.items():
            center = np.mean([np.mean(vals) for (_,h),vals in d.items() if g==h])
            need(abs(z[who,g]-np.mean(obs)+center)<1.e-12,'Explicit peer comparisons')
        numerator = [z[u,i]*z[u,j] for (u,i) in d for (v,j) in d if u==v and i!=j]
        sign = np.random.default_rng(2).choice([-1.,1.],size=(7,499))
        need(abs(test.statistic(z,sign)[0]-np.mean(numerator))<1.e-12,'Direct pair estimate')
    return True


def review(args):
    phase,q = args
    modes,ids,_ = first.plan(args)
    tag = 'pairs-'+phase+'-'+q
    rec = read(LOCAL/tag/'REVIEW.json')
    final = completed(tag)
    need(rec['tag']==tag and rec['module']=='pairs' and rec['args']==args
         and rec['pins']==runner.pins(first) and rec['parameters']==first.review(args)
         and not final['human_fold'] and not final['release'] and final['modes']==modes
         and final['registration']==first.SEAL and final['phase']==phase
         and final['panels']==len(ids) and set(final['files'])==set(map(str,ids)),'Wrong shard')
    return dict(parent=tag,terminal=sha(LOCAL/tag/'BLOCK_DONE.json'),modes=modes,ids=ids)


def load(parent,i,modes,files):
    p = LOCAL/parent/'work'/f'p{i:04}.json'
    need(sha(p)==files[str(i)],'World changed')
    row = read(p)
    need(row['index']==i and row['modes']==modes,'Wrong world')
    data = np.array(row['values'],float)
    need(data.shape==(len(modes),7,4) and np.isfinite(data).all(),'Missing comparison')
    return data


def execute(d,rec):
    par = rec['parameters']
    who = par['parent']
    manifest = completed(who)['files']
    rebuilt = Replay(*graph())
    need(rebuilt.total==44538410 and int(rebuilt.present.sum())==71913,'Role support')
    largest = 0.
    for j,i in enumerate(par['ids']):
        expected = load(who,i,par['modes'],manifest)
        actual = rebuilt.run(i,par['modes'])
        gap = float(np.max(np.abs(expected-actual)))
        need(gap<1.e-8 and np.array_equal(expected[:,:,3],actual[:,:,3]),'Replay mismatch')
        largest = max(largest,gap)
        if j%4==0 or j+1==len(manifest):
            tick(d,'independent replay',j+1)
    return dict(**par,registration=first.SEAL,verified=True,max_gap=largest,
                release=False,human_fold=False)
