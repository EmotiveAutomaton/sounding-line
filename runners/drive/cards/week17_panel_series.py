"""DERIVE-2 complete, dated, same-source sequences after the short controls.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: compressing gaps creates false persistence.
Measure sessions in their own clocks, exclude ambiguous endpoints, compare
lengths on identical origins, and keep complete persons out of training.
Verdict bands per arm, exhaustive: reject any control, edition or clock drift,
withhold missing clocks, insufficient groups, null failures and degenerate
contrasts. Other terms are local paired descriptions only.
"""
from pathlib import Path
import numpy as np
import pandas as pd

from runners.stage14.common import REPO,read,filehash,now,atomic,freeze
from .week15 import digest,require
from . import week17 as w,week17_bind as bind,week17_joint_records as auth
from . import week17_diary_temporal as short

gate,base=short.gate,short.base
PARENTS=short.PARENTS
MEMORY,FORECAST=4,1500
PINS={
    '0057':'fcd123f3725e977b008102fdcc30d16ac10e1ed4c7c294936e7ede6f3d059d3f',
    '0075':'32e2694b44b7ab90c95bc189f36be2053983211a5c14fb4118ba28543947213b',
    '0076':'5923ffffa062b749dd1b0ec84b624d6c7c242b31627b07ed5b9a1efad98ae4e4',
    '0010':'811f41aeaeb8dbfaa67ca8f8a5387d222701c42fc316f9eb3d61326d138bc8ee',
    '0011':'fb00b91345b371dd63d46fd3b12537c61c2afa8fe6859b352ff8692a71ae816d'}
GRID={f'W17-DERIVE-2-native-{k}':k for k in PINS}
UNITS=list(GRID)
FIELDS={
    '0057':[[f'{c}_{s}' for s in 'proud angry excluded ashamed enthusiastic relaxed anxious sad lonely'.split()]
            for c in ('int','occup')],
    '0075':[['needs_'+x+'_'+y for x in ('autonomy','competence','relatedness')
            for y in ('satisfied','frustrated')]],
    '0076':['interaction_pleasant interaction_meaningful interaction_playful want_other_people'.split()],
    '0010':['cheerful worried fearful sad relaxed'.split()],'0011':[]}
CLOCK={'0057':['wave','created_esm'],'0075':['date'],'0076':['beep','start_time'],
       '0010':['beep','study_period'],'0011':['beep']}
LENGTHS={'0057':[2,6],'0075':[2,6,16],'0076':[2],'0010':[2,6],'0011':[]}


def paths(k):
    name='openesm-'+k
    root=bind.folder(name)
    data=bind.one(name,'*_ts.tsv')
    require(data.resolve().is_relative_to(root.resolve()) and filehash(data)==PINS[k],'Changed diary')
    parent=gate.authenticated('DERIVE-bind')[0]
    item=read(parent/'RESERVATION.json')['review']
    pins=read(w.STATE/'reviews'/item['review'])['pins']
    files=[root/f for f in ['SOURCE.json','CARD.md','REPORTING_R48.md','SCHEMA.json']]
    require(all(pins[str(f.resolve())]==filehash(f) for f in files),'Changed terms')
    extra=root/('CLOCK_CHECKS.json' if k=='0075' else 'DOCUMENTED_METADATA.json')
    return [data,*files,extra]


def inputs(u):
    files=paths(GRID[u])+short.inputs(short.UNITS[0])+[
        Path(m.__file__) for m in (short,auth,bind)]+[w.DESIGN/'DIARY_SERIES.md',
        REPO/'tests/test_week17_panel_series.py', REPO/'tools/week17_diary_successor.py']
    return files+[w.RAW/v/f for v in short.UNITS for f in ('COMPLETE.json','CHECKS.json','RESULT.json')]


def decisions(counts,before):
    require(set(counts)=={(h,name) for h in short.LENGTHS for name in ('smooth','axes')},'Null coverage')
    out={}
    for h in (2,6,16):
        methods=([1]+list(short.methods(h))) if h==16 else list(short.methods(h))
        if h<16:
            for name in ('smooth','axes'):
                require(set(counts[h,name])==set(methods),'Method coverage')
        out[h]=[j for j in methods if before[j] and (h==16 or
               all(counts[h,name][j]<=10 for name in ('smooth','axes')))]
    return out


