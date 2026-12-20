"""Clock-safe CoAuthor opportunities.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null random lexical boundaries
have equal expected overlap. Under the alternative word overlap drops after a pause.
Failure direction: counting punctuation as a word in the paused windows
would bias lexical overlap downwards. A false positive could also come
from mixing inserted and typed text. The direction of that bias depends
on the source of the inserted passage. Exclude both routes before matching.
Verdict bands per arm, exhaustive: reject broken source pins and synthetic
failures, count unsupported contrasts only, otherwise describe without a verdict.
"""
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json
import math
import numpy as np
from .week14 import DESIGN, REPO, RAW, read, require, report, filehash, rng
from .week14_common import interval
from . import week14_menu as menu, timing_text

P6 = RAW.parent/'drive-wave-20261017-w1/P6-recovery'
INDEX = P6/'output/P6_INDEX.json'
INDEX_SHA = '49a0d0850f11ee2376fcbe51dba4d5ef3b1317471ba594d4a3426272cf4bb991'


def inputs(u):
    p = {DESIGN/'SPANS.md':None, Path(menu.__file__):None,
         REPO/'tools/week14_spans.py':None, REPO/'tools/week14_reserve.py':None,
         REPO/'tools/week14_sunday.py':None, REPO/'tools/week14_revisions.py':None}
    if u=='OVERLAY-writing-spaced':
        p.update(menu.inputs(u))
    else:
        p.update({INDEX:INDEX_SHA, P6/'COMPLETE.json':'99ac1069cd7da9e1495e38e677c976e6ce33ba22df6af5b69bc4e1e3ae1ed6e2',
                  Path(timing_text.__file__):None, Path(menu.base.__file__):None})
    return p


def spaced(rows, start, end):
    prev = -float('inf')
    for r in rows:
        require(r[start]<=r[end], 'Backward time')
        if prev<r[start]:
            yield r
            prev = r[end]


def run_menus(u):
    cw = menu.base.parent.cw
    audit = cw.selection.load(cw.inputs())
    sessions = read(cw.inputs()['sessions'])
    writers = defaultdict(list)
    groups = defaultdict(lambda:defaultdict(list))
    totals = Counter()
    keys = set()

    def record(rows, who, name):
        totals[name] += len(rows)
        for a,b,c in zip(rows,rows[1:],rows[2:]):
            triple = menu.triple(a,b,c)
            if triple is not None:
                _,ret,matched = triple
                groups[name][who].append(ret)
                if matched:
                    groups[name+' matched'][who].append(ret)

    for s in sessions:
        seq = s['rows']
        require(seq and all(a['open_at']<=b['open_at'] for a,b in zip(seq,seq[1:])), 'Unordered menus')
        for r in seq:
            require(r['key'] not in keys and r['writer']==s['writer'] and r['session']==s['session'], 'Identity')
            keys.add(r['key'])
            require(len(audit.join(r)['canonical_positions'])==int(r['handling'] in menu.ACTIONS[:2]), 'Selection')
        record(list(spaced(seq,'open_at','resolved_at')),s['writer'],'Within')
        writers[s['writer']].append(s)
    require(len(keys)==16855 and len(writers)==61, 'Census')
    for who, seq in writers.items():
        counts = Counter(s['timestamp'] for s in seq)
        ordered = sorted([s for s in seq if counts[s['timestamp']]==1],key=lambda s:s['timestamp'])
        firsts = [s['rows'][0] for s in spaced(ordered,'timestamp','end_at')]
        record(firsts,who,'Across')
    rows = [['Original menus',len(keys),'menus'],['Spaced menus',totals['Within'],'menus'],
            ['Bypassed menus',len(keys)-totals['Within'],'menus'],['Distinct session openings',totals['Across'],'sessions']]
    cis,sizes = {},{}
    for name in ('Within','Within matched','Across','Across matched'):
        obs = groups[name]
        rows.extend([[name+' writers',len(obs),'writers'],[name+' eligible',sum(map(len,obs.values())),'triples']])
        if len(obs)>=11:
            values = [float(np.mean(v)) for v in obs.values()]
            key = name+' return'
            rows.append([key,float(np.mean(values)),'fraction'])
            cis[key] = interval(values,u+name)
            sizes[key] = len(values)
    return report('Does the earlier action recur when tied menu openings are skipped?',
        'CoAuthor canonical options. Use each writer separately and audit selection against original positions.',
        'After each retained menu take the first opening strictly after resolution. Separately take first menus from distinct nonoverlapping sessions with unique start times. Compare uptake with non-uptake following a reversal, then match menu count and draft length band. Bootstrap 2,000 writer means.',
        rows,'Exploratory response to sparse consecutive triples. Prompts and menu content can change. This is neither manual effort nor a comparison of enduring preferences.',
        sizes=sizes,intervals=cis)


