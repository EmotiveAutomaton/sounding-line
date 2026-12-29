"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""No behavior scored. Link only documented turn order and individual directed acts."""
import re,gzip,json
from collections import Counter,defaultdict
from .week19_run import need,read,sha,freeze,atomic,now
from .week19_bind import one,path,pinned
from .week19_cal import dependency
FILES=['week19_bind.py','week19_run.py','week19_cal.py','week19_kernel.py']
PEAK=2
HUMAN=False
def review(args):
    need(args==['c4'],'Scope')
    card=path('_handoffs/repo-requests/DC-20261228-R49/W19-SOURCES/READY.json')
    need(sha(card)=='00765d6851b0a11e9625fe27cab880e487ea796a6f3584d17ebdd30ace4fe87b','Edition')
    for k in ['note','evidence']:pinned(read(card)[k])
    return dict(bind=dependency('spill-rebind','c4'),source=sha(card),
                estimand='Eligibility only. No minute scale inferred from dialogue adjacency.')
def items(which):
    with gzip.open(one('c4','situated_'+which+'.jsonl.gz'),'rt',encoding='utf-8')as f:
        for line in f:yield json.loads(line)
def person(x):return bool(x and re.fullmatch('[0-9a-f]{32}',x))
def directed(a,to):
    return len(to)==1 and person(a) and person(to[0]) and to[0]!=a
def adjacent(ranges):
    # Use only fully localized consecutive ranges. Never connect across a gap,
    # overlap, tie, unmapped intervening dialogue or concurrent conversation.
    if not ranges or any(r is None for r in ranges):return []
    order=sorted(range(len(ranges)),key=lambda j:ranges[j][0])
    out=[]
    for i,j in zip(order,order[1:]):
        a,b=ranges[i];c,d=ranges[j]
        if b>=c:continue
        if all(t<a or s>d for k,(s,t) in enumerate(ranges) if k not in (i,j)):
            out.append((i,j))
    return out
def fixture():
    A,B='1'*32,'2'*32
    need(directed(A,[B]) and not any(directed(A,t) for t in (['All'],[B,A],[],[A])),'Targets')
    return (adjacent([(4,7),(1,2),(10,11)])==[(1,0),(0,2)] and
            not adjacent([(1,7),(1,4),(8,10)]) and not adjacent([(1,2),None,(4,6)]))
def execute(d,rec):
    turns={};games=defaultdict(list)
    for v in items('turns'):
        k=(v['game_key'],v['event_key'])
        need(k not in turns,'Turn key')
        turns[k]=(v['turn_ordinal'],v['emitter'])
        games[k[0]].append(v['turn_ordinal'])
    need(len(games)==45 and len(turns)==34075 and all(len(x)==len(set(x)) for x in games.values()),'Turn frame')
    atomic(d/'STEP.json',dict(source='c4',at=now(),completed=1))
    observed={};n=0
    for rel in ('incoming','outgoing'):
        for row in items(rel):
            k=(row['game_key'],row['global_id'])
            core=(row['event_key'],row['emitter'],row['dialogue_act'],tuple(row['addressee']))
            need(observed.setdefault(k,core)==core,'Repeated segment disagreement')
            n+=1
    resources=defaultdict(list)
    for x in items('resources'):
        if x['containing_spans']==1:resources[x['global_id']].append(x['Quantity'])
    flags=Counter();links=defaultdict(list);ids=set()
    for j,v in enumerate(items('dialogues')):
        game=v['game_key']
        seq=[];edges=[];ok=True
        for k,u in enumerate(v['edus'],1):
            seg=u['seg_id'];a=u['speaker'];to=u['addressee'];label=u['dialogue_act']
            need(seg not in ids and u['edu_ordinal']==k,'Elementary units')
            ids.add(seg)
            if (game,seg) in observed:
                row=observed[game,seg]
                need(row[:3]==(u['event_key'],a,label),'Event agreement')
                if row[3]!=tuple(to):flags['recipient_mismatch']+=1;continue
            if u['alignment']!='matched' or (game,u['event_key']) not in turns:
                ok=False;continue
            pos,who=turns[game,u['event_key']]
            if who!=a:ok=False;continue
            seq.append(pos)
            if label not in ('Offer','Counteroffer','Accept','Refusal'):continue
            if not directed(a,to):flags['target_unresolved']+=1;continue
            edges.append((a,to[0],pos,label,seg))
            if seg in resources:flags['resource_mentions']+=1
        support=(min(seq),max(seq)) if ok and seq and seq==sorted(seq) else None
        flags['unresolved_ranges']+=int(support is None)
        links[game].append((support,edges))
    need(len(ids)==44399 and len(links)<=45,'Dialogue coverage')
    sizes=[]
    for game in sorted(games):
        group=links[game]
        pairs=adjacent([x[0] for x in group])
        flags['disjoint_ranges']+=len(pairs)
        total=0
        for i,j in pairs:
            for a,b,turn,label,_ in group[i][1]:
                if label not in ('Offer','Counteroffer'):continue
                if not any(q==b and z==a and w>turn and y in ('Accept','Refusal')for q,z,w,y,_ in group[i][1]):continue
                total+=int(any(q==a and z!=b for q,z,*_ in group[j][1]))
        sizes.append(total)
    freeze(d/'STRUCTURE.json',dict(games=45,turns=len(turns),edus=len(ids),incidences=n,
          unique_incident_segments=len(observed),flags=dict(flags),ordered_upper_bound=sorted(sizes),
          unique_successor_certified=False,minute_clock_certified=False,inventory_at_decision_certified=False))
    return dict(structure=sha(d/'STRUCTURE.json'),release=False,human_fold=False)
