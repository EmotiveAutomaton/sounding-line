"""Independent direct data rebuild, block ridge, quadrature and paired draws for PERSON-1.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, training leakage can create a false
positive. Under the alternative, a broken join or an omitted cluster can hide a gain
in either direction. Verify support, fold separation, control decisions and replay.
Verdict bands per arm, exhaustive: hold an invalid control, mark inadequate support,
otherwise require independent agreement and the six-place Holm check before a reading.
"""
import csv
from itertools import product
import numpy as np
from scipy import optimize, special
from . import week17_trait_spec as s
from .week15 import digest,require
from runners.stage14.common import filehash


def inputs(u):
    return s.inputs()


def read_bfas(paths):
    def read_table(p):
        with p.open(encoding='utf-8-sig',errors='replace',newline='') as stream:
            return np.array([[float(row[key]) for key in s.FIELDS] for row in csv.DictReader(stream)])
    one,two,combined=map(read_table,paths[:3])
    require(len(one)==205 and len(two)==501,'Source counts')
    np.testing.assert_allclose(combined,np.concatenate((one,two)),rtol=0,atol=1e-5)
    v=combined[:,10:]/100.
    require(np.all((v>=0)&(v<=1)),'Invalid POMP')
    a=special.logit(np.minimum(.98,np.maximum(.02,v)))
    samples=np.repeat([0,1],[205,501])
    rng=np.random.default_rng(2026122304)
    folds=np.concatenate([rng.permutation(n)%10 for n in (205,501)])
    blocks=[]
    for targets,cues in (([1,5],[0,2,3,2,4]),([6,7],[0,1,3,2,4]),
                          ([8,9],[0,1,3,2,4]),([10],[0,1,3,2,4])):
        z=a[:,cues]*[1,1,-1,1,1]
        blocks.append((combined[:,:10],z,a[:,targets],np.arange(706)))
    return blocks,folds,samples


def read_diary(paths):
    # Separately reconstruct signed scoring and stable respondent/time ordering.
    import pandas as pd
    a=pd.read_csv(paths[3],sep='\t',dtype={'id':str},usecols=['id',*s.ITEMCOL]).set_index('id')
    require(a.index.is_unique and len(a)==2272,'Static roster')
    valid=a.loc[a.notna().all(axis=1),s.ITEMCOL].sort_index()
    reverse={1,3,7,8,10,14,17,19,20,21,24,26,27,28,30}
    pairs=[(10,25),(8,23),(14,29),(1,16),(2,17),(5,20),(3,18),(4,19),
           (6,21),(7,22),(15,30),(13,28),(9,24),(11,26),(12,27)]
    x=valid.to_numpy(dtype=float).copy()
    require(len(x)==1645 and np.isin(x,[1,2,3,4,5]).all(),'Trait bounds')
    for i in reverse:
        x[:,i-1]=6-x[:,i-1]
    z=x[:,np.array(pairs)-1].mean(2)
    t=pd.read_csv(paths[4],dtype={'id':str},sep='\t',usecols=[*s.OBS,*s.TASK,*s.SOC])
    require(len(t)==64810 and set(t.id)==set(a.index),'Unmatched roster')
    joined=t.merge(pd.DataFrame({'id':valid.index,'i':np.arange(len(x))}),on='id',validate='many_to_one')
    joined=joined.sort_values(['i','created_esm']).reset_index(drop=True)
    require(joined.created_esm.notna().all() and not joined.duplicated(['i','created_esm']).any() and
            joined.interaction.value_counts().to_dict()=={1:30586,2:19629},'Diary links')
    g=joined.i.to_numpy()
    require(np.array_equal(np.unique(g),np.arange(len(x))),'Participant missing')
    p=np.empty((len(g),8))
    for branch,fields in [(1,s.SOC),(2,s.TASK)]:
        hit=joined.interaction==branch
        v=joined.loc[hit,fields].to_numpy(float)
        require(((v>=1)&(v<=6)&(v%1==0)).all(),'Invalid prompt item')
        if branch==1:
            v=np.column_stack(((v[:,1]+v[:,0])/2,v[:,1],(v[:,2]+v[:,3])/2,v[:,0],v[:,4:]))
        p[hit]=np.c_[v,np.full(len(v),2-branch)]
    fold=np.random.default_rng(2026122305).permutation(1645)%5
    return z[g],p[:,[0,1,2,3,4,7]],p[:,5:7]-1,g,fold[g],digest(list(valid.index))


