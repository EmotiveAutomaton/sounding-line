"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
from .week19_run import need,read,now,LOCAL,sha
from . import week19_meaning as m
from .week19_cal import dependency
import pandas as pd
import numpy as np
HUMAN=False
PEAK=1
FILES=m.FILES+['week19_meaning.py']
def fixture():return m.fixture()
def review(args):
    need(args==['atus','ew'],'Target')
    return {k:dependency('wash-rebind',k)for k in ('atus','who','ew')}

def execute(d,rec):
    totals=[]
    for year in [2010,2012,2013,2021]:
        f=m.archive(year,'wbact',m.KEY+['WUFNACTWTC','WUFNACTWT','WUMEANING','WUHAPPY']+m.Z)
        good=f['WUFNACTWTC' if 'WUFNACTWTC' in f else 'WUFNACTWT'].gt(0)
        complete=f[['WUMEANING','WUHAPPY']+m.Z].isin(range(7)).all(axis=1)
        totals.append(dict(year=year,raw=[len(f),f.TUCASEID.nunique()],
                           positive=[int(good.sum()),f.loc[good].TUCASEID.nunique()],
                           valid=[int((good&complete).sum()),f.loc[good&complete].TUCASEID.nunique()]))
    p=m.b.one('ew','data study')
    f=pd.read_table(p)
    fields=['swls'+str(j)for j in range(1,6)]
    num=f.groupby('id')[fields].nunique()
    return dict(release=False,human_fold=False,years=totals,
                diary_has_change=bool(num.gt(1).any(axis=None)),
                daily_targets=[s for s in f.columns if s.endswith('_dd')and ('swl' in s or 'life' in s or 'meaning' in s)])
