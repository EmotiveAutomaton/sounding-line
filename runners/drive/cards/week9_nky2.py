"""Need frustration and recalled mood in two ratings-only study projections.

DESIGN CHECK (2026-11-29)
Lessons read: LESSONS sections 2, 3 and 5; CONTROLS section 6.
Gates, null/alternative/direction: a general bad memory may correlate every
frustration with every negative feeling, so a positive own-cell association
alone is insufficient. A specific link must exceed that need's cross-mood
average as well. Under the null of equally nonspecific negative mood the
expected own-minus-cross margin is zero even when the own association is
positive. Under the alternative, the matched feeling has a larger positive
association than the other feelings; the expected margin is positive.
Each frustration must correlate negatively with happiness
before the reading proceeds. A reversed or absent control voids the unit.
Verdict bands per arm, exhaustive: use the supplied above rule for the two
registered pairs. Positive own and own-minus-cross lower bounds meet it.
A negative upper cross-margin misses it. Overlap is undecided. A missing
cell is void. The separate condition contrasts report their own uncertainty.
"""
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from . import week9_ratings as source, week9_block2_game as calibration
from . import week9_local as local, week9_replay

ADMIT="NKY2-episode-ratings-admission"
STUDY="NKY2-episode-comparisons"
REPLAYS={"NKY2-own-cross-replay":"own_cross","NKY2-cell-contrast-replay":"cell_contrast"}


def design(unit):
    if unit in REPLAYS:
        return calibration.replay_design("NKY2",2200)
    if unit not in (ADMIT,STUDY):
        raise ValueError("Unknown need-support unit")
    patterns=[f"Study {s} - *.{ext}" for s in ("1c","2b") for ext in ("dat","docx")]
    files,pins=source.inputs(source.NEED,patterns)
    return local.design("NKY2","Need-support Studies 1c and 2b, CC0",
            [*files,Path(calibration.__file__)],pins,1000 if unit==ADMIT else 13000,1.,
            [] if unit==ADMIT else [ADMIT,*REPLAYS])


fixture=source.fixture


def run(unit,directory,mode):
    if unit in REPLAYS:
        return calibration.replay(REPLAYS[unit],directory,mode)
    f,counts=source.episodes()
    study=f.study.eq("2b").to_numpy()
    if not set(f.loc[study,"nscond"].dropna().unique())<={1,2} or not study.any() or study.all():
        raise ValueError("Study or condition mapping differs")
    mood=np.column_stack([f[["depressed","unhappy"]].mean(axis=1,skipna=False),f.worried,
                          f[["angry","frustrated"]].mean(axis=1,skipna=False)])
    happy=f[["happy","joyful","pleased","enjoyment"]].mean(axis=1,skipna=False)
    needs={s:np.column_stack([f[[f"{n}{s}{i}" for i in range(1,4)]].mean(axis=1,skipna=False)
                              for n in "rac"]) for s in "fs"}
    controls={n:float(spearmanr(needs["f"][:,j],happy,nan_policy="omit").statistic)
              for j,n in enumerate(("relatedness","autonomy","competence"))}
    if not all(x<0 for x in controls.values()):
        raise ValueError("Frustration-happiness control failed")
    values={"source_binding":"two disjoint study files, one episode per person"}
    if unit==STUDY:
        pairs=[(0,0),(1,2)]
        own=local.bundle.operator("own_cross")
        for label,r in needs.items():
            table=own.run(r,mood,pairs,np.arange(len(f)),covariates=study[:,None].astype(float),B=2000,seed=39)
            values[label]=dict(table=table,decisions=[own.verdict(table,p,"above") for p in pairs] if label=="f" else [])
        contrast=local.bundle.operator("cell_contrast")
        cond=f.loc[study,"nscond"].to_numpy()
        columns=np.column_stack([mood,happy])[study]
        for j,name in enumerate(("depressed_unhappy","worried","angry_frustrated","happy")):
            y=columns[:,j]
            sd=np.nanstd(y)
            if not sd>0:
                values["condition_"+name]={"void":True,"reason":"constant response"}
                continue
            values["condition_"+name]=contrast.run((y-np.nanmean(y))/sd,cond==1,cond==2,
                np.zeros(len(y),int),np.arange(len(y)),B=2000,seed=39)
    local.summary(directory,mode,counts,controls,values)


def check(unit,directory):
    return week9_replay.check(unit,directory) if unit in REPLAYS else local.checked(unit,directory)