def layout(x,c,g,train,halo):
    rows=np.flatnonzero(train)
    unique=rows[np.r_[True,np.diff(g[rows])!=0]]
    def std(a,i):
        sig=np.std(a[i],axis=0)
        return (a-a[i].mean(0))/np.where(sig>1e-10,sig,1.)
    z=std(x,unique)
    q=std(c,train)
    common=np.column_stack((np.ones(len(g)),q))
    if halo:
        direction=np.linalg.svd(z[unique],full_matrices=False)[2][0]
        if direction[np.argmax(abs(direction))]<0:
            direction=-direction
        common=np.column_stack((common,z@direction))
        z=z-(z@direction)[:,None]*direction
    avg=np.stack([z[:,j::5].mean(1) for j in range(5)],axis=1)
    if z.shape[1]==10:
        a,b=np.hsplit(z,2)
    else:
        a=np.c_[z[:,:3],.5*(z[:,3]+z[:,13]),z[:,4]]
        b=np.c_[.5*(z[:,5:8]+z[:,10:13]),z[:,8],.5*(z[:,9]+z[:,14])]
    angle=np.arange(-90,90,5)*np.pi/180
    def basis(k):
        return np.array([[np.cos(k),np.sin(k)],[-np.sin(k),np.cos(k)]])
    def merit(k):
        coords=avg[train,3:]@basis(k)
        return sum((v@w)**2/max(v@v,1e-12) for v,w in zip(coords.T,q[train,3:5].T))
    theta=max(angle,key=merit)
    rotation=np.array([[1.,-1.],[1.,1.]])/np.sqrt(2.)
    weights=np.c_[a[:,:3],a[:,3:]@rotation]
    shifts=np.c_[b[:,:3],b[:,3:]@rotation]*q[:,:5]
    social=np.c_[a[:,3:5],b[:,3:5]]
    ipc=np.c_[a[:,:3],social,shifts[:,:3],q[:,3:4]*social,q[:,4:5]*social]
    return common,[(std(mat,train),split) for mat,split in (
        (avg,5),(np.c_[avg[:,:3],avg[:,3:]@basis(theta)],5),(shifts,5),
        (np.c_[weights,shifts],5),(ipc,7))]


def penalties(dim,split):
    for a,b in product(s.PEN,s.PEN if dim>split else (np.inf,)):
        yield np.array([a]*split+[b]*(dim-split))


def train_path(common,block,y,tr):
    # Independent nuisance projection and symmetric penalized normal equations.
    v,split=block
    M=np.linalg.pinv(common[tr],rcond=1.e-9)
    y0=M@y[tr]
    proj=M@v[tr]
    x=v[tr]-common[tr]@proj
    h=x.T@x
    rhs=x.T@(y[tr]-common[tr]@y0)
    for penalty in penalties(v.shape[1],split):
        keep=penalty!=np.inf
        beta=np.zeros_like(rhs)
        if keep.any():
            A=h[keep][:,keep]+np.diag(penalty[keep])
            r=np.linalg.cholesky(A)
            beta[keep]=np.linalg.solve(r.T,np.linalg.solve(r,rhs[keep]))
        yield y0-proj@beta,beta,penalty


