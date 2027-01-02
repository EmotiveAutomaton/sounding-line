"""Stage 15 Week 22, OS–OX. Stage 1. Local candidates only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""

from collections import Counter
from pathlib import Path
from runners.stage14.common import REPO
import numpy as np
import pandas as pd
from . import week22_tail as previous, week22_keyed_check as replay
from .week22_tail import (need,read,sha,q,cp,ROOT,ATLAS_PATH,tier,SUBSETS,compare,adjusted,closed,family)
from .week22_bank import DESIGN
from .week22_score import src,m,c

HUMAN=True
PEAK=2
FILES=previous.FILES+['week22_tail.py','week22_tail_run.py','week22_keyed_check.py']
KEY=DESIGN/'BRI_400_BLIND_KEY.json'
OLD=ROOT.parent/'serial03'
FLOW=[('model-bri-key2','model'),('companion-bri-key2','extras'),('r2-atlas-key2','atlas'),
      ('check-bri-key2','replay'),('check22-key2','holm')]

def verify_predecessor():
    fail=ROOT/'model-bri-key1'
    need(sha(fail/'FAILED.json')=='62d7e799f96dbc38411a7221f7c48e6d172a706e2da0ec4e5d74ea469d383e71'
         and sha(ROOT.parent/'serial04/FAILED.json')=='6d66c9356f77443b727ec1ebb537e5c763dd1d34edd4f8cadea56652b41eda40'
         and not (fail/'RESULT.json').exists(),'Failed support guard')
    h=previous.verify_predecessor()
    need(sha(KEY)==read(DESIGN/'BRI_KEY_RECEIPT.json')['key']==
         '8b67963d1a9675b9fb5a6471a695cf4b351e807777a35249bcefa6305ce517bc','Key')
    need(sha(OLD/'BLOCK_DONE.json')=='28ab694f331a7c38cd0b4e3aaf46514abe3ae6a0376c95d6447d58b4a458d2cd','Previous serial')
    p=read(OLD/'PLAN.json')
    need(all(sha(REPO/name)==v for name,v in p['pins'].items()),'Original pins')
    need(sha(ATLAS_PATH/'R1.json')==h and read(ATLAS_PATH/'RESULT.json')['audit']==h,'Depth')
    return h

def review(args):
    stage,=args
    need(stage in dict(FLOW).values(),'Sign correction only')
    r=dict(registry=sha(q.REG),depth=verify_predecessor(),scope=stage,key=sha(KEY),
           frame=q.authorize('bri'),original=sha(OLD/'BLOCK_DONE.json'))
    if stage=='model':r.update(control=q.review(['bri']))
    if stage=='extras':
        r.update(corrected_model=cp.dependency('model-bri-key2'),angle=q.parent('ext-angle-bri'),
                 transfer=q.parent('ext-cross-bri'))
    if stage=='atlas':r.update(source=tier.review(['atlas']),model=cp.dependency('model-bri-key2'))
    if stage=='replay':r.update(rebuild={k:cp.dependency(k)for k,_ in FLOW[:3]})
    if stage=='holm':
        r.update(family=read(q.REG)['family'],verified={k:cp.dependency(check_tag(k))for k in SUBSETS})
    return r

def check_tag(k):
    return 'check-bri-key2' if k=='bri' else 'check-'+k

def signed(values,sign):
    need(np.isin(sign,[-1,1]).all() and np.isin(values[np.isfinite(values)],np.arange(1,6)).all(),'Scored fields')
    v=np.maximum(values-2,0.)
    # Three times the blind key's 0..1 frequency, on the design's 0..3 scale.
    return np.where(sign>0,v,3.-v)

def support(raw,ref):
    # Preserve raw mask and the stricter common-support rule as separate checks.
    mask,sg,ix,o,f=ref
    expected=raw.copy()
    for j in m.TEST:
        for pol in (1,-1):
            cols=(ix//2==j)&(sg==pol)
            counts=np.array([(ix[cols]%2==i).sum()for i in (0,1)])
            expected[:,cols]&=(raw[:,cols].sum(1)>counts.max())[:,None]
    need(np.array_equal(expected,mask),'Stable permutation support')

def project():
    q.authorize('bri')
    entries={Path(e['path']).name:e for e in q.proof.paths('bri')}
    fields=read(src.path('open/escs-goldberg-94/SCHEMA.json'))['tables'][0]['fields'][1:]
    need(fields[94:]==['bri'+str(j+1)for j in range(400)],'BRI order')
    p=src.pin(entries['bfas_bri.csv.gz'])
    data=pd.read_csv(p,encoding_errors='replace',usecols=fields,na_values=['','.'])[fields].to_numpy(float)
    with np.load(m.path('bri'),allow_pickle=False)as z:
        need(np.array_equal(z['mask'],np.isfinite(data)),'ESCS sentinel drift')
    need(np.isin(data[np.isfinite(data)],np.arange(1,6)).all(),'ESCS scale')
    ref=c.layout('bri')
    mask,sg,ix,o,f=ref
    x=(data[:,:94]-3)*sg
    codes=read(KEY)
    cols=[]
    for group in codes['scales']:
        entries=[(fields.index(name),direction) for name,cat,direction in codes['items'] if cat==group]
        take,directions=zip(*entries)
        v=signed(data[:,list(take)],np.array(directions))
        n=np.isfinite(v).sum(axis=1)
        cols.append(np.where(2*n>=len(take),np.nansum(v,axis=1)/n.clip(min=1),np.nan))
    y=np.column_stack(cols)
    need(np.nanmax(abs(x))<=2 and np.array_equal(np.isfinite(y),o),'Criterion support')
    support(np.isfinite(x),ref)
    return np.nan_to_num(x),np.nan_to_num(y),ref

def fixture():
    key=read(KEY)
    need(len(key['items'])==len(set(v[0] for v in key['items']))==400 and
         Counter(v[2] for v in key['items'])=={0:305,1:70,-1:25} and
         all((g=='exclude')==(s==0)for _,g,s in key['items']),'Frozen directions')
    expected=np.array([[0,3],[0,3],[1,2],[2,1],[3,0],[np.nan,np.nan]])
    v=np.repeat(np.array([1,2,3,4,5,np.nan])[:,None],2,axis=1)
    need(np.array_equal(signed(v,np.array([1,-1])),expected,equal_nan=True),'Direct coding')
    need(np.array_equal([[replay.code(x,d) for d in (1,-1)] for x in v[:,0]],expected,equal_nan=True),'Independent coding')
    with np.load(m.path('bri'),allow_pickle=False) as z:
        obs=z['mask'][:,:94]
    ref=c.layout('bri')
    need(not np.array_equal(obs,ref[0]),'Distinct raw and analytic masks')
    support(obs,ref)
    need(np.array_equal(ref[3],m.layout('bri')[3]),'Unchanged criteria')
    return previous.fixture()

def execute(d,rec):
    stage,=rec['args']
    if stage=='replay':return replay.execute()
    if stage=='holm':return reconcile(rec)
    x,y,ref=project()
    if stage=='model':
        result,draws,ranks=q.analyze('bri',x,y,ref,d=d)
        p=d/'work/resample.npz'
        np.savez(p,replicates=draws,statistics=ranks)
        return dict(source='bri',arm='model',candidate=result,product=sha(p),human_fold=True,release=False)
    if stage=='extras':
        pairs,ok=c.results(*c.halves(x,ref),y,ref)
        need(set(np.flatnonzero(ok))==q.proof.persons('bri')['transfer'],'Transfer support')
        return dict(source='bri',angle=cp.angle('bri',x,y,ref),people=len(pairs),
                    transfer=cp.st.summary(pairs,'transfer-bri').tolist(),draws=2000,human_fold=True,release=False)
    need(stage=='atlas','Stage')
    ids=sorted(q.proof.persons('bri')['atlas'])
    need(len(ids)==rec['parameters']['frame']['history']['atlas']['people'] and
         read(ATLAS_PATH/'R1.json')['os-bri-common']['passed'],'Atlas support')
    v=previous.paired_atlas(x,y,ref,ids)
    return dict(candidate=v.tolist(),people=len(ids),draws=2000,audit=rec['parameters']['depth'],release=False,human_fold=True)

def reconcile(rec):
    r=read(q.REG)
    need(r['m']==5 and r['alpha']==.05 and r['family']==rec['parameters']['family'],'Lead positions')
    dep=read(ATLAS_PATH/'RESULT.json')
    need(sha(ATLAS_PATH/'R1.json')==dep['audit'],'Audit hash')
    deep=tier.audit()
    need(deep==read(ATLAS_PATH/'R1.json'),'Second tranche recount')
    errors={}
    for key in SUBSETS:
        v=read(ROOT/check_tag(key)/'RESULT.json')
        need(v['draws']==2000 and v['source']==key and v['maximum_error']<1.e-12,'Replay')
        errors[key]=v['maximum_error']
    gates=[]
    raw=[]
    for k in ('bri','sun'):
        a=read(ROOT/('model-bri-key2' if k=='bri' else 'model-sun')/'RESULT.json')['candidate']
        guard=deep[q.proof.BASE[k]]['passed']
        gates.append(a['gated'] if guard else 1.)
        raw.append(a['p'] if (guard and a['rank']<3 and a['peak']>2.8 and a['lower']>0.) else 1.)
    compare(gates,raw)
    p=family(*gates)
    direct=[min(1.,max(4*max(raw),2*raw[0])),1.,1.,1.,1.]
    compare(p,direct)
    holm=adjusted(p)
    err=compare(holm,closed(direct))
    return dict(source='holm',family=r['family'],probabilities=p,adjusted=holm.tolist(),unavailable=r['family'][1:],
                architecture='withheld',depth=dep['audit'],maximum_error=max(err,*errors.values()),
                scope='Step 1 only. Descriptions do not enter the lead family.',release=False,human_fold=True)
