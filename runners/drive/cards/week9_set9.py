"""Week 9 SET9 entry; see the registered row design."""
from collections import Counter
from pathlib import Path
import numpy as np
from . import week9_dating as science
from . import week9_dating_checks as splits
from .week9_local import checked as check
from runners.stage14.common import read

PARENT='SET9-dating-recovered-FM'
HALVES={f'SET9-HLF1-rater-half{i}':i for i in (0,1)}
SHUFFLE='SET9-NUL10-within-rater'


def design(unit):
    if unit in HALVES or unit==SHUFFLE:
        info=science.design('SET9','SET9-dating')
        summary=science.local.bundle.gear.ROOT/PARENT/'execute_SUMMARY.json'
        return info|dict(requires=[PARENT],inputs=[*info['inputs'],Path(splits.__file__),summary],
                         cap=4500 if unit in HALVES else 12000)
    if unit in ("SET9-dating-recovered", "SET9-dating-recovered-FM"):
        return science.design("SET9","SET9-dating") | {"requires":[]}
    return science.design("SET9", unit)


def fixture():
    return dict(science.fixture(),**splits.fixture())


def run(unit, directory, mode):
    if unit not in HALVES and unit!=SHUFFLE:
        return science.run("SET9", unit, directory, mode)
    panel,_=science.panel('SET9')
    if unit in HALVES:
        if not (panel.iid==panel.iid.astype(int)).all():
            raise ValueError('Dating IDs differ from the registered integer source keys')
        panel=panel.loc[panel.iid.astype(int).map(splits.half)==HALVES[unit]].copy()
    control=science.positive_control(panel)
    counts=dict(people=panel.iid.nunique(),partners=panel.pid.nunique(),occasions=len(panel))
    result=science.settings(panel)
    if unit==SHUFFLE:
        truth=read(science.local.bundle.gear.ROOT/PARENT/'execute_SUMMARY.json')['readings']['decisions']
        if result['decisions']!=truth:
            raise ValueError('Original rater decisions differ before shuffling')
        choices=panel.dec.to_numpy(copy=True)
        groups=list(panel.groupby('iid').indices.values())
        rng=np.random.default_rng(40)
        tallies={k:Counter() for k in truth}
        for _ in range(200):
            panel['dec']=splits.shuffled(choices,groups,rng)
            for k,v in science.settings(panel)['decisions'].items():
                tallies[k][v['verdict']]+=1
        if any(sum(v.values())!=200 for v in tallies.values()):
            raise ValueError('Incomplete null accounting')
        counts['draws']=200
        result={'comparisons':{k:dict(parent=v['verdict'],by_verdict=dict(tallies[k]),
                                     same_as_parent=tallies[k][v['verdict']]) for k,v in truth.items()}}
    science.local.summary(directory,mode,counts,dict(within_rater_attractiveness_slope=control),result)
