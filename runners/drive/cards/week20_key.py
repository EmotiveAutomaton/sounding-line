"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_items import FILES as OLD, header, project, T
from .week20_source import entries, pin, tick, need, completed, history, controls, sha
import numpy as np
import re
from pathlib import Path
FILES=OLD+['week20_items.py']
HUMAN=False
PEAK=2
def review(args):
    need(args==['c2b'],'Scope')
    return dict(mask=completed('items-c2b')['mask'],sha=[e['sha256'] for e in entries('c2b')])
def diagnostic(v,z):
    out=[]
    for j in range(10):
        a=v[:,j::10]
        ok=np.isfinite(a).all(1)
        candidate=[]
        for r in range(10):
            use=ok&np.isfinite(z[:,r])
            if use.sum()<11:continue
            x=a[use].mean(1); y=z[use,r]
            if x.std()<1e-6 or y.std()<1.e-6:continue
            corr=np.corrcoef(x,y)[0,1]
            if abs(corr)>.999:
                slope,b=np.polyfit(x,y,1)
                candidate.append((r,round(float(slope),5),round(float(b),5),
                             round(float(np.max(abs(y-x))),7),round(float(corr),8)))
        out.append(candidate)
    return out
def fixture():
    x=np.random.default_rng(409).normal(size=(200,100))
    y=x.reshape(200,10,10).mean(1)
    return all(len(r)==1 and r[0][0]==j and r[0][-1]==1 for j,r in enumerate(diagnostic(x,y))) and controls()
def execute(d,rec):
    out={}; people=set(); peers=set(); mapping={}; other={}
    for e in entries('c2b'):
        p=pin(e); m=p.stem
        h=header(p)
        item=sorted(t for t in h if re.fullmatch('bfas[0-9]{3}R?',t))
        need([int(t[4:7])for t in item]==list(range(1,101)),'Serials')
        keys=['ID']+(['PeerID'] if m.startswith('peer')else [])
        names=['bfas_'+('opennessaspect' if t=='openness' else t) for t in T]
        f=project(p,keys+item+names)
        v=f[item].to_numpy(float);z=f[names].to_numpy(float)
        sign=np.array([-1 if t.endswith('R')else 1 for t in item])
        out[m]=dict(stored=diagnostic(v,z),reverse=diagnostic(3+(v-3)*sign,z),
                    support=np.isfinite(z).sum(0).tolist(),observed=int(np.isfinite(v).all(1).sum()))
        people.update(f.ID)
        if 'PeerID'in f:
            alt=sign.copy();alt[40]=-1
            out[m]['selfkey']=diagnostic(3+(v-3)*alt,z)
            peers.update(f.PeerID)
            for a,b in zip(f.ID,f.PeerID):mapping.setdefault(b,set()).add(a)
        tick(d,'reporter keys',len(out))
    return dict(release=False,human_fold=False,checks=out,targets=len(people),reporters=len(peers),
                ids_reused=sum(len(v)>1 for v in mapping.values()),whole=history(people,[],[people]))