def integral(y,mean,g,scale,tau,derivatives):
    abscissa,mass=special.roots_hermitenorm(15)
    count=np.bincount(g)
    require(np.all(count>0) and np.all(g[1:]>=g[:-1]),'Person order')
    shifts=tau*abscissa
    z=(y-mean-shifts[:,None])/scale
    logpdf=-.5*(z*z+np.log(2*np.pi))
    left=y==0
    logobs=logpdf-np.log(scale)
    logobs[:,left]=special.log_ndtr(z[:,left])
    joint=np.stack([np.bincount(g,a) for a in logobs])+np.log(mass/mass.sum())[:,None]
    value=special.logsumexp(joint,axis=0)
    if not derivatives:
        return value/count
    dz=z.copy()
    dz[:,left]=-np.exp(logpdf[:,left]-logobs[:,left])
    posterior=np.exp(joint-value)[:,g]
    mu_grad=posterior*dz/scale
    return value.sum(),mu_grad.sum(0),shifts@mu_grad.sum(1),np.sum(posterior*(dz*z-(~left)))


def fit(y,x,who,pen,scale=None):
    group=np.cumsum(np.r_[False,who[1:]!=who[:-1]])
    n=x.shape[1]
    def loss(p):
        value,dm,dt,ds=integral(y,x@p[:n],group,scale if scale is not None else np.exp(p[-1]),np.exp(p[n]),True)
        grad=np.r_[pen*p[:n]-x.T@dm,-dt,-ds]
        return .5*pen@(p[:n]**2)-value,grad[:len(p)]
    t=np.r_[-.8,np.zeros(n-1),np.log(.35)]
    if scale is None:
        t=np.r_[t,0.]
    res=optimize.minimize(loss,t,jac=True,bounds=[(None,None)]*n+[(-6.,1.5)]*(len(t)-n),
                          method='L-BFGS-B',options=dict(maxiter=180,ftol=1e-8,maxls=35))
    require(res.success and np.isfinite(res.fun),'Independent marginal fit failed')
    return res.x[:n],np.exp(res.x[n]),np.exp(res.x[-1]) if scale is None else scale


def fold_check(panel,index,halo,diary):
    X,c,y,g,f=panel
    test=f==index
    train=~test
    people,inverse=np.unique(g[test],return_inverse=True)
    require(not np.isin(people,g[train]).any(),'Mixed holdout')
    errors=[0.]*5
    oof=np.zeros((6,len(y),y.shape[1]))
    for k in (0,1,2):
        val=train&(g%3==k)
        fitset=train&~val
        u,arms=layout(X,c,g,fitset,halo)
        for m,arm in enumerate(arms):
            foldloss=[]
            for j,(a,b,_) in enumerate(train_path(u,arm,y,fitset)):
                pred=u[val]@a+arm[0][val]@b
                if not m:
                    oof[j,val]=pred
                foldloss.append(np.linalg.norm(y[val]-pred)**2)
            errors[m]=errors[m]+np.asarray(foldloss)
    best=[int(np.where(np.isclose(e,e.min(),rtol=1e-11,atol=1e-10))[0][0]) for e in errors]
    predicted=oof[best[0],train]
    if diary:
        calib=np.column_stack((np.ones(len(predicted)),predicted))
        shared=fit(y[train,0],calib,g[train],np.zeros(2))[2]
    else:
        shared=np.mean(np.square(predicted-y[train]),axis=0)
    u,arms=layout(X,c,g,train,halo)
    contributions=[]
    for arm,choice in zip(arms,best):
        a,b,p=list(train_path(u,arm,y,train))[choice]
        if diary:
            pen=np.r_[np.zeros(u.shape[1]),p]
            keep=np.isfinite(pen)
            matrix=np.column_stack((u,arm[0]))[:,keep]
            beta,tau,_=fit(y[train,0],matrix[train],g[train],pen[keep],shared)
            value=integral(y[test,0],matrix[test]@beta,inverse,shared,tau,False)
        else:
            fitted=u[test]@a+arm[0][test]@b
            value=-np.mean((y[test]-fitted)**2/shared,axis=1)/2
        contributions.append(value)
    return people,np.stack(contributions[1:],1)-contributions[0][:,None]


