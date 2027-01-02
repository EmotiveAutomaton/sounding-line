"""Week 17 registered reserve descriptions. No changes to the active R3 modules.

DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: both-null and common shocks cancel in a
paired comparison. Under the alternative, a planted direction survives pairing.
Loss of a person can bias either direction. A tie is never an observed effect.
Verdict bands per arm, exhaustive: reject corrupt sources and control drift,
record unsupported arms, keep qualified descriptions for local review only.
"""
from pathlib import Path
import re
from runners.stage14.common import REPO

import numpy as np
import pandas as pd

from runners.drive.cards import week17 as w, week17_gate as gate, week17_coef as coef
from runners.drive.cards.week15 import require, digest
from runners.stage14.common import read, filehash, freeze, atomic, now

PARENTS = dict(VOICE='DERIVE-1', PLAY='SOCIAL-2', GAP='NONFUNG-1',
               HALO='PERSON-1', PUPIL='WASH-1')
UNITS = {'W17-EXT-'+k: v for k, v in PARENTS.items()}
JOIN = 'W17-'+w.RESERVE[3]
CHAIN = w.STATE/'r4'
PLAN = w.DESIGN/'R4_BUILD.md'
SEEDS = dict(VOICE=172801, PLAY=172802, GAP=172803)
HELD = {'PERSON-1', 'WASH-1'}


def held(label, reason, **details):
    return dict(label=label, status='unsupported', reason=reason, **details)


def describe(label, effect, boot, people, observations, membership, **details):
    require(people >= 11 and len(boot) == 2000 and np.isfinite(boot).all()
            and np.isfinite(effect), 'Unsafe or undefined statistic')
    lo, hi = np.quantile(boot, [.025, .975])
    meta = dict(people=int(people), observations=int(observations),
                membership=membership, draws=2000, **details)
    if hi-lo <= 1.e-9:
        return held(label, 'collapsed interval', **meta)
    return dict(label=label, status='descriptive', estimate=float(effect),
                lower=float(lo), upper=float(hi), **meta)


def paired_change(left, right, draws):
    def slopes(term):
        num, den = term
        d = den[draws].sum(1)
        if (den > 1.e-10).sum() < 11 or np.any(d <= 1.e-10):
            return None
        return float(num.sum()/den.sum()), num[draws].sum(1)/d
    a, b = slopes(left), slopes(right)
    if a is None or b is None:
        return None
    return a[0]-b[0], a[1]-b[1]


def play_frames(df):
    from .. import week17_social_2 as play
    reverse = df.copy()
    reverse['start_time'] = pd.Timestamp(0, tz='UTC') - (
        df.start_time-pd.Timestamp(0, tz='UTC'))
    for field in ('day', 'beep'):
        reverse[field] = -df[field].astype(float)
    f = play.prepare('0076', df.copy())
    r = play.prepare('0076', reverse)
    for a, b in zip(f[:3], r[:3]):
        b = b.assign(time=-b.time)
        z = a.merge(b, on=['who', 'time'], suffixes=('_f', '_r'), validate='one_to_one')
        require(z.x_f.equals(z.x_r) and z.pleasant_f.equals(z.pleasant_r)
                and (z.dt_f > 0).all() and (z.dt_r > 0).all(), 'Unmatched center')
        yield z.sort_values(['who', 'time']).reset_index(drop=True)


def play_slope(z, suffix, g):
    x, y, p, baseline = (coef.z(z[v+suffix]) for v in ('x', 'outcome', 'pleasant', 'base'))
    age = z['age'+suffix].to_numpy()
    dt = z['dt'+suffix].to_numpy()
    cov = [p, p*p, baseline, dt, np.exp(-.45*age)*baseline]
    if z.attrs['rotating']:
        cov.append(age)
    return coef.partial(x, y, cov, g, (g,))


