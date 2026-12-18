"""Independent CoAuthor replays for DR1-context and S6.

DESIGN CHECK. LESSONS 2 to 5. Compare the registered point to three
decimals, retaining ties and both directions. The DR1 prompt pool excludes
all gallery writers. S6 keeps both conflict columns even on resampled fits.
An unsupported mandatory column stops the fit. No new reading word.
"""
from collections import defaultdict
from pathlib import Path
import numpy as np
from runners.stage14.common import read, filehash
from . import week12 as w, week12_inventory as inv
from . import week12_ratings_replay as paired, week12_pauses as pauses
from .week11_r44_common import summary

KEYS = ('SL-DR1-context', 'SL-S6')


def checked(path, digest):
    if filehash(path) != digest:
        raise ValueError('Writer input hash changed')
    return path


def original_inputs(pins):
    config = read(pauses.unique(pins,'PLAN.json'))
    done = Path(config['inputs']['dr1_completion'])
    if done not in pins or config['config']['mode'] != 'human':
        raise ValueError('Original context run required')
    hashes = read(checked(done,pins[done]))['outputs']
    def source(k):
        return read(checked(done.parent/k,hashes[k]))
    plan = source('PLAN.json')
    bind = source('output/DR1_BINDINGS.json')
    original = Path(plan['inputs']['pmap_completion'])
    checked(original,bind['inputs']['pmap_completion'])
    roster = [a['writer'] for a in source('output/DR1_PRIMARY.json')['writer_rows']]
    if roster != sorted(set(roster)):
        raise ValueError('Ambiguous original roster')
    return config['config']['seed'], original, roster


def design(bound):
    from .week12_hard import LIST
    key,leg,fit,_,pins,public,review = bound
    if leg not in ('replay','halves') or read(public)['aggregate']['decision']!='kept':
        raise ValueError('Wrong prior or leg')
    if key==KEYS[0]:
        _,manifest,_=original_inputs(pins)
        pins={**pins,manifest:filehash(manifest)}
    else:
        pauses.unique(pins,'PRIVATE_DESIGN.json.gz')
    return w.plan(fit['source'],pins,[LIST],1200,2.4,
                  [Path(m.__file__) for m in (inv,paired,pauses)]+[public,review])


def style(rows, seed):
    ids=sorted({a[0] for a in rows})
    if len(ids)<6 or len({a[1] for a in rows})!=len(rows):
        raise ValueError('Inadequate or duplicate sessions')
    role={k:i%3 for i,k in enumerate(np.random.default_rng(seed).permutation(ids))}
    halves={}
    for k in ids:
        by_prompt=defaultdict(list)
        reports=sorted([a for a in rows if a[0]==k],key=lambda a:(a[2],a[3],a[1]))
        for row in reports:
            by_prompt[row[3]].append(row)
        if len(reports)<4 or len(by_prompt)<2:
            raise ValueError('Insufficient prompt split')
        halves[k]=[[r for values in list(by_prompt.values())[side::2] for r in values]
                   for side in (0,1)]
    scores={}
    def mean(values):
        a=np.asarray(values,float)
        return np.divide(np.nansum(a,axis=0),np.isfinite(a).sum(axis=0),
                         out=np.full(a.shape[1],np.nan),where=np.isfinite(a).any(axis=0))
    for f in range(3):
        donors=defaultdict(list)
        for k,_,_,p,features in rows:
            if role[k]==f:
                donors[p].append(features)
        context={p:mean(members) for p,members in donors.items()}
        missing=np.full_like(rows[0][-1],np.nan,dtype=float)
        gallery=[k for k in ids if role[k]!=f]
        def identify(project):
            banks=[np.array([mean([project(r) for r in halves[k][i]]) for k in gallery])
                   for i in (0,1)]
            return paired.nearest(*banks)
        delta=identify(lambda a:a[4])-identify(lambda a:context.get(a[3],missing))
        scores.update({k:x for k,x in zip(gallery,delta) if role[k]==(f+1)%3})
    if set(scores)!=set(ids):
        raise ValueError('Missing probe')
    return np.array([scores[k] for k in ids])


