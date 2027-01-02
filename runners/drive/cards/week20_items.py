"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import csv, re, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import openpyxl
from .week20_source import BASE, entries, pin, meta, tick, need, freeze, sha, controls
from .week19_model import precision,pair
FILES=BASE+['week19_model.py','week19_kernel.py','week19_bind.py','week19_run.py','week7_answered_v1.py']
PEAK=2
HUMAN=False
T='compassion politeness industriousness orderliness assertiveness enthusiasm intellect openness volatility withdrawal'.split()
ABBR='compass polite indust order assert enthus intel open volatil withdraw'.split()
BFI='agreeableness conscientiousness extraversion openmindedness emotionality'.split()
Y='MAS_POMP AUT_POMP REL_POMP R_POMP PUR_POMP M_POMP SWL_POMP P_POMP N_POMP'.split()
def review(args):
    need(len(args)==1 and args[0] in ('sun','c2b','c2'),'Scope')
    return {k:[e['sha256']for e in entries(k)]for k in args}
def header(p):
    with p.open(encoding='utf-8-sig',errors='replace',newline='')as f:return next(csv.reader(f))
def project(p,cols):
    need(set(cols)<=set(header(p)) and not any(re.search('sex|gender',x,re.I)for x in cols),'Projection')
    return pd.read_csv(p,usecols=cols,encoding_errors='replace',na_values=['-999','-9999'])[cols]
def eiv(cov):
    # One common factor identified by the three off-diagonals. Error
    # precisions are valid only in the interior of the feasible cone.
    c=np.asarray(cov,float)
    a,b,t=c[0,1],c[0,2],c[1,2]
    need(min(a,b,t)>0,'Nonpositive common covariance')
    load=np.sqrt([a*b/t,a*t/b,b*t/a])
    err=c.diagonal()-load**2
    need(min(err)>1.e-9,'Inadmissible uniqueness')
    return (load/err)/(1+np.sum(load**2/err))
def fixture():
    load=np.array([1.,.8,.55]);v=np.array([.49,1.3225,.36])
    cov=np.outer(load,load)+np.diag(v)
    need(np.allclose(eiv(cov),np.linalg.solve(cov,load),atol=1e-11),'EIV')
    try:eiv(np.ones((3,3)))
    except ValueError:pass
    else:return False
    x=np.random.default_rng(2000).normal(size=(250,20))
    seen=np.ones_like(x,bool);sgn=np.tile([1.,-1.],10)
    b,s,contrast=pair(x,seen,sgn,precision(x,seen,sgn))
    need(np.isfinite(b+s+contrast).all() and not np.array_equal(b,s),'Precision')
    return controls()
def verify_aspects(x,means):
    # Check identities only. No selection on any criterion.
    rows=[]
    for j in range(10):
        y=means[:,j]
        v=x[:,10*j:10*j+10]
        m=np.isfinite(y)&np.isfinite(v).all(1)
        if m.sum()<11:rows.append('no_support');continue
        z=v[m].mean(1)
        rows.append('direct' if np.allclose(z,y[m],atol=1.e-6) else
                    'rounded' if np.max(np.abs(z-y[m]))<.005001 else 'disagree')
    return rows
def c2b(pp):
    pieces=[];ids={};diag={};n={};forms={};people=set()
    for role in ('self','peer'):
        for wave in range(1,5):
            p=pp[f'{role}w{wave}.csv']
            h=header(p)
            item=sorted(t for t in h if re.fullmatch('bfas[0-9]{3}R?',t))
            need([int(t[4:7]) for t in item]==list(range(1,101)),'Missing item')
            need(set(['epsi_coherence','epsi_confusion']+[f'epsi{i:02}'for i in range(1,13)])<=set(h),'Identity schema')
            names=['bfas_'+('opennessaspect' if t=='openness' else t) for t in T]
            keys=['ID']+(['PeerID'] if role=='peer' else [])
            f=project(p,keys+item+names)
            need(not f[keys].isna().any().any() and not f.duplicated(keys).any(),'Wave key')
            ids[role,wave]=set(f.ID)
            people.update(f.ID)
            sign=np.array([-1 if t.endswith('R') else 1 for t in item])
            need((sign<0).sum()==(46 if role=='self' else 45),'Reporter polarity')
            # Canonical item-to-aspect key verified against provider means in every wave.
            v=f[item].to_numpy(float)
            need(np.all(np.isnan(v)|((v>=1)&(v<=5))),'Scale')
            x=(3+(v-3)*sign)
            z=f[names].to_numpy(float)
            vals=[]
            for j in range(10):
                a=x[:,j::10];ok=np.isfinite(a).all(1)
                good=[r for r in range(10) if (ok&np.isfinite(z[:,r])).sum()>=11
                      and np.allclose(a[ok&np.isfinite(z[:,r])].mean(1),z[ok&np.isfinite(z[:,r]),r],atol=1.e-6)]
                vals.append(good)
            diag[p.stem]=vals
            if sorted(sum(vals,[]))==list(range(10)) and all(len(t)==1 for t in vals):
                lookup=[v[0]for v in vals]
                order=[q for j in range(10)for q in range(lookup.index(j),100,10)]
                forms[p.stem]=dict(order=order,sign=sign[order].tolist())
            pieces.append((p.stem,len(f),f.ID.to_numpy(),np.isfinite(x)))
            n[role]=n.get(role,0)+len(f)
    need(n=={'self':796,'peer':1023},'Wave lengths')
    return dict(people=len(people),rows=n,agreement=diag,forms=forms,
                key_ok=len(forms)==8 and len({tuple(f['order'])for f in forms.values()})==1,
                unmatched_peer_targets=[len(ids['peer',w]-ids['self',w]) for w in range(1,5)]),pieces

