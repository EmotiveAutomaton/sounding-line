"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""CHECK19 second estimator. Validate every chronology column from raw data,
prove that the sort is a permutation, reconstruct windows and matches afresh.
A second PGN reader separately verifies every selected clock before release.
"""
import hashlib
import pandas as pd
import numpy as np
import pyarrow.parquet as parquet
from .week19_run import read,sha,need,freeze,atomic,now,LOCAL
from .week19_bind import pinned,one
from .week19_history import release_check
from .week19_check_clock import review as prereq,FILES as inputs
FILES=inputs+['week19_check_clock.py']
PEAK=14
HUMAN=True
RAW=LOCAL/'chess-layout'
EARLY=LOCAL/'chess-clocks'
M=89288421
def review(args):
    return dict(arm='CHECK19-SPILL-1-a1',gate=prereq(args),frame=sha(RAW/'STRUCTURE.json'),
                strategy='Prove raw chronology, biunique identity map and ordered permutation. Rebuild pair selection by stratum and signed cumulative balance. Independent elapsed and studentization arithmetic, fixed draws.')
def pair_rows(frame):
    # If the running balance was +3 and a negative occurs it consumes
    # the oldest positive outstanding, which is its within-stratum ordinal.
    dims=['group','format','band','lag_bin']
    pos=frame.loc[frame.exposure==1].copy()
    neg=frame.loc[frame.exposure==-1].copy()
    for z in (pos,neg):
        z['occurrence']=z.groupby(dims,sort=False).cumcount()
    return pos.merge(neg,on=dims+['occurrence'],how='inner',suffixes=('_a','_b'),validate='one_to_one')
def fixture():
    df=pd.DataFrame(dict(group=[0]*5,format=[3]*5,band=[4]*5,lag_bin=[1]*5,
                    exposure=[1,1,-1,-1,1],event=np.arange(5)))
    m=pair_rows(df)
    return list(m.event_a)==[0,1] and list(m.event_b)==[2,3]
def write(d,label,n):
    atomic(d/'STEP.json',dict(source='a1',stage=label,completed=int(n),at=now()))
def certify(d,meta):
    frame={}
    for k,pin in meta['cache'].items():
        p=RAW/'work'/(k+'.npy')
        need(sha(p)==pin,'Index hash')
        frame[k]=np.load(p,mmap_mode='r')
    info=read(RAW/'REVIEW.json')['parameters']['sidecar']
    cp=np.empty(M,dtype=np.int64);start=0
    for f in pd.read_csv(pinned(info),compression='gzip',chunksize=524288):
        end=start+len(f)
        need(np.array_equal(f.game_idx.values,np.arange(start,end)),'Sidecar alignment')
        mask=f.pre_loss_eval_kind=='numeric'
        need((mask==f.pre_loss_eval_cp.notna()).all(),'Sidecar typing')
        cp[start:end]=f.pre_loss_eval_cp.fillna(2**34).values
        start=end
        write(d,'Independent loss table',start)
    need(start==M,'Full sidecar')
    mapping={}
    cols='game_idx player_white_hash player_black_hash UTCDate UTCTime base_seconds inc_seconds WhiteElo BlackElo Result Termination n_plies final_clk_white_s final_clk_black_s'.split()
    start=0
    for batch in parquet.ParquetFile(one('a1')).iter_batches(batch_size=262144,columns=cols,use_threads=False):
        t=batch.to_pandas(use_threads=False)
        end=start+len(t)
        need(np.array_equal(t.game_idx,np.arange(start,end)),'Source order')
        ts=pd.to_datetime(t.UTCDate+' '+t.UTCTime,format='%Y.%m.%d %H:%M:%S',utc=True).astype('datetime64[ns, UTC]').astype('int64').to_numpy()//10**9
        base=t.base_seconds.fillna(-1).to_numpy(np.int64)
        inc=t.inc_seconds.fillna(-1).to_numpy(np.int64)
        moves=t.n_plies.fillna(-1).to_numpy(np.int64)
        cap=2*base+inc*moves
        left=t.final_clk_white_s.to_numpy();right=t.final_clk_black_s.to_numpy()
        valid=(base>=0)&(base<=300)&(inc>=0)&(moves>=0)&(left>=0)&(right>=0)&np.isfinite(left+right)
        spent=np.where(valid,np.maximum(0,np.round(1000*(cap-(left+right)))),-1.)
        for i,side in enumerate(['white','black']):
            loc=slice(2*start+i,2*end,2)
            def same(label,data):need(np.array_equal(frame[label][loc],data),'Source '+label)
            code=frame['person'][loc]
            labels,values=pd.factorize(t['player_'+side+'_hash'],sort=False)
            need((labels>=0).all(),'Identity coverage')
            index=np.empty(len(values),np.int32)
            index[labels]=code
            need(np.array_equal(index[labels],code),'Player split')
            for token,integer in zip(values,index):
                need(mapping.setdefault(token,integer)==integer,'Identity changed')
            same('opp',frame['person'][2*start+1-i:2*end:2])
            same('stamp',ts);same('cap',cap);same('elapsed',spent);same('tc',base*4294967296+inc)
            same('elo',t[side.title()+'Elo'].fillna(-1))
            loss=t.Result.eq(['0-1','1-0'][i]).values
            value=cp[start:end]*(1-2*i)
            low=t.Termination.eq('Normal').values&(value<=-300)
            high=(t.Termination.eq('Normal').values&(value>=-50))|(t.Termination.eq('Time forfeit').values&(value>0))
            same('exposure',np.where(loss&(cp[start:end]<2**34),high.astype(int)-low.astype(int),0))
        start=end
        if end%1048576==0:write(d,'Source projection',start)
    need(start==M and len(mapping)==len(set(mapping.values()))==meta['players'],'Bijection')
    del mapping,cp
    return frame
def build(d,frame,ticks):
    order=frame['order']
    seen=np.zeros(2*M,bool)
    ratings=np.zeros(65536,dtype=np.int64)
    pieces=[];last=-1
    for j in range(0,2*M,1000000):
        seq=order[j:j+1000000]
        need(seq.min()>=0 and seq.max()<2*M,'Player positions')
        seen[seq]=True
        r=frame['elo'][seq]
        values=np.bincount(r[r>0])
        ratings[:len(values)]+=values
        key=frame['person'][seq].astype(np.int64)*4294967296+frame['stamp'][seq]
        need(last<=key[0] and (key[1:]>=key[:-1]).all(),'Unsorted timeline')
        last=key[-1]
        a=np.flatnonzero(frame['exposure'][seq]!=0)+j
        a=a[(a>0)&(a<len(order)-1)]
        event=order[a];pre=order[a-1];post=order[a+1]
        person=frame['person'];stamp=frame['stamp'];elapsed=frame['elapsed']
        mask=(person[pre]==person[post])&(stamp[pre]<stamp[event])&(stamp[event]<stamp[post])
        mask&=stamp[post]//86400==stamp[event]//86400
        mask&=(frame['opp'][event]!=frame['opp'][post])&(frame['elo'][event]>0)
        mask&=(elapsed[event]>=0)&(elapsed[post]>=0)
        for edge,step in [(pre,-2),(post,2)]:
            pos=a+step
            compare=order[pos.clip(0,len(order)-1)]
            mask&=(pos<0)|(pos>=len(order))|(person[edge]!=person[compare])|(stamp[edge]!=stamp[compare])
        dt=(stamp[post]-stamp[event]).astype('int64')
        lag=1000*dt-elapsed[event]
        mask&=(lag>=60000)&(lag<=1800000)
        for ix in [pre,post]:
            b=ix[mask]
            clock=ticks[b[:,None]//2,2*np.arange(5)+b[:,None]%2]
            inc=frame['tc'][b]%4294967296
            valid=(clock.min(axis=1)>=0)&(inc<=86400)&(np.diff(clock,axis=1).max(axis=1)<=1000*inc)
            mask[mask]=valid
        v=event[mask]
        pieces.append(pd.DataFrame(dict(group=person[v],format=frame['tc'][v],elo=frame['elo'][v],
              lag_bin=np.digitize(lag[mask],[300000,900000]),event=v,pre=pre[mask],post=post[mask],
              exposure=frame['exposure'][v],strict=dt[mask]>frame['cap'][v])))
        if j%5000000==0:write(d,'Rebuilt eligibility',j)
    need(seen.all(),'Permutation')
    frame0=pd.concat(pieces,ignore_index=True)
    edges=np.searchsorted(ratings.cumsum()*10,ratings.sum()*np.arange(1,10))
    frame0['band']=np.digitize(frame0.elo,edges)
    return pair_rows(frame0)
def execute(d,rec):
    info=read(RAW/'STRUCTURE.json');n=info['players']
    need(release_check(range(n),[]),'Roster')
    f=certify(d,info)
    first=EARLY/'work'/'first-ten-ms.i4'
    need(sha(first)==read(EARLY/'RESULT.json')['clock_hash'],'Clock pin')
    a=np.memmap(first,mode='r',dtype='<i4',shape=(M,10))
    pairs=build(d,f,a)
    h=LOCAL/'chess-match'
    need(sha(h/'work'/'layout.npz')==read(h/'STRUCTURE.json')['geometry'],'Layout')
    with np.load(h/'work'/'layout.npz') as z:
        orig=z['events'][z['pairs'],2]
    need(np.array_equal(orig[np.argsort(orig[:,0])],pairs.sort_values('event_a')[['event_a','event_b']].values),'Independent pairs')
    def pace(name):
        ix=pairs[name].to_numpy()
        vals=a[ix[:,None]//2,ix[:,None]%2+np.arange(0,10,2)]
        inc=f['tc'][ix]%4294967296
        return -np.log(1+inc-np.diff(vals,axis=1).mean(axis=1)/1000)
    pa,pb=pace('pre_a'),pace('pre_b')
    sd=np.std(np.r_[pa,pb])
    names=np.unique(pairs.group)
    def agg(y,ok):
        rows=pd.Series(y[ok],index=pairs.group.values[ok])
        return rows.groupby(level=0).mean().reindex(names,fill_value=0.).values
    def z(v):
        return v.sum()/np.sqrt((np.square(v).sum()-v.sum()**2/n)*n/(n-1))
    x=(pace('post_a')-pace('post_b'))/sd
    b=(pa-pb)/sd
    all_rows=np.ones(len(pairs),bool)
    lead=agg(b,all_rows)
    adjust=abs(z(lead))>1.959963984540054 and abs(lead.sum())>.25*abs(agg(x,all_rows).sum())
    if adjust:x-=b
    u,v,w=[agg(x,pairs.lag_bin.values==i)for i in range(3)]
    st=agg(x,(pairs.strict_a&pairs.strict_b&pairs.lag_bin.eq(0)).values)
    table=np.vstack([u,u-w,st,lead]);p=len(names)
    seed=int.from_bytes(hashlib.sha256(b'W19-v1/a1/player-resample').digest()[:16],'big')
    gen=np.random.default_rng(seed)
    dist=np.array([1/n]*p+[(n-p)/n])
    sample=np.empty((2000,4))
    for i in range(2000):
        sample[i]=table@gen.multinomial(n,dist)[:-1]/n
    est=table.sum(1)/n
    lo,hi=np.percentile(sample,[2.5,97.5],axis=0)
    nums={label:list(map(float,row))for label,row in zip(['early','gradient','strict','lead'],zip(est,lo,hi))}
    return dict(n=n,summary=nums,z=float(z(u)),pretrend_adjusted=bool(adjust),
                decreasing=bool(sum(u)>sum(v)>sum(w)),target='universe',human_fold=True,release=False)
