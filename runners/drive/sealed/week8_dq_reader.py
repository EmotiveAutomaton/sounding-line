"""Part-zero sealed TP72 readers, with original source checks and independent replay.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null an
unbound source or an unreleasable cohort gives a fixed exit. Under the
alternative the inventoried full cohort precedes selection of part zero,
and the submitted part reproduces before release. The failure direction is a
partial person's history or an entire paired conversation enters the wrong
part. Verdict bands, exhaustive: a released whole part or a native disposition.
"""
import csv
import hashlib
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure
from runners.drive.sealed import week7_tmp1_shell as shell, week8_dp_source as dp
from runners.drive.sealed import week8_dq as dq, week8_dq_release as release
from runners.drive.sealed import week8_tmp2_source as dj, week8_tmp4 as tmp4
from runners.drive.sealed import week8_tmp3_receiver as speech, week8_tp72_prior as prior


def halves(producer,projection,frozen,panels,excluded):
    """One average on each side of comment-ID parity, correlated between people."""
    with (projection/'traits.csv').open(newline='',encoding='utf8') as stream:
        roster={r['author'] for r in csv.DictReader(stream)}
    totals={}
    cache=producer.VectorCache(frozen)
    for batch in producer.batches(producer.eligible_rows(projection,roster,excluded,set())):
        vectors=cache.get([v[3] for v in batch])
        for author,ident,_,text,_ in batch:
            h=hashlib.sha256(ident.encode('utf8')).digest()[-1]&1
            sums,counts=totals.setdefault(author,(np.zeros((2,768)),np.zeros(2,dtype=int)))
            a,b=vectors[text]
            sums[h,:384]+=a;sums[h,384:]+=b;counts[h]+=1
    people=tuple(sorted(p for p,(_,counts) in totals.items() if min(counts)>0))
    if len(people)<11:return []
    avg=np.stack([totals[p][0]/totals[p][1][:,None] for p in people])
    names=list(frozen.names)
    dirs=frozen.directions('trained',0)
    sides=[panels.project(avg[:,h,:384],avg[:,h,384:],dirs) for h in (0,1)]
    all_means=np.stack([totals[p][0].sum(0)/totals[p][1].sum() for p in people])
    tags=panels.project(all_means[:,:384],all_means[:,384:],dirs)[:,:len(panels.TAGS)]
    for h,side in enumerate(sides):
        standardized=np.divide(side[:,:len(panels.TAGS)]-tags.mean(0),tags.std(0),
                  out=np.full_like(tags,np.nan),where=tags.std(0)>0)
        composites=[standardized[:,[panels.TAGS.index(v) for v in group]].mean(1) for group in panels.GROUPS.values()]
        sides[h]=np.column_stack((side,*composites))
    estimates=panels.correlations(*sides,True)
    cells=[]
    for i,output in enumerate([*names,*panels.GROUPS]):
        corr=estimates[:,i]
        if not np.isfinite(corr).all() or np.any(1+corr<1e-10):continue
        sb=2*corr/(1+corr)
        lo,hi=np.quantile(sb[1:],[.025,.975])
        r=dict(output=output,n=len(people),value=sb[0],lo=lo,hi=hi)
        cells.append(('reliability.csv',(output,),frozenset(people),r))
    return cells


def archives(root,config,scratch):
    projection=scratch/'clean'
    dj.verify(root,config['files'])
    universe,groups=dp.repair(root,config['files'],scratch,projection,part=[0])
    if len(groups['kept'])<300:raise SealedFailure(83,'Fewer than 300 retained authors across all parts')
    prior_counts=tmp4.forms(universe,groups)
    # Match the actual released TMP4 table, then protect its rosters jointly.
    observed={k:sorted(tuple(sorted(r.items())) for r in rs) for k,rs in prior_counts.items()}
    expected={k:sorted(tuple(sorted(r.items())) for r in rs) for k,rs in config['tmp4_counts'].items()}
    if observed!=expected:raise SealedFailure(14,'Prior source census does not reproduce')
    known=[frozenset(groups['profiles']),frozenset(groups['kept'])]
    for row in prior_counts.get('counts',[]):known.append(frozenset(groups[dp.MEASURES[row['measure']-1]]))
    if prior_counts.get('summary'):known.append(frozenset(groups['kept']))
    excluded=set(json.loads((projection/'excluded_communities.json').read_bytes()))
    with (projection/'traits.csv').open(newline='',encoding='utf8') as stream:
        projected={r['author'] for r in csv.DictReader(stream)}
    if projected!={a for a in groups['kept'] if dq.part_of(a)==0}:raise SealedFailure(14,'Incomplete part')
    return projection,universe,known,excluded


