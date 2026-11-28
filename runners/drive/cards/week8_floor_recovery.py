"""Continue two interrupted Week 8 local studies from their verified files.

DESIGN CHECK. An interrupted calculation adds no scientific result. An atlas
cell is reusable only after both original fits agree and its roster key and
bytes are verified. The AMI original is reusable after a successful measured
child and a full census. Its new verification starts from the original audio.
"""
import hashlib
from math import floor
from pathlib import Path
from tempfile import TemporaryDirectory

from runners.stage14.common import atomic, filehash, freeze, read
from tools.week8_atlas_coverage import checkpoint_receipt
from . import week8_atl3 as atlas, week8_lgh8 as meeting, week8_gear as gear

ATLAS = 'ATL3-remaining-all-source-cells-floor1'
AMI = 'LGH8-AMI-equal-windows-replay-floor1'
PREVIOUS = {ATLAS: atlas.UNIT, AMI: 'LGH8-AMI-equal-windows-numeric1'}
CARDS = {ATLAS: 'ATL3', AMI: 'LGH8'}
REVIEWS = gear.REPO/'.agent-state/drive-20261127/week8/reviews'


def copy_pinned(source, destination, expected):
    if source.is_symlink():
        raise ValueError('Checkpoint cannot be a symbolic link')
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('Checkpoint changed before reuse')
    with destination.open('xb') as target:
        target.write(data)


def predecessor(unit):
    previous = PREVIOUS[unit]
    source = gear.ROOT/previous
    review = REVIEWS/(previous+'.json')
    q = read(review)
    res = read(source/'RESERVATION.json')
    cost = read(source/'COST.json')
    term = read(source/'FAILED.json')
    local = source/'LOCAL_REVIEW.json'
    if (term['unit'] != previous or term['reason'] != 'Shared resource floor' or
            term['card'] != CARDS[unit] or q['unit'] != previous or q['card'] != term['card'] or
            res['card'] != term['card'] or res['sealed'] or (source/'COMPLETE.json').exists() or
            filehash(local) != filehash(review) or res['pins'].get(str(review)) != filehash(review) or
            any(res['pins'].get(k) != h for k,h in q['pins'].items()) or
            cost['reservation_sha256'] != filehash(source/'RESERVATION.json') or cost['never_submitted'] or
            res['reserved_cpu_seconds'] != q['cap']):
        raise ValueError('Predecessor review, terminal or reservation differs')
    usages = sorted(source.glob('*_JOB_USAGE.json'))
    expected_modes = {'EXECUTE'} if unit == ATLAS else {'EXECUTE','VERIFY'}
    if {p.name.removesuffix('_JOB_USAGE.json') for p in usages} != expected_modes:
        raise ValueError('Unexpected measured operations')
    measured = [read(p) for p in usages]
    if (not all(x['includes_all_descendants_and_exited_processes'] for x in measured) or
            sum(x['cpu_seconds'] for x in measured) != cost['charged_cpu_seconds'] or
            not 0 < cost['charged_cpu_seconds'] < q['cap']):
        raise ValueError('Incomplete predecessor charge')
    inputs = [source/name for name in ('LOCAL_REVIEW.json','FAILED.json','COST.json','RESERVATION.json')]
    return q, [review, *inputs, *usages], floor(q['cap']-cost['charged_cpu_seconds'])


def design(unit):
    q, inputs, cap = predecessor(unit)
    source = gear.ROOT/PREVIOUS[unit]
    if unit == AMI:
        if (read(source/'EXECUTE_JOB_USAGE.json')['exit_code'] != 0 or
                (source/'verify_SUMMARY.json').exists()):
            raise ValueError('AMI original or replay disposition differs')
        for mode in ('execute','verify'):
            path = source/(mode+'_COVERAGE.json')
            c = read(path)
            if c['expected'] != 171 or not 0 <= c['meetings'] <= 171 or (mode=='execute' and c['meetings']!=171):
                raise ValueError('Unexpected corpus coverage')
            inputs.append(path)
        inputs.append(source/'execute_SUMMARY.json')
    else:
        _, order, _ = atlas.roster()
        audit = checkpoint_receipt(source, order)
        inputs.extend([source/'PRIOR_SOURCE_HALVES.json', source/'ATLAS_PROGRESS.json'])
        inputs.extend(source/'verified_cells'/name for name in audit['checksums'])
    return dict(source=q['source'], peak=q['peak'], cap=cap,
                inputs=[*(Path(p) for p in q['pins']), *inputs], expected=q['pins'])


