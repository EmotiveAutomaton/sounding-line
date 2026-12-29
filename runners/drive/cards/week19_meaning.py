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
PEAK=4
FILES=b.FILES+['week19_kernel.py','week19_cal.py']
HUMAN=False
KEY=['TUCASEID','TUACTIVITY_N']
Z=['WUSAD','WUSTRESS','WUPAIN','WUTIRED']

def review(args):
    src,=args
    arm='MEANING-1-'+src
    deps={src:dependency('model-rebind' if src=='bw' else 'wash-rebind',src)}
    if src=='atus':deps['who']=dependency('wash-rebind','who')
    return dict(arm=arm,bank=R['arms'][arm],bind=deps)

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
        wb=archive(year,'wbact',KEY+['WUFNACTWTC','WUFNACTWT'])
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
    need(len(full)==120887 and len(u)==40871,'ATUS release counts')
    select=full.weight.gt(0).to_numpy()
    x=full[['work','craft','assigned','chosen']].astype(float)
    x['other_activity']=~(full.tv|full.work|full.craft)
    x['other_company']=~(full.alone|full.assigned|full.chosen)
    return ids[select],len(u),x.to_numpy(float)[select],full.weight.to_numpy()[select]

def layout(src):
    if src=='atus':return atus()
    if src=='bw':
        base=pd.read_csv(b.one('bw','baseline'),usecols=['ID'],dtype=str).ID
        idx=pd.Index(base)
        groups=[]
        for t in range(1,8):
            fields=['str.satis_1','str.satis_2','str.satis_3']+['emotions.daily_'+str(j)for j in range(1,10)]
            f=pd.read_csv(b.one(src,'followup'+str(t)+' '),usecols=['ID']+fields,dtype={'ID':str})
            need(f.ID.is_unique and f.ID.isin(idx).all(),'Daily key')
            groups.append(idx.get_indexer(f.ID[f[fields].notna().all(1)]))
        return np.concatenate(groups),len(base),None,None
    if src=='0063':
        fields='good_at_this social_company chose_doing feels_like_obligation happy satisfied cheerful tired down anxious goal_pursuit inspired'.split()
        p=b.one(src,'0063_vanwoerkom_ts')
    elif src=='0075':
        fields='needs_competence_satisfied needs_relatedness_satisfied needs_autonomy_satisfied affective_valence life_satisfaction'.split()
        p=b.one(src,'0075_ballou_ts')
    else:
        fields=[f'{a}_sat_{j}_dd' for a in ('com','rel','aut') for j in range(1,4)]+[a+str(j)for a in ('swls','pa')for j in range(1,6)]
        p=b.one('ew','data study')
    f=pd.read_table(p,usecols=['id','day']+fields,na_values=['NA','-9999','-999'])
    need(len(f)=={'0063':8491,'0075':16346,'ew':8600}[src] and f.id.notna().all(),'Day roster')
    ids,u=pd.factorize(f.id,sort=True)
    if src=='ew':
        # Availability of a within-person estimand, never the direction.
        v=f.groupby('id')[['swls'+str(i) for i in range(1,6)]].nunique()
        need(v.gt(1).any(axis=1).sum()>=11,'Static SWLS cannot identify within-person changes')
    return ids[f[fields].notna().all(axis=1)],len(u),None,None

def within(group,n,v,weights):
    total=np.bincount(group,weights=weights,minlength=n)
    def one(col):
        sums=np.bincount(group,weights=weights*col,minlength=n)
        return col-sums[group]/total[group]
    return np.column_stack([one(col) for col in v.T])

def iv(group,n,y,happy,x,instruments,weights):
    w=weights/np.mean(weights)
    mat=within(group,n,np.column_stack([y,happy,x,instruments]),w)
    p=x.shape[1]
    y,h=mat.T[:2]
    x=mat[:,2:2+p]
    ivs=mat[:,2:]
    first=np.linalg.lstsq((ivs.T*w)@ivs,(ivs.T*w)@h,rcond=1.e-10)[0]
    fitted=ivs@first
    proj=x@np.linalg.lstsq((x.T*w)@x,(x.T*w)@h,rcond=1.e-10)[0]
    partial=1.-(w@(h-fitted)**2)/max(w@(h-proj)**2,1.e-12)
    need(partial>=.10,'Weak first stage')
    design=np.column_stack([x,h])
    inst=np.column_stack([x,fitted])
    mat=(inst.T*w)@design
    need(np.linalg.matrix_rank(mat)==p+1,'Identifiable instrument')
    inv=np.linalg.inv(mat)
    beta=inv@((inst.T*w)@y)
    residual=w*(y-design@beta)
    by_group=np.column_stack([np.bincount(group,weights=residual*col,minlength=n) for col in inst.T])
    influence=by_group@inv.T
    return beta,influence,partial

def t_stat(beta,influence,direction):
    product=influence@direction
    scale=np.sqrt(product@product*len(product)/(len(product)-1))
    need(scale>1.e-10,'No variation')
    return float((beta@direction)/scale)

def run_panel(geo,src,i,mode,doses):
    group,n,indicators,w=geo
    r=rng(src,'meaning',i,mode)
    size=len(group)
    if w is None:w=np.ones(size)
    c,a=r.uniform(size=(2,size))
    if src=='atus' and mode!='curvature':
        x=indicators
        shift=.45*x[:,0]+.6*x[:,1]+.6*x[:,3]-.1*x[:,2]
        primary=np.array([1.,1.,-1.,1.,0.,0.,0.])
        injection=x[:,0]+x[:,1]+x[:,3]
    else:
        c2=c*c;a2=a*a
        curve=np.log1p(c+a)
        x=np.column_stack([c,a,c2,a2,c*a,curve])
        shift=.4*(c+a)
        primary=np.array([0.,0.,0.,0.,1.,0.,0.]) if mode=='curvature' else np.array([1.,1.,0.,0.,0.,0.,0.])
        injection=(c+a)/np.sqrt(1./6.)
    latent=shift+.75*r.normal(size=size)
    happy=latent+np.sqrt(.35/.65)*np.std(latent)*r.normal(size=size)
    tools=-latent[:,None]+r.normal(size=(size,4))
    y=latent+r.normal(size=n)[group]+r.normal(size=size)
    if mode=='curvature':y+=1.25*curve
    if mode!='plant':
        beta,inf,_=iv(group,n,y,happy,x,tools,w)
        return [abs(t_stat(beta,inf,primary))]
    # The additive plant lies in the column span, so it changes the fitted
    # coefficient, leaving the residuals and the influence matrix unchanged.
    beta,inf,_=iv(group,n,y,happy,x,tools,w)
    dev=np.linalg.lstsq(x,injection,rcond=1.e-10)[0]
    need(np.max(abs(x@dev-injection))<1.e-7,'Plant identities')
    return [t_stat(beta+t*np.r_[dev,0.],inf,primary) for t in doses]

def fixture():
    r=rng('iv-known')
    group=np.repeat(np.arange(200),5)
    n=len(group)
    h=r.normal(size=n)
    x=r.normal(size=(n,2))
    y=h+.5*x[:,0]-.25*x[:,1]+r.normal(size=200)[group]
    ans=iv(group,200,y,h,x,h[:,None],np.ones(n))[0]
    need(np.allclose(ans,[.5,-.25,1.]),'IV fixture')
    return True

def execute(d,rec):
    src=rec['args'][0]
    geo=layout(src)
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