def all_scores(data,h,diary=False):
    result=np.empty((len(np.unique(data[3])),4))
    filled=np.zeros(len(result),bool)
    for f in sorted(set(data[-1])):
        ids,gain=fold_check(data,f,h,diary)
        require(not filled[ids].any(),'Person reused')
        result[ids]=gain
        filled[ids]=True
    require(filled.all() and np.isfinite(result).all(),'Missing person')
    return result


def sample(a,seed):
    r=np.random.default_rng(seed)
    n=len(a)
    out=[]
    for _ in range(2000):
        counts=np.bincount(r.integers(n,size=n),minlength=n)
        out.append(counts@a/n)
    return np.array(out)


def trial():
    src=s.sources()
    datasets,fold,split=read_bfas(src)
    x,c,outcome,groups,f,ids=read_diary(src)
    rows=[]
    for halo in [True,False]:
        values=[]
        for k in (fold,split):
            values.append(sum(len(part[2].T)*all_scores((*part,k),halo) for part in datasets)/7.)
        values.append(np.mean([all_scores((x,c,a[:,None],groups,f),halo,True) for a in outcome.T],axis=0))
        draws=[sample(a,2026122306+int(i==2)) for i,a in enumerate(values)]
        values=[v.mean(0) for v in values]
        values.append(sum(v*w for v,w in zip(values,(.25,.25,.50))))
        draws.append(sum(v*w for v,w in zip(draws,(.25,.25,.50))))
        for cohort,est,distribution in zip(['BFAS 10-fold','BFAS transfer','0057','joint'],values,draws):
            for label,j in zip(['AB-A','B-A','C-A','D-A','D-C'],range(5)):
                a=est[j] if j<4 else est[-1]-est[-2]
                b=distribution[:,j] if j<4 else distribution[:,-1]-distribution[:,-2]
                rows.append(dict(component=cohort,halo=halo,model=label,estimate=float(a),
                                 lower=float(np.percentile(b,2.5)),upper=float(np.percentile(b,97.5))))
        if halo:
            series=draws[-1][:,2]
            primary=dict(solver='independent',lead='PERSON-1',kind='iterative',status='estimated',
                         people=2351,groups=2351,requirements=True,estimate=float(values[-1][2]),
                         upper=float(np.percentile(series,97.5)),lower=float(np.percentile(series,2.5)),
                         tail=int(np.count_nonzero(series<=0)),draws=series.tolist(),
                         membership=digest([ids,205,501,len(groups)]),
                         fold_hash=digest([fold.tolist(),split.tolist(),f.tolist()]))
    return primary,rows+sapa(src)


def fixture(u):
    b,d=s.artificial()
    who,z=fold_check(b,0,True,False)
    p,v=fold_check(d,0,True,True)
    require(z[:,2].mean()>0 and np.isfinite(v).all(),'Independent signal')
    return dict(people=len(who),mixed=len(p),known=True,signature=np.round(np.r_[z[:,2],v[:,2]],7).tolist())


def assemble(u,d,token,replay=False):
    audited_control()
    return s.assemble(u,d,token,replay,'independent',trial)


