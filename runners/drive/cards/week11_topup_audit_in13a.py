"""Audit the 273 registered Crowd-enVENT confirmation contrasts on the numeric projection.

Design check, December 13. Preserve discovery scales, signs, appraisal profiles,
response-style adjustment and the original writer split. Permute complete
profiles only between writers with the same report count, aligned in source
order. Estimate the same contrasts after removing writer means. Pointwise
deal bands are descriptive. The original simultaneous intervals and sensitivity
limits stay attached to each contrast. No source-sized made world licenses a kept call.
"""
import hashlib
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from runners.stage14.common import read
from . import week6_in13_v1 as original, week11_topup_audit_appraisals as donor
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

UNIT = 'TAUD-SL-IN13A'
SOURCE = audit.ROOT.parent/'drive-week5-20261107/IN-source'
FIT = audit.ROOT.parent/'drive-week6-20261115/IN13A-PRIMARY-full-source-prefix-v1-continuation-1'
RECORD = audit.STAGE/'WEEK5/IN13A_COMPLETE_20261116.json'
ITEMS = original.common.APPRAISALS
LABELS = original.common.LABELS


def coefficients(labels, ratings, styles):
    """Coefficient of each label after a constant and the item-specific style score."""
    x = labels - labels.mean(axis=0)
    y = ratings - ratings.mean(axis=0)
    z = styles - styles.mean(axis=0)
    zz = (z*z).sum(axis=0)
    with np.errstate(divide='ignore', invalid='ignore'):
        adjust = (x.T @ z) / zz
        residual_ss = (x*x).sum(axis=0)[:, None] - adjust*(x.T @ z)
        beta = (x.T @ y - adjust*(z*y).sum(axis=0)) / residual_ss
    return np.where((zz > 1e-10) & (residual_ss > 1e-10), beta, np.nan)


def demean(values, codes):
    counts = np.bincount(codes)
    sums = np.zeros((len(counts), values.shape[1]))
    np.add.at(sums, codes, values)
    return values - (sums/counts[:, None])[codes]


def fixture():
    rng = np.random.default_rng(42)
    ids = np.repeat(np.arange(30), 3)
    x = rng.integers(0, 2, size=(len(ids), 2)).astype(float)
    z = rng.normal(size=(len(ids), 2))
    y = x[:, :1]*2 + z + ids[:, None]/10
    design = np.column_stack((np.ones(len(x)), x[:, 0], z[:, 0]))
    assert np.isclose(coefficients(x,y,z)[0,0], np.linalg.lstsq(design,y[:,0],rcond=None)[0][1])
    assert np.isclose(coefficients(demean(x,ids),demean(y,ids),demean(z,ids))[0,0],2.)
    perm = donor.deal(np.arange(len(ids)),donor.roster_matrices(ids,np.zeros(len(ids))),rng)
    assert np.array_equal(np.sort(perm),np.arange(len(ids))) and np.all(np.diff(perm.reshape(-1,3),axis=1)==1)
    assert not np.array_equal(perm,np.arange(len(ids)))


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    fixture()
    old = read(RECORD)['authentication']
    files = read(SOURCE/'PLAN.json')['inputs']
    info = read(FIT/'output/RESULT.json')['source_identity']
    pins = {FIT/'COMPLETE.json':old['terminal_sha256'], FIT/'output/RESULT.json':old['result_sha256'],
            FIT/'PLAN.json':old['plan_sha256'], SOURCE/'COMPLETE.json':info['source_complete'],
            SOURCE/'output/generation.parquet':info['qualified_table_sha256'],
            Path(files['source']):info['archive_sha256'],Path(files['salt']):info['salt_sha256']}
    return dict(source='Crowd-enVENT qualified numeric reports and the original held-out writer split',
                peak=1.2,cap=1800,operations=['execute'],requires=['TAUD-class'],expected=pins,
                inputs=[*pins,RECORD,SOURCE/'PLAN.json',Path(__file__),Path(original.__file__),
                        Path(original.common.__file__),Path(original.common.original.__file__),Path(donor.__file__)])