def ready():
    short.ready()
    old=read(gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    ok={i:old[f'episode-M{i:02d}']['status']=='CALIBRATED_NULL' for i in range(1,16)}
    counts={}
    for u,(h,label,dose) in short.GRID.items():
        d=auth.engineering(u)
        done=read(d/'COMPLETE.json')
        r=read(d/'RESULT.json')
        require(short.assemble(u,d,done['review'],True)==r,'Control replay')
        info=r['rows'][0]
        require(info['h']==h and info['world']==label and info['panels']==200,'Wrong panel')
        if dose==0:
            raw=[row for f in sorted(d.glob('cell-panel-*.json')) for row in read(f)['values']]
            require(len(raw)==200,'Null rows')
            checks={j:sum(row['mean'][i+1]>=.005 for row in raw) for i,j in enumerate(short.methods(h))}
            require(list(checks.values())==info['calls'],'Threshold')
            counts[h,label.split('-')[1]]=checks
    return decisions(counts,ok)


def times(df,k):
    x=df.copy()
    keys=['id']
    if k=='0057':
        keys+=['wave']
    if k=='0010':
        keys+=['study_period']
    if k!='0075':
        keys+=['day']
    tick={'0057':'created_esm','0075':'date','0010':'beep','0076':'start_time'}[k]
    ix={'0057':'_t','0075':'day','0010':'beep','0076':'beep'}[k]
    x['_t']=x[tick] if k=='0010' else pd.to_datetime(x[tick],utc=True,errors='raise')
    x=x.sort_values(keys+[ix],kind='stable').reset_index(drop=True)
    valid=x[keys+[ix,'_t']].notna().all(axis=1)
    for c in set([ix,'_t']):
        valid &= ~x.duplicated(keys+[c],keep=False)
    same=x[keys].eq(x[keys].shift()).all(axis=1)
    step=same & x._t.gt(x._t.shift())
    if k=='0075':
        step &= x.day.diff().eq(1)&x._t.dt.normalize().diff().eq(pd.Timedelta(days=1))
    if k in ('0010','0076'):
        step &= x.beep.diff().eq(1)
    return x,valid.to_numpy(),step.to_numpy()


def windows(frame,k,fields,h):
    x,valid,steps=times(frame,k)
    vals=x[fields].to_numpy(float)
    valid = valid & np.isfinite(vals).all(1)
    end=valid.copy()
    for _ in range(h):
        end=valid & steps & np.r_[False,end[:-1]]
    pos=np.flatnonzero(end)
    rows=pos[:,None]+np.arange(-h,1)
    groups=np.unique(x.id.to_numpy()[pos].astype(str),return_inverse=True)[1]
    return vals[rows],np.asarray(groups).reshape(-1,1)


def forecast(data,groups,eligible):
    """Keep the shared base scale. Fit only the declared candidate projections."""
    raw,y=data[:,:-1],data[:,-1]
    h=raw.shape[1]
    require(h in (2,6,16) and data.min()>=0 and np.isfinite(data).all(),'Score input')
    keep=[j for j in eligible if j!=8 or y.shape[1]>5]
    def paths(train,test):
        if h==16:
            from itertools import islice
            a,b,c,g=base.paths(dict(history=raw,appraisal=raw[:,-1,:3],
                         action=raw[:,-2,:3],future=y),train,test)
            terms=islice(g,10)
        else:
            a,b,c,terms=short.paths(raw,y,train,test)
        return a,b,c,((j,z) for j,z in terms if j in keep)
    out=np.full((len(groups),len(keep)+1),np.nan)
    for train,test in base.folds(groups,np.ones(len(groups),bool),True):
        require(not set(groups[train,0])&set(groups[test,0]),'Participant overlap')
        err=np.zeros((6,y.shape[1]))
        alt=np.zeros(6)
        sse={j:np.zeros((6,6)) for j in keep}
        for rr,vv in base.folds(groups,train,False):
            a,b,c,extra=paths(rr,vv)
            e=a-b
            err+=np.square(e).sum(1)
            alt+=np.square(a-c).sum((1,2))
            norm=np.square(e).sum((1,2))
            for j,z in extra:
                sse[j]+=norm[:,None]+np.square(z).sum((1,2))-2*e.reshape(6,-1)@z.reshape(6,-1).T
        best=int(err.sum(1).argmin())
        var=err[best]/train.sum()
        if np.any(var<=1.e-12):
            return None
        require(np.isfinite(var).all() and np.isfinite(list(sse.values())).all(),'Invalid statistics')
        a,b,c,extra=paths(train,test)
        def cost(p):
            return 2.5*np.log1p(np.square(a-p)/(2*var)).mean(1)
        ref=cost(b[best])
        out[test,0]=ref-cost(c[alt.argmin()])
        for j,z in extra:
            add,origin=divmod(int(sse[j].T.argmin()),6)
            out[test,1+keep.index(j)]=ref-cost(b[origin]+z[add])
    require(np.isfinite(out).all(),'Incomplete episode coverage')
    return [0]+keep,out


def summarize(scores,groups,seed):
    # Draw whole people once per sample, including all the same eligible origins.
    g=groups.ravel()
    distinct=len(np.unique(g))
    require(distinct>=11 and np.array_equal(np.unique(g),np.arange(distinct)),'Group identity')
    mass=np.bincount(g)
    groupsums=np.zeros((distinct,scores.shape[1]))
    np.add.at(groupsums,g,scores)
    rng=np.random.default_rng(seed)
    take=[]
    for _ in range(20):
        weights=rng.multinomial(distinct,np.ones(distinct)/distinct,size=100)
        take.append((weights@groupsums)/(weights@mass)[:,None])
    boot=np.concatenate(take,0)
    require(len(boot)==2000 and np.isfinite(boot).all(),'Invalid draws')
    pair=np.quantile(boot,[.025,.975],axis=0)
    return [dict(withheld=True) if lo>=hi else
            dict(mean=float(v),low=float(lo),high=float(hi))
            for v,lo,hi in zip(scores.mean(0),*pair)]


def describe(a,groups,ok,seed):
    n=len(a)
    k=len(np.unique(groups))
    if k<11:
        return dict(hold='Below contributor floor')
    # Insufficient inner training origins are an estimability issue.
    for f in range(4):
        g=np.sort(np.unique(groups))
        z=groups[~np.isin(groups[:,0],g[f::4]),0]
        if min((~np.isin(z,np.unique(z)[b::3])).sum() for b in range(3))<=15:
            return dict(hold='Insufficient inner training')
    h=a.shape[1]-1
    lengths=sorted({h,2})
    arrays=[]
    label=[]
    pred={}
    for length in lengths:
        role=forecast(a[:,-length-1:],groups,ok[length])
        if role is None:
            return dict(hold='Constant base scale')
        methods,values=role
        pred[length]=dict(zip(methods,values.T))
        label.extend([f'{length}/M{j}/drift' for j in methods])
        arrays.append(values)
        for j in methods[1:]:
            label.append(f'{length}/M{j}/axes')
            arrays.append((pred[length][j]-values[:,0])[:,None])
    if h!=2:
        for j in sorted(set(pred[2])&set(pred[h])):
            if j==0:
                continue
            label.append(f'{h}-2/M{j}/matched')
            arrays.append((pred[h][j]-pred[2][j])[:,None])
    scores=np.column_stack(arrays)
    require(len(label)==scores.shape[1] and len(set(label))==len(label),'Unpaired')
    return dict(people=k,origins=n,draws=2000,rows=dict(zip(label,summarize(scores,groups,seed))))


def fixture(u):
    require(u in GRID,'Unit')
    f=pd.DataFrame(dict(id=['x']*6,day=[1]*6,beep=[1,2,3,4,5,6],x=[1.,2.,3.,np.nan,5.,6.],
                        start_time=pd.date_range('2026-10-01',periods=6,freq='h',tz='UTC')))
    a,g=windows(f,'0076',['x'],2)
    require(a.shape==(1,3,1) and g.shape==(1,1) and a[0,-1,0]==3.,'Gap')
    f.loc[1,'beep']=1
    require(windows(f,'0076',['x'],2)[0].shape[0]==0,'Tie')
    return dict(whole=True,days=True,gaps=True,source=GRID[u])


def evaluate(k,mapping,tick):
    fields=FIELDS[k]
    headers=list(dict.fromkeys(['id','day',*CLOCK[k],*(x for keys in fields for x in keys)]))
    f=pd.read_table(paths(k)[0],usecols=headers,dtype={'id':str},low_memory=False)
    require(f.id.notna().all() and len(f)=={'0057':64810,'0075':16346,'0076':43596,
                                 '0010':28600,'0011':6329}[k],'Inventory')
    if k=='0011':
        require(f[['day','beep']].isna().all().all(),'Timing key changed')
        return [dict(hold='The bound edition supplies neither day nor prompt time. No row-order substitution.')]
    results=[]
    for i,col in enumerate(fields):
        # Fixed published response grid, with no test-set range fitting.
        level={'0057':6,'0075':7,'0076':5,'0010':7}[k]
        observed=f[col].to_numpy(float)
        ok=np.isfinite(observed)
        if not (ok.any() and np.isin(observed[ok],np.arange(1,level+1)).all()):
            results.append(dict(arm=i,hold='Check response scale against documentation'))
            continue
        for h in LENGTHS[k]:
            tick(i,h)
            a,g=windows(f,k,col,h)
            z=(a-1)/(level-1)
            results.append(dict(arm=i,h=h,**describe(z,g,mapping,1773000+int(k)*100+i*20+h)))
    return results


def assemble(u,d,token,replay=False):
    path=d/'cell-episodes.json'
    k=GRID[u]
    if not replay:
        mapping=ready()
        def step(i,h):
            atomic(d/'WORK.json',dict(at=now(),arm=i,history=h))
        results=evaluate(k,mapping,step)
        payload=dict(rows=results,upstream=digest(mapping))
        freeze(path,dict(review=token,unit=u,data=payload,sha=digest(payload)))
    rec=read(path)
    p=rec['data']
    require(rec['review']==token and rec['unit']==u and digest(p)==rec['sha']
            and p['rows'] and p['upstream']==digest(ready()),'Record')
    for arm in p['rows']:
        if 'hold' in arm:
            continue
        require(arm['people']>=11 and arm['draws']==2000 and arm['rows'] and all(
                v.get('withheld') or (np.isfinite([v['mean'],v['low'],v['high']]).all() and
                v['low']<v['high']) for v in arm['rows'].values()),'Interval')
    return dict(unit=u,sample=len(p['rows']),rows=[dict(verified=True)],
                limit='Distinct cohort and clock arms. Local descriptions with original exclusions. No person release.')