def held_scores(values,target,fold):
    def fit_set(tr,te):
        loc=np.nanmean(values[tr],axis=0)
        require(np.isfinite(loc).all(),'No responses')
        x=np.nan_to_num(values-loc)
        u=np.c_[np.ones(len(x)),~np.isfinite(values)]
        v=x.reshape(-1,2,5).mean(axis=1)
        answer=[]
        for features in (v,x):
            sd=features[tr].std(0)
            z=(features-features[tr].mean(0))/np.where(sd>1e-10,sd,1.)
            preds=[u[te]@a+z[te]@b for a,b,_ in train_path(u,(z,z.shape[1]),target[:,None],tr)]
            answer.append(np.column_stack(preds))
        return np.asarray(answer)
    score=np.zeros(len(target))
    for k in range(10):
        h=(fold==k)
        cv=sum(np.sum((fit_set((fold%3!=j)&~h,v)-target[v,None])**2,axis=1)
               for j in range(3) for v in [(fold%3==j)&~h])
        choice=[np.where(np.isclose(c,c.min(),rtol=1.e-11,atol=1.e-10))[0][0] for c in cv]
        means=fit_set(~h,h)
        residuals=[(p[:,j]-target[h])**2 for j,p in zip(choice,means)]
        var=cv[0,choice[0]]/np.count_nonzero(~h)
        require(var>1e-12,'No variation')
        score[h]=(residuals[0]-residuals[1])/(2*var)
    return score


def sapa(paths):
    import pandas as pd
    require(filehash(paths[8])==filehash(paths[9]),'Item roster')
    key=pd.read_csv(paths[5],index_col=0,encoding='latin1')
    selection=[key['BFAS'+a].loc[lambda v:v.ne(0)] for a in s.SAPA]
    columns=[item for group in selection for item in group.index]
    require(len(set(columns))==100 and all(len(x)==10 and set(x)<=set([-1,1]) for x in selection),'Item key')
    result=[]
    for i,src in enumerate(paths[6:8]):
        panel=pd.read_csv(src,encoding='latin1',usecols=[*columns,*s.ENDS,'RID'],low_memory=False)
        require(len(panel)==panel.RID.nunique()==(23679,54855)[i],'Duplicate participants')
        features=[]
        for mask in selection:
            v=panel[mask.index].astype(float)
            require((v.isna()|v.isin(range(1,7))).all().all(),'Bad response')
            features.append(((v-3.5)*mask).mean(1))
        t=np.column_stack(features)
        for j,end in enumerate(s.ENDS):
            response=panel[end]
            require(set(response.dropna())<=set(s.CODES[j]),'Unknown category')
            idx=np.where(response.notna()&np.any(np.isfinite(t),axis=1))[0]
            y=np.array([int(v in ('married','domesticPrtnr')) if j==4 else s.CODES[j].index(v)
                        for v in response.iloc[idx]],float)
            n=len(idx)
            require(n>=110,'Endpoint floor')
            seed=2026122404+10*i+j
            f=np.random.default_rng(seed).permutation(n)%10
            z=held_scores(t[idx],y,f)
            q=np.percentile(sample(z[:,None],seed+200),[2.5,97.5])
            result.append(dict(component=s.SOURCES[i]+' '+end,model='10-5',people=n,estimate=float(z.mean()),
                               lower=float(q[0]),upper=float(q[1])))
    return result


def audited_control():
    from runners.stage14.common import read
    directory=s.w.completed('PERSON-1-cal')
    term=read(directory/'COMPLETE.json')
    known=read(directory/'CHECKS.json')['files']
    columns=[]
    for name,dose in [('domains',0.),('halo',0.),('small',.12),('medium',.22),('large',.35)]:
        tests=[]
        for p in sorted(directory.glob('cell-'+name+'-*.json')):
            v=read(p)
            require(v['start']==len(tests) and v['dose']==dose and v['label']==name and
                    v['token']==term['review'] and digest(v['tests'])==v['simulation_sha256']
                    and filehash(p)==known[p.name],'Unverified simulation')
            tests+=v['tests']
        require(len(tests)==200,'Partial calibration')
        columns.append([sum(v[k] for v in tests) for k in ('call','transfer_call','diary_call')])
    ok=all(a<=12 and b<=10 and a+b<=20 and c<=d<=e and d>=165 for a,b,c,d,e in zip(*columns))
    require(ok==s.gate.audit('PERSON-1')['passed'],'Independent qualification mismatch')
