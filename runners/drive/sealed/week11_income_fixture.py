"""Invented SPSS records for the two-host IS27 rehearsal. No source input."""
from hashlib import sha256
import numpy as np
import pandas as pd
from runners.drive.sealed import week8_sld5 as loss

def make(root, options):
    import pyreadstat
    keys=np.arange(1,401)
    group=(keys-1)//80
    frames=[]
    for w in (1,2,3):
        f=pd.DataFrame(np.nan,index=pd.Index(keys,name='M2ID'),columns=[c for c in loss.fields(w) if c!='M2ID'])
        f['M2FAMNUM']=(keys-1)//2+1
        for c in loss.old.PURPOSE[w-1]:f[c]=3.
        f[loss.STATUS[w-1]]=1
        frames.append(f)
    a,b,c=frames
    a[loss.AGE]=40+((keys-1)%3)*10
    a['A1PI_MO'],a['A1PI_YR']=6,1995
    for f,pre,year in ((b,'B1',2005),(c,'C1',2015)):
        f[pre+'PIDATE_MO'],f[pre+'PIDATE_YR']=6,year
    b.loc[group==0,['B1PB19','B1PB29M','B1PB29Y']]=[4,6,2000]
    b.loc[group==1,['B1PB19','B1PB28M','B1PB28Y']]=[3,6,2000]
    c.loc[group==0,'C1PB19']=4
    c.loc[group==1,'C1PB19']=3
    c.loc[group==2,['C1PB19','C1PB29M','C1PB29Y']]=[4,6,2010]
    rung=(keys-1)%10+1
    b['B1STINC1']=c['C1STINC']=(rung-1)*30000
    b['B1SE3'],c['C1SE3']=11-rung,rung
    pins=[]
    for i,f in enumerate(frames,1):
        name='invented-wave-'+str(i)+'.sav'
        path=root/name
        pyreadstat.write_sav(f.reset_index().astype(float),str(path))
        pins.append((name,path.stat().st_size,sha256(path.read_bytes()).hexdigest()))
    known={f'{i}-{j}':160 if i==1 else 80 for i in (1,2,3) for j in (1,2)}
    return dict(files=pins,known=known,loss_counts={'1':160,'2':80,'3':80,'4':80},
                draws=options['draws'],shuffles=options['shuffles'])
