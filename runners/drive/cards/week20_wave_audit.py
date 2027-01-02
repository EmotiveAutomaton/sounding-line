"""Week 20 MY. Verify the unlabelled acoustic inputs on W.

DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, equivalent encodings, clocks and splits agree and quiet
clips have no windows. Under the alternative, a shifted clock, altered
feature, speaker conflict or repeated signal across folds must be detected.
Undetected reuse can inflate transfer. Losing windows can hide support.
Verdict bands per arm, exhaustive:
Require exact inventories and offsets, errors strictly below 1e-8 and no
cross-fold signal reuse. Preserve conflicts, hold mismatches, never change
membership. A clean check licenses no scoring or disclosure.
"""
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import wave
import zipfile

import numpy as np
from scipy import linalg, signal
from .week20_gate import DEF, admissible, completed
from .week20_source import LOCAL, controls, entries, need, pin, read, sha, tick
from .week20_run import STAGE

FILES = DEF + ['week20_bursts.py', 'week20_islands.py', 'week20_features.py',
               '../../../docs/design/stage-15/week20/ACOUSTIC_FRAME.md',
               '../../../docs/design/stage-15/week20/WAVE_AUDIT.md',
               '../../../results/phase_2_4_stage_15/WEEK20/FRAME_CHECKS.json']
PEAK = 5
HUMAN = False
GRID = {'c3': (11, 1), 'c3b': (5, 5), 'ravdess': (6, 2), 'crema': (5, 2)}


def review(args):
    k, = args
    need(k in GRID, 'Unknown route')
    ref = read(STAGE/'FRAME_CHECKS.json')[k]
    r = completed('frame-'+k)
    m = completed('islands-'+k)
    need(r['source'] == m['source'] == k and r['labels'] is False and
         r['human_fold'] is r['release'] is m['human_fold'] is m['release'] is False
         and m['all_speakers'] and m['joint_history'], 'Support only')
    need(r['frame'] == sha(LOCAL/('frame-'+k)/'work/frame.npz') and
         m['mask'] == r['mask'] == sha(LOCAL/('islands-'+k)/'work/support.npz')
         and r['rows'] == ref['windows'] and r['verified_folds'] == ref['folds']
         and sha(LOCAL/('frame-'+k)/'BLOCK_DONE.json') == ref['terminal'], 'Frame drift')
    return dict(bind=admissible(k), frame=r['frame'], mask=m['mask'], ref=ref,
                inventory=completed('voice04' if k in ('c3','c3b') else 'voice03')['checks'][k])


def decode(buf):
    # Explicit signed PCM decoding, including packed 24-bit and offset binary.
    try:
        with wave.open(io.BytesIO(buf), 'rb') as f:
            rate, channels, width = f.getframerate(), f.getnchannels(), f.getsampwidth()
            raw = f.readframes(f.getnframes())
            need(len(raw) == f.getnframes()*channels*width, 'Truncated audio')
        if width == 3:
            b = np.frombuffer(raw, 'u1').reshape(-1,3).astype('i4')
            v = b[:,0] + (b[:,1] << 8) + (b[:,2] << 16)
            x = ((v ^ 8388608) - 8388608) / 8388608.
        elif width == 1:
            x = np.frombuffer(raw, 'u1') / 128. - 1
        else:
            need(width in (2,4), 'Unsupported width')
            x = np.frombuffer(raw, '<i'+str(width)) / float(1 << (width*8-1))
        x = x.reshape(-1,channels).mean(axis=1)
        reader = 'pcm'
    except wave.Error:
        from scipy.io.wavfile import read as unpack
        rate, x = unpack(io.BytesIO(buf))
        need(x.dtype.kind == 'f', 'Unrecognised PCM container')
        x = x.astype(float).reshape(len(x),-1).mean(axis=1)
        reader = 'float'
    need(len(x) and np.isfinite(x).all(), 'Bad samples')
    return signal.resample_poly(x, 16000, rate), reader


