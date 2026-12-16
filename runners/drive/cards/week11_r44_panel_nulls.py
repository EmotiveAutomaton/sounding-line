"""
DESIGN CHECK (2026-12-16) · Round 44 historical controls.
Lessons read: sections 2–5, L73 and L132. Compare each frozen interval
with the absolute 95th percentile under broken alignment. A stable effect
can clear either boundary. Full inclusion is gone, overlap is inconclusive.
Changing the eligible roster or splitting a response vector can narrow the
reference and favour retention. Check exact support and replay before use.
"""

from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, now, read
from . import (week11_topup_audit_atlas as atlas, week11_topup_audit_kp1 as kp1,
               week11_topup_audit_wlg1 as wlg, week11_topup_audit_status as status,
               week11_topup_audit_pst as pst)
from .week11_r44_history import finish

OPERATORS = dict(KP1=kp1, WLG1=wlg, PSD1=status, PRD1=status, PST=pst, ATL=atlas)


def cell(name, estimate, interval, draws, people, observations, verdict, unit='people'):
    draws = np.asarray(draws)
    if (draws.shape != (200,) or not np.isfinite(draws).all() or not people or
            not np.isfinite([estimate, *interval]).all() or interval[0] > interval[1]):
        raise ValueError('Invalid point, interval, support or reference for '+name)
    margin = float(np.quantile(np.abs(draws), .95))
    return dict(name=name, estimate=float(estimate), interval=list(interval), people=int(people),
                observations=observations, unit=unit, median=float(np.median(draws)),
                margin=margin, reading=verdict(*interval, margin))


def sessions(stream, size=65536):
    """Read one session at a time from an authenticated JSON array."""
    import json
    decoder=json.JSONDecoder()
    buf=''
    state='open'
    while True:
        chunk=stream.read(size)
        buf=(buf+chunk).lstrip()
        while buf:
            if state=='open':
                if buf[0]!='[':raise ValueError('Expected an array')
                buf=buf[1:].lstrip()
                state='first'
            elif state in ('first','comma') and buf[0]==']':
                if buf[1:].strip() or stream.read().strip():raise ValueError('Trailing payload')
                return
            elif state=='comma':
                if buf[0]!=',':raise ValueError('Missing separator')
                buf=buf[1:].lstrip()
                state='value'
            else:
                try:
                    record,end=decoder.raw_decode(buf)
                except json.JSONDecodeError:
                    if not chunk or len(buf)>16*1024**2:raise
                    break
                if not isinstance(record,dict):raise ValueError('Malformed session')
                yield record
                buf=buf[end:].lstrip()
                state='comma'
        if not chunk:raise ValueError('Incomplete array')


def streamed(path):
    import gzip
    with gzip.open(path,'rt',encoding='utf8') as f:
        yield from sessions(f)


def design(u, parent, verdict):
    module = OPERATORS[u.split('-')[3]]
    assert cell('negative',-3,[-4,-2],np.ones(200),40,100,verdict)['reading']=='kept'
    assert cell('zero',0,[-1,1],np.ones(200),40,100,verdict)['reading']=='gone'
    # For a ratio the no-effect value is one. Compare the excess over one.
    x=np.arange(1.,61.).reshape(3,20)
    labels=np.arange(x.size)%2==0
    groups=np.repeat(np.arange(3),20)
    assert np.isclose(ratio(x.ravel(),labels,groups),np.median([10/11,30/31,50/51])-1)
    ref=module.design(parent)
    if module is wlg:
        import io, json
        from .week11_r44_common import ROOT
        test=[dict(writer=i,intervals=[dict(value='a, ]')]) for i in range(10)]
        assert list(sessions(io.StringIO(json.dumps(test)),7))==test
        assert not (ROOT/u/'RESERVATION.json').exists()
        # One session, at most 16 MiB serialized, plus 351,106 numeric pairs.
        # No decompressed corpus or corpus-wide Python dictionary tree.
        ref['peak']=2.
    ref['inputs'].extend(Path(m.__file__) for m in OPERATORS.values())
    return ref


def run(u, parent, d, verdict):
    key=u.split('-')[3]
    fn=dict(PRD1=feelings,PSD1=feelings,ATL=conflict,KP1=continuation,WLG1=boundary,PST=stability)[key]
    return fn(u,parent,d,verdict)


