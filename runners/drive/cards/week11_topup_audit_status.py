"""Round 43 controls for the published PRD1 and PSD1 status-diary estimates.

The archived DRT1 staging directory has retired. The currently admitted 0056
and 0057 source tables and four provider records must have the same bytes as
the historical plan. Only the original outcome and predictor columns enter.
The two diaries are shuffled independently within respondent. The combined
reference fixes the originally published inverse-variance weights. It tests
alignment conditional on those weights, not a refitted variance estimator.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import atomic,filehash,now,read
from . import week6_person_small_v1 as pride, week7_status_v1 as shame
from . import week11_topup_audit_lb1 as control, week11_topup_worlds as worlds
from . import week11_topup_taud as audit

UNITS={'TAUD-S15-W6-PRD1-20261121':('PRD1','20261121'),'TAUD-S15-W6-PSD1-20261122':('PSD1','20261122')}
ANCHOR={'0056':'LD1-rows-0056-full-20261120','0057':'LD3-rows-0057-full-20261120'}
KEYS={'PRD1':{'a/contrast':'pooled'},'PSD1':{'criticised_minus_abs_admired':'pooled_contrast','status_admired':'pooled_admired','status_criticised':'pooled_criticised'}}


def combined(est,sd):
    sd=np.asarray(sd,float);x=np.asarray(est,float)
    if sd.shape!=(2,) or (sd<=0).any() or not np.isfinite(sd).all() or x.shape[-1]!=2:
        raise ValueError('Invalid two-diary weights or estimates')
    w=1/sd**2
    return (x*w).sum(axis=-1)/w.sum()


def fixture():
    if not np.allclose(combined([[1.,5.],[4.,4.]],[1.,2.]),[1.8,4.]):raise ValueError('Incorrect fixed weights')
    try:combined([1,2],[0,1])
    except ValueError:pass
    else:raise ValueError('Zero variance accepted')
    ids=np.repeat([0,1,2],8);pairs=np.column_stack([np.arange(24),-np.arange(24)])
    idx=control.permutations.moved_indices(24,control.permutations.exchange_groups(ids,pairs),np.random.default_rng([43,1,56]))
    if (not np.array_equal(ids,ids[idx]) or np.array_equal(idx,np.arange(24)) or (pairs[idx].sum(axis=1)!=0).any()):
        raise ValueError('Constructed joint or within-person permutation failed')

    # The planted data exercise both historical solvers. Equal feelings have
    # zero admiration contrast. A criticism-linked shame variable has a
    # positive criticism-minus-absolute-admiration contrast.
    rng=np.random.default_rng(74);n=480;events=rng.integers(1,7,(n,6))
    common={'id':np.repeat(np.arange(24),20).astype(str),'interaction':np.ones(n,int)}
    common.update({k:events[:,j] for j,k in enumerate(pride.EVENTS)})
    y=rng.integers(1,4,n)
    pf=pd.DataFrame(dict(common,int_proud=y,int_enthusiastic=y))
    data=pride.prepare('PRD1','0056',pf)
    val=pride.evaluate(data,None,lambda:None)['a/contrast']
    if val is None or abs(val)>1e-12:raise ValueError('Equal-feeling fixture failed')
    prob=1/(1+np.exp(-.8*(events[:,2]-3.5)))
    sf=pd.DataFrame(dict(common,int_ashamed=1+(rng.random(n)<prob).astype(int)))
    data=shame.prepare('PSD1',sf,False)
    val=shame.evaluate(data,None,lambda:None)['criticised_minus_abs_admired']
    if val is None or val<.3:raise ValueError('Planted criticism fixture failed')


def provenance(unit):
    card,stamp=UNITS[unit]
    joint=audit.ROOT.parent.parent/'WEEK5'/f'{card}_DIARIES_{stamp}.json';r=read(joint)
    if r['scientific_admission'] is not True or not r['full_write_through'] or set(r['sources'])!=set(ANCHOR):
        raise ValueError('Prior report incomplete')
    pins={joint:filehash(joint)};members={}
    for m,anchor in ANCHOR.items():
        rec=r['sources'][m];rec=rec.get('original',rec);e=rec.get('integrity',rec)
        old=audit.ROOT.parent/'drive-week6-20261115'/rec['attempt']
        pl=read(old/'PLAN.json');t=read(old/'COMPLETE.json');ins=pl['inputs'];src=old/'output/execute/ENGINE_RESULT.json'
        if (t['status']!='COMPLETE' or not t['fresh_process_verified'] or
            t['outputs']['output/execute/ENGINE_RESULT.json']!=e['execute_aggregate_sha256'] or
            ins['manifest_sha256']!=pride.MANIFEST or pl['config']['member']!=m or pl['config']['card']!=card):
            raise ValueError('Archived member review differs')
        pins.update({old/'PLAN.json':e['plan_sha256'],old/'COMPLETE.json':e['terminal_sha256'],src:e['execute_aggregate_sha256']})
        anchor_dir=old.parent/anchor;ap=read(anchor_dir/'PLAN.json');at=read(anchor_dir/'COMPLETE.json')
        tab=Path(ap['inputs']['source_path']);folder=tab.parent.parent
        if folder.name!='openesm-'+m or tab.parent.name!='raw' or ap['config']['panel_config']['source_pin']['sha256']!=ins['source_sha256']:
            raise ValueError('Current and archived source differ')
        pins.update({anchor_dir/'PLAN.json':at['outputs']['PLAN.json'],Path(ap['inputs']['source_admission_path']):ap['inputs']['source_admission_sha256'],tab:ins['source_sha256']})
        historical=Path(ins['data_root'])/'open'/('openesm-'+m)
        for name in ('SOURCE.json','SCHEMA.json','DOCUMENTED_METADATA.json','LICENCE_RECORD.json'):
            pins[folder/name]=pl['pins'][str(historical/name)]
        keys=pride.source_columns(card,m) if card=='PRD1' else shame.columns(card)
        layout,= [s for s in read(folder/'SCHEMA.json')['files'] if s['file']==tab.name]
        features={f['name']:f for f in read(folder/'DOCUMENTED_METADATA.json')['features']}
        source=read(folder/'SOURCE.json')
        if (set(keys)-features.keys() or set(keys)-{x['name'] for x in layout['columns']} or
            layout['sha256']!=ins['source_sha256'] or layout['malformed_row_count'] or source['slug']!='openesm-'+m or
            source['class'] not in ('open-clean','open-tests-only') or not source['licence']['name'] or
            any(str(features[k]['answer_categories'])!='6' for k in keys if k.startswith(('int_','occup_','status_')))):
            raise ValueError('Unbound status-diary field or terms')
        pins.update({Path(k):v for k,v in pl['pins'].items() if k.endswith('.py') and Path(k).name.startswith(('week6_person_small','week7_status','week6_ld12','week6_lattice_diary'))})
        members[m]=(tab,keys,read(src))
    return r,members,pins


def design(unit):
    fixture();_,_,pins=provenance(unit)
    return dict(source='Original openESM 0056 and 0057 status-diary tables and published '+UNITS[unit][0]+' pooling record',
                peak=3.,cap=7200,operations=['execute'],requires=['TAUD-class'],inputs=[*pins,Path(__file__),
                Path(control.__file__),Path(control.permutations.__file__),Path(worlds.__file__),
                Path(audit.__file__).with_name('week11_topup_audit_fit.py')],expected=pins)


def run(unit,d):
    card,_=UNITS[unit];r,members,pins=provenance(unit)
    if any(filehash(p)!=h for p,h in pins.items()):raise ValueError('Changed pinned status-diary input')
    panels=[];originals={};banks={};sds={}
    for m,(tab,cols,prior) in members.items():
        if card=='PRD1':
            frame=pd.read_csv(tab,sep='\t',dtype=str,usecols=cols,keep_default_na=False,na_filter=False)
            data=pride.prepare(card,m,frame)
            # The separate 0057 success table is outside the registered admiration contrast.
            data.panels.pop('b',None);p=data.panels['a'];ids=p.ids;y=p.y.copy();op=pride
            def assign(idx): p.y=y[idx]
        else:
            frame=pd.read_csv(tab,sep='\t',usecols=cols,dtype={'id':str})
            data=shame.prepare(card,frame,False);ids,x,y=data.panels['logit'];op=shame
            def assign(idx):data.panels['logit']=(ids,x,y[idx])
        keys=list(KEYS[card]);n=len(ids);people=len(np.unique(ids));groups=[np.flatnonzero(ids==i) for i in np.unique(ids)]
        obs=op.evaluate(data,None,lambda:None);replay=op.evaluate(data,None,lambda:None,verify=True)
        matched=(prior['support']['panels']['a']['rows'] if card=='PRD1' else prior['support']['matched_prompts'])
        if n!=matched:raise ValueError('Matched prompt count differs')
        this=[];originals[m]=[];sds[m]=[]
        for k in keys:
            metric=prior['metrics'][k]
            if not np.allclose([obs[k],replay[k]],metric['estimate'],atol=1e-7,rtol=0):raise ValueError('Original outcome replay differs: '+k)
            originals[m].append(metric['estimate']);sds[m].append(metric['bootstrap_sd'])
            this.append(dict(panel=m,contrast=k,estimate=obs[k],interval=metric['interval'],people=people,occasions=n))
        samples=[]
        for j in range(200):
            idx=control.permutations.moved_indices(n,groups,np.random.default_rng([43,j+1,int(m)]))
            assign(idx);values=op.evaluate(data,None,lambda:None);samples.append([values[k] for k in keys])
            atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),member=m,completed_deals=(0 if m=='0056' else 200)+j+1,target=400))
        control.bands(samples,this,200);panels.extend(this);banks[m]=np.asarray(samples,float)
    pooled=[]
    for i,(k,pk) in enumerate(KEYS[card].items()):
        sd=[sds[m][i] for m in members];ref=r[pk]
        observed=combined([originals[m][i] for m in members],sd)
        if not np.isclose(observed,ref['estimate'],atol=1e-9,rtol=0):raise ValueError('Original weighted estimate differs')
        a=dict(contrast=k,estimate=ref['estimate'],interval=ref['interval'])
        draws=combined(np.column_stack([banks[m][:,i] for m in members]),sd)
        control.bands(draws[:,None],[a],200);pooled.append(a)
    worlds.summary(d,unit,panels=panels,pooled=pooled,deals=200,reading='could not say',
                   limit='Feelings and perceived treatment were reported together. The combined control holds the published diary weights fixed. It does not re-estimate their variances on each shuffle. No matched source-sized null simulation was identified.')
