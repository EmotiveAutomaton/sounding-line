"""Workstation-only analysis after a checked calibration and historical roster.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 6.
Gates, null/alternative/direction: under the null, selected replies, shared
speakers and common budgets can produce false precision. Under the alternative,
reversing the roles or using a post-offer predictor can mask a true effect.
Check both directions with ordered fixtures and intact cluster resampling.
Verdict bands per arm, exhaustive: hold on broken support, missing evidence,
excess null calls, weak or decreasing recovery or replay disagreement.
A pass qualifies the named description alone. No protected vote changes.
"""
from . import week18_companion_queue as queue, week18_companion_sources as source
from . import week18_companion_replay as replay, week18_companion_bank as bank
from . import week18_disclosure as disclosure
from . import week18_specificity_repair as repair
from collections import defaultdict
from pathlib import Path
import json
import os
import re
import xml.etree.ElementTree as tree
from zipfile import ZipFile

import numpy as np

need = queue.need
w = queue.w
ID = '{http://nite.sourceforge.net/}id'


def reply(path,labels):
    links,_ = source.reverse(source.messages(path))
    entries = {}
    with ZipFile(path) as archive, archive.open('diplomacy-corpus/utterances.jsonl') as lines:
        for line in lines:
            item = json.loads(line)
            meta = item['meta']
            entries[item['root'],meta['absolute_message_index']] = meta
    for key,(i,j) in links.items():
        t = key[0]
        caller = entries[t,i]
        future = entries[t,j]
        # The new speaker is the original recipient. This is already their margin.
        yield key,t.partition('-')[0],(float(caller['game_score']),
                labels[caller['speaker_intention']],float(future['game_score_delta']))


def negotiation(path,labels):
    rows = w.b.load(path)
    selected,_ = repair.prefixes(rows)
    for d in rows:
        k = d['dialogue_id']
        if k not in selected:
            continue
        info = d['participant_info']
        pre = defaultdict(list)
        for t in d['chat_logs'][:selected[k]]:
            if t['text'].strip():
                pre[t['id']].append(source.specific(t['text']))
        for speaker in info:
            target, = [i for i in info if i!=speaker]
            a = float(np.mean(pre[speaker]))
            b = labels[info[speaker]['personality']['svo']]
            yield (k,speaker),k,(a,b,float(info[target]['outcomes']['points_scored']))


def proportion(xml,known):
    total = numerator = 0
    ids = set()
    for act in tree.fromstring(xml):
        need(act.tag=='dact' and act.get(ID) and act.get(ID) not in ids,'Act identity')
        ids.add(act.get(ID))
        codes = [x.get('href') for x in act if x.tag.endswith('}pointer') and x.get('role')=='da-aspect']
        if not codes:
            continue
        need(len(codes)==1,'Conflicting types')
        m = re.fullmatch(r'da-types\.xml#id\((ami_da_[0-9]+)\)',codes[0])
        need(m and m[1] in known,'Unknown act')
        numerator += m[1] in {'ami_da_5','ami_da_8','ami_da_11','ami_da_13'}
        total += 1
    need(total>0,'No typed acts')
    return numerator/total


def rooms(path):
    selected,groups,_ = source.rooms(path)
    with ZipFile(path) as f:
        known = {e.attrib[ID] for cat in tree.fromstring(f.read('ontologies/da-types.xml')) for e in cat}
        for room,mapping in selected.items():
            scores = {}
            for role,(_,seat) in mapping.items():
                xml = f.read(f'dialogueActs/{room}.{seat}.dialog-act.xml')
                scores[role] = proportion(xml,known)
            yield room,groups[room],scores['PM']-(scores['ME']+scores['ID']+scores['UI'])/3


def arrays(records):
    ordered = sorted(records,key=lambda r:r[0])
    need(len(ordered)>0 and len({row[0] for row in ordered})==len(ordered),'Duplicate or empty')
    group = {key:i for i,key in enumerate(sorted({x[1] for x in ordered}))}
    g = np.array([group[r[1]] for r in ordered])
    data = np.asarray([r[2] for r in ordered],float)
    need(np.isfinite(data).all(),'Unusable measurement')
    return [a for a,_,_ in ordered],g,data


def validation(examples,excluded,evaluation):
    # The two codes are independent decisions on a separate blinded validation sample.
    need(len(examples)>=100 and not set(excluded)&set(evaluation),'Training overlap or sample')
    people = set()
    pairs = np.zeros((2,2),int)
    counts = np.zeros((2,2),int)
    for person,text,a,b in examples:
        need(person in excluded and a in (0,1) and b in (0,1),'Validation identity')
        people.add(person)
        pairs[int(a),int(b)] += 1
        scored = source.specific(text)
        need(scored==source.other.specific(text),'Rubric replay')
        if a==b:
            counts[int(a),int(scored)] += 1
    need(len(people)>=100 and min(counts.sum(1))>=25,'Validation coverage')
    chance = np.dot(pairs.sum(0),pairs.sum(1))/pairs.sum()**2
    need(chance<1 and (pairs.trace()/pairs.sum()-chance)/(1-chance)>=.70 and
         min(counts.diagonal()/counts.sum(1))>=.80,'Unqualified rubric')


