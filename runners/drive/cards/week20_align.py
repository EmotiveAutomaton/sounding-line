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
FILES=ITEMS+['week20_items.py']
HUMAN=False
PEAK=2
LOCK='709e277af0931fcdabb98a678e44cf9f892404032391b6bc65856f0303932417'
SUPPORT='_handoffs/repo-requests/DC-20261229-R50/W20-SUPPORT/READY.json'
ORDER=[9,0,2,5,6,8,1,3,4,7]
WAVES=['selfw'+str(i)for i in range(1,5)]+['peerw'+str(i)for i in range(1,5)]
def review(args):
    need(args in (['ds003987'],['0019','0052'],['c2b','sun','c2']),'Route')
    need(sha(path(SUPPORT))==LOCK,'Support receipt')
    return dict(receipt=LOCK,orig={k:[e['sha256']for e in entries(k)]for k in args})
def masks(p,fields):
    # Capture only field presence, never decode any outcome as a number.
    with p.open(encoding='utf-8-sig',errors='replace',newline='')as f:
        it=csv.reader(f)
        h=next(it);idx=[h.index(c) for c in fields]
        return np.array([[row[i].strip().lower()not in ('','na','nan','n/a','-999','-9999','null','.')for i in idx]for row in it],bool)
def pst(values,files,t):
    v=np.asarray(values)
    # Determine the representation of each event file before conversion.
    x=np.zeros(len(v),int)
    missing=0;low=0;high=0
    for k in np.unique(files):
        ii=files==k
        sample=v[ii]
        if not np.isfinite(sample).all() or not np.all(sample==np.floor(sample)):
            missing+=1;continue
        if np.any((sample<0)|(sample>65535)):missing+=1;continue
        if np.all(sample<256):low+=1;x[ii]=sample
        elif np.all(sample>=65280):high+=1;x[ii]=sample.astype(int)%256
        else:missing+=1
    # Keep event kinds only. No evaluation or decision by value of the feedback.
    q=np.flatnonzero(x==31);a=q[q+2<len(x)]
    b=(files[a]==files[a+2])&(t[a]<t[a+1])&(t[a+1]<t[a+2])
    good=a[b&np.isin(x[a+1],[34,35])&np.isin(x[a+2],[32,39])]
    short=a[(files[a]==files[a+1])&np.isin(x[a+1],[32,39])]
    return dict(pair=len(q),complete=len(good),no_choice=len(short),low=low,high=high,unresolved=missing),good
def fixture():
    t=np.arange(6)
    q,ix=pst([65311,65314,65312,31,35,39],t//3,t)
    return ix.tolist()==[0,3] and q['high']==q['low']==1 and controls()
def trigger(d,p):
    receipt=read(path(SUPPORT))
    for x in receipt['sources'][:3]:pin(x)
    f=pd.read_csv(p['events.tsv'],sep='\t',usecols=['file_index','source_row','participant_id','onset','value','session'])
    v=pd.to_numeric(f.value,errors='coerce').to_numpy()
    q,idx=pst(v,f.file_index.to_numpy(),f.onset.to_numpy())
    vset=set(f.participant_id)
    roster=pd.read_csv(p['participants.tsv'],sep='\t')
    need(len(vset)==23 and set(roster.participant_id)==vset,'Roster')
    valid=not roster[['Sess1_Drug','Sess2_Drug','Sess3_Drug']].isna().any().any()
    q.update(n=len(vset),supported_by_people=f.iloc[idx].participant_id.nunique(),visit_map=valid,
             all_candidate=history(vset,[vset],[set(f.iloc[idx].participant_id)]),
             signal='probabilistic correctness only',samples=len(f),null_values=int(np.isnan(v).sum()))
    return q
def chronology(d,p,k):
    x='notification_time'if k=='0019'else 'start_time'
    q,=p.values()
    f=pd.read_csv(q,sep='\t',usecols=['id','day','beep',x])
    raw=f[x]
    explicit=raw.str.contains(r'(?:Z|[+-]\d{2}:?\d{2})$',na=False)
    time=pd.to_datetime(raw.where(explicit),utc=True,errors='coerce')
    who=pd.factorize(f.id)[0]
    gap=time.diff().dt.total_seconds()/60.
    same=f.id.eq(f.id.shift()) & f.day.eq(f.day.shift())
    flagged=same & gap.le(0)
    aligned=(same & gap.gt(0) & f.beep.diff().eq(1) & ~flagged.shift(1,fill_value=False))
    valid=aligned&gap.between(30,180)
    people=set(who[valid]);u=set(who)
    dest=d/'work'/(k+'.npz')
    np.savez(dest,person=who,dt=gap.where(aligned).to_numpy(),same=valid.to_numpy())
    return dict(n=len(u),records=len(who),offset_exact=int(time.notna().sum()),reversals=int(flagged.sum()),
                pairs=int(valid.sum()),covered=len(people),history=history(u,[],[people]),mask=sha(dest))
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
            data['sun_y']=masks(pp['CombinedPOMP.csv'],Y)
            u=set(range(706));old=[u,set(range(205)),set(range(205,706))]
            checks[k]=dict(n=len(u),signed=True,second_stored_keyed=True,
                           history=history(u,old,[u]),joint_criteria=history(u,old,[set(np.where(c)[0])for c in data['sun_y'].T]))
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
                per_form=history(u,[],[set(np.where(c)[0])for c in observed.T]),history=history(u,[],[u]))
    dest=d/'work/masks.npz';np.savez_compressed(dest,**data)
    return dict(mask=sha(dest),model=checks)
def execute(d,rec):
    pp={k:{Path(e['path']).name:pin(e) for e in entries(k)}for k in rec['args']}
    if 'c2b'in pp:out=items(d,pp)
    elif 'ds003987'in pp:out=trigger(d,pp['ds003987'])
    else:out={k:chronology(d,p,k) for k,p in pp.items()}
    return dict(human_fold=False,release=False,checks=out)
