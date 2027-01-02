"""Independent reconstruction for the Week 18 three-scope supplement.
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
from collections import Counter,defaultdict
import json
import re
import xml.etree.ElementTree as tree
from zipfile import ZipFile


def directed(messages):
    by_key = defaultdict(list)
    sent = {}
    seen = set()
    for t,a,b,y,i in messages:
        g = t.partition('-')[0]
        if (g,i) in seen:
            raise ValueError('Nonunique clock')
        seen.add((g,i))
        by_key[t,a,b,y].append(i)
        sent[g,a,y] = min(i,sent.get((g,a,y),i))
    matches = {}
    for (t,b,a,y),incoming in by_key.items():
        old = (t,a,b,y-1)
        if old in by_key:
            source = sorted(by_key[old])[-1]
            if sent[t.partition('-')[0],b,y]>source:
                matches[old] = source,sorted(incoming)[0]
    misses = Counter()
    for k,entries in by_key.items():
        if k in matches:
            continue
        t,_,b,y = k
        first = sent.get((t.partition('-')[0],b,y+1))
        misses['absent' if first is None else 'ambiguous' if first<=max(entries) else 'other'] += 1
    return matches,dict(misses)


def reply(path):
    with ZipFile(path) as arc:
        lines = arc.read('diplomacy-corpus/utterances.jsonl').splitlines()
    def fields(r):
        m = r['meta']
        return r['root'],r['speaker'],m['receiver'],int(m['year']),m['absolute_message_index']
    return directed(fields(json.loads(s)) for s in reversed(lines))


def negotiations(path):
    out,skips = {},Counter()
    for d in json.loads(path.read_bytes()):
        talk = d['chat_logs']
        boundary = next((j for j,t in enumerate(talk) if t['text'].strip() in
                         ('Accept-Deal','Walk-Away','Reject-Deal','Submit-Deal')),None)
        if boundary is None:
            skips['absent'] += 1
        elif all(any(z['text'].strip() and z['id']==seat for z in talk[:boundary])
                 for seat in d['participant_info']):
            out[d['dialogue_id']] = boundary
        else:
            skips['limited'] += 1
    return out,dict(skips)


def specific(text):
    for sentence in re.split(r'[;.!?\n]',text.lower()):
        tokens = re.findall(r"\w+(?:['’]\w+)?",sentence)
        if any(t.replace("'",'').replace('’','') in
               ('no','not','never','dont','doesnt','wont','didnt') for t in tokens):
            continue
        divider = next((i for i,t in enumerate(tokens) if t in ('since','because') or
                        tokens[i:i+2]==['so','that']),None)
        if divider is None:
            continue
        before = set(tokens[:divider])
        phrases = {' '.join(tokens[i:i+2]) for i in range(divider-1)}
        if not before & {'water','firewood','food'}:
            continue
        if not (before & {'need','needs','needed','require','required','requires'}
                or phrases & {'short of','must have','out of'}
                or ' running low on ' in ' '+' '.join(tokens[:divider])+' '):
            continue
        if any(t.isdecimal() or t.startswith(('allerg','cook','heat')) or t in
               'one two three four baby babies children child kid kids family sick medicine health shelter freezing cold'.split()
               for t in tokens[divider+1:]):
            return True
    return False


def roles(path):
    with ZipFile(path) as f:
        meetings = tree.fromstring(f.read('corpusResources/meetings.xml'))
    teams,selected = {},{}
    for m in meetings:
        k = m.attrib['observation']
        teams[k] = {p.attrib['global_name'].strip() for p in m}
        if sorted(p.get('role','') for p in m)==['ID','ME','PM','UI']:
            selected[k] = {p.attrib['role']:(p.attrib['global_name'].strip(),p.attrib['nxt_agent']) for p in m}
    # Independent component propagation across all pairs including excluded meetings.
    comp = {i:i for i in teams}
    for left in teams:
        for right in teams:
            if left<right and teams[left] & teams[right]:
                old,new = sorted((comp[left],comp[right]),reverse=True)
                comp = {x:new if c==old else c for x,c in comp.items()}
    return selected,comp,teams


def volumes(path,cutoffs):
    numbers = []
    for d in json.loads(path.read_bytes()):
        if d['dialogue_id'] in cutoffs:
            turns = d['chat_logs'][:cutoffs[d['dialogue_id']]]
            grouped = Counter(t['id'] for t in turns if t['text'].strip())
            numbers.extend([grouped['mturk_agent_1'],grouped['mturk_agent_2']])
    return numbers


def refit(data,labels,key,reps=2000):
    """Direct least squares on reconstructed cluster samples, no sufficient statistics."""
    import numpy as np
    labels = np.asarray(labels)
    sets = [np.where(labels==u)[0] for u in np.unique(labels)]
    if data.ndim==1:
        def estimate(rows):
            return [float(np.average(data[rows]))]
    else:
        centered = data-data.mean(axis=0)
        a,b,y = (centered/np.sqrt(np.average(centered**2,axis=0))).T
        x = np.stack([np.ones_like(a),a,b,.25*(a+b)*(a+b),a*b],axis=-1)
        def estimate(rows):
            beta,_,rank,_ = np.linalg.lstsq(x[rows],y[rows],rcond=None)
            if rank!=5:
                raise ValueError('Unidentified predictor')
            return beta.tolist()
    point = estimate(np.arange(len(labels)))
    generator = np.random.default_rng(key)
    draws = []
    for _ in range(reps):
        idx = generator.integers(0,len(sets),size=len(sets))
        draws.append(estimate(np.concatenate([sets[j] for j in idx]))[-1])
    if not np.isfinite(draws).all() or np.ptp(draws)<=1.e-12:
        raise ValueError('Unusable bootstrap')
    lo,hi = np.percentile(draws,[2.5,97.5]).tolist()
    call = lo>0 and (len(point)==1 or (point[1]+point[-1]>0 and point[1]-point[-1]<0))
    return dict(beta=point,interval=[lo,hi],call=bool(call),replicates=reps)


def compare(left,right):
    import numpy as np
    for k in ['beta','interval']:
        if len(left[k])!=len(right[k]) or not np.all(np.abs(np.subtract(left[k],right[k]))<1.e-8):
            raise ValueError('Rebuild disagreement')
    for k in ['replicates','call']:
        if left[k]!=right[k]:
            raise ValueError('Decision disagreement')
