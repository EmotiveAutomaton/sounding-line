"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from pathlib import Path
import csv
import numpy as np
import pandas as pd
from .week20_source import BASE, LOCAL, entries, path, pin, read, tick, need, completed, history, controls, sha
from .week20_items import FILES as ITEMS, eiv, T, BFI, Y, header, project, pair, precision
from .week20_source import gate
def joint(u,old,groups):
    return gate.strict(set(u),old,groups) and all(history(u,[*old,*groups],[g]) for g in groups)
FILES=ITEMS+['../../../docs/design/stage-15/week20/MASK_H1.md']+['week20_items.py']
HUMAN=False
PEAK=2
LOCK='709e277af0931fcdabb98a678e44cf9f892404032391b6bc65856f0303932417'
SUPPORT='_handoffs/repo-requests/DC-20261229-R50/W20-SUPPORT/READY.json'
ORDER=[9,0,2,5,6,8,1,3,4,7]
WAVES=['selfw'+str(i)for i in range(1,5)]+['peerw'+str(i)for i in range(1,5)]
def review(args):
    need(args==['c2b','sun','c2'],'Route')
    need(sha(path(SUPPORT))==LOCK,'Support receipt')
    return dict(receipt=LOCK,orig={k:[e['sha256']for e in entries(k)]for k in args})
def masks(p,fields):
    # Capture only field presence, never decode any outcome as a number.
    with p.open(encoding='utf-8-sig',errors='replace',newline='')as f:
        it=csv.reader(f)
        h=next(it);idx=[h.index(c) for c in fields]
        return np.array([[row[i].strip().lower()not in ('','na','nan','n/a','-999','-9999','null','.')for i in idx]for row in it],bool)
def fixture():
    rows=np.arange(100).reshape(10,10).T
    return joint(set(range(33)), [], [set(range(22)), set(range(11,33))]) and not joint(set(range(33)), [], [set(range(22)), set(range(10,33))]) and controls() and rows[0].tolist()==list(range(0,100,10)) and sorted(ORDER)==list(range(10))
def items(d,ps):
    checks={};data={}
    src=completed('key02')
    need(src['ids_reused']==0 and set(src['checks'])==set(WAVES),'Reporter links')
    for k,pp in ps.items():
        prev=completed('items-'+k)
        lock=LOCAL/('items-'+k)/'work/masks.npz'
        need(sha(lock)==prev['mask'],'Mask')
        with np.load(lock,allow_pickle=False)as z:
            for name in z.files:data[name]=z[name]
        if k=='c2b':
            for name in WAVES:
                report=src['checks'][name]
                need(all(len(x)==1 and x[0][0]==i and x[0][3]==0 for x,i in zip(report['stored'],ORDER)),'Key')
                p=pp[name+'.csv']
                items=sorted(x for x in header(p)if x.startswith('bfas')and x[4:5].isdigit())
                need(len(items)==100,'Items')
                sign=np.array([-1 if col.endswith('R')else 1 for col in items])
                order=np.array([q for j in range(10)for q in range(ORDER.index(j),100,10)])
                data[name+'_sign']=sign[order];data[name+'_order']=order
                data[name]=data[name][:,order]
                data[name+'_y']=masks(p,['epsi_coherence','epsi_confusion'])
            u=set(range(259))
            need(u==set(data['selfw1_ix']),'Baseline ID')
            present=[set(data[name+'_ix'][data[name+'_y'].all(1)])for name in WAVES]
            follow=set.union(*present[1:4])
            checks[k]=dict(n=len(u),reporters=src['reporters'],base=history(u,[],[u]),
                           longitudinal=history(u,[],[follow]),overlap=len(follow),already_keyed=True)
        if k=='sun':
            v=prev['checks']
            need(v['key_ok'] and set(v['s2_keyed'])=={'direct'},'Second sample')
            data['sun_sign']=np.array(v['sign'])
            data['sun_y']=masks(pp['AspectsWB_5_CombinedPOMP.csv'],Y)
            u=set(range(706));old=[u,set(range(205)),set(range(205,706))]
            checks[k]=dict(n=len(u),signed=True,second_stored_keyed=True,
                           history=history(u,old,[u]),joint_criteria=joint(u,old,[set(np.where(c)[0])for c in data['sun_y'].T]))
        if k=='c2':
            raw=[];fields=['bfas_'+t for t in T]+['bfi_'+t for t in BFI]
            for arm in ('Prolific','REP'):
                p=pp['Selection_Study_'+arm+'_Final.csv']
                data[arm+'_y']=masks(p,'Info_seek_1 Info_seek_2 curiosity_d curiosity_i pragmatic benefit barriers'.split())
                raw.append(project(p,fields).to_numpy(float))
            x=np.vstack(raw);u=set(range(len(x)))
            fits=0;boundary=[]
            strata=np.r_[np.arange(377)%5,np.arange(667)%5]
            for j in range(5):
                a=x[:,[j*2,j*2+1,10+j]]
                for b in range(5):
                    train=a[(strata!=b)&np.isfinite(a).all(1)]
                    try:eiv(np.cov(train,rowvar=False));fits+=1
                    except ValueError:boundary.append((j,b))
            observed=np.vstack([data[arm+'_y'] for arm in ('Prolific','REP')])
            checks[k]=dict(n=len(u),valid_training_eiv=fits,boundary=boundary,
                per_form=joint(u,[],[set(np.where(c)[0])for c in observed.T]),history=history(u,[],[u]))
    dest=d/'work/masks.npz';np.savez_compressed(dest,**data)
    return dict(mask=sha(dest),model=checks)
def execute(d,rec):
    pp={k:{Path(e['path']).name:pin(e) for e in entries(k)}for k in rec['args']}
    return dict(human_fold=False,release=False,checks=items(d,pp))