def restore_cells(source, destination, order, pins):
    audit = checkpoint_receipt(source, order)
    files = source/'verified_cells'
    dest = destination/'verified_cells'
    dest.mkdir(exist_ok=False)
    expected = {Path(p).name:h for p,h in pins.items() if Path(p).parent == files}
    if expected != audit['checksums']:
        raise ValueError('Checkpoint roster differs from its recovery review')
    for name, digest in expected.items():
        copy_pinned(files/name, dest/name, digest)
    atomic(destination/'ATLAS_PROGRESS.json', dict(planned=len(order), verified=len(expected)))
    return len(expected)


def run(unit, directory, mode):
    source = gear.ROOT/PREVIOUS[unit]
    pins = read(directory/'LOCAL_REVIEW.json')['pins']
    if unit == AMI:
        if mode == 'execute':
            for name in ('execute_COVERAGE.json','execute_SUMMARY.json'):
                copy_pinned(source/name,directory/name,pins[str(source/name)])
        elif mode == 'verify':
            meeting.run(PREVIOUS[unit],directory,mode)
        else:
            raise ValueError('Unexpected AMI operation')
        return
    if unit != ATLAS:
        raise ValueError('Unregistered recovery')
    if mode == 'verify':
        freeze(directory/'CHECKPOINT_VERIFICATION.json',atlas.check(atlas.UNIT,directory))
        return
    if mode != 'execute':
        raise ValueError('Unexpected atlas operation')
    _, order, items = atlas.roster()
    prior = 'PRIOR_SOURCE_HALVES.json'
    copy_pinned(source/prior, directory/prior, pins[str(source/prior)])
    start = restore_cells(source, directory, order, pins)
    dest = directory/'verified_cells'
    first, second = atlas.atlas.OriginalDiaries(), atlas.atlas.OriginalDiaries()
    for i in range(start,len(order)):
        key = order[i]
        a = atlas.measure(first,items[key],16)
        b = atlas.measure(second,items[key],11)
        if a != b:
            raise ValueError('Independent source or split replay differs')
        freeze(dest/f'{i:04}.json',dict(event=key[0],feeling=key[1],scope=key[2],**a))
        atomic(directory/'ATLAS_PROGRESS.json',dict(verified=i+1,planned=len(order)))
    audit = checkpoint_receipt(directory, order)
    freeze(directory/'ATLAS_COMPLETE.json',audit)
    freeze(directory/'SOURCE_HALVES.json',atlas.reliability(read(dest/n)['source_halves'] for n in audit['checksums']))


def check(unit,directory):
    if unit == AMI:
        return meeting.check(PREVIOUS[unit],directory)
    if unit != ATLAS:
        raise ValueError('Unregistered recovery')
    checks=read(directory/'CHECKPOINT_VERIFICATION.json')
    if set(checks) != {'PRIOR_SOURCE_HALVES.json','SOURCE_HALVES.json','ATLAS_COMPLETE.json'} or any(
            filehash(directory/p)!=h for p,h in checks.items()):
        raise ValueError('Recovered atlas differs after verification')
    return checks


def fixture():
    with TemporaryDirectory() as tmp:
        base=Path(tmp)
        old,new=base/'old',base/'new'
        (old/'verified_cells').mkdir(parents=True)
        new.mkdir()
        path=old/'verified_cells/0000.json'
        freeze(path,dict(event='e',feeling='f',scope='all'))
        order=[('e','f','all'),('g','h','all')]
        freeze(old/'ATLAS_PROGRESS.json',dict(verified=1,planned=2))
        pins={str(path):filehash(path)}
        assert restore_cells(old,new,order,pins)==1
        assert (new/'verified_cells/0000.json').read_bytes()==path.read_bytes()
        assert not (new/'verified_cells/0001.json').exists()
        original=old/'execute_SUMMARY.json'
        freeze(original,{'constructed':True})
        copy_pinned(original,new/'execute_SUMMARY.json',filehash(original))
        freeze(new/'verify_SUMMARY.json',{'constructed':True})
        check(AMI,new)
        atomic(new/'verify_SUMMARY.json',{'constructed':False})
        try: check(AMI,new)
        except ValueError: pass
        else: raise AssertionError('An unequal AMI replay was accepted')
        atomic(path,dict(event='other',feeling='f',scope='all'))
        try: copy_pinned(path,base/'changed.json',pins[str(path)])
        except ValueError: pass
        else: raise AssertionError('A changed checkpoint was accepted')
    return dict(replayed_prefix_preserved=True,changed_checkpoint_refused=True,original_and_replay_compared=True)
