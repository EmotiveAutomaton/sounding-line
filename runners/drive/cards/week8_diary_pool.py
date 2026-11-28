"""Combine replay-verified November 28 diary contrasts under the registered rules.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null two
copies of a diary have the same precision as one copy. Under the alternative a
consistent third-day step can clear its prespecified margin. The failure
direction is counting dependent item estimates as independent replications.
Verdict bands, exhaustive: above the registered margin, below it, undecided,
or unsupported by the identified source contrasts.
"""
from collections import defaultdict
from pathlib import Path
import numpy as np

from . import week8_adm3_inventory as census
from . import week8_catalogue as catalogue
from . import week8_sad1 as sad, week8_pbk2 as play, week8_nky1 as needs, week8_gear as gear
from runners.stage14.common import filehash, freeze, read

STATE=gear.REPO/'.agent-state/drive-20261127/week8'
SOURCES={'SAD1':(sad.PREFIX,sad.items.SAD),'PBK2':(play.PREFIX,play.items.PLAY),
         'NKY1':(needs.PREFIX,needs.FEELINGS)}


def requirements(card):
    prefix,members=SOURCES[card]
    names=[]
    for m in sorted(members):
        first=prefix+m
        replacement=first+catalogue.SUFFIX
        names.append(replacement if (STATE/'reviews'/(replacement+'.json')).exists() else first)
    if card=='NKY1':names.append('NKY1-bwr2a-daily-needs')
    if card=='SAD1':names.append('SAD1-bwr2a-scheduled-occasions')
    return names


def terminal(unit,card,suffix):
    d=gear.ROOT/unit
    terminal=d/'COMPLETE.json'
    review=STATE/'reviews'/(unit+'.json')
    done=read(terminal)
    if not done.get('verified') or done.get('unit')!=unit or done.get('card')!=card or done.get('review_sha256')!=filehash(review):
        raise ValueError('Unverified diary terminal: '+unit)
    paths=[d/(m+'_'+suffix+'.json') for m in ('execute','verify')]
    if any(done['results'].get(p.name)!=filehash(p) for p in paths) or filehash(paths[0])!=filehash(paths[1]):
        raise ValueError('Independent source results differ: '+unit)
    return paths[-1],[terminal,review,*paths]


def roster(card):
    inventory,basepins=terminal(census.UNIT,'ADM3','INVENTORY')
    expected={k for k,r in read(inventory).items() if r.get('sad1',{}).get('status')=='counted'}
    if expected-set(sad.items.SAD):raise ValueError('A newly bound diary needs its source unit first')
    inputs=[]
    for unit in requirements(card):
        status=STATE/'source-dispositions'/(unit+'.json')
        if status.is_file() and not (gear.ROOT/unit/'COMPLETE.json').exists():
            record=read(status)
            evidence=Path(record['evidence'])
            if (record['unit']!=unit or record['card']!=card or record['status']!='void'
                    or not record['reason'] or filehash(evidence)!=record['evidence_sha256']):
                raise ValueError('Unverified source disposition')
            basepins.extend([status,evidence])
            continue
        p,refs=terminal(unit,card,card)
        inputs.append(p)
        basepins.extend(refs)
    return inputs,basepins


def design(unit):
    card=unit.split('-')[0]
    if card not in SOURCES or unit!=card+'-verified-diary-pool':raise ValueError('Unknown diary pool')
    _,pins=roster(card)
    return dict(inputs=[*pins,gear.ADDENDUM,Path(sad.__file__),Path(play.__file__),Path(needs.__file__),Path(census.__file__)],
                expected={},peak=.55,cap=1200,source='Verified diary component estimates and indexed whole-person draws')


def vector(point,boot,shuffles):
    a=np.asarray([point,*boot,*shuffles],dtype=float)
    return a if len(boot)==2000 and len(shuffles)==200 and np.isfinite(a[:2001]).all() else None


def pool(vectors):
    valid=[v for v in vectors if v is not None and np.isfinite(v[:2001]).all() and np.var(v[1:2001],ddof=1)>0]
    if not valid:return None
    a=np.stack(valid)
    weights=1/np.var(a[:,1:2001],axis=1,ddof=1)
    return np.average(a,weights=weights,axis=0)


def interval(v):
    if v is None:return dict(estimate=None,interval=None)
    return dict(estimate=float(v[0]),interval=np.quantile(v[1:2001],[.025,.975]).tolist(),
                shuffled_points=[float(x) if np.isfinite(x) else None for x in v[2001:]])