def gallery(pins, ref, rng,split=False):
    seed, manifest, people=original_inputs(pins)
    paths=read(manifest)['outputs']
    def path(k):
        p=(manifest.parent/k).resolve()
        p.relative_to(manifest.parent.resolve())
        return checked(p,paths[k])
    schema=read(path('output/STYLE_DICTIONARY.json'))
    rows=[]
    names=[k for k in paths if k.startswith('output/sessions/') and k.endswith('.json.gz')]
    if read(path('output/PRIMARY.json'))['source_audit']['sessions']!=len(names):
        raise ValueError('Incorrect session count')
    for key in sorted(names):
        r=pauses.unpack(path(key))
        if r['writer'] not in people:
            continue
        cols=[(r['word_counts'],schema['words']),(r['punctuation_counts'],schema['punctuation'])]
        total=sum(sum(a.values()) for a,_ in cols)
        x=np.array([a.get(v,0)/total if total else np.nan for a,keys in cols for v in keys])
        rows.append((r['writer'],r['session'],r['timestamp'],r['prompt'],x))
    if {r[0] for r in rows}!=set(people) or len(people)!=ref['people']:
        raise ValueError('Probe roster changed')
    if split:
        from .week12_hard import half
        parts=[]
        for j in (0,1):
            selected=[r for r in rows if half(r[0])==j]
            scores=style(selected,seed)
            parts.append((len(scores),len(selected),scores.mean()))
        return parts
    scores=style(rows,seed)
    return scores.mean(),rng.choice(scores,(2000,len(scores))).mean(axis=1),len(rows)


def joint(parts, counts):
    n,within,means=parts
    gram=np.einsum('i,ijk->jk',counts,within)+means.T@((n*counts)[:,None]*means)
    scale=np.sqrt(np.maximum(np.diag(gram),1e-30))
    normalized=gram/np.outer(scale,scale)
    use=[]
    for j in [*range(2,12),1,0]:
        trial=use+[j]
        if gram[j,j]>1e-10 and np.linalg.matrix_rank(normalized[np.ix_(trial,trial)],tol=1e-9)==len(trial):
            use.append(j)
        elif j in (0,10,11) or (j==1 and gram[j,j]>1e-10):
            raise ValueError('Own, donor or conflict column unidentified')
    ix=sorted(use)+[12]
    return pauses.slope((n,within[:,ix][:,:,ix],means[:,ix]),counts,True)


def conflict(pins,ref,rng,split=False):
    rows=pauses.unpack(pauses.unique(pins,'PRIVATE_DESIGN.json.gz'))
    by=defaultdict(list)
    for r in rows:
        by[r['writer']].append([r['own_surprise'],r['donor_surprise'],1.,
            *[r[k] for k in pauses.CONTROLS],r['on_screen'],r['session_surprisal'],
            r['entropy'],r['negative_margin'],r['log_pause']])
    n=len(by)
    if (n,len(rows))!=(ref['people'],ref['words']):
        raise ValueError('Scored word population differs')
    groups=[np.array(v,float) for v in by.values()]
    if any(not np.isfinite(x).all() for x in groups):
        raise ValueError('Missing scored predictor')
    if split:
        from .week12_hard import half
        result=[]
        for j in (0,1):
            chosen=[g for k,g in zip(by,groups,strict=True) if half(k)==j]
            result.append((len(chosen),sum(map(len,chosen)),joint(pauses.components(chosen),np.ones(len(chosen)))))
        return result
    parts=pauses.components(groups)
    point=joint(parts,np.ones(n))
    return point,[joint(parts,a) for a in rng.multinomial(n,np.full(n,1/n),size=2000)],len(rows)


