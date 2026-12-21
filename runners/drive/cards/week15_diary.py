"""Diary descriptions with intact participant pairs.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the trait interaction is zero.
Under the alternative the planted interaction enters with its own sign.
The failure direction of mixing levels and changes is spurious moderation.
Verdict bands per arm, exhaustive: stop on broken pins, withhold cells
below eleven contributors, otherwise descriptions only.
"""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from .week15 import require, report, rng, result, completed, DESIGN
from . import week15_bind as b

from . import week15_preempt as pre,week15_lag as lag

def inputs(u):
    return {**b.inputs(b.A),**b.traits.pins('U11-bind-0056'),Path(pre.__file__):None,
        Path(lag.__file__):None,Path(b.__file__):None,DESIGN/'DIARY.md':None}

def model(mat,ix,trait):
    z=lag.centered(mat,ix)
    xx=np.column_stack((z[:,:-1],z[:,:-1]*trait[ix,None]))
    return lag.regression(np.c_[xx,z[:,-1]],ix)

def fixture(u):
    ix=np.repeat(np.arange(30),10)
    t=rng('t').normal(size=30)
    v=rng('v').normal(size=300)
    for size in (0,.2):
        beta,se=model(np.c_[v,ix+v+size*t[ix]*v],ix,t)
        require(abs(beta[-1]-size)<1e-7,'Interaction sign')
    return dict(centering=True,interaction=True)

def run(u,d):
    rows=[];ci={}
    def append(key,v,err,unit):
        rows.append([key,float(v),unit])
        ci[key]=[float(v-1.96*err),float(v+1.96*err)]
    if u=='PREEMPT-0056':
        layout=pre.layout('0056')
        rows,ci=pre.totals(layout[4],layout,True)
        return report('What falls follow three types of cue arrival in the other diary?',b.diary.di.SOURCE+' · 0056.',
            'Compare four elevated start items against three arriving cues after removing personal means. Subtract the mean fall without an arrival, using 2,000 draws of people. Mark small cells as excluded from contrasts.',
            rows,'No comfort item on this form. Same-report ratings cannot identify the cause of a change.',intervals=ci)
    if u=='ARROW-persist':
        t,paired=b.daily(b.diary_data())
        scores=b.traits.scores('0057').dropna()
        other=t.motivated.shift(-1)
        mask=paired.shift(-1,fill_value=False)
        ids=t[mask].groupby('id').size()
        ids=ids[ids>=10].index.intersection(scores.index)
        low=t.pleasant<t.groupby('id').pleasant.transform('mean')
        keep=mask&t.id.isin(ids)
        names,ix=np.unique(t.id[keep],return_inverse=True)
        require(len(names)>=80,'Undersupport')
        started=t.motivated-t.groupby('id').motivated.transform('mean')
        mat=np.c_[started,low.astype(float),started*low,other][keep]
        rows.extend([['Consecutive pairs',len(mat),'day pairs'],['Participants',len(names),'people']])
        for k,v in scores.loc[names].items():
            fit,se=model(mat,ix,((v-v.mean())/v.std()).to_numpy())
            append(k+' low pleasant additional carry',fit[-1],se[-1],'slope change per SD')
            # Reparameterize to retain covariance for the low-day slope.
            mat2=mat.copy()
            mat2[:,2]=mat[:,0]-mat[:,2]
            fit,se=model(mat2,ix,((v-v.mean())/v.std()).to_numpy())
            append(k+' carry on low days',fit[3],se[3],'slope change per SD')
        return report('Does motivation persist differently by trait after a less pleasant day?',b.diary.di.SOURCE+' · 0057.',
            'For people with at least ten consecutive-day pairs, define low as below personal mean pleasant. Center motivation within person. Regress next-day motivation on today’s, low, their product and interactions with one standardized trait at a time, person intercepts and person-clustered intervals.',
            rows,'The diary records a rating. Serial dependence and a short observation span can distort within-person slopes.',intervals=ci)
    require(u=='ARROW-lag-0056','Unit')
    scores=b.traits.scores('0056').dropna().iloc[:,0]
    f=b.ih.sequence('0056',['status_respected','int_success','int_proud','status_criticised','status_ignored','int_anxious'])
    f=f[f.interaction.eq(1)&f.id.isin(scores.index)].copy()
    f=f[f.groupby('id').id.transform('size')>=10].copy()
    f['created']=f.created_esm.map(b.ih.clock.clock.seconds)
    f['x0']=f.status_respected
    f['x2']=(f.status_criticised+f.status_ignored)/2
    f['y0']=(f.int_success+f.int_proud)/2
    f['y2']=f.int_anxious
    q=b.ih.paired(f,['created','answered','x0','x2','y0','y2'])
    q=q[q.b_created>q.a_answered].copy()
    q['gap']=np.log1p((q.b_created-q.a_answered)/60)
    for j in (2,0):
        mx,names,ix,z=lag.panel(q.sort_values('id'),j)
        v=scores.loc[names]
        require(len(v)>=11,'Small cell')
        fit,se=model(mx,ix,((v-v.mean())/v.std()).to_numpy())
        label=lag.NAMES[j]
        rows.extend([[label+' participants',len(names),'people'],[label+' pairs',len(ix),'pairs']])
        append(label+' base',fit[0],se[0],'slope')
        append(label+' Neuroticism',fit[4],se[4],'slope per SD')
    return report('Does Neuroticism accompany the lag from criticism and ignoring to anxiety in the other diary?',b.diary.di.SOURCE+' · 0056.',
        'Within-person adjacent same-day reports after ten interactions. Regress later feeling on earlier cue and feeling, current cue and log gap. Interact each with standardized Neuroticism. Person-clustered intervals. Show the available comparison separately.',
        rows,'The different questionnaire and missing comfort, exclusion and loneliness preclude the full common-shift comparison. No reading word.',intervals=ci)
