"""LGH9. Reproduce acoustic profiles and describe at most two moments per group.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null a
repeated meeting cannot supply two examples for a component. Under the
alternative two eligible meetings supply the top member from each in rank
order. The failure direction is exposing speaker labels or recording keys.
Verdict bands, exhaustive: a component has two, one or zero example moments.
The table and examples are descriptive.
"""
from collections import defaultdict
from pathlib import Path
import numpy as np

from . import week8_lgh6 as prior
from runners.stage14.common import read, freeze, filehash, atomic, now

CORPORA={'LGH9-ICSI-profile-moments':'ICSI','LGH9-AMI-profile-moments':'AMI'}
CORPORA.update({'LGH9-ICSI-profile-moments-numeric1':'ICSI',
                'LGH9-AMI-profile-moments-numeric1':'AMI'})
FIELDS={'minute','previous_floor','laugher_held_floor','annotated_seconds','bursts','voiced_share',
        'joiners','join_delays_ms','speech_overlap','full_followup'}


def design(unit):
    corpus=CORPORA[unit]
    spec=prior.design('LGH6-'+corpus+'-prejoin-DN')
    spec.update(cap=29000 if unit=='LGH9-ICSI-profile-moments-numeric1' else 30000)
    spec['inputs']=[*spec['inputs'],Path(prior.__file__),prior.gear.ADDENDUM]
    return spec


def description(event,features,speech,marks,end):
    if not np.isfinite(np.asarray(features, dtype=float)).all():
        return None
    a,b=event['start'],event['end']
    floor=defaultdict(list)
    overlaps=False
    for u in speech:
        start,stop=u['start'],u['end']
        if min(b,stop)>max(a,start):overlaps=True
        interval=max(start,a-10),min(stop,a)
        if interval[1]>interval[0]:floor[u['speaker']].append(interval)
    totals={p:sum(y-x for x,y in prior.icsi.union(spans)) for p,spans in floor.items()}
    if totals:
        high=max(totals.values())
        top=[p for p,t in totals.items() if np.isclose(t,high,rtol=0,atol=1e-9)]
    else:top=[]
    who='none' if not top else 'shared' if len(top)>1 else 'A' if top[0]==event['speaker'] else 'B'
    delays={}
    for mark in marks:
        other=mark['speaker']
        start=mark['start']
        if other!=event['speaker'] and a<=start<=a+3:
            delays[other]=min(delays.get(other,float('inf')),start-a)
    return dict(minute=round(a/60,3),previous_floor=who,
                laugher_held_floor=None if who=='shared' else who=='A',
                annotated_seconds=round(b-a,4),bursts=int(features[1]),voiced_share=round(float(features[2]),5),
                joiners=len(delays),join_delays_ms=sorted(round(v*1000) for v in delays.values()),
                speech_overlap=bool(overlaps),full_followup=bool(a+3<=end))


def select(indices,probability,rooms):
    found=set()
    output=[]
    for i in sorted(indices,key=lambda i:(-probability[i],i)):
        if rooms[i] not in found:
            found.add(rooms[i]);output.append(i)
            if len(output)==2:break
    return output


def fixture():
    marks=[dict(speaker=s,start=t,end=t+.4) for s,t in [('x',12),('y',12.13),('y',12.24),('z',14)]]
    speech=[dict(speaker='y',start=5.,end=9.),dict(speaker='x',start=10.,end=12.2)]
    d=description(marks[0],np.array([.4,2,.5,0,0,0]),speech,marks,21.)
    assert set(d)==FIELDS and d['previous_floor']=='B' and d['speech_overlap']
    assert d['join_delays_ms']==[130,2000] and d['joiners']==2
    assert description(marks[0],[.4,2,.5,None,0,0],speech,marks,21.) is None
    assert select([0,1,2],[.8,.99,.9],['same','same','other'])==[1,2]
    return dict(top_distinct_meetings=True,anonymous_schema=True,joiners_counted_once=True,
                undefined_feature_no_example=True)


def run(unit,d,mode):
    corpus=CORPORA[unit]
    _,info,archive,old,total,_=prior.inputs('LGH6-'+corpus+'-prejoin-DN')
    root=Path(read(prior.ROOT/'.agent-state/data_collection_root.json')['root'])
    inventory=info['inventory' if corpus=='ICSI' else 'files']
    expected=read(old.parent/(old.name+'_SUMMARY.json'))
    all_features=[];facts=[];moments=[]
    for k,(meeting,files,marks,speech,ref) in enumerate(prior.meetings(corpus,archive,inventory),1):
        features={};ends=[]
        for p,key in files.items():
            pin=inventory[key]
            if corpus=='ICSI':
                wave,hz=prior.icsi.decode_sphere(root/'open/icsi-close-talk/raw'/key,pin,prior.HIST/'icsi-decoder/sph2pipe.exe')
            else:
                wave,hz=prior.read_headset(root/'open'/pin['edition']/'raw'/key,pin)
            ends.append(len(wave)/hz)
            ix=[i for i,m in enumerate(marks) if m['speaker']==p]
            values=prior.icsi.channel_features(wave,hz,ref.get(p,[]),[marks[i] for i in ix])
            for i,row in zip(ix,values,strict=True):
                if row is not None:features[i]=[row[name] for name in prior.prev.FEATURES]
        metadata=prior.prev.heldout_facts(meeting,speech,marks,0.,min(ends),{})
        for i in sorted(features):
            v=features[i]
            all_features.append(v);facts.append(metadata[i])
            # Features that cannot enter the mixture have no candidate description.
            moments.append(description(marks[i],v,speech,marks,min(ends)))
        atomic(d/(mode+'_COVERAGE.json'),dict(meetings=k,expected=total,at=now()))
    if k!=total:raise ValueError('Meeting roster differs')
    x=np.asarray(all_features,float)
    test,_,_=prior.prior_membership(x,facts,old,expected)
    good=np.flatnonzero(np.isfinite(x).all(1))
    train,again=np.array_split(np.random.default_rng(2026112205).permutation(good),2)
    if not np.array_equal(again,test):raise ValueError('Held-out split differs')
    z=(x-x[train].mean(0))/x[train].std(0)
    mixture=prior.prev.mixture(z[train])
    pr=mixture.predict_proba(z[test])
    groups=pr.argmax(1)
    participants=[facts[i]['speaker'] for i in test]
    meetings=[facts[i]['conversation'] for i in test]
    output=[]
    for j in range(pr.shape[1]):
        subset=np.flatnonzero(groups==j)
        examples=select(subset,pr[:,j],meetings)
        profile=dict(zip(prior.prev.FEATURES,np.mean(x[test[subset]],0).tolist())) if len(subset) else {}
        output.append(dict(component=j+1,share=len(subset)/len(test),laughs=len(subset),
                      speakers=len({participants[i] for i in subset}),profile=profile,
                      moments=[moments[test[i]] for i in examples]))
    freeze(d/(mode+'_SUMMARY.json'),dict(corpus=corpus,meetings=total,heldout_laughs=len(test),groups=output))


def check(unit,d):
    result=prior.check(unit,d)
    for row in read(d/'execute_SUMMARY.json')['groups']:
        if len(row['moments'])>2 or any(set(m)!=FIELDS or m['previous_floor'] not in ('none','shared','A','B')
                                        for m in row['moments']):
            raise ValueError('Moment release differs from DR')
    return result
