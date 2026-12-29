"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
import numpy as np
import pandas as pd
import zipfile
from .week19_run import read,need,freeze,atomic,now,sha,LOCAL,R
from . import week19_bind as b
from .week19_kernel import summarize,rng
from .week19_cal import dependency
from .week19_meaning import fixture,run_panel
PEAK=4
FILES=b.FILES+['week19_kernel.py','week19_cal.py','week19_meaning.py']
HUMAN=False
KEY=['TUCASEID','TUACTIVITY_N']
Z=['WUSAD','WUSTRESS','WUPAIN','WUTIRED']

def review(args):
    src,=args
    need(src=='atus','Only ATUS')
    arm='MEANING-1-'+src
    deps={src:dependency('model-rebind' if src=='bw' else 'wash-rebind',src)}
    if src=='atus':deps['who']=dependency('wash-rebind','who')
    return dict(arm=arm,bank=R['arms'][arm],bind=deps,structure=sha(LOCAL/'meaning-layout'/'RESULT.json'))

def archive(year,prefix,cols):
    k='atus' if prefix=='wbact' else 'who'
    entry,=[e for e in b.selected(k) if str(year) in e['path'] and b.Path(e['path']).name.startswith(prefix)]
    with zipfile.ZipFile(b.pinned(entry))as f:
        name,=[p for p in f.namelist()if p.lower().endswith('.dat')]
        with f.open(name)as g:
            return pd.read_csv(g,usecols=lambda v:v in cols,dtype={'TUCASEID':str})

def atus():
    frames=[]
    for year in (2010,2012,2013,2021):
        wb=archive(year,'wbact',KEY+['WUFNACTWTC','WUFNACTWT','WUMEANING','WUHAPPY']+Z)
        act=archive(year,'atusact',KEY+['TRCODE','TEWHERE'])
        who=archive(year,'atuswho',KEY+['TUWHO_CODE'])
        need(not wb.duplicated(KEY).any() and not act.duplicated(KEY).any(),'Unique activity')
        code=who.TUWHO_CODE
        cols=['alone','assigned','chosen']
        who=who.assign(alone=code.isin([18,19]),assigned=code.isin([59,60,61,62]),chosen=code.isin([54,20,21]))
        who=who.groupby(KEY,sort=False)[cols].max().reset_index()
        f=wb.merge(act,on=KEY,validate='one_to_one',how='left').merge(who,on=KEY,validate='one_to_one',how='left')
        need(len(f)==len(wb) and f.TRCODE.notna().all(),'Activity support')
        f[cols]=f[cols].eq(True)
        exclusive=f[cols].sum(axis=1).eq(1)
        c=f.TRCODE.astype(int).astype(str).str.zfill(6)
        f['work']=c.str.startswith('0501') & f.TEWHERE.eq(2)
        f['craft']=(c.str[:4].isin(['0203','0204','0205','0207','0208'])|c.between('120307','120312'))&f.TEWHERE.eq(1)
        f['tv']=c.eq('120303')
        f['assigned']&=exclusive
        f['chosen']&=exclusive
        f['alone']&=exclusive
        f['weight']=f['WUFNACTWTC' if 'WUFNACTWTC' in f else 'WUFNACTWT']
        f['uid']=str(year)+'-'+f.TUCASEID
        frames.append(f)
    full=pd.concat(frames,ignore_index=True)
    ids,u=pd.factorize(full.uid,sort=True)
    need(len(full)==123257 and len(u)==41467,'Full survey population')
    valid=full[['WUMEANING','WUHAPPY']+Z].isin(range(7)).all(axis=1)&full.weight.gt(0)
    nvalid=valid.groupby(full.uid).transform('sum')
    select=(valid & nvalid.ge(2)).to_numpy()
    need(select.sum()==120887 and len(set(ids[select]))==40871,'Repeated valid episode count')
    x=full[['work','craft','assigned','chosen']].astype(float)
    x['other_activity']=~(full.tv|full.work|full.craft)
    x['other_company']=~(full.alone|full.assigned|full.chosen)
    return ids[select],len(u),x.to_numpy(float)[select],full.weight.to_numpy()[select]

def execute(d,rec):
    src=rec['args'][0]
    geo=atus()
    spec=rec['parameters']['bank']
    freeze(d/'STRUCTURE.json',dict(subjects=geo[1],episodes=len(geo[0]),source=src))
    panels={}
    for j in range(200):
        a=[v for mode in ('hedonic','curvature','plant') for v in run_panel(geo,src,j,mode,spec['doses'])]
        freeze(d/'work'/f'{j:04d}.json',dict(panel=j,statistics=a))
        panels[j]=a
        if j%5==4:atomic(d/'STEP.json',dict(source=src,at=now(),completed=j+1))
    return dict(release=False,human_fold=False,arm=rec['parameters']['arm'],structure=sha(d/'STRUCTURE.json'),
                panels={str(i):sha(d/'work'/f'{i:04d}.json')for i in panels},decision=summarize(panels,spec))