def resonances(x):
    prev = np.zeros_like(x)
    prev[1:] = x[:-1]
    y = (x-prev + .03*prev) * np.hamming(4000)
    c = np.fft.irfft(np.square(np.abs(np.fft.rfft(y,8192))),8192)[:19]
    c[0] *= 1.00001
    if c[0] <= 1e-12:
        return
    coef = linalg.solve_toeplitz((c[:-1],c[:-1]), -c[1:])
    need(np.max(abs(linalg.toeplitz(c[:-1]) @ coef + c[1:])) < 1e-8*c[0], 'LPC residual')
    poles = np.linalg.eigvals(linalg.companion(np.insert(coef,0,1.)))
    hz = np.arctan2(poles.imag,poles.real)*8000/np.pi
    width = -np.log(np.clip(abs(poles),1e-8,None))*16000/np.pi
    f = sorted(hz[(hz>100) & (hz<5000) & (width>0) & (width<800)])
    if len(f) >= 3:
        return [*f[:3], f[1]-f[0]]


def rebuild(x):
    if len(x) < 4000:
        return
    frames = x[np.arange(0,len(x)-399,200)[:,None]+np.arange(400)]
    frames -= frames.mean(axis=1)[:,None]
    power = np.square(np.abs(np.fft.rfft(frames,1024)))
    ac = np.fft.irfft(power,1024)
    rms = np.sqrt(ac[:,0].clip(min=0)/400.)
    lag = 20 + np.argmax(ac[:,20:246],axis=1)
    periodic = ac[np.arange(len(ac)),lag] / ac[:,0].clip(min=1e-12)
    sound = rms > max(1e-5, rms.max()*.0316228)
    voiced = periodic >= .32
    kernel = np.ones(19, dtype=int)
    eligible = ((np.convolve(sound,kernel,'valid') == 19) &
                (np.convolve(voiced,kernel,'valid') >= 14))
    bins = np.arange(513)*(16000/1024)
    cuts = np.searchsorted(bins,[60,500,1500,3500,7800])
    for start in np.flatnonzero(eligible[::10])*10:
        t = start*200
        roots = resonances(x[t:t+4000])
        if roots is None:
            continue
        block = slice(start,start+19)
        pitch = 16000./lag[block][voiced[block]]
        h, e = periodic[block], rms[block]
        p = power[block].sum(axis=0)/19
        p = p / max(1e-12,p.sum())
        center = p @ bins
        bands = [np.log(max(1e-12,p[a:b].sum())) for a,b in zip(cuts,cuts[1:])]
        yield [t, np.log(pitch.mean()), np.log(pitch).std(), np.log(pitch[-1]/pitch[0]),
               np.diff(np.log(pitch)).std(), h.mean(), h.std(), np.log(e.mean()),
               e.std()/e.mean(), np.diff(e).std()/e.mean(), np.log(e[-1]/e[0]),
               center/8000, np.sqrt(p @ np.square(bins-center))/8000, *bands, *roots]


def compare(a,b):
    return (a.shape == b.shape and np.array_equal(a[:,0],b[:,0]) and
            np.all(np.abs(a[:,1:] - b[:,1:]) < 1e-8))


def fixture():
    from .week20_bursts import windows
    rng = np.random.default_rng(621)
    z = np.arange(16000)/16000.
    y = (sum(8000*np.sin(2*np.pi*215*j*z)/j for j in range(1,13))
         + rng.normal(0,120,len(z))).astype('<i2')
    raw = io.BytesIO()
    with wave.open(raw,'wb') as f:
        f.setparams((2,2,16000,len(y),'NONE',''))
        f.writeframes(np.repeat(y,2).tobytes())
    x,reader = decode(raw.getvalue())
    need(reader == 'pcm' and np.array_equal(x,y/32768.), 'Stereo fixture')
    a = np.array(list(rebuild(x)))
    b = np.array([np.r_[t,p,q] for t,p,q in windows(16000,y)])
    need(len(a)>1 and compare(a,b), 'Harmonic fixture')
    b[0,0] += 200
    need(not compare(a,b), 'Shift undetected')
    b[0] = a[0]
    b[0,5] += .001
    need(not compare(a,b) and not list(rebuild(np.zeros(4100))) and
         not list(rebuild(x[:3999])) and not list(rebuild(rng.normal(size=8000))), 'Negative fixture')
    return bool(controls())


def inventory(k, archive, paths):
    if k == 'ravdess':
        for member in archive.namelist():
            name = Path(member)
            if re.fullmatch(r'03-01-(?:[0-9]{2}-){4}[0-9]{2}\.wav',name.name):
                fields = name.stem.split('-')
                yield member, fields[-1], fields[4], None
    elif k == 'crema':
        with paths['WAV_MANIFEST.jsonl'].open(encoding='utf-8-sig') as f:
            for line in f:
                row = json.loads(line)
                m = row['member']
                actor, script = Path(m).stem.split('_',2)[:2]
                yield m, actor, script, row.get('wav_sha256') or row['sha256']
    else:
        with paths['wav_manifest.csv'].open(encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f):
                yield (row['member'],row['speaker_token'],row.get('sentence_code',''),
                       row.get('sha256') or row['wav_sha256'])


