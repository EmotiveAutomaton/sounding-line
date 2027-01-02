"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from pathlib import Path
import csv,hashlib,io,json,re,zipfile
import numpy as np
import pandas as pd
from .week20_source import BASE, entries, pin, meta, tick, need, completed, history, controls, sha
FILES=BASE
HUMAN=False
PEAK=3
DIARY={'0011':('', 'angry depressed sad anxious relaxed happy'),
       '0019':('notification_time time', 'stressed angry lonely'),
       '0021':('timestamp', ''),'0023':('hour', ''),
       '0027':('', 'pa na'),'0052':('start_time end_time','irritable anhedonia depressed'),
       '0058':('time_since_start','active interested excited irritable upset afraid_anxious sad')}
WASH=['c1','urai','ds002011','vzs63','ds003987']
RATER=['dices','multipico','daunay']
KEY={'EXT':(1,3,5,7,9),'EST':(2,4),'AGR':(2,4,6,8,9,10),'CSN':(1,3,5,7,9,10),'OPN':(1,3,5,7,8,9,10)}
ITEM=[t+str(i) for t in KEY for i in range(1,11)]
def review(args):
    need(args in [list(DIARY),WASH,RATER,['rt']],'Scope')
    return {k:[e['sha256']for e in entries(k)]for k in args}
def laggable(groups,t,n):
    # Never cross a run or a gap, including a single skipped trial.
    start=(np.diff(groups)!=0)|(np.diff(t)!=1)
    breaks=np.maximum.accumulate(np.where(np.r_[True,start],np.arange(len(t)),0))
    return np.arange(len(t))-breaks>=n
def fixture():
    return (laggable([1,1,1,1,2,2,2],[1,2,4,5,1,2,3],2).tolist()==[False]*6+[True] and
            len(set(ITEM))==50 and sum(map(len,KEY.values()))==26 and controls())
def arm(k,d,p):
    k1=k=='c1'
    f1='subject_id session_id run_id trial_id'.split() if k1 else 'subjnr sessionnr blocknr trialnr'.split()
    extra=['drug','sr_mapping']if k1 else []
    f=pd.read_csv(p['df.csv' if k1 else '2ifc_data_allsj.csv'],usecols=f1+extra)
    need(not f[f1].isna().any().any() and not f.duplicated(f1).any(),'Trial key')
    who=pd.factorize(f[f1[0]])[0]
    blocks=f.groupby(f1[:3],sort=False)
    need((blocks[f1[-1]].diff().dropna()>0).all(),'Order')
    b=blocks.ngroup().to_numpy();n=len(set(who))
    need((n,len(blocks),len(f))==((19,462,73840)if k1 else (27,1350,67175)),'Design')
    tr=f[f1[-1]].to_numpy()
    lag=laggable(b,tr,8)
    col=[who,b,tr]
    if k1:
        need(f.groupby(f1[0]).drug.nunique().eq(2).all() and blocks.drug.nunique().eq(1).all(),'Visits')
        col.extend([pd.factorize(f.drug)[0],pd.factorize(f.sr_mapping)[0]])
    dest=d/'work'/(k+'.npy')
    np.save(dest,np.stack(col).astype('i4'))
    return dict(n=n,records=len(f),blocks=len(blocks),eight=int(lag.sum()),layout=sha(dest),
                eligible=history(set(who),[set(who)],[set(who[lag])]) and set(who[lag])==set(who))
def other(k,d,p):
    if k=='vzs63':
        nrows={}
        for name,q in p.items():
            table=pd.read_csv(q,sep=None,engine='python',usecols=lambda x:x.strip('" ').lower() in ('subject','drug'))
            nrows[name]=len(table)
            if table.shape[1]!=2:
                return dict(rows='unresolved',schema=meta(k,'SCHEMA.json')['schema'],choices=False)
            ids=next(c for c in table.columns if 'subject'in c.lower())
            n=table[ids].nunique()
        return dict(n=n,records=nrows,choices=False,whole=history(range(n),[range(n)],[range(n)]))
    roster=pd.read_csv(p['participants.tsv'],sep='\t',usecols=['participant_id'])
    g=pd.read_csv(p['events.tsv'],sep='\t',usecols=['participant_id','file_index','source_row','onset'])
    n=set(roster.participant_id);m=set(g.participant_id)
    need(not g.duplicated(['file_index','source_row']).any(),'Source rows')
    return dict(n=len(n),records=len(g),event_people=len(m),chronology_reversals=int((g.groupby('file_index').onset.diff()<0).sum()),
                whole=m<=n and history(n,[] if k=='ds002011'else [n],[m]),choices=False)
