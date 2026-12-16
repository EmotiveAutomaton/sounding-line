"""
DESIGN CHECK (2026-12-16) · Round 44 historical controls.
Lessons read: sections 2–5, L73 and L132. Compare each frozen interval
with the absolute 95th percentile under broken alignment. A stable effect
can clear either boundary. Full inclusion is gone, overlap is inconclusive.
Changing the eligible roster or splitting a response vector can narrow the
reference and favour retention. Check exact support and replay before use.
"""

from collections import Counter,defaultdict
import csv, io, math, zipfile
from pathlib import Path
import numpy as np
from runners.stage14.common import read, atomic, now, filehash
from . import week7_crv1_pitch as pitch, week11_topup_crv1_timing as timing
from .week11_r44_common import ROOT, design_for
from .week11_r44_record_nulls import cell

OLD=ROOT.parent/'drive-week7-20261122/CRV1-Hilton-Moser-paired-pitch-20261125'


def draws(pairs):
    # Unit of weighting is the original person. One permutation moves
    # all measurements of a clip together between the two labelled slots.
    n=len(pairs)
    rows=np.asarray(pairs).reshape(2*n,-1)
    rng=np.random.default_rng(0)
    return np.array([np.diff(rows[rng.permutation(len(rows))].reshape(n,2,-1)[:,::-1],axis=1)
                     .mean(axis=0)[0] for _trial in range(200)])


def design(u,parent,verdict):
    test=np.tile([[2.,1.]],(60,1))
    assert np.quantile(abs(draws(test)),.95)<.4
    assert np.all(draws(np.ones_like(test))==0)
    if u.endswith('-timing'):
        timing.fixture()
        pins=timing.pins(parent)
        pins[Path(timing.__file__)]=filehash(timing.__file__)
        return design_for(timing.SOURCE,[parent],pins,cap=300,peak=.8)
    reservation=OLD/'RESERVATION.json'
    if read(OLD/'COST.json')['reservation_sha256']!=filehash(reservation):
        raise ValueError('Unverified paired clip study')
    pins={Path(k):v for k,v in read(reservation)['pins'].items()
          if Path(k).name in ('week7_crv1_pitch.py','week7_lgh1_sound_v1.py',
                             'CRV1_ARCHIVE_LAYOUT_20261125.json','SOURCE.json')}
    layout,=[p for p in pins if p.name.startswith('CRV1_ARCHIVE')]
    raw=next(p.parent for p in pins if p.name=='SOURCE.json')/'raw'
    for name,digest in read(layout)['file_sha256'].items():
        if name in ('IDS-corpus-raw.zip','IDS-textGrids.zip'):
            pins[raw/name]=digest
    pins[OLD/'verify_INTERNAL.json']=read(OLD/'COMPLETE.json')['result_sha256']
    pins[reservation]=filehash(reservation)
    return design_for('Hilton, Moser and Mehr v1 paired speech clips and annotations',[parent],pins,cap=1200,peak=2.)


def speech_pairs(raw_path, grid_path, progress):
    from .week7_crv1_pitch import audio_members,inventory,wavfile,summarize_clip,annotation
    counts = Counter()
    differences = []
    with zipfile.ZipFile(raw_path) as raw, zipfile.ZipFile(grid_path) as grids:
        wav = audio_members(raw,raw_path)
        ann = inventory(grids,'.textgrid')
        if set(wav) != set(ann):
            raise ValueError('Recording and annotation inventories differ')
        ids = sorted({key[:-1] for key in wav})
        for i,person in enumerate(ids,1):
            if not all(person+role in wav for role in 'BD'):
                counts['missing_partner'] += 1
                continue
            values,flags = [],[]
            for role in 'BD':
                key = person+role
                rate,samples = wavfile.read(io.BytesIO(raw.read(wav[key])))
                value,flag = summarize_clip(rate,samples,annotation(grids.read(ann[key])))
                flags.append(flag)
                values.append(value)
            if 'clock' in flags:
                counts['clock'] += 1
            elif 'low_voicing' in flags:
                counts['low_voicing'] += 1
            else:
                differences.append(values)
            if i%10 == 0:
                progress(i)
    return np.asarray(differences),len(ids),dict(counts)