def fixture():
    rows=[(str(k),(k,i),i,i%2,np.eye(9)[k]) for i in range(4) for k in range(9)]
    assert np.allclose(style(rows,2),1-1/6)
    assert np.allclose(style([(*a[:4],np.ones(3)) for a in rows],2),0)
    try:
        style([(*r[:3],(r[0],r[3]),r[4]) for r in rows],2)
    except ValueError:
        pass
    else:
        raise AssertionError('A private prompt leaked into its donor reference')
    rng=np.random.default_rng(109)
    matrices=[]
    for k in range(6):
        x=rng.normal(size=(48,12)); x[:,2]=1; x[:,7]=0
        x[:,10]+=x[:,0]
        error=rng.normal(size=48)
        y=.6*x[:,0]+2*x[:,10]-.3*x[:,1]+error-x@np.linalg.lstsq(x,error,rcond=None)[0]
        matrices.append(np.column_stack((x,y)))
    assert np.isclose(joint(pauses.components(matrices),np.ones(6)),.6)
    for a in matrices:
        a[:,11]=a[:,10]
    try:
        joint(pauses.components(matrices),np.ones(6))
    except ValueError:
        pass
    else:
        raise AssertionError('Collinear conflict controls accepted')
    return dict(ties=True,donor_separation=True,personal_slope=True,alias_refused=True)


def run(bound,u,d,classify):
    key,_,fit,ref,pins,_,_=bound
    context=key==KEYS[0]
    if bound[1]=='halves':
        parts=(gallery if context else conflict)(pins,ref,None,split=True)
        if sum(n for n,_,_ in parts)!=ref['people'] or not all(np.isfinite(x) for _,_,x in parts):
            raise ValueError('Writer split failed')
        kept=all(np.sign(x)==np.sign(ref['estimate']) for _,_,x in parts)
        rows=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],
                   n=ref['people'],unit='writers',obs=sum(c for _,c,_ in parts))]
        rows.extend(dict(label='Writer half '+str(j),val=x,n=n,unit='writers',obs=c)
                    for j,(n,c,x) in enumerate(parts))
        summary(d,u,source=fit['source']+'.',sample='The original writers and all their eligible sessions.',
                method=('Refit style matching less separate-donor prompt matching. Alternate entire prompts and rotate the three writer roles within each half. Split ties equally.' if context else
                        'Refit the log pause slope for own surprise with a random writer intercept. Include donor, population and session surprise, word length and frequency, sentence start, preceding punctuation, screen presence, entropy and negative margin.'),
                decision='sign kept' if kept else 'sign changed',
                basis='Group by the first SHA-256 byte of the writer key and compare signs only.',
                limit=('Smaller galleries and fewer prompt donors can change the comparison.' if context else
                       'Both halves use the original writing conditions. Pauses can include other activities.'),quantities=rows)
        return
    point,draws,obs=(gallery if context else conflict)(pins,ref,np.random.default_rng(451825))
    sizes=dict(n=ref['people'],obs=obs,unit='writers')
    summary(d,u,source=fit['source']+'.',
        sample=('Original writer roster and their sessions.' if context else 'All words in the original supported joint comparison.'),
        method=('Split each writer’s sessions by alternating whole prompts. Compare nearest profile accuracy for style against prompt means from separate writers, rotating the three writer groups so each writer is tested once. Split ties equally.' if context else
                'Fit log pause duration with a writer intercept of random size. Include own and donor surprise, population and session surprisal, word length and frequency, sentence start, preceding punctuation, screen presence, entropy and negative margin.'),
        decision='reproduces' if classify(point,ref['estimate'],False) else 'differs',
        basis='Compare at three decimals. The independent 95% interval uses 2,000 whole-writer draws'+(' with fixed galleries.' if context else ' with the joint model refitted each time.'),
        limit=('A reduced gallery and shared writing conditions limit generalization.' if context else 'These are the same pauses. Other activities can contribute to their duration.'),
        quantities=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],**sizes),
                    dict(label='Independent replay',val=point,iv=np.quantile(draws,[.025,.975]),**sizes)])