def play_rows(df):
    blocks = list(play_frames(df))
    labels = ('approach', 'self-esteem', 'productivity')
    require(len(blocks) == len(labels), 'Diary outcomes')
    roster = sorted({k for z in blocks for k in z.who})
    n = len(roster)
    if n < 11:
        return [held('play', 'too few people', people=n)]
    ids = dict(zip(roster, range(n)))
    draws = np.random.default_rng(SEEDS['PLAY']).integers(n, size=(2000, n))
    results, ok, used, contributors = [], [], [], set()
    for i, (label, z) in enumerate(zip(labels, blocks)):
        z.attrs['rotating'] = bool(i)
        if (z.groupby('who').x_f.nunique() >= 2).sum() < 11:
            results.append(held(label, 'insufficient repeated centers', observations=len(z)))
            continue
        group = z.who.map(ids).to_numpy(int)
        levels, g = np.unique(group, return_inverse=True)
        terms = []
        for suffix in ('_f', '_r'):
            full = np.zeros((2, n))
            full[:, levels] = play_slope(z, suffix, g)
            terms.append(full)
        people = np.flatnonzero((terms[0][1] > 1.e-10) & (terms[1][1] > 1.e-10))
        change = paired_change(*terms, draws)
        if len(people) < 11 or change is None:
            results.append(held(label, 'insufficient paired variation', observations=len(z)))
            continue
        signature = digest(list(zip(z.who.tolist(), z.time.tolist())))
        rec = describe(label, *change, len(people), len(z), signature)
        results.append(rec)
        if rec['status'] == 'descriptive':
            ok.append(change)
            contributors.update(people)
            used.append(signature)
    if len(ok) == 3:
        weights = 1/np.array([np.var(b, ddof=1) for _, b in ok])
        mean = np.average([m for m, _ in ok], weights=weights)
        draws = np.average(np.array([b for _, b in ok]), axis=0, weights=weights)
        results.append(describe('pooled', mean, draws, len(contributors),
                                sum(map(len, blocks)), digest(used)))
    else:
        results.append(held('pooled', 'requires all three carry comparisons'))
    return results

def gap_fit(tag, data, order):
    from .. import week17_nonfung_1 as nf
    groups = dict(zip(order, range(len(order))))
    folds = np.arange(len(order)) % 5
    fold = folds[data.cluster.map(groups).to_numpy(int)]
    if len(set(fold)) < 5:
        return held(tag, 'missing fold')
    gaps = data.elapsed.to_numpy()
    require(np.all(gaps > 0), 'Unordered exposure')
    cut = np.array([np.median(gaps[fold != j]) for j in range(5)])
    near = gaps <= cut[fold]
    arms = [data.loc[near], data.loc[~near]]
    available = []
    for arm in arms:
        varied = arm.groupby('who').x.nunique()
        available.append(set(varied.index[varied >= 2]))
    common = available[0] & available[1]
    if len(common) < 11:
        return held(tag, 'too few people on both sides', people=len(common))
    aligned = [arm.loc[arm.who.isin(common)] for arm in arms]
    fits = [nf.fit(arm, groups, folds, 1) for arm in aligned]
    if any(term is None for term in fits):
        return held(tag, 'one half lacks independent fold support')
    ids = np.array(sorted(groups[k] for k in common))
    if any(np.any(arm[1][ids] <= 1.e-9) for arm in fits):
        return held(tag, 'unequal information on the common roster')
    draws = np.random.default_rng(SEEDS['GAP']).choice(ids, size=(2000, len(ids)))
    diff = paired_change(fits[0][:2], fits[1][:2], draws)
    if diff is None:
        return held(tag, 'unsupported person draws')
    return describe(tag, *diff, len(ids), sum(map(len, aligned)),
                    digest([a[2][-1] for a in fits]), near_rows=len(aligned[0]),
                    far_rows=len(aligned[1]), cut_digest=digest(cut.tolist()))