def continuation(u, unit, directory, verdict):
    from .week11_topup_audit_kp1 import ORIGINAL, PUBLIC, kp, VARIANT, compress, slope
    plan = read(ORIGINAL / 'PLAN.json')
    cfg = plan['config']
    public = read(PUBLIC)
    corpus = kp.source.load_authenticated(plan['inputs'], decisions=cfg['source_decisions'])
    prepared = kp.remainder(corpus['rows'], corpus['frozen_fit'])
    kept = kp.kp1_rows(prepared, VARIANT)
    writers = sorted({r['writer'] for r in prepared})
    group = np.asarray([r['writer'] for r in kept])
    support = public['support'][VARIANT]
    if len(kept) != support['words'] or len(writers) != support['writers'] or set(writers) != set(group):
        raise ValueError('Continuation roster differs')

    x = np.array([[r['remainder'], *[r[c] for c in kp.COVARIATES]] for r in kept])
    y = np.asarray([r[VARIANT] for r in kept])
    subsets = [np.flatnonzero(group==w) for w in writers]
    def fit(key):
        full=np.column_stack((key,x[:,1:],y))
        return slope(compress([full[idx] for idx in subsets]),np.ones(len(writers)))
    old=public['estimates'][VARIANT]
    if not np.isclose(fit(x[:,0]),old['point'],rtol=0,atol=1e-9):
        raise ValueError('Frozen continuation slope differs')
    rng=np.random.default_rng(0)
    draws=[fit(rng.permutation(x[:,0])) for _ in range(200)]
    c=cell('Continuation slope',old['point'],[old['ci_low'],old['ci_high']],draws,len(writers),len(kept),verdict)
    finish(directory,u,[c],'Lee, Liang and Yang (2022), CoAuthor. KP1 continuation roster.',
           'Reassigned residual pauses across all eligible word positions across writers. Refit the original '
           'within-writer model with its covariates 200 times. The margin is the 95th percentile of absolute slopes.',
           'The control breaks the alignment of pauses and words. It cannot distinguish attention from typing difficulty.')


def ratio(seconds, labels, groups):
    return np.median([np.median(seconds[(groups==w)&labels])/np.median(seconds[(groups==w)&~labels])
                      for w in np.unique(groups)])-1.


def boundary(u, unit, directory, verdict):
    from .week11_topup_audit_wlg1 import PUBLIC, inputs, original
    _,intervals,_,_=inputs()
    pieces=defaultdict(list)
    for s in streamed(intervals):
        for r in s['intervals']:
            if r['target']=='single_character_insert' and r['location'] in ('before_sentence','before_word'):
                pieces[s['writer']].append((r['location']=='before_sentence',float(r['interval_seconds'])))
    arrays=[np.asarray(v,float) for v in pieces.values() if 0<sum(x[0] for x in v)<len(v)]
    labels,seconds=np.vstack(arrays).T
    if not np.isfinite(seconds).all() or np.any(seconds<=0):
        raise ValueError('Invalid historical pauses')
    labels=labels.astype(bool)
    old=read(PUBLIC)
    raw=old['metrics']
    counts=old['support']
    if len(arrays)!=counts['included_writers'] or sum(labels)!=counts['start_samples'] or sum(~labels)!=counts['comparison_samples']:
        raise ValueError('WLG1 support differs')
    groups=np.repeat(np.arange(len(arrays)),[len(a) for a in arrays])
    slots=[(np.flatnonzero((groups==w)&labels),np.flatnonzero((groups==w)&~labels)) for w in range(len(arrays))]
    def refit(y):
        return np.median([np.median(y[i])/np.median(y[j]) for i,j in slots])-1.
    if not np.allclose([refit(seconds),ratio(seconds,labels,groups)],raw['estimate']-1,rtol=0,atol=1e-9):
        raise ValueError('Original pause ratio differs')
    rng=np.random.default_rng(0)
    draws=[refit(rng.permutation(seconds)) for _ in range(200)]
    c=cell('Median pause ratio minus one',raw['estimate']-1,np.asarray(raw['interval'])-1,
           draws,len(arrays),len(seconds),verdict)
    finish(directory,u,[c],'Lee, Liang and Yang (2022), CoAuthor. WLG1 single-character insertions.',
           'Dealt pause durations across the pooled writer positions, keeping the boundary counts for every writer. '
           'Refit the median of writer ratios 200 times and subtracted one from each ratio and both original '
           'endpoints. The margin is the 95th percentile of absolute departures from one.',
           'The reference mixes writers with different typing speeds. Pauses cannot identify a mental operation.')


def feelings(u, unit, d, verdict):
    from .week11_topup_audit_status import UNITS, KEYS, provenance, pride, shame, control, combined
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
            idx=control.permutations.moved_indices(n,groups,np.random.default_rng([0,j+1,int(m)]))
            assign(idx);values=op.evaluate(data,None,lambda:None);samples.append([values[k] for k in keys])
            atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),member=m,completed_deals=(0 if m=='0056' else 200)+j+1,target=400))
        control.bands(samples,this,200);panels.extend(this);banks[m]=np.asarray(samples,float)
    cells=[]
    for p in panels:
        draws=banks[p['panel']][:,list(KEYS[card]).index(p['contrast'])]
        cells.append(cell(p['panel']+' '+p['contrast'],p['estimate'],p['interval'],draws,p['people'],p['occasions'],verdict))
    for i,(k,pk) in enumerate(KEYS[card].items()):
        sd=[sds[m][i] for m in members];ref=r[pk]
        observed=combined([originals[m][i] for m in members],sd)
        if not np.isclose(observed,ref['estimate'],atol=1e-9,rtol=0):raise ValueError('Original weighted estimate differs')
        draws=combined(np.column_stack([banks[m][:,i] for m in members]),sd)
        cells.append(cell('Combined '+k,ref['estimate'],ref['interval'],draws,len(members),None,verdict,'diaries'))
    finish(d,u,cells,'Ryvkina (2023), openESM 0056 and 0057, CC BY 4.0. Week 6 '+card+'.',
           'Reassigned the responses within each person in each diary and refit the original models. '
           'Combined corresponding draws with the original fixed weights. Each margin is the 95th percentile '
           'of 200 absolute refits.',
           'Common prompts can influence both ratings. Holding the pooling weights fixed omits their sampling variability.')