def sad_pool(rows):
    families=defaultdict(list)
    used=defaultdict(int)
    for r in rows:
        if r.get('scheduled_occasion_description'):continue
        for p in r['pairs']:
            if 'ordinary' not in p or p['support']['binary_event_description']:continue
            a=p['ordinary']
            for j in range(3):
                boot=[b[j] for b in a['bootstrap_steps']]
                v=vector(a['steps_2_3_4plus'][j],boot,[b[j] for b in a['shuffle_steps']])
                if v is not None:
                    families[p['family'],j].append(v)
                    used[p['family'],j]+=1
    family={k:pool(v) for k,v in families.items()}
    overall={j:pool([v for (f,col),v in family.items() if col==j]) for j in range(3)}
    third=interval(overall[1])['interval']
    verdict=('unsupported' if third is None else 'rise' if third[0]>.10 else 'fade' if third[1]<-.10 else 'undecided')
    return dict(verdict=verdict,steps={str(k+2):interval(v) for k,v in overall.items()},
                families=[dict(family=k,day=j+2,contributing_item_pairs=used[k,j],**interval(v)) for (k,j),v in sorted(family.items())])


def component(record):
    return vector(record['estimate'],record['bootstrap'],record['shuffles'])


def play_pool(rows):
    absolute=defaultdict(list)
    eligible=defaultdict(list)
    answer=[]
    for r in rows:
        if r.get('descriptive_only') or 'quantities' not in r:continue
        quantities=r['quantities']
        usable=all(quantities[k]['interval'] and quantities[k]['interval'][1]<0
                   for k in ('play_anxious','interest_anxious'))
        if usable:answer.append(r['member'])
        for key,value in quantities.items():
            absolute[key].append(component(value))
            if usable:eligible[key].append(component(value))
    pooled={k:interval(pool(v)) for k,v in eligible.items()}
    ci=pooled.get('determinant',{}).get('interval')
    verdict='unsupported' if ci is None else 'play' if ci[0]>0 else 'interest' if ci[1]<0 else 'undecided'
    return dict(verdict=verdict,diaries_with_both_negative_references=answer,eligible=pooled,
                all_registered_diaries={k:interval(pool(v)) for k,v in absolute.items()})


def key_pool(rows):
    pooled=defaultdict(list)
    selectors=[]
    for r in rows:
        # One registered field per feeling per diary avoids an unverified joint
        # bootstrap across synonym items with different complete-case rosters.
        names=(needs.FEELINGS.get(r['member']) or
               {'sadness':['emotions.daily_10','emotions.daily_11'],'fear':['emotions.daily_13','emotions.daily_15'],
                'anger':['emotions.daily_16']})
        for family,keys in names.items():
            field=keys[0]
            q=r['outcomes'].get(field,{})
            if q.get('single_family',True):continue
            selectors.append(dict(member=r['member'],feeling=family,item=field))
            for name,value in q['weights'].items():pooled[family,name].append(component(value))
    by_family=defaultdict(dict)
    for (feeling,name),vs in pooled.items():
        v=pool(vs)
        if v is not None:by_family[feeling][name]=v
    output={}
    for feeling,vs in by_family.items():
        keys=list(vs)
        directional=np.stack([vs[k]*(-1 if feeling=='interest' else 1) for k in keys])
        best=int(np.argmax(directional[:,0]))
        gap=directional[best]-np.delete(directional,best,axis=0).max(axis=0) if len(keys)>1 else None
        contrast=interval(gap)
        output[feeling]=dict(weights={k:interval(v) for k,v in vs.items()},gap=contrast,
                             lead=keys[best] if gap is not None and contrast['interval'][0]>0 else None)
    return dict(outcomes=output,selected_fields=selectors)


def fixture():
    rng=np.random.default_rng(27)
    same=np.r_[.2,rng.normal(.2,.05,2000),rng.normal(0,.1,200)]
    assert np.allclose(pool([same,same]),same)
    assert pool([None,np.ones(2001)]) is None
    assert interval(same)['interval'][0]<.2<interval(same)['interval'][1]
    assert interval(same)['shuffled_points']==same[2001:].tolist()
    q={key:dict(estimate=-.3,interval=[-.4,-.2],bootstrap=(-.3+same[1:2001]-.2).tolist(),shuffles=same[2001:].tolist()) for key in play.NAMES}
    q['determinant']=dict(estimate=.2,interval=[.1,.3],bootstrap=same[1:2001].tolist(),shuffles=same[2001:].tolist())
    assert play_pool([dict(member='a',quantities=q)])['verdict']=='play'
    q['interest_anxious']['interval']=[-.3,.1]
    assert play_pool([dict(member='a',quantities=q)])['verdict']=='unsupported'
    return dict(paired_duplicates_preserve_precision=True,negative_reference_gate=True,undefined_variance_checked=True)


def run(unit,d,mode):
    card=unit.split('-')[0]
    inputs,_=roster(card)
    values={'SAD1':sad_pool,'PBK2':play_pool,'NKY1':key_pool}[card]([read(p) for p in inputs])
    freeze(d/(mode+'_POOL.json'),dict(card=card,source_hashes=[filehash(p) for p in inputs],pooled=values))


def check(unit,d):
    files=[d/(m+'_POOL.json') for m in ('execute','verify')]
    if read(files[0])!=read(files[1]):raise ValueError('Diary pooling replay differs')
    return {p.name:filehash(p) for p in files}