def pooled(people,universe,history,fit=None):
    need(history is not None,'Incomplete historical partition')
    people,universe = frozenset(people),frozenset(universe)
    history = tuple(frozenset(h) for h in history)
    with disclosure.support() as (base,independent,forms):
        if not disclosure.strict(universe,history,[people]):
            raise base.SealedFailure(12,'Unsafe joint partition')
        beta,lo,hi = (0.,0.,0.) if fit is None else (fit['beta'][-1],*fit['interval'])
        entry = independent.Entry(dict(n=len(people),estimate=beta,lower=lo,upper=hi),people)
        table = [(1,'summary',[entry])]
        out = forms.choose(dict(fine=[],coarse=[],summary=table),universe,history)
        again,_ = independent.decide(table,universe,history)
        if out!=again or len(out.get('summary',[]))!=1:
            raise base.SealedFailure(12,'Release readers disagree')
        return dict(entry.fields)


def population(name,path,mapping,labels):
    """Mapping must come from checked participant evidence, never role strings alone."""
    if name=='ROLES':
        keep,_,full = source.rooms(path)
        need(not labels and not mapping,'Use original AMI speakers')
        return {p for m in keep for p in full[m]},set.union(*full.values())
    groups = defaultdict(set)
    used = set()
    need(set(labels.values())=={-1,1},'Coding key')
    if name=='REPLY':
        selected,_ = source.reverse(source.messages(path))
        for thread,a,b,year in selected:
            used.update([a,b])
        for _,a,b,_,_ in source.messages(path):
            for key in (a,b):
                groups[mapping[key]].add(key.rpartition('-')[2])
        need(len(mapping)==len(groups),'Unresolved repeated game seats')
    else:
        data = w.b.load(path)
        selected,_ = repair.prefixes(data)
        for d in data:
            key = d['dialogue_id']
            for seat in d['participant_info']:
                p = (key,seat)
                groups[mapping[p]].add(key)
                if key in selected:
                    used.add(p)
        need(len(mapping)==2*len(data) and len(mapping)==len(groups),'Repeated worker requires regrouping')
    need(all(len(s)==1 and person for person,s in groups.items()),'Cluster change requires calibration')
    return {mapping[i] for i in used},set(groups)


def estimates(name,path,labels,sizes,key):
    streams = {'REPLY':lambda:reply(path,labels),'SPECIFICITY':lambda:negotiation(path,labels),
               'ROLES':lambda:rooms(path)}
    rows,group,data = arrays(streams[name]())
    rebuilt,labels2,values = arrays(replay.run(name,path,labels))
    need(rows==rebuilt and np.array_equal(group,labels2) and sorted(np.bincount(group))==sizes
         and values.shape==data.shape and np.max(np.abs(data-values))<1.e-8,'Grouping or raw values')
    left = bank.fit(data,group,key)
    right = source.other.refit(values,labels2,key)
    source.other.compare(left,right)
    return left


def cleared(card,key):
    card.reconcile(key)
    need(w.read(card.out/'STRUCTURE.json')['summary']['calibrated'] is True,'Calibration hold')
    layout = w.read(card.out/'BIND.json')
    if card.attempt=='SPECIFICITY':
        need(card.name==repair.NAME,'Require the zero-safe review')
        rebuilt = repair.fixed_bind()
    else:
        rebuilt = source.bind(card.attempt)
    need(layout==rebuilt,'Support changed')
    return layout


def run(card,key,job,evidence):
    """Called in a subsequently reviewed W child. Returns only the pooled fields in memory."""
    need(os.name=='nt' and __debug__ and w.q.width()==5,'Workstation')
    w.check_stop()
    record = w.read(job/'START.json')
    need(record['threads']==1 and record['family']=='W18' and
         record['card']==card.unit+'-analysis-bind' and w.is_same_live_process(record['native'])
         and any(w.read(p)['native']==record['native'] and w.read(p)['attempt_root']==str(job)
                 for p in w.q.R.lease_paths()),'Unmeasured job')
    review = w.read(job.parent/'REVIEW.json')
    need(record['review']==w.filehash(job.parent/'REVIEW.json') and review['calibration']==key
         and review['readers']==reader_pins() and review['history_complete'] is True
         and review['evidence']==w.filehash(evidence),'Review or history')
    layout = cleared(card,key)
    name = card.attempt
    path = source.checked(name)
    inputs = w.read(evidence)
    need(inputs['unit']==card.unit and inputs['source']==w.filehash(path) and
         inputs['history_complete'] is True and inputs['source_evidence'],'Historical support')
    mapping = {(tuple(k) if isinstance(k,list) else k):p for k,p in inputs['seats']}
    need(len(mapping)==len(inputs['seats']),'Conflicting seats')
    labels = inputs['labels']
    people,universe = population(name,path,mapping,labels)
    if name=='SPECIFICITY':
        need(inputs['independent_blinded'] is True,'Validation design')
        validation(inputs['examples'],inputs['excluded'],people)
    history = inputs['history']
    pooled(people,universe,history)
    value = estimates(name,path,labels,layout['sizes'],bank.seed(name,0,0,'human'))
    card.verify(key)
    need(w.filehash(path)==inputs['source'] and w.filehash(evidence)==review['evidence'] and
         reader_pins()==review['readers'],'Inputs changed')
    return pooled(people,universe,history,value)


def reader_pins():
    return {Path(f).name:w.filehash(Path(f)) for f in (
        __file__,replay.__file__,source.__file__,source.other.__file__,bank.__file__,
        disclosure.__file__,queue.__file__,queue.FORMS,repair.__file__)}
