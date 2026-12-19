"""CPU comparison of rendered histories at the original four-way decision.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null unchanged text must
give identical probabilities. Under the alternative changed retrieval
weights can change a prediction. The failure direction is false positive
advantage from a displaced option, donor or label. Require identical
menus, an original history match and label-order equivariance.
Verdict bands per arm, exhaustive: incorrect alignment voids that row,
insufficient support gives coverage only and a valid score is an exposed
description. None can replace an earlier language model's benchmark.
"""
import numpy as np
from pathlib import Path
from collections import Counter
from . import week12_cw as cw,week13_stats as st
from .week13 import report,require,digest,read

def inputs(u):
    d=cw.design('CW-bind')
    return {**{p:d['expected'].get(str(p)) for p in d['inputs']},
            Path(st.__file__):None,Path(cw.__file__):None,cw.D/'EVALUATOR.json':None}

def features(s):
    t=' '+s.lower()+' '
    return Counter(t[i:i+3] for i in range(len(t)-2))

def similarity(a,b):
    return sum((a&b).values())/max(1,sum((a|b).values()))

def rank(target,history,actions):
    votes=Counter()
    context=features(target['draft_end'][-200:])
    menu=features(' '.join(sorted(target['menu'])))
    for row in history:
        cue=features(row['draft_end'])
        insertion=features(row.get('inserted',''))
        weight=1+similarity(context,cue)+2*similarity(menu,insertion)
        votes[row['decision']]+=weight
    return {k:(1+votes[k])/(len(actions)+sum(votes.values())) for k in actions}

def fixture(u):
    a=list(cw.data.ACTIONS)
    x=dict(draft_end='garden',menu=['oak','elm'])
    h=[dict(draft_end='garden',inserted='elm',decision=a[0])]
    y=rank(x,h,a)
    require(y==rank(x,h,a[::-1]) and y[a[0]]>y[a[1]],'Label effect')
    require(rank(x,[],a)==dict.fromkeys(a,1/len(a)),'Common reference')
    require(y==rank(dict(x,menu=x['menu'][::-1]),h,a),'Menu order effect')
    return dict(actions=len(a),renderer=cw.fixture(),invariance=True)

def run(u,d):
    audit=cw.selection.load(cw.inputs())
    sessions=read(cw.inputs()['sessions'])
    positions={};lookup={}
    for session in sessions:
        for j,r in enumerate(session['rows']):
            proof=audit.join(r)
            ix=proof['canonical_positions']
            require(len(ix)==int(r['handling'] in ('accept','edit')),'Target alignment')
            positions[r['key']]=ix[0] if ix else None
            lookup[r['key']]=(session['rows'],j)
    require(len(lookup)==16855,'Incomplete writer audit')
    train=read(cw.D/'TRAINING.json')
    requests=read(cw.D/'READER.json')
    evaluator={x['key']:x for x in read(cw.D/'EVALUATOR.json')}
    arms=['H0','H1','H2','H3']
    actions=list(cw.data.ACTIONS)
    rows=[];ivs={};sizes={}
    for pilot in (True,False):
        scores={};changed=Counter()
        for r in requests:
            a=r['arm'];key=r['target']
            if r['pilot']!=pilot or a not in arms:continue
            target=r['public']['common']
            e=evaluator[key]
            require(e['menu']==target['menu'] and e['writer']==r['writer'] and e['pilot']==pilot,'Target mismatch')
            seq,j=lookup[key]
            past=[] if a=='H0' else ([x for x in seq[:j] if x['resolved_at']<=seq[j]['open_at']][-16:][::-1]
                                     if a=='H1' else train[r['writer']][a.lower()])
            original=cw.data.render_history(past)
            require(r['public']['history']==original,'Original rendering changed')
            corrected=cw.corrected(past,positions)
            changed[a]+=int(corrected!=original)
            for name,history in [('archive',original),('canonical',corrected)]:
                probs=rank(target,history,actions)
                require(probs==rank(target,history,actions[::-1]),'Label permutation')
                scores.setdefault((a,name),{})[key]=-np.log(probs[e['handling']])
        targets=sorted(scores[('H0','canonical')])
        require(len(targets)==(12 if pilot else 234) and all(sorted(s)==targets for s in scores.values()),'Coverage')
        if pilot:
            rows.append(['excluded pilot',len(targets),'targets'])
            continue
        require([changed[a] for a in arms]==[0,10,50,103],'Changed target count')
        writers=np.array([evaluator[k]['writer'] for k in targets])
        def score(a,v):return np.array([scores[(a,v)][k] for k in targets])
        for arm in arms:
            b=score(arm,'canonical')
            rows.append([arm+' canonical loss',float(st.means(b,writers).mean()),'nats per decision'])
            rows.append([arm+' changed',changed[arm],'of 234 prompts'])
            for name,baseline in [('archive',score(arm,'archive')),('H0',score('H0','canonical'))]:
                delta=st.means(baseline-b,writers)
                label=arm+' gain over '+name
                rows.append([label,float(delta.mean()),'nats per decision'])
                ivs[label]=st.interval(delta,label);sizes[label]=len(delta)
    return report('Does correcting the inserted option change a local history forecast?',
        f'CoAuthor. Four-way handling prediction for 234 targets from {len(np.unique(writers))} writers. Twelve excluded pilot targets.',
        'Keep each archived menu, donor and renderer. Apply the same add-one action-frequency ranker in every arm, weighting earlier decisions by character-trigram overlap with the draft and available menu. H0 is the uniform prior. Bootstrap mean loss differences over writers 2,000 times.',
        rows,'This is a CPU retrieval comparator. No frontier or substitute language model ran. Reusing inspected targets cannot confirm a mechanism.',
        headline='H2 gain over archive',sizes=sizes,intervals=ivs,sample_hash=digest(targets),rival='original reconstruction under the same ranker')