def rating(k,d,p):
    if k=='daunay':
        t=pd.read_csv(p['listener_trials.csv'],usecols=['session_token','clip_token'])
        w=pd.read_csv(p['wav_manifest.csv'],usecols=['speaker_token','clip_token','is_highpass_75hz'])
        im=w[~w.is_highpass_75hz.astype(str).str.lower().isin(['1','true'])]
        return dict(clips=len(im),speaker=im.speaker_token.nunique(),sessions=t.session_token.nunique(),
                    rows=len(t),unknown=len(set(t.clip_token)-set(im.clip_token)),certified_cross_role=False)
    cols=('rater_token item_token stem_token' if k=='dices' else 'annotator_token pair_token conversation_token').split()
    f=pd.read_csv(p['ratings.csv'],usecols=cols,dtype=str,keep_default_na=False)
    a,b,c=cols
    r=f[a].nunique()
    return dict(n=r,items=f[b].nunique(),components=f[c].nunique(),records=len(f),
                duplicates=int(f.duplicated([a,b]).sum()),pairs=int(f.drop_duplicates([a,c]).shape[0]),
                token_gate=history(range(r),[],[range(r)]),verified_person=False)
def diary(k,d,p):
    v,=p.values()
    times,fields=[x.split()for x in DIARY[k]]
    spec=next(a for a in meta(k,'SCHEMA.json')['files'] if a['file']==v.name)
    need(set(fields)<={c['name']for c in spec['columns']},'Affect inventory')
    f=pd.read_csv(v,sep='\t',usecols=['id','day','beep']+times,dtype={'id':str})
    need(len(f)==spec['row_count'] and f.id.notna().all(),'Diary roster')
    clock={}
    for x in times:
        y=f[x].dropna().astype(str)
        clock[x]=dict(complete=len(y),numeric=int(pd.to_numeric(y,errors='coerce').notna().sum()),
                templates=[t for t in y.str.replace('[0-9]','d',regex=True).str.replace('[A-Za-z]','a',regex=True).value_counts().index[:4]])
    n=f.id.nunique();out=dict(n=n,rows=len(f),affects=len(fields),times=clock,
            repeated=int(f.duplicated(['id','day','beep']).sum()),virgin_test=history(range(n),[],[range(n)]))
    if k=='0023':out.update(virgin_test=False,prior='W10-LAT1-0023')
    return out
def rt(k,d,p):
    q,=p.values()
    with zipfile.ZipFile(q)as z:
        base='IPIP-FFM-data-8Nov2018/'
        code=z.read(base+'codebook.txt')
        need(hashlib.sha256(code).hexdigest()=='56aac37ecf1c54531b6e9f85ad69fbb8e104fc8ff7853570fb25742839a85322','Codebook')
        need(re.findall(r'(?m)^([A-Z]{3}[0-9]+)\t',code.decode())==ITEM,'Polarity inventory')
        with z.open(base+'data-final.csv')as f:
            h=f.readline().decode().strip().split('\t')
            need(h[:100]==ITEM+[x+'_E'for x in ITEM],'Timer schema')
            n=0
            for l in f:
                n+=1
                if n%100000==0:tick(d,'tabular frame',n)
    return dict(n=n,items=len(ITEM),key=KEY,unit='ms',actual_timer_eligibility='defer to approved projection',
                universe_test=history(range(n),[],[range(n)]))
def execute(d,rec):
    out={}
    for k in rec['args']:
        p={Path(e['path']).name:pin(e)for e in entries(k)if not e['path'].endswith('waveforms.zip')}
        fn=arm if k in ('c1','urai')else other if k in WASH else rating if k in RATER else rt if k=='rt' else diary
        out[k]=fn(k,d,p)
        tick(d,k,len(out))
    return dict(release=False,human_fold=False,checks=out)
