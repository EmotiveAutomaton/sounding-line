"""Round 42 participant halves and extended shuffles for the six-lag phone result.

DESIGN CHECK (LESSONS sections 3 and 5). Only the registered shorter-memory
comparison on the prediction-error stream qualified. Preserve play parity,
the oldest included lag, all three input streams and the outcome threshold.
A person and all their plays stay together under the hash. An excess shuffle
pass rate voids the reading. These checks reuse the same source population.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week10_hlf2 as previous_halves
from . import week11_bundle as bundle
from . import week11_game as parent

PARENT = 'SEN3-GEN2-K6'
HALVES = 'HLF3-GEN2-K6-shorter-memory'
SHUFFLES = 'NUL12-GEN2-K6-shorter-memory'
KIND = 'shorter_memory'
STREAM = 2


def parent_result():
    directory = bundle.gear.ROOT / PARENT
    terminal = read(directory/'COMPLETE.json')
    summary = directory/'execute_SUMMARY.json'
    if not terminal['verified'] or terminal['results'][summary.name] != filehash(summary):
        raise ValueError('Unverified parent')
    data = read(summary)
    panel = data['panels']['all']
    fit = panel['fit']
    decision = bundle.operator('kernel').verdict(fit,KIND,stream=STREAM)
    if (decision != panel['readings'][KIND] or decision['verdict'] != 'met' or
            (fit['K'],fit['first'],fit['lobe_from'],fit['rate'],fit['shuffles']['n']) != (6,2,3,.7,200)):
        raise ValueError('The registered six-lag outcome did not qualify')
    return data


def design(unit):
    if "-LAT2-" in unit:
        from . import week11_lat2_controls as controls
        info = controls.design(unit)
        info["inputs"].append(Path(__file__))
        return info
    if unit not in (HALVES,SHUFFLES):
        raise ValueError(unit)
    parent_result()
    spec = parent.design(PARENT)
    spec['inputs'] += [Path(parent.__file__),Path(previous_halves.__file__),Path(__file__)]
    spec.update(cap=22000 if unit == SHUFFLES else 11000,peak=5.8,requires=[PARENT],
                source='Rutledge phone-game repeat plays. Controls for the six-lag prediction-error memory contrast.')
    return spec


def memberships(keys):
    unique, index = np.unique(keys,return_inverse=True)
    groups = np.fromiter((previous_halves.person_half(k) for k in unique),dtype=int,count=len(unique))
    return groups[index]


def fixture():
    basic = parent.fixture()
    keys = np.array([111,11,111,22,27,11,22])
    sample = memberships(keys)
    assert set(sample)=={0,1} and np.array_equal(sample[::-1],memberships(keys[::-1]))
    assert sample[0]==sample[2] and sample[1]==sample[5]
    rng=np.random.default_rng(84)
    signal=rng.normal(size=(60,12,3))
    y=signal[:,:,STREAM]+rng.normal(size=(60,12))
    clock=np.tile(np.arange(1,13),(60,1))
    person=np.repeat(np.arange(30),2)
    op=bundle.operator('kernel')
    def comparison(copies):
        return op.kernel(y,signal,clock,person,np.arange(60)%2,.7,K=6,lobe_from=3,
                         first=2,B=40,B_shuffle=24,n_shuffle=copies,seed=42,streams=parent.STREAMS)
    base,longer=comparison(2),comparison(4)
    assert base['streams']==longer['streams'] and base['pooled']==longer['pooled']
    assert all(longer['shuffles'][KIND][j] >= base['shuffles'][KIND][j] for j in range(3))
    from . import week11_lat2_controls as controls
    return dict(parent=basic,original_keys_hashed=True,plays_stay_with_people=True,
                fixed_fit_with_extended_control=True,lat2=controls.fixture())


def source(parent_data):
    phone=parent.game.phone
    with np.load(phone.game.SRC/'task.npz',allow_pickle=False) as archive:
        keep,people,counts=phone.tr1.roster(archive)
        keys=archive['person'][keep]
        attempt=archive['counter'][keep]
        plays=archive['plays'][keep]
    if (counts['people'],counts['plays'])!=(15463,59291) or not np.all(np.isfinite(plays[:,:,9]).sum(axis=1)==12):
        raise ValueError('Repeat-play source or rating schedule changed')
    parity=attempt%2
    paired=np.intersect1d(people[parity==0],people[parity==1])
    take=np.isin(people,paired)
    if len(paired)!=parent_data['people'] or int(take.sum())!=parent_data['plays']:
        raise ValueError('Source differs from the completed six-lag roster')
    plays=plays[take]
    y,clock=phone.game.clock(plays)
    return y,parent.signals(plays),clock,people[take],parity[take],memberships(keys[take])


def run(unit,directory,mode):
    if "-LAT2-" in unit:
        from . import week11_lat2_controls as controls
        return controls.run(unit,directory,mode)
    if unit not in (HALVES,SHUFFLES) or mode!='execute':
        raise ValueError((unit,mode))
    primary=parent_result()
    y,signal,clock,people,parity,groups=source(primary)
    op=bundle.operator('kernel')
    def compare(mask,draws):
        return op.kernel(y[mask],signal[mask],clock[mask],people[mask],parity[mask],.7,
                         K=6,lobe_from=3,first=2,B=2000,n_shuffle=draws,seed=42,streams=parent.STREAMS)
    masks = {'half 0':groups==0,'half 1':groups==1} if unit==HALVES else {'all':slice(None)}
    if unit==SHUFFLES:
        ref=primary['panels']['all']['fit']
        checkpoint=directory/'parent-replay.json'
        if not checkpoint.exists():
            replay=compare(slice(None),200)
            if replay!=ref:
                raise ValueError('Original 200-shuffle replay differs')
            atomic(checkpoint,replay)
        if read(checkpoint)!=ref:
            raise ValueError('Saved parent replay differs')
    outputs = {}
    for label,mask in masks.items():
        path=directory/(label.replace(' ','-')+'.json')
        if not path.exists():
            fit=compare(mask,200 if unit==HALVES else 2000)
            if unit==SHUFFLES and any(fit[k]!=ref[k] for k in ('streams','pooled','n_rows','n_people')):
                raise ValueError('Extending the shuffle altered the empirical fit')
            atomic(path,dict(fit=fit,reading=op.verdict(fit,KIND,stream=STREAM),plays=len(people[mask])))
        outputs[label]=read(path)
    atomic(directory/'execute_SUMMARY.json',dict(unit=unit,parent=PARENT,kind=KIND,stream=STREAM,panels=outputs,
           people=len(np.unique(people)),plays=len(people),hash='SHA-256 of the original source person key, first byte modulo 2'))


def check(unit,directory):
    if "-LAT2-" in unit:
        from . import week11_lat2_controls as controls
        return controls.check(unit,directory)
    path=directory/'execute_SUMMARY.json';data=read(path)
    expected={'half 0','half 1'} if unit==HALVES else {'all'}
    if data['unit']!=unit or set(data['panels'])!=expected:
        raise ValueError('Incomplete controls')
    files=[path]
    for label,panel in data['panels'].items():
        local=directory/(label.replace(' ','-')+'.json');files.append(local)
        if read(local)!=panel or panel['fit']['shuffles']['n']!=(200 if unit==HALVES else 2000):
            raise ValueError('Incomplete shuffle or participant panel')
    if sum(p['fit']['n_people'] for p in data['panels'].values())!=data['people']:
        raise ValueError('Participant coverage differs')
    if unit==SHUFFLES:
        files.append(directory/'parent-replay.json')
    return {p.name:filehash(p) for p in files}