def stability(u, unit, directory, verdict):
    from .week11_topup_audit_pst import bindings, source, PUBLIC, original, adjusted
    tab, cols, _ = bindings()
    data = source.project(pd.read_csv(tab,sep='\t',usecols=cols,dtype=str,keep_default_na=False),'0056')
    saved = read(PUBLIC)['result']
    if data['counts'] != saved['counts']:
        raise ValueError('Diary counts differ from the original')
    panels = []
    for split, half in sorted(data['splits'].items()):
        reference = saved['splits'][split]
        groups,_ = original.half_panel(data,half,False)
        if original.slope_support(groups) != reference['support']:
            raise ValueError('Diary half support differs')
        for name,parts in sorted(groups.items()):
            only = np.isfinite(parts[0]['b']) & np.isfinite(parts[1]['b'])
            a,b = original.supported(parts,only)
            n = len(a['b'])
            if n < 2:
                # No original interval exists outside the supported split.
                continue
            old = reference['PST1'][name]['adjusted_variance']
            point = adjusted(a,b,np.arange(n))
            if not np.isclose(point,old['estimate'],rtol=0,atol=1e-8):
                raise ValueError('Original adjusted covariance differs')
            draws = []
            for draw in range(200):
                # Random ranks identify participants consistently across slopes;
                # restriction preserves each cell's original supported roster.
                ranks = np.random.default_rng([0,56,draw]).random(data['n'])
                draws.append(adjusted(a,b,np.argsort(ranks[only])))
            panels.append(cell(split+' '+name,point,old['interval'],draws,n,None,verdict))
    finish(directory,u,panels,'Ryvkina (2023), openESM 0056, CC BY 4.0. PST diary halves.',
           'Reassigned the second set of slopes across people with both estimates, retaining support for each pair. '
           'Refit the adjusted covariance 200 times and used the 95th percentile of its absolute values.',
           'The comparison covers pairs with estimable slopes in both halves. Reporting style may persist across halves.')


def conflict(u, unit, d, verdict):
    from .week11_topup_audit_atlas import HIST, directory, KEY
    sys.path.insert(0,str(HIST))
    import atl_other as orig
    p,digest=orig.source('0003')
    if filehash(p)!=digest:raise ValueError('Original diary differs')
    f=pd.read_csv(p,sep='\t',usecols=['id','day','argument_stress','irritated'],dtype=str,keep_default_na=False)
    f=f[~f.id.isin(['','NA'])].reset_index(drop=True)
    ids=pd.factorize(f.id)[0]
    def numbers(k):
        raw=f[k].replace({'TRUE':'1','FALSE':'0','True':'1','False':'0'})
        v=pd.to_numeric(raw,errors='coerce')
        if (v.isna() & ~raw.isin(['','NA','nan','NaN'])).any():raise ValueError('Unbound '+k)
        return v.to_numpy(float)
    from atl_status import count_matrices, fit
    x,y=numbers('argument_stress'),numbers('irritated')
    old=read(directory('0003')/'verify_INTERNAL.json')[KEY]
    def statistic(x):
        use=np.isfinite(x)&np.isfinite(y)
        people,A,c,h=count_matrices(ids[use],x[use],(y[use]>1).astype(float))
        w=np.ones(len(people))
        return fit(A,c@w,h@w)
    if not np.isclose(statistic(x),old['point'],atol=1e-10,rtol=0):
        raise ValueError('Conflict point did not reproduce')
    blocks=orig.Blocks(ids)
    rng=np.random.default_rng(0)
    draws=[]
    for _ in range(200):
        index=blocks.indices(rng)
        if not np.array_equal(ids[index],ids):
            raise ValueError('Exchanged occasions between people')
        draws.append(statistic(x[index]))
    c=cell('Conflict and irritation',old['point'],old['bootstrap']['interval'],draws,
           old['people'],old['prompts'],verdict)
    finish(d,u,[c],'openESM diary 0003, the previously unread conflict cell of the Week 7 atlas.',
           'Refit the original occurrence model after reassigning argument stress within each person. '
           'Used the 95th percentile of 200 absolute coefficients.',
           'One diary contributed the unread contrast. Ratings at one prompt cannot establish temporal order.')