def sun(pp):
    w=openpyxl.load_workbook(pp['Codebook.xlsx'],read_only=True,data_only=True)
    def stems(s):
        return {re.sub('[^a-z]','',str(r[1]).lower()).removeprefix('bfas'):r[0]for r in s.values
                if str(r[0]).startswith('BFAS_')and not str(r[0]).endswith('s')}
    a,b=map(stems,list(w)[:2])
    need(len(a)==100 and a.keys()==b.keys(),'Item bijection')
    match={b[t]:a[t] for t in a}
    second=[next(k for k in match if k.endswith('_'+z+str(i))) for z in T for i in range(1,11)]
    first=[match[k]for k in second];keyed=[k+'s'for k in first]
    f=project(pp[w.sheetnames[0]],first+keyed+ABBR)
    g=project(pp[w.sheetnames[1]],second+ABBR)
    pool=pp[w.sheetnames[2]]
    need(set(Y)<=set(header(pool)),'Criteria schema')
    ref=project(pool,ABBR).to_numpy(float)
    need([len(f),len(g),len(ref)]==[205,501,706],'Sun sizes')
    v=f[first].to_numpy(float);u=f[keyed].to_numpy(float)
    sign=[]
    for i in range(100):
        m=np.isfinite(v[:,i])&np.isfinite(u[:,i])
        good=[s for s in [1,-1] if np.allclose((v[m,i]-3)*s+3,u[m,i])]
        need(m.sum()>=11 and len(good)==1,'No polarity')
        sign.append(good[0])
    y=g[second].to_numpy(float)
    yy=3+(y-3)*np.array(sign)
    s1=verify_aspects(u,f[ABBR].to_numpy(float))
    raw=verify_aspects(yy,g[ABBR].to_numpy(float))
    keyed2=verify_aspects(y,g[ABBR].to_numpy(float))
    full=np.vstack([f[ABBR].to_numpy(float),g[ABBR].to_numpy(float)])
    same=np.allclose(full,ref,atol=1e-5,equal_nan=True)
    return dict(people=706,s1=s1,s2_raw=raw,s2_keyed=keyed2,aligned=bool(same),names=[first,second],sign=sign,
                key_ok=bool(same and set(s1)=={'direct'} and (set(raw)=={'direct'} or set(keyed2)=={'direct'}))),[
                ('sun',706,np.arange(706),np.isfinite(np.vstack([v,y])))]
def c2(pp):
    pieces=[]
    for label,n in [('Prolific',377),('REP',667)]:
        p=pp['Selection_Study_'+label+'_Final.csv'];h=header(p)
        b=['bfi_'+t for t in BFI];a=['bfas_'+t for t in T]
        fac=[t for t in h if t.startswith('bfi_')and not t.endswith('_fs') and t not in b]
        woo=[t for t in h if t.startswith('o_')and not t.endswith('_fs')]
        need(len(fac)==15 and len(woo)==6 and set('Info_seek_1 Info_seek_2 curiosity_d curiosity_i pragmatic benefit barriers'.split())<=set(h),'Inventory')
        f=project(p,a+b+fac+woo)
        need(len(f)==n,'C2 size')
        pieces.append((label,n,np.arange(n)+(377 if label=='REP'else 0),f.notna().to_numpy(bool)))
    return dict(people=1044,bfi_facets=15,bfi_domains=5,aspect_count=10,woo=6,key_ok=True),pieces
def execute(d,rec):
    k,=rec['args']
    pp={Path(e['path']).name:pin(e)for e in entries(k)}
    out,pieces={'sun':sun,'c2b':c2b,'c2':c2}[k](pp)
    dest=d/'work/masks.npz'
    np.savez(dest,**{name:mask for name,n,ids,mask in pieces},
             **{name+'_ix':pd.factorize(np.concatenate([p[2]for p in pieces]),sort=True)[0][sum(p[1]for p in pieces[:i]):sum(p[1]for p in pieces[:i])+n] for i,(name,n,ids,mask) in enumerate(pieces)})
    return dict(release=False,human_fold=False,source=k,mask=sha(dest),checks=out)
