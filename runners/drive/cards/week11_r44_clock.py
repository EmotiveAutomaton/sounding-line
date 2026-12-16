"""Compare the literal and answered diary clocks before selecting a sequence."""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import filehash
from . import week11_topup_diary as diary, week7_answered_v1 as clock
from . import week11_topup_t21 as weights

SOURCE = 'OpenESM 0057 and 0056, Wave 1 answered prompts and interaction reports'


def pins(unit):
    fixture()
    inputs = diary.pins('T21-bind' if unit == 'U27-bind' else 'T43-bind')
    for mod in (diary, clock, weights):
        path = Path(mod.__file__)
        inputs[path] = filehash(path)
    return inputs


def answered(k, columns):
    f = diary.previous.get(k, [*clock.CLOCKS, 'beep', 'interaction', *columns])
    order, audit = clock.chronology(f[list(clock.CLOCKS)], include_validity=True)
    ordered = f.loc[order.index[order.valid_clock]].copy()
    ordered['answered'] = ordered.ended_esm.map(clock.seconds)
    return ordered, audit


def pairs(f, days=0, partner=False):
    ok = f.id.eq(f.id.shift()) & f.day.diff().between(0, days)
    if partner:
        kind = f[diary.PARTNERS].bfill(axis=1).iloc[:, 0]
        ok &= kind.eq(kind.shift())
    return ok


def support(f, ok):
    return dict(pairs=int(ok.sum()), people=int(f.loc[ok, 'id'].nunique()))


def ruling(coverage, agreement):
    return 'answered' if coverage < .5 or (agreement is not None and agreement >= .95) else 'disagree'


def fixture():
    x = pd.DataFrame(dict(id=[1,1,1,2,2], day=[1,1,2,2,4]))
    for key in diary.PARTNERS:
        x[key] = [2,1,1,1,1]
    assert support(x, pairs(x, 1, True)) == dict(pairs=1, people=1)
    assert pairs(x).sum() == 1 and pairs(x, 1).sum() == 2
    assert ruling(.5, .94) == 'disagree' and ruling(.49, None) == 'answered'
    assert ruling(1, .95) == 'answered'


def compare():
    fields = ['int_angry','int_sad','status_respected','status_admired','comfort',*diary.PARTNERS]
    raw = diary.previous.get('0057', ['id','interaction','day','beep',*diary.PARTNERS])
    raw = raw.loc[raw.interaction.eq(1)]
    literal, audit = diary.clock.usable_clock(raw, True)
    literal = literal.sort_values(['id','day','beep'])
    f, clock_audit = answered('0057', fields)
    inter = f.loc[f.interaction.eq(1)].copy()
    inter['ordinal'] = inter.groupby(['id','day']).cumcount() + 1
    complete = inter[['int_angry','int_sad','status_respected','status_admired','comfort']].notna().all(axis=1)
    counted = pairs(inter, 1) & complete & complete.shift(fill_value=False)
    counts = dict(literal_partner=support(literal, pairs(literal, 1, True)),
                  answered_partner=support(inter, pairs(inter, 1, True)),
                  answered_rge1=support(inter, counted),
                  answered_all=support(f, pairs(f)))
    if counts['answered_rge1'] != dict(pairs=33648, people=1813):
        raise ValueError('Prior RGE1 adjacency failed to reproduce')
    coverage = float(raw.beep.notna().mean())
    for name, frame in [('both_branches', f), ('interaction', inter)]:
        valid = pairs(frame) & frame.beep.notna() & frame.beep.shift().notna()
        correct = valid & frame.beep.diff().gt(0)
        counts[name] = dict(**support(frame, valid), rising=int(correct.sum()),
                            share=float(correct.sum()/valid.sum()) if valid.any() else None)
    return dict(decision=ruling(coverage, counts['both_branches']['share']), cells=counts,
                interaction_rows=len(raw), numbered_rows=int(raw.beep.notna().sum()),
                numbered_share=coverage, literal_filter=audit, clock_excluded=int(clock_audit['clock_excluded_people']))


def within(x, y, ids):
    f = pd.DataFrame({'x': x,'y': y,'id': ids}).dropna()
    z = f[['x','y']] - f.groupby('id')[['x','y']].transform('mean')
    value = z.x.corr(z.y)
    return float(value) if np.isfinite(value) else None


def sequence(k):
    extra = diary.fields(k, ['occup_angry','occup_ashamed','occup_superior'])
    f, _ = answered(k, ['int_superior','int_angry','int_ashamed','status_respected',*extra])
    z = f.loc[f.interaction.eq(1)]
    data = {}
    for name, frame, score in [('interaction',z,z.status_respected),
                               ('all',f,f.int_superior.where(f.interaction.eq(1), f.occup_superior))]:
        valid = pairs(frame) & score.notna() & score.shift().notna()
        data[name] = dict(**support(frame, valid), two_pairs=int(frame.id[valid].value_counts().ge(2).sum()),
                          repeat=within(score[valid], score.shift()[valid], frame.id[valid]))
    data['other_branch_items'] = extra
    return data


def learning_clock():
    f, _ = answered('0057', ['status_criticised', *diary.PARTNERS])
    a = f[f.interaction.eq(1)].copy()
    a['kind'] = a[diary.PARTNERS].bfill(axis=1).iloc[:, 0]
    gap = a.groupby(['id','kind']).day.shift(-1) - a.day
    cells = {}
    for code, label in diary.previous.PARTNER.items():
        use = a.kind.eq(code) & a.status_criticised.gt(1) & gap.notna()
        cells[label] = dict(**support(a, use), same=int((use & gap.eq(0)).sum()),
                            next=int((use & gap.eq(1)).sum()), later=int((use & gap.gt(1)).sum()))
    days = a[['id','day']].drop_duplicates().copy()
    days['half'] = weights.halves(days)[1]
    middle = days.groupby(['id','half']).day.median().unstack().dropna()
    return dict(cells=cells, decision='answered', people_with_both_halves=len(middle),
                gap_quartiles=diary.quartiles(middle[1]-middle[0]))


def bind(unit, directory):
    if unit == 'U10-clock':
        return compare()
    if unit == 'U12-clock':
        return learning_clock()
    return dict(decision='answered', cells={k:sequence(k) for k in ('0057','0056')})