def codes(values):
    lookup = {v:i for i,v in enumerate(sorted(set(values)))}
    return np.array([lookup[x] for x in values])


def folds(k, actors, scripts, pcm):
    from .week20_bursts import splits
    a,b = GRID[k]
    ia, ib = codes(actors)%a, codes(scripts)%b
    hits = np.zeros(len(ia),int)
    overlaps = set()
    actual = list(splits(actors,scripts,k))
    need(len(actual) == a*b, 'Fold count')
    for index,(train,test) in enumerate(actual):
        j,l = divmod(index,b)
        ref_test = (ia == j) & (ib == l)
        ref_train = (ia != j) if b == 1 else (ia != j) & (ib != l)
        need(np.array_equal(ref_test,test) and np.array_equal(ref_train,train)
             and not set(actors[train]).intersection(actors[test])
             and (b == 1 or not set(scripts[train]).intersection(scripts[test])), 'Fold defect')
        overlaps.update(set(pcm[test]).intersection(pcm[train]))
        hits += ref_test
    need((hits==1).all(), 'Unequal validation coverage')
    return len(overlaps)


def execute(d,rec):
    k, = rec['args']
    spec = rec['parameters']
    tick(d, 'checking pinned inventory', 0)
    paths = {Path(e['path']).name:pin(e) for e in entries(k)
             if e['path'].endswith(('.zip','manifest.csv','.jsonl'))}
    bundle, = [v for name,v in paths.items() if name.endswith('.zip')]
    seen, pcm, data, formats, sizes = {}, [], [], set(), []
    conflicts = 0
    with zipfile.ZipFile(io.BytesIO(bundle.read_bytes())) as archive:
        need(len(archive.namelist()) == len(set(archive.namelist())), 'Nonunique member names')
        for count,(member,actor,script,digest) in enumerate(inventory(k,archive,paths),1):
            raw = archive.read(member)
            identity = hashlib.sha256(raw).hexdigest()
            need(digest == identity or (digest is None and k == 'ravdess'), 'Archive digest')
            if identity in seen:
                conflicts += int((actor,script) != seen[identity])
                continue
            seen[identity] = (actor,script)
            x,reader = decode(raw)
            formats.add(reader)
            pcm.append(hashlib.sha256(x.astype('<f8').tobytes()).hexdigest())
            rows = list(rebuild(x))
            sizes.append(len(rows))
            data.extend(rows)
            if count%25 == 0:
                tick(d, 'independent unlabelled waveform check', count)
    need(count == spec['inventory']['decoded'] and len(seen) == spec['inventory']['unique'],
         'Member census')
    tick(d, 'checking crossed partitions', count)
    speaker, phrase = map(codes,zip(*seen.values()))
    n = np.repeat(np.arange(len(sizes)),sizes)
    with np.load(LOCAL/('islands-'+k)/'work/support.npz',allow_pickle=False) as m:
        for name,values in [('group',speaker),('script',phrase),('counts',sizes)]:
            need(np.array_equal(m[name],values), 'Clip support '+name)
    with np.load(LOCAL/('frame-'+k)/'work/frame.npz',allow_pickle=False) as f:
        need(np.array_equal(f['actor'],speaker[n]) and np.array_equal(f['script'],phrase[n])
             and np.array_equal(f['clip'],n), 'Window membership')
        a = np.array(data)
        b = np.column_stack((f['offset'],f['features'],f['formants']))
        need(compare(a,b) and len(a) == spec['ref']['windows'], 'Window disagreement')
    valid = np.asarray(sizes)>0
    keys = np.array(pcm)[valid]
    crossing = folds(k,speaker[valid],phrase[valid],keys)
    out = d/'work/eligible_pcm.npy'
    np.save(out,keys,allow_pickle=False)
    return dict(source=k,release=False,human_fold=False,labels=False,files=count,
                unique=len(seen),windows=len(n),formats=sorted(formats),folds=spec['ref']['folds'],
                index=sha(out),extra_equivalent=len(keys)-len(set(keys)),
                assignment_conflicts=conflicts,cross_fold=crossing,frame=spec['frame'],
                verified=(conflicts==0 and crossing==0))
