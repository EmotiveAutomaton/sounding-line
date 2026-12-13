"""Test the number of held-out feature-to-feeling patterns on the registered diaries.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null two dimensions suffice.
Under the alternative a third pattern repeats on held-out people and exceeds
the largest null-world share margin. Failure direction: noisy pleasure and
activation sliders can exaggerate a conditional gain even with two dimensions.
Verdict bands per arm, exhaustive: met, below the calibrated margin, or
unresolved. A conditional gain remains descriptive in all cases.
"""
import csv
import os
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

import numpy as np

from runners.stage14.common import read,filehash
from . import week11_topup_t22 as common, week11_topup_diary as diary
from . import week11_topup_worlds as worlds, week11_topup_t20 as t20, week11_topup_gear as gear


def core(sliders):
    cols=[];z=[]
    for x in sliders.T:
        tenths=np.searchsorted(np.quantile(x,np.arange(.1,1.,.1)),x)
        cols.extend((tenths==j).astype(float) for j in range(1,10))
        sd=x.std()
        z.append((x-x.mean())/(sd if sd>0 else 1))
    return np.column_stack([*cols,z[0]*z[1]])


def calibration(directory,shape):
    root=worlds.verified_operator('rank')
    out=directory/'pf_rank.txt'
    if out.exists():raise FileExistsError(out)
    with ZipFile(gear.TOPUP_BUNDLE) as archive:
        for p in [root/'pf_rank.py',*(root/'ops').glob('*.py')]:
            if p.read_bytes()!=archive.read(t20.PREFIX+p.relative_to(root).as_posix()):raise ValueError('Bundle changed')
    env={k:v for k,v in os.environ.items() if not k.startswith('PF_')}
    env.update(PF_OUT=str(out),PF_SHAPES=shape,PF_PROCS='2',PYTHONUTF8='1')
    subprocess.run([sys.executable,'-B',str(root/'pf_rank.py')],cwd=directory,env=env,check=True)
    lines=out.read_text('utf8').splitlines()
    cells=list(csv.DictReader((s for s in lines if s and not s.startswith('#')),delimiter='\t'))
    if {c['cell'] for c in cells}!={'TWO','TWO_FLOOR','ONE','BEND_0.15','BEND_0.3','THIRD_0.1','THIRD_0.2','THIRD_0.4'} or any(c['shape']!=shape or int(c['N_REP'])!=12 for c in cells):
        raise ValueError('Incomplete source-sized rank calibration')
    foot=[s.split('\t') for s in lines if s.startswith('# shape '+shape+'\t')]
    margin,=[float(r[2]) for r in foot if r[1]=='m_share']
    detection,=[r[2] for r in foot if r[1]=='smallest third thing found']
    recovery,=[dict(zip(r[2::2],map(float,r[3::2]))) for r in foot if r[1]=='read beyond at m_share']
    return dict(source_shape=shape,margin=margin,detection=detection,recovery=recovery,
                table=out.name,table_sha256=filehash(out),worlds_per_cell=12)


def design(unit):
    source=unit[-4:]
    if source not in ('0057','0056') or unit not in ('T91-rank-'+source,'T91-cal-'+source,'T91-cond-0057'):
        raise ValueError(unit)
    deps=[common.FEATURE_BIND,common.BIND]
    if '-cal-' not in unit:deps.append('T91-cal-'+source)
    pins=diary.pins('T91-bind')
    return dict(source=diary.SOURCE,operations=['execute'],cap=26000 if '-cal-' in unit else 3000,peak=2.8,
                inputs=[*pins,Path(common.__file__),Path(diary.__file__),*worlds.provenance('rank'),
                        worlds.verified_operator('model_compare')/'ops/op_model_compare.py'],expected=pins,requires=deps)


def fixture():
    import numpy as np
    x=np.array([[1,2],[2,2],[3,2]],float)
    c=core(x)
    if c.shape!=(3,19) or not np.all(c[:,-1]==0):raise ValueError('Tied slider or reference tenth differs')
    op=worlds.operator('rank')
    op.selftest()
    return dict(supplied_rank_selftest=True,constant_slider_and_reference_tenth=True)


def run(unit,directory,mode):
    source=unit[-4:];features,feelings=common.columns(source)
    if '-cond-' in unit:
        selected=['int_angry','int_lonely','int_proud'];sliders=['int_pleasure','int_activity']
        frame=diary.interactions(source,[*features,*selected,*sliders]);panels={}
        for name in selected:
            f=frame.dropna(subset=[*features,*sliders,name])
            x=core(f[sliders].to_numpy(float))
            panels[name]=common.compare(worlds.operator('model_compare'),f[name],x,np.column_stack((x,f[features])),f.id,
                                        f.day.to_numpy(int)%2,['core','core_plus'],2000)
        worlds.summary(directory,unit,panels=panels,limit='A noisy or nonlinear slider allows the features to add predictive value even in a two-dimensional world.')
        return
    frame=diary.interactions(source,[*features,*feelings]).dropna(subset=[*features,*feelings])
    size=frame.groupby('id').size()
    frame=frame[frame.id.isin(size[size>=6].index)]
    persons=frame.id.nunique();rows=len(frame);shape=f'{persons}:{round(rows/persons)}'
    if '-cal-' in unit:
        worlds.summary(directory,unit,people=persons,observations=rows,**calibration(directory,shape));return
    cal=read(gear.ROOT/('T91-cal-'+source)/'execute_SUMMARY.json')
    if (cal['people'],cal['observations'],cal['source_shape'])!=(persons,rows,shape):raise ValueError('Source shape changed')
    op=worlds.operator('rank')
    r=op.run(frame[feelings],frame[features],frame.id,rank=2,n_folds=10,n_shuffle=20,feeling_names=feelings,feature_names=features)
    verdict=op.verdict(r,'beyond',m=cal['margin'])
    worlds.summary(directory,unit,result=r,reading=verdict,margin=cal['margin'],detection=cal['detection'],
        limit='A third pattern could be a general dimension such as dominance. Feelings and features were answered at one prompt. A weak third pattern can fall below this diary’s sensitivity.')


check=worlds.check
