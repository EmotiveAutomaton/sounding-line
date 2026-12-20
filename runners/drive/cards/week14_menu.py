"""Logged menu choices within session.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a redundant history cannot
improve expected log loss at the conditional optimum. Under the alternative
useful information can lower held loss.
Failure direction: exposing future turns makes loss too low and the gain too high.
Require a strict cutoff to exclude decisions unavailable at opening.
Verdict bands per arm, exhaustive: stop on failed joins, count unsupported
traces only and describe covered contrasts without a decision.
"""
from pathlib import Path
from collections import defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from . import week14_writing as base
from .week14 import DESIGN, REPO, read, require, report, rng
from .week14_common import interval, means

ACTIONS = ('accept','edit','dismiss','ignore')


def inputs(u):
    return {**base.inputs(u), Path(base.__file__):None, DESIGN/'SUNDAY.md':None,
            REPO/'tools/week14_sunday.py':None, REPO/'tools/week14_reserve.py':None}


def history(past, opening):
    available = sorted((r['resolved_at'], j, ACTIONS.index(r['handling']))
                       for j,r in enumerate(past) if r['resolved_at'] < opening)
    codes = [x[2] for x in available]
    return [codes.count(i) for i in range(4)] + [int(bool(codes) and codes[-1]==i) for i in range(4)]


def triple(a,b,c):
    if not (a['resolved_at'] < b['open_at'] and b['resolved_at'] < c['open_at']):
        return None
    x,y,z = (r['handling'] in ACTIONS[:2] for r in (a,b,c))
    if x == y:
        return None
    match = len({(len(r['menu']), len(r['document'])//500) for r in (a,b,c)}) == 1
    return int(x), int(x==z), match


def visible(r, j):
    options = r['menu']
    return [j, len(r['document']), len(options), sum(map(len,options)),
            sum(ch in '.,?!' for text in options for ch in text)]


def fixture(u):
    a,b,c = [dict(handling=k, open_at=2*j, resolved_at=2*j+1, document='d', menu=['a'])
             for j,k in enumerate(('edit','dismiss','accept'))]
    require(triple(a,b,c)==(1,1,True) and triple(a,b,dict(c,handling='ignore'))==(1,0,True),'Reversal')
    require(triple(a,dict(b,resolved_at=4),c) is None and triple(a,dict(b,handling='edit'),c) is None,'Leak')
    require(history([a,b,c],3)==history([a,dict(b,handling='edit')],3) and not any(history([],0)),'Clock')
    require(visible(a,0)==visible(dict(a,handling='ignore',inserted='future'),0),'Suffix')
    return dict(aligned=True, strict_cutoff=True, alternatives=4)


def losses(x,y,people,seed):
    _, idx = np.unique(people,return_inverse=True)
    fold = (rng(seed).permutation(idx.max()+1)%5)[idx]
    ll = np.full((len(y),3), np.nan)
    for k in range(5):
        tr = fold!=k
        te = ~tr
        prior = (np.bincount(y[tr], minlength=4)+1)/(tr.sum()+4)
        ll[te,0] = -np.log(prior[y[te]])
        for col, width in enumerate((5,13),1):
            scale = StandardScaler().fit(x[tr,:width])
            m = LogisticRegression(max_iter=1500).fit(scale.transform(x[tr,:width]),y[tr])
            require(list(m.classes_)==list(range(4)) and max(m.n_iter_)<1500,'Fold support')
            ll[te,col] = -m.predict_log_proba(scale.transform(x[te,:width]))[np.arange(te.sum()),y[te]]
    require(np.isfinite(ll).all(),'Unscored')
    return np.column_stack([means(vec,people) for vec in ll.T])


def run(u,d):
    cw = base.parent.cw
    audit = cw.selection.load(cw.inputs())
    sessions = read(cw.inputs()['sessions'])
    seen = set()
    groups = defaultdict(lambda:defaultdict(list))
    x,y,people = [],[],[]
    for s in sessions:
        past = []
        for j,r in enumerate(s['rows']):
            require(r['key'] not in seen and r['writer']==s['writer'] and r['session']==s['session'],'Identity')
            seen.add(r['key'])
            require(len(audit.join(r)['canonical_positions'])==int(r['handling'] in ACTIONS[:2]),'Join')
            require(not past or r['ordinal']>past[-1]['ordinal'],'Menu order')
            x.append(visible(r,j)+history(past,r['open_at']))
            y.append(ACTIONS.index(r['handling']))
            people.append(s['writer'])
            if j>=2:
                t = triple(past[-2],past[-1],r)
                if t is not None:
                    uptake,ret,matched = t
                    for k in (['All','Uptake first' if uptake else 'No uptake first']+(['Matched'] if matched else [])):
                        groups[k][s['writer']].append(ret)
            past.append(r)
    require(len(seen)==16855 and len(set(people))==61,'Panel')
    rows = [['Writers',len(set(people)),'writers'],['Menus',len(seen),'menus'],['Sessions',len(sessions),'sessions']]
    limits = 'Menu handling only. Earlier actions can reflect task or menu changes. No manual effort, persistence of text, semantic endorsement or causal effect.'
    if u=='OVERLAY-writing-return':
        sizes, cis = {}, {}
        for k in ('All','Uptake first','No uptake first','Matched'):
            v = groups[k]
            label = k+' return'
            rows.extend([[k+' triples', sum(map(len,v.values())), 'triples'], [k+' writers',len(v),'writers']])
            if len(v)>=11:
                panel = [float(np.mean(z)) for z in v.values()]
                rows.append([label,float(np.mean(panel)),'writer mean fraction'])
                sizes[label] = len(panel)
                cis[label] = interval(panel,u+k)
        return report('After changing how they handle a suggestion, how often do writers return to the first action?',
            'CoAuthor canonical projection. Three consecutive menus in a session with successive resolutions strictly before the following openings.',
            'Combine unchanged and edited insertions as uptake. Require opposite first and second actions. Compare both directions and match menu size and 500-character draft bands. Average within writer. Resample writers 2,000 times.',
            rows, limits, sizes=sizes, intervals=cis)
    require(u=='SPOTLIGHT-writing-history','Scope')
    x,y = np.asarray(x), np.asarray(y)
    first, second = [losses(x,y,people,u+str(i)) for i in (1,2)]
    label = 'Resolved history gain'
    gain = first[:,1]-first[:,2]
    rows.extend([[label,float(gain.mean()),'nats per menu'],
                 ['Second split gain',float((second[:,1]-second[:,2]).mean()),'nats per menu'],
                 ['Cold starts',int((x[:,5:9].sum(1)==0).sum()),'menus']])
    for i,k in enumerate(('Training prior','Visible menu','With history')):
        rows.append([k+' loss',float(first[:,i].mean()),'nats per menu'])
    return report('Does strictly earlier handling help predict a new menu decision for a held writer?',
        'CoAuthor canonical menus. Retain unchanged uptake, editing, dismissal and ignore as four distinct outcomes, including cold starts.',
        'Compare a smoothed prior, an opening-only multinomial logit with position, draft length, menu size, lengths and punctuation, then add earlier resolution counts and last resolution. Train preprocessing within five writer folds. Repeat the split once. Bootstrap 2,000 writer means on the first split.',
        rows, limits+' The interval describes a fitted panel. The sequential histories cannot be freely exchanged.',
        sizes={label:len(gain)}, intervals={label:interval(gain,u)})
