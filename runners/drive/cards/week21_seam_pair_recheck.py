"""W21 T35 original task selection and deduplicated coverage on W.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
from collections import defaultdict
from pathlib import Path
from . import week17_prompt_keys as task_rules
from . import week21_seam_audit as base, week21_bank as bank
from .week21_run import need,read,sha,LOCAL,DESIGN
from .week21_seam_audit import (bb, TBL, T35, parse, components, table, order, history)
HUMAN=False
PEAK=5
FILES=base.FILES+['week21_seam_audit.py','week17_prompt_keys.py','week16_bind_speech.py','week17_bind.py','week15.py']
def review(args):
    review=base.review(args)
    archive=bb.prior.path('_handoffs/repo-requests/DC-20261230-R51/W21-SUPPORT-02/READY.json')
    need(sha(archive)=='5e6ffcbf5601c76b90b6aecaed6db157bc09f4616f0c391b4c433e0fb46f608c','Supplement drift')
    need(bank.receipt('seamless-map-check')['aggregate']['prior_checked'],'Initial map')
    return dict(**review,failed=sha(LOCAL/'seamless-pairs-check/FAILED.json'),metadata=sha(archive),scope=sha(DESIGN/'SEAMLESS_PAIRS.md'),
                prior=sha(LOCAL/'seamless-map-check/BLOCK_DONE.json'))
def fixture():
    x='V01_S02_I00000003_P004'
    y=x[:-1]+'5'
    a=x.replace('I00000003','I00000004')
    c={'00000003':0,'00000004':None}
    return (task_rules.paired([x,y,a],c)==[(x,y)] and base.fixture()
            and task_rules.join(x)[2]==('01','004') and parse(x)[2]!=parse(y)[2])

def execute(d,rec):
    tasks,roster,annotations,recordings=task_rules.source_paths()
    files=read(bb.prior.path(TBL))['local_files']
    audio=read(bb.prior.path(T35))
    need(audio['status']=='held' and audio['verified_manifest_sha256']==sha(bb.prior.path(audio['verified_manifest'])),'Tranche')
    sounds={Path(e['path']).stem:e for e in audio['local_files']}
    labels={r['file_id']:r['label'] for r in table(files,'filelist')}
    need(len(labels)==129370 and set(sounds)==set(labels),'Covered roster')
    join=read(bb.prior.pin(dict(path='open/seamless-interaction-transcript-vad-annotations/SOURCE.json',
                          **bb.PINS['seamless']['open/seamless-interaction-transcript-vad-annotations'])))
    streams=defaultdict(set)
    for e in join['local_files']:
        p=Path(e['path']);streams[p.parent.name].add(p.stem)
    one=streams['1P-IS'];three=streams['3P-IS'];annot=one|three
    need(len(one)==491 and len(three)==1663 and annot<=streams['transcript']&streams['vad'],'Annotation map')
    taskrows=list(table(files,'interactions'))
    codes,totals=task_rules.crosswalk(taskrows)
    need(totals=={**task_rules.JOINT,**task_rules.EVALUATION} and len(codes)==1312,'Prompt coverage')
    ipc={r['prompt_hash'].zfill(8):r['ipc_b'] for r in taskrows}
    cols=[s+'_raw' for s in ['extraversion','agreeableness','conscientiousness','neuroticism','openness']]
    recorded=set();universe=set()
    for row in table(files,'participants'):
        who=(row['vendor_id'],row['participant_id'])
        universe.add(who)
        missing=[row[key]=='Undisclosed' for key in cols]
        need(all(missing) or not any(missing),'Partial disclosure')
        if not any(missing):recorded.add(who)
    need(len(recorded)==2347 and len(universe)==4284,'Speaker frame')
    parts=components(labels)
    groups=defaultdict(list);prior=[set(),set(),set()]
    for key in labels:
        session,prompt,speaker=parse(key)
        if speaker in recorded:
            prior[0].add(speaker)
            if ipc[prompt]:prior[1].add(speaker)
            if key in one:prior[2].add(speaker)
        groups[session,prompt].append(key)
    need(list(map(len,prior))==[2280,424,60],'Week 16 contributor recovery')
    eligible={k:tuple(sorted(v)) for k,v in groups.items() if len(v)==2
        and len({parse(x)[2] for x in v})==2 and all(x in streams['transcript'] and x in streams['vad'] for x in v)}
    pairs=task_rules.paired(list(labels),codes)
    paired={x for pair in pairs for x in pair}
    need(len(pairs)==106 and len(paired)==212 and all(labels[x]=='improvised' for x in paired)
        and all(parts[x]==parts[y] and parse(x)[2]!=parse(y)[2] for x,y in pairs),'Task coverage')
    missing_streams=paired-(streams['transcript']&streams['vad'])
    used=paired|annot
    already={tuple(sorted((parse(x)[2],parse(y)[2]))) for x,y in eligible.values() if x in used or y in used}
    # Select distinct dyads, stratified round-robin by full graph component.
    choices=defaultdict(list);family=set();extra=[]
    for k in sorted(eligible,key=order):
        x,y=eligible[k]
        if x in used or y in used:continue
        who=tuple(sorted((parse(x)[2],parse(y)[2])))
        if who in family or who in already:continue
        family.add(who);choices[parts[x]].append((x,y))
    strata=sorted(choices,key=order)
    for pos in range(max(map(len,choices.values()))):
        for g in strata:
            if pos<len(choices[g]):extra.append(choices[g][pos])
            if len(extra)==1200:break
        if len(extra)==1200:break
    selected=annot|paired|{x for v in extra for x in v}
    selected_people={parse(k)[2] for k in selected}
    missing=len(selected_people-universe)
    full=universe|{parse(x)[2] for x in labels}
    eligible_frame=selected_people<=universe and len(extra)==1200 and not missing_streams
    ok=history(selected_people,prior,full) and eligible_frame
    aggregate=dict(annotation_union=len(annot),overlap=len(one&three),paired_sides=len(paired),unique=len(selected),
                   extra=len(extra),absent_from_table=missing,complete_population=eligible_frame,
                   possible_dyads=len(family),full=len(full),components=len({parts[x] for x in selected}),prior_checked=True,frame_ok=ok)

    need(len(extra)==1200 and len(selected)==len(used)+2400,'Supplemental dyad count')
    aggregate.update(pair_coverage=not missing_streams,overlap_with_tasks=len(annot&paired))
    return dict(aggregate=aggregate,admission=False,products={},release=False,human_fold=False)
