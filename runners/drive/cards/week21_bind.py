"""W21 source identity, population and schema audit without a response fit.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
import csv
import gzip
from collections import Counter
from pathlib import Path

import numpy as np

from .week21_run import R, DESIGN, LOCAL, read, sha, need, room
from . import week20_source as prior

FILES = [*prior.BASE, 'week18_bind.py', 'week20_model.py']
HUMAN = False
PEAK = 3
HANDOFF = '_handoffs/repo-requests/DC-20261230-R51'
PINS = read(DESIGN/'SOURCE_PINS.json')
GROUPS = {
    'model': ['tzjgat', 'c2b', 'sun', 'c2'],
    'streams': ['0036','0041','0046','0059','twostep','hardwick','urai','c1','winczewski','casino','hassles','sened','stac'],
    'voice': ['crema','ravdess','c3b','tess','ami','icsi','seamless','emofilm','mosei','candor']
}
DIARY = {
    '0036': (2973, 'creation_time day happy content excited inspired determined sad depressed afraid nervous ashamed hostile'),
    '0041': (8599, 'day beep pa na stressed dominance affiliation functioning'),
    '0046': (21521, 'day beep empathy_global empathy_aff empathy_cog pa_self na_self pa_other na_other'),
    '0059': (3780, 'day beep time miss_status happy content relaxed downhearted distressed nervous ruminate_feelings')
}
COUNTS = {'c2b':259,'c2':1044,'sun':706,'tzjgat':48350,'life':48350,'bri':778,
          'crema':91,'ravdess':24,'c3b':20,'tess':2,'emofilm':44,'urai':27,'c1':19,'twostep':189,'hardwick':14}

def review(args):
    need(len(args)==1,'One bind group')
    name=args[0]
    if name in GROUPS:
        return {'sources':GROUPS[name]}
    slug=R['conditional'][name]
    ready=read(prior.path(HANDOFF+'/READY.json'))
    rec=ready['entries'][slug]
    need(ready['commission']=='DC-20261230-R51' and ready['dispositions'][slug]=='promoted','Unpromoted')
    need(rec['status']['path']==HANDOFF+'/checks/'+slug+'/STATUS.json','Status path')
    return {'sources':[name], 'entry':rec}

def promoted(k,entry):
    slug=R['conditional'][k]
    prefix='open/'+slug+'/'
    for kind,file in [('source','SOURCE.json'),('manifest','MANIFEST.json'),('schema','SCHEMA.json')]:
        need(entry[kind]['path']==prefix+file,'Package boundary')
        prior.pin(entry[kind])
    st=read(prior.pin(entry['status']))
    need(st['slug']==slug and st['status']=='promoted' and set(st['gates'])==set('1234')
         and all(st['gates'].values()) and st['ready'] and st['source_sha256']==entry['source']['sha256']
         and st['schema_sha256']==entry['schema']['sha256'] and st['sha256_manifest']==entry['manifest']['sha256'],'Promotion')
    source=read(prior.pin(entry['source']))
    need(source['status']=='held' and source['slug']==slug,'Source disposition')
    for obj in st['files']:
        need(obj['path'].startswith(prefix) and '..' not in obj['path'],'Package escape')
        prior.pin(obj)
    need({(o['path'],o['sha256']) for o in st['files']} ==
         {(o['path'],o['sha256']) for o in source['local_files']},'File ledger mismatch')
    return source,st

def proof(n, known, *groups):
    # Array positions are opaque surrogates for the frozen contributor map.
    u=set(range(n))
    hist=[set(g) for g in known]
    asks=[set(g) for g in groups] or [u]
    cells=Counter(tuple(i in g for g in hist+asks) for i in u)
    ok=all(g<=u for g in hist+asks) and prior.history(u,hist,asks)
    return dict(whole=n,atoms=len(cells),floor=bool(cells and min(cells.values())>=11 and ok),
                support=[len(g) for g in asks],minimum=min(cells.values(),default=0))

def fixture():
    return (prior.controls() and proof(30,[],range(30))['floor']
            and not proof(30,[range(15)],range(16))['floor']
            and not proof(30,[range(15)],range(31))['floor']
            and room(2,['W21']*2,8,5) and not room(3,['W21']*3,8,5)
            and not room(1,['W21']+['other']*5,8,5)
            and room(4,['W20']*2+['W21']*2,8,5)
            and not room(0,[],8,1))

def base_sources(k):
    out=[]
    for v,meta in PINS[k].items():
        if meta is None:
            out.append({'status':'separate_word_manifest_required'})
            continue
        p=prior.pin(dict(path=v+'/SOURCE.json',**meta))
        out.append(read(p))
    return out

def diary(k,source,d):
    n,req=DIARY[k]
    files=[obj for obj in source['local_files'] if obj['path'].endswith('_ts.tsv')]
    need(len(files)==1,'Diary source')
    with prior.pin(files[0]).open(encoding='utf-8-sig',newline='') as f:
        rd=csv.DictReader(f,delimiter='\t')
        need(set(['id',*req.split()])<=set(rd.fieldnames),'Unipolar columns')
        people={};keys=[]; clocks=[]
        for row in rd:
            who=row['id'].strip()
            need(who not in ('','NA','NaN','-99'),'Participant key')
            keys.append(people.setdefault(who,len(people)))
            clocks.append(tuple(row[i] for i in ('day','beep')))
    need(len(keys)==n,'Diary count')
    np.save(d/(k+'.npy'),np.array(keys,dtype=np.int32))
    return dict(rows=n,channels=True,frame=proof(len(people),[]),clock_duplicates=n-len(set(zip(keys,clocks))),
                hold='Verify response masks, sentinel dictionary and chronological segments')

def survey(k,source,d,st):
    items=100 if k!='bri' else 94
    target={'tzjgat':0,'life':8,'bri':400}[k]
    kd=next(obj for obj in source['local_files'] if '_KEY.json' in obj['path'])
    raw=next(obj for obj in source['local_files'] if obj['path'].endswith('.csv.gz'))
    code=read(prior.pin(kd))
    kk={i['item']:i for i in code['items']}
    need(code['complete'] and len(kk)==items and len({i['aspect'] for i in kk.values()})==10 and
         all(i['sign'] in (-1,1) for i in kk.values()),'Signed key')
    with gzip.open(prior.pin(raw),'rt',encoding='utf-8-sig',newline='') as f:
        rd=csv.reader(f); head=next(rd)
        need(head[0]=='respondent_token' and set(head[1:1+items])==set(kk)
             and len(head)==1+items+target,'Inventory')
        if k=='bri':need(head[-400:]==['bri'+str(i+1) for i in range(400)],'Act inventory')
        if k=='life':need(head[-8:]=='occPrestige occIncomeEst education jobstatus relstatus marstatus exer smoke'.split(),'Criteria')
        mask=np.empty((COUNTS[k],items+target),bool);seen=set()
        for i,row in enumerate(rd):
            need(len(row)==len(head) and row[0] and row[0] not in seen,'Token uniqueness')
            seen.add(row[0])
            mask[i]=[v.strip().lower() not in ('','na','nan','null','n/a','.') for v in row[1:]]
    need(len(seen)==COUNTS[k],'Frame size')
    keys=[kk[x] for x in head[1:1+items]]
    sign=np.array([i['sign'] for i in keys],int)
    aspects=np.array([i['aspect'].lower() for i in keys])
    np.savez_compressed(d/(k+'.npz'),mask=mask,sign=sign,aspects=aspects)
    valid=mask[:,:items].any(1)
    blanks=int((~valid).sum())
    if items==100:need(blanks==28,'Unexpected blank forms')
    if target:valid &= mask[:,items:].any(1)
    return dict(rows=len(mask),items=items,endpoints=target,blanks=blanks,
                frame=proof(len(mask),[],np.flatnonzero(valid)),whole=proof(len(mask),[]),
                hold='Confirm edition history, sentinel and exact contributing intersection before evaluation')

def inherited(k,d):
    from .week20_model import layout
    n=COUNTS[k];u=range(n)
    if k in ('c2','sun','c2b'):
        digest=prior.completed('model-h1')['checks']['mask']
        X,sgn,Y,_,folds,ids=layout(k,digest)
        known=[u,range(205),range(205,706)] if k=='sun' else []
        # Retain only layouts. Never transport actual missingness patterns.
        np.savez_compressed(d/(k+'.npz'),mask=X,y=Y,sign=sgn if sgn is not None else np.empty(0),
                            folds=folds)
        return dict(rows=n,eligible_rows=len(ids),frame=proof(n,known,ids),
                    by_endpoint=proof(n,known,*[ids[col] for col in Y.T]),
                    hold='Check complete reporter history and final joint masks')
    if k in ('urai','c1'):
        r=prior.completed('wash01')['checks'][k]
        src=prior.LOCAL/'wash01/work'/(k+'.npy')
        need(r['layout']==sha(src) and r['n']==n and r['eligible'],'Choice map')
        who=np.load(src,allow_pickle=False)[0]
        need(len(set(who))==n,'Choice population')
        return dict(rows=len(who),frame=proof(n,[u]),hold='Require reset calibration and held-block proof')
    tag='frame-'+k
    r=prior.completed(tag)
    path=prior.LOCAL/tag/'work/frame.npz'
    need(r['frame']==sha(path) and r['labels'] is False,'Frame identity')
    with np.load(path,allow_pickle=False) as z:
        need(len(set(z['actor']))==n and len(z['actor'])==r['rows'],'Frame grouping')
        return dict(rows=len(z['actor']),scripts=len(set(z['script'])),frame=proof(n,[u]),
                    hold='Unselected tick gate, script transfer and independent Week 20 readback')

def audit(k,entry,d):
    if entry:
        source,st=promoted(k,entry)
        if k in ('life','bri'):return survey(k,source,d,st)
        return dict(promoted=True,hold='Review grouping, scope and response map')
    src=base_sources(k)
    if k in DIARY:return diary(k,src[0],d)
    if k=='tzjgat':return survey(k,src[0],d,None)
    if k in ('urai','c1','c2','sun','c2b','crema','c3b','ravdess'):return inherited(k,d)
    if k in ('hardwick','twostep'):
        rows=0; files=[x for x in src[0]['local_files'] if x['path'].endswith('Experiment2.tsv' if k=='hardwick' else '.csv')]
        ids=set()
        for i,obj in enumerate(files):
            with prior.pin(obj).open(encoding='utf-8-sig',newline='') as stream:
                reader=csv.DictReader(stream,delimiter='\t' if k=='hardwick' else ',')
                req=('Subject Session RT ResponseNum TargetButton' if k=='hardwick' else 'runID trialID doRareTrans outcomeBin Resp1 RT1').split()
                need(set(req)<=set(reader.fieldnames),'Timing and choice schema')
                for row in reader:
                    if k=='hardwick' and row['Session'] not in ('25','26'):continue
                    ids.add(row['Subject'] if k=='hardwick' else i)
                    rows+=1
        return dict(rows=rows,files=len(files),frame=proof(len(ids),[]),
                    hold='Resolve stable participant and episode boundaries')
    return dict(metadata=[obj.get('status','separate authority') for obj in src],
                inventory=[len(obj.get('local_files',[])) for obj in src],
                nominal=proof(COUNTS[k],[]) if k in COUNTS else None,
                hold='Metadata only. Resolve prior sets, admissible records and linkage')

def execute(d,rec):
    checks={}
    args=rec['parameters']
    for k in args['sources']:
        prior.tick(d,k,len(checks))
        checks[k]=audit(k,args.get('entry'),d/'work')
    return dict(checks=checks,products={p.name:sha(p) for p in (d/'work').glob('*.np*')},
                release=False,human_fold=False,admission=False)
