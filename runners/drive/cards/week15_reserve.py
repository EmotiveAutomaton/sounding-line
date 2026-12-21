"""Registered sensitivity grids and descriptions.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null adding history earns no gain.
Under the alternative repeated choices increase the gain.
The failure direction of overlapping records is spurious agreement.
Verdict bands per arm, exhaustive: stop on broken pins, withhold cells
below eleven contributors, otherwise descriptions only.
"""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from .week15 import require, report, rng, result, completed, DESIGN
from . import week15_bind as b

from . import week15_stack as stack, week15_mediate as med, week15_edits as edits, week15_writing as menu

def module(u):
    if u.startswith('PARETO'):return med
    if u.startswith('CALLOUT-stack'):return stack
    if u.startswith('COOL-edits'):return edits
    if u in ('CALLOUT-menu-grid','PREEMPT-tempo'):return menu
    require(u=='COOL-schola','Unlisted')
    return b.edit

def inputs(u):
    m=module(u)
    ps=m.inputs('OVERLAY-schola-edits' if u=='COOL-schola' else u)
    return {**ps,Path(m.__file__):None,Path(b.__file__):None,DESIGN/'RESERVE.md':None}

def fixture(u):
    if u=='COOL-schola':
        t=[{'timestamp':j,'before text':a,'after text':c} for j,(a,c) in enumerate([('a','b'),('b','c'),('c','b')])]
        require(list(returns(t))==[(1,True),(1,False)],'Reversal')
    elif u=='PREEMPT-tempo':
        require(nearest([1.,2.,3.],2.)==1 and nearest([1.,3.],2.) is None,'Equal pause')
    else:module(u).fixture(u)
    return dict(original=True,scope=u)

def grids(k):
    m=3 if k==2 else 5
    s,f,a,y=stack.aggregate(stack.profiles(k,m))
    expected={name:v for name,v,_ in result(b.S)['rows']}
    require(len(s)==expected[f'Eligible with k={k} and m={m}'] and len(s)>=11,'Roster')
    gain,prior,_=stack.forecast(stack.counts(a),y,s,f)
    n=y.sum(2)
    draws=med.draws(len(s))
    rows=[['Editors',len(s),'site editors']]
    ci={}
    def add(label,v,r):
        rows.append([label,float(v),'nats per edit'])
        ci[label]=np.quantile(r,[.025,.975]).tolist()
    for i,t in enumerate(('routine','prompted')):
        for j,h in enumerate(('routine','prompted')):
            label=t+' to '+h
            add(label+' gain',gain[:,i,j].sum()/n[:,j].sum(),(draws@gain[:,i,j])/(draws@n[:,j]))
            rows.extend([[label+' prior',float(prior[:,j].sum()/n[:,j].sum()),'nats per edit'],
                         [label+' fraction',float(gain[:,i,j].sum()/prior[:,j].sum()),'share']])
    add('Diagonal difference',stack.score(stack.counts(a),y,s,f),
        (draws@gain[:,1,1])/(draws@n[:,1])-(draws@gain[:,0,0])/(draws@n[:,0]))
    return report('Does the gain pattern persist with '+str(k)+' matches?',b.SITES,
        f'Use {k} matched edits per regime and at least {m} later edits in each. Refit all five folds. Resample editors 2,000 times.',rows,
        'A different minimum selects a different group. The original bank applies only at the registered size.',intervals=ci)

def objective(name):
    x,y,folds,p,ok,d,pay=med.layout()
    draws=med.draws(int(ok.sum()))
    rows=[['Agreed',int(ok.sum()),'dialogues']]
    ci={}
    for key,features in zip(med.CUT,x):
        z=med.predict(features,y,folds)
        chosen=pay[np.arange(len(ok)),med.propose(z,d,name)][ok]
        comp=med.contrast(chosen,p[ok],pay[ok].sum(2).max(1),draws)
        for stat,target,unit in [('gap','interval','points'),('captured','captured_interval','fraction')]:
            rows.append([key+' '+stat,comp[stat],unit])
            ci[key+' '+stat]=comp[target]
        rows.extend([[key+' total',float(chosen.sum(1).mean()),'points'],[key+' lower',float(chosen.min(1).mean()),'points'],
                     [key+' product',float((chosen-d).prod(1).mean()),'squared points']])
    desc='Maximize the sum' if name=='sum' else 'Maximize the smaller fraction of the attainable gain above disagreement for the two roles'
    return report('How do offline outcomes change under the '+name+' objective?',med.pa.SAMPLE,
        desc+' subject to both expected payoffs reaching disagreement. Keep the original forecasts and ties. Draw 2,000 agreement samples.',rows,med.pa.LIMIT,intervals=ci)

def returns(stream):
    clock=Counter(r['timestamp'] for r in stream)
    seen={}
    out=[]
    for j in range(len(stream)-1,-1,-1):
        r=stream[j]
        t=r['timestamp']
        if j>0 and clock[t]==clock[stream[j-1]['timestamp']]==1:
            out.append((t-stream[j-1]['timestamp'],seen.get(r['before text'],t)>t))
        key=r['after text']
        seen[key]=max(t,seen.get(key,t))
    return reversed(out)