def timing_pairs(path, measure):
    duration = measure == 'vowel_ms'
    if not duration and measure != 'syllables_per_phonation_second':
        raise ValueError('Unexpected timing measure')
    required = {'id_parent','session','register'} | (
        {'vowel_dur'} if duration else {'phonation_time_ms','n_syllables'})
    by_session = defaultdict(list)
    seen = set()
    excluded = Counter()
    rows = 0
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader = csv.DictReader(f)
        if not required.issubset(reader.fieldnames or ()):
            raise ValueError('Missing provider field')
        for row in reader:
            rows += 1
            parent, session, register = (row[k].strip() for k in ('id_parent','session','register'))
            if any(x.casefold() in {'','na','nan'} for x in (parent,session,register)):
                excluded['missing_key'] += 1
                continue
            register = register.upper()
            if register not in ('IDS','ADS'):
                raise ValueError('Unexpected register')
            seen.add((parent,session))
            try:
                length=float(row['vowel_dur' if duration else 'phonation_time_ms'])
                syllables=0.0 if duration else float(row['n_syllables'])
            except (TypeError,ValueError):
                excluded['missing_measure'] += 1
                continue
            if not math.isfinite(length) or length<=0 or not math.isfinite(syllables) or syllables<0 or not syllables.is_integer():
                excluded['invalid_measure'] += 1
                continue
            value=length if duration else 1000*syllables/length
            by_session[parent,session,register].append(value)
    differences=defaultdict(list)
    for parent,session in sorted(seen):
        infant=by_session.get((parent,session,'IDS'))
        adult=by_session.get((parent,session,'ADS'))
        if infant and adult:
            differences[parent].append([np.mean(infant),np.mean(adult)])
    return np.asarray([np.mean(differences[p],axis=0) for p in sorted(differences)])


def sample(u,parent,d,verdict):
    if u.endswith('-pitch'):
        raw=timing.archive()/'open/hilton-moser-vocalizations/raw'
        pairs,n,excluded=speech_pairs(raw/'IDS-corpus-raw.zip',raw/'IDS-textGrids.zip',
                                    lambda k:atomic(d/'COVERAGE.json',dict(at=now(),checked=k)))
        old=read(OLD/'verify_INTERNAL.json')
        replay=pitch.aggregate(pairs[:,0]-pairs[:,1])
        if n!=old['inventory_people'] or excluded!=old['exclusions'] or replay!=old['paired']:
            raise ValueError('Frozen speech contrasts or support changed')
        null=draws(pairs)
        cells=[]
        for j,key in enumerate(('pitch_height','pitch_spread')):
            ref=old['paired']['contrasts'][key]
            cells.append(cell(key+' in semitones',ref['mean'],ref['interval'],null[:,j],len(pairs),2*len(pairs),verdict))
        return (cells,'Hilton, Moser and Mehr, recordings v1. Original paired speech clips.',
                'Reconstructed pitch height and spread from the annotated clips. Dealt the two measures jointly '
                'across speaker and register positions, retaining a pair for each speaker.',
                'The planned order coincides with the addressee. No independent adjustment for order is possible.')
    raw=timing.archive()/'open/rosslund-infant-directed-speech-2024/raw'
    old=read(timing.OLD/'verify_INTERNAL.json')
    cells=[]
    for key,name in [('vowel_ms','vowel_duration.csv'),('syllables_per_phonation_second','pitch_pitch_range_articulation_rate.csv')]:
        replay=timing.checked_replay(raw/name,key,old[key])
        pairs=timing_pairs(raw/name,key)
        if len(pairs)!=replay['people'] or not np.isclose(np.mean(pairs[:,0]-pairs[:,1]),replay['mean'],atol=1e-10,rtol=0):
            raise ValueError('Parent contrast failed to reproduce')
        cells.append(cell(key,replay['mean'],replay['interval'],draws(pairs)[:,0],len(pairs),replay['paired_sessions'],verdict))
    return (cells,'Rosslund et al. (2024), original vowel and phrase tables. Counts refer to parents and paired visits.',
            'Averaged each register over paired visits for each parent. Dealt these means across parent and '
            'register positions. Refit the equally weighted infant-directed minus adult-directed contrast.',
            'Registers were recorded in separate blocks. Timing may also reflect block order or familiarity.')