def metric(tokens):
    left,right = Counter(tokens[:5]),Counter(tokens[5:])
    dot = sum(v*right[k] for k,v in left.items())
    norm = math.sqrt(sum(v*v for v in left.values())*sum(v*v for v in right.values()))
    entropy = -sum((v/10)*math.log(v/10) for v in (left+right).values())
    return dot/norm, entropy


def valid(r):
    return (r['is_word'] and not r['revised'] and r['all_single_character_deltas']
            and r['pause_seconds'] is not None and r['pause_seconds']>=0)


def pairs(words):
    if not words:
        return [], []
    start = min(r['seconds'] for r in words)
    span = max(1e-8,max(r['seconds'] for r in words)-start)
    real, pseudo = [], []
    chain = []
    for i,r in enumerate(words):
        if not valid(r):
            chain.clear()
            continue
        if chain and (r['previous_typed_token_index']!=chain[-1]['index'] or r['seconds']<chain[-1]['seconds']):
            chain.clear()
        chain.append(r)
        if len(chain)<10:
            continue
        chain = chain[-10:]
        if any(v['pause_seconds']>2 for j,v in enumerate(chain) if j not in (0,5)):
            continue
        m = chain[5]
        group = ((i-4)*3//len(words), min(2,int(3*(m['seconds']-start)/span)),bool(m['sentence_start']))
        dest = real if m['pause_seconds']>2 else pseudo
        dest.append((i,group,metric([v['token'] for v in chain])))
    return real,pseudo


def fixture(u):
    require(metric(['a']*10)==(1,0) and metric(['a']*5+['b']*5)[0]==0,'Lexical contrast')
    sample = [dict(index=i,previous_typed_token_index=i-1,seconds=i,token='one',is_word=True,revised=False,
                   all_single_character_deltas=True,pause_seconds=3 if i==5 else 1,sentence_start=False) for i in range(10)]
    require(len(pairs(sample)[0])==1,'True pause')
    for field,value in [('is_word',False),('all_single_character_deltas',False),('revised',True),('previous_typed_token_index',-1)]:
        changed = sample[:]
        changed[5] = dict(changed[5],**{field:value})
        require(pairs(changed)==([],[]),'Spurious boundary')
    r = [dict(a=i,b=i+1) for i in range(5)]
    require(list(spaced(r,'a','b'))==r[::2],'Tie')
    return dict(linked=True,disjoint=True,punctuation_excluded=True,strict_time=True)


def run(u,d):
    if u=='OVERLAY-writing-spaced':
        return run_menus(u)
    require(u=='SPOTLIGHT-manual','Scope')
    idx = read(INDEX)
    require(len(idx)==len({r['session'] for r in idx})==1399 and filehash(INDEX)==INDEX_SHA,'Roster')
    panels = defaultdict(list)
    gen = rng(u)
    n = candidates = support = with_real = 0
    for r in idx:
        path = (P6/'output'/r['file']).resolve()
        require(path.is_relative_to(P6/'output/scores') and filehash(path)==r['sha256'],'Score pin')
        rec = json.loads(gzip.decompress(path.read_bytes()))
        require(rec['writer']==r['writer'] and rec['session']==r['session'] and len(rec['words'])==r['word_count'],'Identity')
        real,pseudo = pairs(rec['words'])
        with_real += int(bool(real))
        candidates += len(real)
        n += len(rec['words'])
        for i,g,m in real:
            other = [z for j,h,z in pseudo if g==h and abs(i-j)>=10]
            if other:
                shuffled = np.asarray(other)[gen.integers(0,len(other),size=200)]
                panels[r['writer']].append(np.asarray(m)-shuffled)
                support += 1
                break
    rows = [['Matched sessions',support,'sessions'],['Writers represented',len(panels),'writers'],
            ['All sessions',len(idx),'sessions'],['With a real split',with_real,'sessions'],
            ['Production records',n,'records'],['Candidate splits',candidates,'splits'],
            ['Matched pseudo sets',200 if panels else 0,'sets']]
    sizes, cis = {},{}
    if len(panels)>=11:
        v = np.asarray([np.mean(a,axis=0) for a in panels.values()])
        for j,k in enumerate(('Cosine difference','Lexical entropy difference')):
            person = v[:,:,j].mean(1)
            rows.append([k,float(person.mean()),'cosine' if j==0 else 'nats'])
            sizes[k]=len(person)
            cis[k]=interval(person,u+k)
    return report('Are adjacent typed word windows less alike across a long pause?',
        'CoAuthor P6 production ledger. Verify every session against its original index. Unrevised linked typed words with single-character deltas only.',
        'Compare five words on each side of the first matchable pause over two seconds with disjoint within-burst windows. Match session, token and elapsed thirds and sentence start. Average 200 placements, then sessions within writer. Resample 2,000 writer means.',
        rows,'This measures lexical overlap on selected stable runs. It does not identify a mental bottleneck, independent topic shifts, or the effect of a request. Pseudo placements are a sensitivity check.',
        sizes=sizes,intervals=cis)
