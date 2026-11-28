"""Extend a measured sealed reader by whole parts under its installed limits.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null a
previous table must reproduce on exactly its contributing people. Under the
alternative each completed prefix reproduces before it can enter the return.
The failure direction is releasing a partial cohort or a small complement.
Verdict bands, exhaustive: verified complete prefix, disclosure withholding,
source failure, or insufficient time to finish any new part.
"""
import csv
import hashlib
import importlib
import io
import json
from pathlib import Path
import shutil
import signal
import sys
from tempfile import TemporaryDirectory
import time

from runners.drive.cards.week6_sealed_support_v1 import SealedFailure
from runners.drive.sealed import week8_dq_reader as pilot, week8_dq_release as release, week8_dq as dq


class TimeLimit(Exception):
    pass


def mounts(root,cfg):
    if root.is_symlink() or {p.name for p in root.iterdir()}!={'payload','projection'}:
        raise SealedFailure(21,'Wrong mounted tree')
    pilot.shell.verify_bundle(root/'payload',cfg['payload'])
    return root/'payload',root/'projection'


def inputs(mode,projection,scratch,cfg,selected):
    if mode=='conversation':
        rows,_=pilot.speech.in_seal(projection)
        universe,known=pilot.prior.conversation_rosters(projection,cfg['prior'])
        return rows,universe,known,set()
    pilot.dj.verify(projection,cfg['files'])
    clean=scratch/'original'
    universe,groups=pilot.dp.repair(projection,cfg['files'],scratch,clean,part=selected)
    if len(groups['kept'])<300:raise SealedFailure(83,'Insufficient eligible author census')
    original=pilot.tmp4.forms(universe,groups)
    normalize=lambda rs: sorted(tuple(sorted(r.items())) for r in rs)
    if {k:normalize(v) for k,v in original.items()}!={k:normalize(v) for k,v in cfg['tmp4_counts'].items()}:
        raise SealedFailure(14,'TMP4 census differs')
    known=[frozenset(groups[k]) for k in ('profiles','kept')]
    for r in original.get('counts',[]):known.append(frozenset(groups[pilot.dp.MEASURES[r['measure']-1]]))
    return clean,universe,known,set(json.loads((clean/'excluded_communities.json').read_bytes()))


def subset(mode,source,dest,parts,guard):
    if mode=='conversation':return [r for r in source if dq.part_of(r.speaker) in parts]
    dest.mkdir()
    shutil.copyfile(source/'excluded_communities.json',dest/'excluded_communities.json')
    for name in ('traits.csv','comments.csv'):
        with (source/name).open(encoding='utf8',newline='') as fi,(dest/name).open('x',encoding='utf8',newline='') as fo:
            reader=csv.DictReader(fi)
            writer=csv.DictWriter(fo,fieldnames=reader.fieldnames);writer.writeheader()
            for index,r in enumerate(reader):
                if index%1024==0:guard()
                if dq.part_of(r['author']) in parts:writer.writerow(r)
    return dest


def memberships(files,mode,base,actual,additional):
    """Reconstruct each released membership privately from this identical execution."""
    extra={(name,labels):people for name,labels,people,_ in additional}
    groups=set()
    for name,blob in files.items():
        if name.endswith('_rotations.csv'):continue
        rows=csv.DictReader(io.StringIO(blob.decode('utf8')))
        for r in rows:
            if name in ('summary_corr.csv','summary_stat.csv'):
                key=(('contrast.csv',('diagonalMinusOther',)) if mode=='history' else
                     ('conversation_affect.csv',('worry','affect')))
            else:
                hdr=base[name][0]
                key=name,tuple(r[k] for k in hdr[:hdr.index('n')])
            owners=extra.get(key)
            if owners is None:owners=frozenset(actual.trained[key][0])
            if len(owners)!=int(r['n']):raise SealedFailure(14,'Prior released cell roster differs')
            groups.add(owners)
    return groups