def gap_rows():
    from .. import week17_nonfung_1 as nf
    path = nf.m.key.inventory()['prompt']
    frame = pd.read_table(path, usecols=nf.m.COLUMNS['prompt'], dtype={'id': str})
    frame['created_esm'] = pd.to_datetime(frame.created_esm, utc=True)
    parts = dict(nf.components('prompt', frame))
    order = sorted({k for table in parts.values() for k in table.cluster})
    parent = read(w.completed('NONFUNG-1')/'RESULT.json')
    for key in ('contest', 'task'):
        ref, = [r for r in parent['rows'] if r['key'] == ['prompt', key, 1]]
        if 'fold' in ref:
            require(ref['fold'] == digest(order), 'Changed 0057 folds')
    return [gap_fit(k, parts[k], order) for k in ('contest', 'task')]


def voice_gain(x, voice, donor, y, speaker, cluster, fold):
    from .. import week17_ridge as m
    gain, base, _, shared, decisions = m.speech(x, voice, y, speaker, cluster, fold)
    centered = m.center(voice, speaker)
    swapped = np.zeros_like(y)
    for j, (_, a, b) in zip(np.unique(fold), decisions):
        train = fold != j
        held_out = ~train
        signal = centered.copy()
        signal[held_out] = donor[held_out]
        first, second = m.speech_features(x, signal, y, train)
        mean = y[train].mean(0)
        target = y-mean
        swapped[held_out] = (mean + m.ridgepath(first, target, train, held_out)[a]
                             + m.ridgepath(second, target, train, held_out)[b])
    placebo = (((y-base)**2-(y-swapped)**2)/(2*shared)).mean(axis=1)
    return gain, gain-placebo


def voice_rows(tick):
    from .. import week17_derive_1 as lead
    from .. import week17_ridge as m
    raw = lead.raw
    enc = raw.view.encoder()
    rows = lead.sample('1P-IS', enc, raw.axes(enc))
    parent = read(w.completed('DERIVE-1')/'RESULT.json')['primary']
    keys = [row[0] for row in rows]
    fold = np.array([r[3] for r in rows])
    require(parent['membership'] == digest(keys) and parent['fold_hash'] == digest(fold.tolist())
            and len(keys) == len(set(keys)) == parent['sides'] == 446, 'Speech roster drift')
    table, layout = lead.roster('1P-IS')
    pairs = {k: other for k, _, _, _, other in layout}
    _, mt, ma = raw.sources()
    cache = {r[0]: r[5] for r in rows}

    def lines(k, tag):
        return raw.view.lines(raw.view.payload(mt.parent.resolve(), table[tag][k]))

    donor_ids, signals, missing = [], [], 0
    for i, key in enumerate(keys):
        other = pairs[key]
        require(other != key and other.rsplit('_', 1)[0] == key.rsplit('_', 1)[0],
                'Mismatched conversation')
        if other not in cache:
            cache[other] = None
            if all(table[t].get(other, {}).get('bytes') for t in ('audio', 'transcript', 'vad')):
                words = re.findall('[a-z]+', ' '.join(v['transcript'] for v in
                                  lines(other, 'transcript')).casefold())
                if words:
                    pcm = raw.view.audio(raw.view.payload(ma.parent.resolve(), table['audio'][other]))
                    seconds = len(pcm)/8000
                    cache[other] = raw.acoustics(pcm, raw.view.intervals(lines(other, 'vad'), seconds),
                                                raw.view.intervals(lines(key, 'vad'), seconds), len(words))
        if cache[other] is None:
            missing += 1
        else:
            donor_ids.append(lead.graph.parse(other)[2])
            signals.append(cache[other])
        if i % 20 == 0:
            tick('matched sides', i)
    if missing:
        return [held('voice', 'incomplete partner measurements', missing=missing, sides=len(keys))]
    def index(v):
        locate = {k: j for j, k in enumerate(sorted(set(v)))}
        return np.array([locate[k] for k in v])
    speaker = index([r[1] for r in rows])
    cluster = index([r[2] for r in rows])
    donors = index(donor_ids)
    require(all(len(set(fold[donors == k])) == 1 for k in set(donors)), 'Speaker crossover')
    x, voice, y = (np.stack([r[j] for r in rows]) for j in (4, 5, 6))
    gain, delta = voice_gain(x, voice, m.center(np.stack(signals), donors), y, speaker, cluster, fold)
    require(abs(float(gain.mean())-parent['estimate']) < 1.e-6, 'Parent estimate changed')
    boot = lead.bank.resample(np.random.default_rng(SEEDS['VOICE']), delta, cluster)
    return [describe('voice', delta.mean(), boot, len(set(speaker)), len(keys),
                     digest(keys), groups=len(set(cluster)))]