def schola():
    import pyarrow as pa
    streams=defaultdict(list)
    for name in b.edit.SHARDS:
        with pa.memory_map(str(b.edit.SC/name),'r') as f:
            for batch in pa.ipc.open_stream(f):
                for r in batch.to_pylist():
                    b.edit.sw.validate(r)
                    streams[r['project'],r['author']].append(r)
    require(len(streams)==12 and sum(map(len,streams.values()))==61504,'Release')
    grouped=defaultdict(list)
    for j,g in enumerate(streams.values()):
        for ms,yes in returns(sorted(g,key=lambda v:v['timestamp'])):
            band=int(np.searchsorted([30,120,720,1440,4320],ms/60000))
            grouped[band].append((j,yes))
    rows=[['Source streams',12,'project authors']]
    stack=[];bands=[]
    for i in range(6):
        stack.extend(grouped[i])
        if len({v[0] for v in stack})>=11:
            bands.append([i,stack])
            stack=[]
    require(bands,'No supported group')
    bands[-1][1].extend(stack);bands[-1][0]=5
    for n,cell in bands:
        label='Through '+['30 minutes','2 hours','12 hours','24 hours','72 hours','end'][n]
        rows.extend([[label+' contributing streams',len(set(t for t,_ in cell)),'streams'],[label+' edits',len(cell),'edits'],
            [label+' later restores',sum(int(y) for _,y in cell),'edits']])
    return report('How many writing changes are subsequently reversed across time bands?', 'ScholaWrite. Twelve project-scoped streams across five projects.',
        'Count edits followed by a strict later exact restore in the same stream. Omit ambiguous gap endpoints. Pool successive bands until eleven streams contribute and merge the residual band. Bands are disjoint.',
        rows,'Counts only. These author streams cannot identify distinct writers across projects. A recorded text match need not indicate a changed preference.')

def nearest(sorted_pause,value):
    j=int(np.searchsorted(sorted_pause,value))
    if j<len(sorted_pause) and abs(sorted_pause[j]-value)<1e-9:return j

def tempo():
    by=defaultdict(lambda:defaultdict(list))
    for s,ww in b.words():
        if len(ww)<11:continue
        pauses0=[w['pause_seconds'] for w in ww if w['pause_seconds'] is not None and w['pause_seconds']>=0]
        if not pauses0:continue
        typical=np.median(pauses0)
        if not np.isfinite(typical) or typical<=0:continue
        def score(j):
            span=ww[j:j+10]
            if len(span)!=10 or any(v['revised'] is None or v['pause_seconds'] is None or v['pause_seconds']<0 for v in span):return
            return [np.median([v['pause_seconds'] for v in span])/typical,np.mean([v['revised'] for v in span])]
        ww.sort(key=lambda v:v['ordinal'])
        end=np.array([v['ordinal'] for v in ww])
        # Exact matching on duration rounded to a tenth of a second.
        control=defaultdict(list)
        for j,w in enumerate(ww[:-10]):
            if w['pause_seconds'] is None or w['pause_seconds']<0:continue
            left=w['seconds']-w['pause_seconds']
            if any(r['open_at']/1000<=w['seconds'] and r['resolved_at']/1000>=left for r in s['rows']):continue
            q=score(j)
            if q is not None:control[round(w['pause_seconds'],1)].append(q)
        pauses=sorted(control)
        for r in s['rows']:
            kind=r['handling']
            if kind not in ('accept','dismiss'):continue
            j=int(np.searchsorted(end,r['end_ordinal'],side='right'))
            while j<len(ww) and ww[j]['seconds']*1000<=r['resolved_at']:j+=1
            q=score(j)
            if q is None:continue
            whom=by[s['writer']]
            whom[kind].append(q)
            gap=round((r['resolved_at']-r['open_at'])/1000,1)
            if nearest(pauses,gap) is not None:
                whom[kind+' matched'].append(q)
                whom[kind+' pause'].append(np.mean(control[gap],axis=0))
    rows=[]; ci={}
    for key in ('accept','dismiss','accept matched','dismiss matched','accept pause','dismiss pause'):
        pools=[z[key] for z in by.values() if z[key]]
        if len(pools)<11:continue
        rows.extend([[key+' support',sum(map(len,pools)),'windows'],[key+' writers',len(pools),'writers']])
        for label,v in zip(('pace','revised'),np.array([np.mean(q,axis=0) for q in pools]).T):
            rows.append([key+' '+label,float(v.mean()),'ratio' if label=='pace' else 'share'])
            ci[key+' '+label]=np.quantile(rng(key,label).choice(v,(2000,len(v))).mean(1),[.025,.975]).tolist()
    return report('What follows a dismissal, an acceptance or a pause of similar length?', 'CoAuthor. Sessions with positive median typed pause.',
        'Take ten subsequent typed words. Compute median pause relative to the session median and the share later revised. For each menu, average control windows from the same session after a no-menu pause matching the menu duration to a tenth of a second. Average within writer. Resample writers 2,000 times.',
        rows,'Pace can reflect haste or task difficulty. Short pauses have more matches. Sparse control groups are withheld.',intervals=ci)

def run(u,d):
    if u.startswith('CALLOUT-stack'):return grids(int(u[-1]))
    if u.startswith('PARETO'):return objective(u.split('-')[-1])
    if u=='CALLOUT-menu-grid':return menu.analyze(True)
    if u=='COOL-schola':return schola()
    if u=='PREEMPT-tempo':return tempo()
    require(u in ('COOL-edits-half','COOL-edits-double'),'Scope')
    return edits.cooling(.5 if u.endswith('half') else 2.)
