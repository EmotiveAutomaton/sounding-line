"""Compare planted recovery with its null reference and describe the real count grids."""
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
import pandas as pd

from . import week9_r40 as common, week9_block2_game as game
from .week9_diaries import clocks, items
from .week9_r40 import check

WORLDS = {'INV0-game': ('carry_recovery','carry_forms',()),
          'INV0-diary': ('diary_forms','diary_forms',('0039','0064','0072','0056','0057')),
          'INV0-items': ('two_items','two_items',('0056','0057','0072','0063','0070')),
          'INV0-night': ('overnight','overnight',('0056','0057'))}


def design(unit):
    world, op, diaries = WORLDS[unit]
    paths = [Path(items.__file__), Path(clocks.__file__)]
    pins = {}
    if not diaries:
        parent = game.phone.design('SET2','SET2-phone')
        paths.extend([*parent['inputs'],Path(game.__file__)])
        pins.update(parent['expected'])
    for member in diaries:
        _,_,sources,expected = items.binding(member, [])
        paths.extend(sources)
        pins.update(expected)
    return common.design('Constructed '+world+' and roster counts', paths, pins, 48000, 1.8, [op])


def play_counts(person):
    n = np.unique(person, return_counts=True)[1]
    return {label:int(((n>=lo)&(n<=hi)).sum()) for label,lo,hi in
            [('2',2,2),('3',3,3),('4-5',4,5),('6-7',6,7),('8+',8,np.inf)]}


def clock_frame(member, fields=()):
    frame, _ = items.load(member, list(fields))
    if member in ('0056','0057'):
        path = items.binding(member, list(fields))[0]
        raw = pd.read_csv(path,sep='\t',usecols=clocks.CLOCKS,dtype={'id':str})
        clock, _ = clocks.chronology(raw,include_validity=True)
        usable = clock.loc[clock.valid_clock]
        frame = frame.reindex(usable.index[usable.index.isin(frame.index)]).copy()
        frame['hour'] = (usable.answered.reindex(frame.index) % 86400) / 3600
    return frame.dropna(subset=['ordinal'])


def diary_counts(frame):
    counts = frame.groupby('id').ordinal.nunique()
    daily = frame.groupby(['id','ordinal']).size()
    return dict(people=len(counts),person_days=len(daily),occasions=len(frame),
                median_days=float(counts.median()),median_prompts_per_observed_day=float(daily.median()),
                at_least_14_days=int((counts>=14).sum()),at_least_21_days=int((counts>=21).sum()))


def fixture():
    example = np.repeat(np.arange(6),[2,3,4,5,7,8])
    assert list(play_counts(example).values())==[1,1,2,1,1]
    counts=diary_counts(pd.DataFrame({'id':[0,0,0,1],'ordinal':[1,1,2,1]}))
    assert (counts['people'],counts['person_days'],counts['occasions'])==(2,3,4)
    return dict(constructed=True, disjoint_play_bands=True, repeated_prompts_count_separately=True)


def run(unit, directory, mode):
    world, op, members = WORLDS[unit]
    if members:
        counts={m:diary_counts(clock_frame(m)) for m in members}
    else:
        with np.load(game.phone.game.SRC/'task.npz',allow_pickle=False) as original:
            keep, person, _ = game.phone.tr1.roster(original)
        counts=dict(people=len(np.unique(person)), plays=len(keep), bands=play_counts(person))
    table=directory/('pf_'+world+'.txt')
    script=common.bundle.BASE/('pf_'+world+'.py')
    with (directory/'world.log').open('wb') as log:
        subprocess.run([sys.executable,'-B',str(script)],cwd=common.bundle.BASE,check=True,
                       env=dict(os.environ,PF_OUT=str(table.resolve())),stdout=log,stderr=subprocess.STDOUT)
    actual=table.read_text('utf-8').splitlines()
    reference=table.with_name(table.name)
    reference=(common.bundle.BASE/reference.name).read_text('utf-8').splitlines()
    if not actual or not any(line and not line.startswith('#') for line in actual):
        raise ValueError('Made world produced no table')
    readings=dict(rows=sum(bool(line) and not line.startswith('#') for line in actual)-1,
                  reference_matches=(actual==reference), operator=op)
    if unit=='INV0-game':
        df=pd.read_csv(table,sep='\t',comment='#')
        mids=df[df.spread=='MID']
        readings['recovery']=[dict(form=r.G,plays=int(r.plays),setting=r.setting,recovery=r.rec_mean,
                                   fraction_clearing=r.clears,usable=bool(r.clears>=.95)) for r in mids.itertuples()]
    common.finish(directory,counts,fixture(),readings,[table.name])