def confirmation():
    paths = read(SOURCE/'PLAN.json')['inputs']
    salt = Path(paths['salt']).read_bytes()
    with ZipFile(paths['source']) as archive:
        with archive.open('corpus/crowd-enVent_generation.tsv') as stream:
            keys = pd.read_csv(stream,sep='\t',usecols=['text_id','prolific_id'],dtype=str,keep_default_na=False)
    if len(keys)!=6600 or keys.eq('').any().any() or keys.text_id.duplicated().any():
        raise ValueError('Original key roster differs')
    keys['discovery'] = keys.prolific_id.map(lambda k: int(hashlib.sha256(k.encode()).hexdigest(),16)%2==0)
    for col, namespace in [('text_id','crowd-text'),('prolific_id','crowd-person')]:
        keys[col] = keys[col].map(lambda k:original.common.original.salted(k,salt,namespace))
    frame = pd.read_parquet(SOURCE/'output/generation.parquet',columns=['text_id','prolific_id','emotion',*ITEMS])
    joined = keys.merge(frame,on=['text_id','prolific_id'],how='inner',validate='one_to_one',sort=False)
    if len(joined)!=len(frame) or len(frame)!=6558:
        raise ValueError('Original numeric source and split do not match')
    return joined[~joined.discovery].copy()


def run(unit,d):
    prior=read(FIT/'output/RESULT.json')
    frame=confirmation()
    ids,inverse,counts=np.unique(frame.prolific_id,return_inverse=True,return_counts=True)
    if len(ids)!=prior['split_counts']['confirmation_writers'] or len(frame)!=prior['split_counts']['confirmation_reports']:
        raise ValueError('Confirmation roster differs')
    rows=prior['table']
    if [(r['label'],r['item']) for r in rows]!=[(l,k) for l in LABELS for k in ITEMS] or not all(r['supported'] for r in rows):
        raise ValueError('Original panel order or support differs')
    x=np.column_stack([frame.emotion.eq(l) for l in LABELS]).astype(float)
    y=np.column_stack([(frame[k]-r['scale_mean'])/r['scale_SD'] for k,r in zip(ITEMS,rows[:len(ITEMS)])])
    z=np.column_stack([(frame[r['style']].mean(axis=1)-r['style_mean'])/r['style_SD'] for r in rows[:len(ITEMS)]])
    signs=np.array([r['direction'] for r in rows]).reshape(len(LABELS),len(ITEMS))
    observed=coefficients(x,y,z)*signs
    if not np.allclose(observed.ravel(),[r['estimate'] for r in rows],atol=1e-9,rtol=0):
        raise ValueError('A registered original contrast did not replay')
    within=coefficients(demean(x,inverse),demean(y,inverse),demean(z,inverse))*signs
    groups=donor.roster_matrices(inverse,np.zeros(len(inverse)))
    rng=np.random.default_rng(43)
    indices=np.arange(len(frame))
    draws=[]
    for _ in range(200):
        perm=donor.deal(indices,groups,rng)
        draws.append(coefficients(x,y[perm],z[perm])*signs)
    if not np.isfinite(draws).all():
        raise ValueError('A registered deal contrast is undefined')
    lo,hi=np.quantile(draws,[.025,.975],axis=0)
    panels=[]
    for r,a,b,w in zip(rows,lo.ravel(),hi.ravel(),within.ravel()):
        panels.append(dict(label=r['label'],item=r['item'],estimate=r['estimate'],interval=r['simultaneous_interval'],
                           original_reading=r['outcome'],sensitivity=r['sees'],null95=[a,b],within=w))
    worlds.summary(d,unit,panels=panels,people=len(ids),observations=len(frame),within_people=int((counts>1).sum()),
                   deals=200,reading='could not say',limit='The deal bands describe individual contrasts. Report counts constrain who can exchange profiles. No matched source-sized made world supplies an audit margin.')