def reading(mode,data,folder,modules,universe,known,excluded,parts,guard):
    panels=modules['panels'];library=modules[mode]
    frozen=panels.Frozen();tables=folder/'tables'
    base=panels.contracts(panels.HISTORY if mode=='history' else panels.CONVERSATION)
    captured=[]
    fn=release.observe(panels,getattr(library,mode),captured.append)
    extra=[]
    if mode=='history':
        fn(data,tables,frozen,excluded=excluded,dropped=set(),check=guard)
        guard()
        extra=pilot.halves(library,data,frozen,panels,excluded)
        base['reliability.csv']=[['output','n','value','lo','hi'],[['lo','hi']],{'output':[*frozen.names,*panels.GROUPS]}]
    else:fn(data,tables,frozen,check=guard)
    if not captured:raise SealedFailure(12,'No eligible producer cells')
    if len(captured)!=1:raise SealedFailure(14,'No unique study calculation')
    outputs=release.select(tables,base,captured[0],universe,known,parts,extra)
    return outputs,memberships(outputs,mode,base,captured[0],extra)


def prefix_loop(parts,clock,build):
    """Publish only the last complete, independently reproduced prefix."""
    last=None
    finished=False
    for i in range(len(parts)):
        prefix=parts[:i+1]
        try:
            candidate=build(prefix)
        except TimeLimit:
            break
        # Part coverage depends on cost and replay, independent of release form.
        # A withheld final prefix supersedes any earlier prefix that was eligible.
        last=candidate
        finished=True
        if not clock.finish():break
    if not finished:raise SealedFailure(84,'No time to authenticate a complete continuation')
    if last is None:raise SealedFailure(12,'No complete releasable prefix')
    return last


def run(root,out,cfg):
    mode=cfg['mode']
    if mode=='fixture':
        from runners.drive.sealed.week8_dq_follow_fixture import rehearse
        return rehearse(root,out,cfg)
    if mode not in ('history','conversation'):raise SealedFailure(21,'Unknown reader')
    parts=dq.validate_parts(cfg['parts'])
    previous=cfg['previous']
    earlier=[i for job in previous for i in job['parts']]
    if not earlier or earlier!=list(range(parts[0])):raise SealedFailure(21,'Prior part coverage differs')
    if cfg['target']:pilot.shell.check_image()
    payload,projection=mounts(root,cfg)
    alarm=signal.getitimer(signal.ITIMER_REAL)[0]
    if alarm<=0:raise SealedFailure(20,'Missing installed wall limit')
    wall=time.monotonic()+alarm
    clock=dq.PartClock(wall,cap=cfg['cpu_cap'])
    def guard():
        if time.process_time()+8>=clock.cap or time.monotonic()+8>=wall:raise TimeLimit()
    sys.path.insert(0,str(payload))
    try:
        modules={k:importlib.import_module(k) for k in ('panels','history','conversation')}
        if any(Path(m.__file__).resolve().parent!=payload.resolve() for m in modules.values()):
            raise SealedFailure(21,'Wrong producer import')
        with TemporaryDirectory() as temp:
            d=Path(temp)
            source,universe,known,excluded=inputs(mode,projection,d,cfg,earlier+list(parts))
            def calc(prefix,where):
                where.mkdir()
                data=subset(mode,source,where/'clean',set(prefix),guard)
                return reading(mode,data,where,modules,universe,known,excluded,prefix,guard)
            for i,prior in enumerate(previous):
                values,owners=calc(prior['parts'],d/f'prior-{i}')
                if {k:hashlib.sha256(v).hexdigest() for k,v in values.items()}!=prior['tables']:
                    raise SealedFailure(14,'Earlier released figures do not replay')
                known=[*known,*owners]
            def checked(prefix):
                guard()
                def attempt(tag):
                    try:return calc(prefix,d/f'{tag}-{prefix[-1]}')
                    except SealedFailure as exc:
                        if exc.code!=12:raise
                        return None,set()
                first=attempt('first')
                second=attempt('replay')
                if first!=second:raise SealedFailure(14,'Completed prefix differs on replay')
                return first[0]
            final=prefix_loop(parts,clock,checked)
            for name,data in final.items():
                with (out/name).open('xb') as f:f.write(data)
    except TimeLimit:
        raise SealedFailure(84,'No time to authenticate a complete continuation')
    finally:sys.path.remove(str(payload))