def gate_review(parent):
    check = gate.audit(parent)
    require(check['passed'] == (parent not in HELD), 'Different parent control decision')
    for k in (parent, 'CHECK17-'+parent):
        d, _, _ = gate.authenticated(k)
        if parent in HELD:
            require(read(d/'RESULT.json')['primary']['status'] == 'held', 'Control disagreement')
    return check


def fixture(u):
    if u == JOIN:
        require(set(UNITS) == {'W17-'+k for k in w.EXTRA} and len(UNITS)==5, 'Extension roster')
        return dict(parents=5, held=sorted(HELD))
    parent = UNITS[u]
    tag = u.split('-')[-1]
    if parent in HELD:
        audit = gate_review(parent)
        require(audit['reasons'] and audit['panels'] % 200 == 0, 'Parent refusal lost')
        return dict(parent=parent, refused=True, panels=audit['panels'], review=digest(audit))
    rng = np.random.default_rng(172899)
    if tag == 'GAP':
        who = np.repeat(np.arange(30), 24)
        a = np.arange(len(who))
        x, y, p, q, z = rng.normal(size=(5, len(who)))
        near = (a%2 == 0)
        data = pd.DataFrame(dict(who=who, cluster=who, origin=a, after=a+1, x=x, p=p,
                                 q=q, b0=z, elapsed=1.+(~near)*2., y=near*x+.2*y))
        order = list(range(30))
        left = gap_fit('plant', data, order)
        right = gap_fit('reverse', data.assign(y=-data.y), order)
        require(left['lower']>0 and right['upper']<0 and
                np.isclose(left['estimate'], -right['estimate']) and
                gap_fit('tie', data.assign(elapsed=1.), order)['status']=='unsupported',
                'Paired median test')
    elif tag == 'VOICE':
        from .. import week17_ridge as m
        sp = np.repeat(np.arange(60), 4)
        f = (sp//2)%5
        x = rng.normal(size=(len(sp),21))
        v = rng.normal(size=(len(sp),8))
        signal = m.center(v,sp)
        y = signal[:,:2]+.15*rng.normal(size=(len(sp),2))
        _, tie = voice_gain(x,v,signal,y,sp,sp//2,f)
        _, alt = voice_gain(x,v,signal[np.arange(len(sp))^4],y,sp,sp//2,f)
        require(np.max(np.abs(tie)) < 1.e-10 and alt.mean() > .1, 'Voice swap support')
    elif tag == 'PLAY':
        from .. import week17_play as spec
        frame = spec.artificial('0076', n=32).sort_values(['id','day','beep']).reset_index(drop=True)
        signal = frame.interaction_playful.to_numpy()
        frame['want_other_people'] = np.roll(signal,1)+.12*rng.normal(size=len(frame))
        alt = play_rows(frame)
        inv = play_rows(frame.assign(want_other_people=-frame.want_other_people))
        require(alt[0]['lower']>0 and inv[0]['upper']<0 and
                np.isclose(alt[0]['estimate'], -inv[0]['estimate']) and
                play_rows(frame[frame.id=='0'])[0]['status']=='unsupported','Paired carry')
    else:
        raise ValueError('Unknown extension')
    require(describe('tie', 0., np.zeros(2000), 11, 22, 'test')['status']=='unsupported',
            'Collapsed draws')
    return dict(parent=parent, seed=SEEDS[tag], synthetic=True, draws=2000, signed=True)


def inputs(u):
    from .. import week17_r3 as r3
    files = [PLAN, Path(coef.__file__), Path(gate.__file__), Path(r3.__file__),
             Path(__file__), REPO/'tools/week17_r4.py', REPO/'tools/week17_recover.py']
    names = list(UNITS) if u == JOIN else [u]
    for name in names:
        parent = UNITS[name]
        for ref in (parent+'-cal', parent, 'CHECK17-'+parent):
            d, _, _ = gate.authenticated(ref)
            files.extend([d/f for f in ('RESERVATION.json','RESULT.json','COST.json',
                                        'EXECUTE_JOB_USAGE.json','CHECKS.json','COMPLETE.json')])
            files.append(w.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
        if u == JOIN:
            continue
        origins = []
        if parent == 'DERIVE-1':
            from .. import week17_derive_1 as lead
            files.extend([Path(lead.__file__), *lead.inputs('W17-'+parent)])
            origins.extend(lead.raw.sources())
        elif parent == 'SOCIAL-2':
            from .. import week17_social_2 as play
            files.extend([Path(play.__file__), Path(play.spec.__file__)])
            origins.append(play.spec.path('0076'))
        elif parent == 'NONFUNG-1':
            from .. import week17_nonfung_1 as nf
            files.extend([Path(nf.__file__), Path(nf.m.__file__), Path(nf.m.key.__file__)])
            origins.append(nf.m.key.inventory()['prompt'])
        spec = read(w.STATE/'reviews'/read(w.completed(parent)/'RESERVATION.json')['review']['review'])
        for path in origins:
            require(spec['pins'].get(str(path.resolve())) == filehash(path), 'Source pin mismatch')
            files.append(path)
    return sorted(set(files))


def join():
    from .. import week17_r3 as r3
    rows = {}
    for u, parent in UNITS.items():
        d = r3.finished(u)
        done = read(d/'COMPLETE.json')
        data = read(d/'cell-proof.json')['data']
        require(data['parent']==parent and data['gate']==gate_review(parent)
                and data['rows'] and not data['release'], 'Parent record changed')
        for row in data['rows']:
            require((row['status']=='refused')==(parent in HELD), 'Gate conflict')
        rows[u] = filehash(d/'COMPLETE.json')
    return dict(parts=rows, release=False)


def assemble(u,d,token,replay=False):
    def tick(stage,n=0):
        atomic(d/'WORK.json',dict(stage=stage,at=now(),completed=n))
    f = d/'cell-proof.json'
    if not replay:
        tick('control verification')
        if u == JOIN:
            data = join()
        else:
            parent = UNITS[u]
            audit = gate_review(parent)
            tick('checked parent')
            if not audit['passed']:
                rows = [dict(label=u, status='refused', reasons=audit['reasons'])]
            elif parent == 'SOCIAL-2':
                from .. import week17_social_2 as play
                rows = play_rows(play.load('0076'))
            elif parent == 'NONFUNG-1':
                rows = gap_rows()
            else:
                require(parent=='DERIVE-1', 'No eligible extension')
                rows = voice_rows(tick)
            data = dict(parent=parent, gate=audit, rows=rows, release=False)
        freeze(f,dict(unit=u,token=token,data=data,checksum=digest(data)))
    proof = read(f)
    data = proof['data']
    require(proof['token']==token and proof['unit']==u and proof['checksum']==digest(data)
            and not data['release'], 'Checkpoint authentication')
    if u == JOIN:
        require(data==join(), 'Join changed')
    else:
        require(data['parent']==UNITS[u] and data['gate']==gate_review(UNITS[u])
                and data['rows'], 'Parent control missing')
        for row in data['rows']:
            require(row['status'] in {'refused','unsupported','descriptive'} and
                    (row['status']=='refused')==(UNITS[u] in HELD), 'Status')
            if row['status']=='descriptive':
                require(row['draws']==2000 and row['people']>=11 and row['membership']
                        and np.isfinite([row['lower'],row['estimate'],row['upper']]).all()
                        and row['lower']<row['upper'], 'Insufficient support')
    return dict(unit=u,sample=len(UNITS) if u==JOIN else 1,
                rows=[dict(checked=True,release=False)],
                limit='Workstation only. An extension cannot reopen a held parent or change a primary decision.')