def apply_reader(mode,data,scratch,modules,frozen,universe,known,excluded=()):
    panels=modules['panels']
    mode_name='history' if mode=='history' else 'conversation'
    library=modules[mode_name]
    base=panels.contracts(panels.HISTORY if mode=='history' else panels.CONVERSATION)
    measured=[]
    target=release.observe(panels,getattr(library,mode_name),measured.append)
    extra=[]
    where=scratch/'tables'
    if mode=='history':
        # DP physically removed excluded rows before this receiver was called.
        # Verify the cleaned input rather than passing a claimed empty exclusion set.
        with (data/'comments.csv').open(newline='',encoding='utf8') as stream:
            for row in csv.DictReader(stream):
                if row['community'] in excluded or dj.TEST_NAMES.search(row['text']) or dj.reporting(row['text']):
                    raise SealedFailure(14,'Residual exclusion after DP')
        target(data,where,frozen,excluded=excluded,dropped=set())
        extra=halves(library,data,frozen,panels,excluded)
        base['reliability.csv']=[['output','n','value','lo','hi'],[['lo','hi']],
                                 {'output':[*frozen.names,*panels.GROUPS]}]
    else:
        target(data,where,frozen)
    if not measured:raise SealedFailure(12,'No eligible producer cells')
    if len(measured)!=1:raise SealedFailure(14,'Ambiguous producer statistic')
    return release.select(where,base,measured[0],universe,known,[0],extra)


def run(root,out,config):
    if dq.validate_parts(config['parts'])!=(0,):raise SealedFailure(21,'Only the part-zero pilot is registered here')
    mode=config['mode']
    fixture=mode=='fixture'
    if config['target']:shell.check_image()
    expected={'payload'} if fixture else {'projection','payload'}
    if root.is_symlink() or {p.name for p in root.iterdir()}!=expected:raise SealedFailure(21,'Incorrect mounted tree')
    payload=root/'payload'
    shell.verify_bundle(payload,config['payload'])
    sys.path.insert(0,str(payload))
    try:
        modules={n:importlib.import_module(n) for n in ('panels','history','conversation','rehearse72','made')}
        if any(Path(mod.__file__).resolve().parent!=payload.resolve() for mod in modules.values()):
            raise SealedFailure(21,'Unexpected producer import')
        with TemporaryDirectory() as work:
            scratch=Path(work)
            if fixture:
                from runners.drive.sealed.week8_tp72_job import original_speech
                from runners.drive.sealed.week8_tp72_fixture import histories
                directory,pins=histories(scratch,modules['made'])
                attempt=scratch/'small';attempt.mkdir()
                try:archives(directory,{'files':pins},attempt)
                except SealedFailure as exc:
                    if exc.code!=83:raise
                else:raise SealedFailure(14,'Small constructed trait source passed the whole-source threshold')
                # Independently exercise the deployed history scorer on original-format
                # invented files, including the hash-half component, before any real start.
                made=scratch/'made-history';made.mkdir()
                _,groups=dp.repair(directory,pins,made,made/'clean')
                excluded=set(json.loads((made/'clean/excluded_communities.json').read_bytes()))
                history_a=None
                for i in (1,2):
                    probe=made/str(i);probe.mkdir()
                    verified=apply_reader('history',made/'clean',probe,modules,modules['panels'].Frozen(),
                                          set(groups['profiles']),[],excluded)
                    if history_a is None:history_a=verified
                    elif history_a!=verified:raise SealedFailure(14,'Constructed history replay differs')
                data=original_speech(modules['rehearse72'].invented_speech())
                # Remap invented identifiers deterministically to test true part selection.
                people={};num=0
                for row in data:
                    while dq.part_of('fixture-'+str(num))!=0:num+=1
                    people[row.speaker]='fixture-'+str(num);num+=1
                data=[speech.Speaker(r.conversation,people[r.speaker],r.turns,r.outcomes) for r in data]
                universe,known,excluded=set(people.values()),[],set()
            elif mode=='history':
                data,universe,known,excluded=archives(root/'projection',config,scratch)
            elif mode=='conversation':
                rows,_=speech.in_seal(root/'projection')
                universe,known=prior.conversation_rosters(root/'projection',config['prior'])
                data=[r for r in rows if dq.part_of(r.speaker)==0]
                excluded=set()
            else:raise SealedFailure(21,'Unknown entry')
            first=None
            for index in (1,2):
                rep=scratch/str(index);rep.mkdir()
                value=apply_reader('conversation' if fixture else mode,data,rep,modules,modules['panels'].Frozen(),
                                   universe,known,excluded)
                if first is None:first=value
                elif first!=value:raise SealedFailure(14,'Whole-part output replay differs')
            for name,blob in first.items():
                with (out/name).open('xb') as stream:stream.write(blob)
    finally:
        sys.path.remove(str(payload))
