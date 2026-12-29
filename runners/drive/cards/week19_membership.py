"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Review release membership and structural grouping before any optional fold.
No labels, stimuli, text, outcome or rater characteristics are used."""
from . import week19_bind as b, week19_arrival as arrivals
from .week19_history import PUBLIC,release_check
from .week19_cal import dependency
from .week19_run import need,LOCAL,R,read,freeze,sha,now,atomic
from .week19_reconcile import local
import pandas as pd
from pathlib import Path
import hashlib
PEAK=2
HUMAN=False
FILES=b.FILES+['week19_history.py','week19_arrival.py','week19_kernel.py','week19_cal.py','week19_reconcile.py']
KEYS={'dices':['dices-990','dices 990','dices990'],'multi':['multipico'],
      'daunay':['daunay','15120255'],'el':['emotions-everyday-life','emotions in everyday life','h2jp3','e7uab'],
      'bw':['bwr2a','emotion-need-diary']}
def review(args):
    k,=args
    if k=='arrival':return {name:review([name]) for name in ('dices','multi','daunay')}
    if k=='diaries':return {name:review([name]) for name in ('bw','el')}
    need(k in KEYS,'Unreviewed edition')
    if k in arrivals.PINS:
        pin=local('r49-qualify-'+k)['terminal']
    else:
        pin=dependency('model-rebind' if k=='bw' else 'voice-rebind',k)
    return dict(source=k,terms=sha(b.path(R['sources'][k]+'/REPORTING_R48.md')),
                binding=pin,terms_to_check=KEYS[k],review='whole reporter and cluster memberships only')
def union_count(f,x,y):
    # Union-find the bipartite graph, including repeated occurrences of an item.
    parent={}
    def root(v):
        parent.setdefault(v,v)
        while v!=parent[v]:
            parent[v]=parent[parent[v]]
            v=parent[v]
        return v
    for a,b0 in f[[x,y]].drop_duplicates().itertuples(index=False,name=None):
        u,v=root((0,a)),root((1,b0))
        if u!=v:parent[u]=v
    return len({root(t) for t in parent})
def fixture():
    tab=pd.DataFrame({'i':[0,1,1,2],'s':[2,2,3,1]})
    return union_count(tab,'i','s')==2 and release_check(range(11),[]) and not release_check(range(10),[])

def corpus():
    reg=hashlib.sha256()
    material=[]
    for p in sorted(PUBLIC.iterdir()):
        if p.name.startswith('W19-') or p.suffix not in ('.md','.json'):continue
        data=p.read_bytes()
        reg.update(p.name.encode()+b'\0'+hashlib.sha256(data).digest())
        text=data.decode('utf8').lower()
        material.append((p,text))
    return reg.hexdigest(),material

def search(k,inventory):
    reg,material=inventory
    hits={}
    for p,text in material:
        lines=[t for t in text.splitlines() if any(x in t for x in KEYS[k])]
        if lines:
            hits[p.name]=sha(p)
            if k=='bw':
                need(all('bwr2a coding did not bind' in t or 'bwr2a diary lacked documented numeric coding' in t for t in lines),'Review prior group')
    verified=(not hits)if k!='bw' else set(hits)=={'NKY1.md','SAD1.md','studies.json'}
    return dict(corpus=reg,prior_mentions=hits,history_resolved=verified)
def frame(k):
    def columns(prefix,txt):
        f=pd.read_csv(b.one(k,prefix),dtype=str,usecols=txt.split())
        need(f.notna().all().all(),'Incomplete grouping')
        return f
    if k=='bw':
        f=columns('baseline','ID')
        need(f.ID.is_unique and len(f)==337,'Baseline')
        return dict(person=len(f))
    if k=='el':
        f=columns(None,'id')
        return dict(person=f.id.nunique())
    if k=='dices':
        overlap=read(b.one(k,'dices_overlap_map'))
        need(overlap['shared_literal_rater_id_count']==0 and overlap['matched_cross_item_pairs']==0,'Cross-edition overlap')
        f=columns('ratings','rater_token stem_token item_token')
        return dict(rater=f.rater_token.nunique(),groups=union_count(f,'stem_token','item_token'),rows=len(f))
    if k=='multi':
        f=columns('ratings','annotator_token pair_token conversation_token')
        return dict(rater=f.annotator_token.nunique(),groups=union_count(f,'pair_token','conversation_token'),rows=len(f))
    f=columns('wav_manifest','speaker_token context_8 clip_token is_highpass_75hz')
    f=f[f.is_highpass_75hz.str.lower().isin(['0','false'])]
    need(f.clip_token.is_unique and f.context_8.nunique()==8,'Raw edition')
    t=columns('listener_trials','session_token clip_token')
    c=columns('context_ratings','session_token')
    need(t.clip_token.isin(f.clip_token).all(),'Unknown clip')
    return dict(speaker=f.speaker_token.nunique(),session=len(set(c.session_token)|set(t.session_token)),
                clips=len(f),rows=len(t))

def audit(k,inventory):
    history=search(k,inventory)
    n=frame(k)
    floors={name:release_check(range(count),[]) for name,count in n.items()
            if name in ('rater','person','groups','speaker','session')}
    # A token or a login session alone does not certify distinct human beings.
    summary=dict(source=k,history=history,counts=n,whole_floor=floors,person_proof_required=k in ('multi','daunay'))
    return summary

def execute(d,rec):
    inventory=corpus()
    out={}
    for k in rec['parameters']:
        out[k]=audit(k,inventory)
        atomic(d/'STEP.json',dict(at=now(),source=k,completed=len(out)))
    freeze(d/'STRUCTURE.json',out)
    return dict(structure=sha(d/'STRUCTURE.json'),scope='membership only',human_fold=False,release=False)
