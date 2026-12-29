"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""A1 support only. No estimate of post-shock play and no use of future evaluation.
Sort ALL games before checking clocks. No bridging of ties or excluded records.
"""
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import pyarrow.csv as csv
from numba import njit
from .week19_run import need,read,sha,freeze,now,atomic
from .week19_bind import path,pinned,one,R48
from .week19_cal import dependency
from .week19_clocks import TOTAL
PEAK=16
HUMAN=False
FILES=['week19_cal.py','week19_kernel.py','week19_bind.py','week19_run.py','week19_clocks.py']
BASE=R48+'W18-ROOMS-2/'
SIDE='cfcd6d9993d35fb0425e0fa22e2d4860566a0dd9549e91b3b91a965509dce3b9'
def review(args):
    need(args==['a1'],'Source')
    m,=[u for u in read(path(BASE+'MANIFEST.json'))['files'] if u['path'].endswith('games_pre_loss_eval.csv.gz')]
    spec=read(path(BASE+'SCHEMA.json'))
    need(m['sha256']==SIDE and spec['rows']==TOTAL and spec['key']=='game_idx' and
         'White perspective' in spec['columns']['pre_loss_eval_cp'],'Sidecar orientation')
    return dict(parent=dependency('spill-rebind','a1'),sidecar=m,
        design='Named players, UTC-day continuity, no tied-start neighbours, both games timed and fast, strict bound sensitivity. Elo strata on pregame ratings. Structural exposure geometry, no pace or risk read.')
@njit
def adjacency(order,stamp,person,opp,cap,elapsed):
    size=len(order)
    a=np.zeros((2,3),np.int64)
    for j in range(size-1):
        here=order[j];nxt=order[j+1]
        if person[here]!=person[nxt] or stamp[here]//86400!=stamp[nxt]//86400:continue
        if stamp[here]>=stamp[nxt] or opp[here]==opp[nxt]:continue
        if j>0:
            prev=order[j-1]
            if person[prev]==person[here] and stamp[prev]==stamp[here]:continue
        if j+2<size:
            after=order[j+2]
            if person[after]==person[nxt] and stamp[after]==stamp[nxt]:continue
        if elapsed[here]<0 or elapsed[nxt]<0:continue
        gap=stamp[nxt]-stamp[here]
        lag=1000*gap-elapsed[here]
        if not 60000<=lag<=1800000:continue
        idx=0 if lag<300000 else 1 if lag<900000 else 2
        a[0,idx]+=1
        if gap>cap[here]:a[1,idx]+=1
    return a
def fixture():
    def eval_pair(t,o,a):
        ix=np.arange(len(t))
        return adjacency(ix,np.array(t),ix*0,np.array(o),ix*0+300,np.array(a))
    need(eval_pair([0,120],[1,2],[60000,0])[0,0]==1,'Closed left')
    need(eval_pair([0,1801],[1,2],[1000,0])[1,2]==1,'Closed right')
    need(eval_pair([0,300],[1,2],[0,0])[1,1]==0,'Open bound')
    for x in [([0,120],[1,1],[0,0]),([0,120],[1,2],[-1,0]),([0,120,120,240],[1,2,3,4],[0]*4),
              ([86399,86500],[1,2],[0,0]),([0,1801],[1,2],[0,0])]:
        need(eval_pair(*x).sum()==0,'Invalid transition')
    return True
def pulse(d,stage,n):
    atomic(d/'STEP.json',dict(at=now(),source='a1',stage=stage,completed=n))
def numeric(arr,fill=-1):
    return pc.fill_null(arr,fill).to_numpy(zero_copy_only=False)
def read_side(d,entry):
    vec=np.full(TOTAL,-2147483648,np.int32)
    pos=0
    stream=csv.open_csv(str(pinned(entry)),read_options=csv.ReadOptions(use_threads=False,block_size=8388608),
        convert_options=csv.ConvertOptions(column_types={'game_idx':pa.int64(),'pre_loss_eval_cp':pa.int32(),
            'pre_loss_eval_kind':pa.string()}))
    for batch in stream:
        end=pos+len(batch)
        need(np.array_equal(numeric(batch[0]),np.arange(pos,end)),'Non-contiguous sidecar')
        mask=pc.equal(batch[2],'numeric').to_numpy(zero_copy_only=False)
        need(np.array_equal(mask,pc.is_valid(batch[1]).to_numpy(zero_copy_only=False)),'Numeric status')
        vec[pos:end]=numeric(batch[1],-2147483648)
        pos=end
        pulse(d,'verified sidecar indices',end)
    need(pos==TOTAL,'Missing sidecar tail')
    return vec
def identities(a,lookup):
    coded=pc.dictionary_encode(a)
    need(not coded.null_count,'Null player')
    table=np.array([lookup.setdefault(k,len(lookup))for k in coded.dictionary.to_pylist()],np.int32)
    return table[numeric(coded.indices)]
def execute(d,rec):
    raw=read_side(d,rec['parameters']['sidecar'])
    keys='game_idx player_white_hash player_black_hash UTCDate UTCTime base_seconds inc_seconds WhiteElo BlackElo Result Termination n_plies final_clk_white_s final_clk_black_s'.split()
    b=2*TOTAL
    stamp,person,opp,cap,elapsed=[np.empty(b,np.int32)for _ in range(5)]
    elo=np.empty(b,np.int32)
    tc=np.empty(b,np.int64)
    exposure=np.zeros(b,np.int8)
    players={};pos=0
    with pq.ParquetFile(one('a1'))as pf:
        for batch in pf.iter_batches(columns=keys,batch_size=524288,use_threads=False):
            end=pos+len(batch)
            idx,white,black,day,ut,base,inc,rw,rb,won,term,moves,cw,cb=batch.columns
            need(np.array_equal(numeric(idx),np.arange(pos,end)),'Unaligned observations')
            secs=pc.cast(pc.strptime(pc.binary_join_element_wise(day,ut,' '),format='%Y.%m.%d %H:%M:%S',unit='s'),pa.int64())
            time=numeric(secs)
            need(time.min()>=1782864000 and time.max()<1785542400,'UTC July')
            u=identities(white,players);v=identities(black,players)
            need(np.all(u!=v),'Self pairing')
            base,inc,moves,cw,cb=map(numeric,(base,inc,moves,cw,cb))
            hi=2*base.astype(np.int64)+moves.astype(np.int64)*inc
            ok=(base>=0)&(base<=300)&(inc>=0)&(moves>=0)&(cw>=0)&(cb>=0)&np.isfinite(cw+cb)
            dur=np.where(ok,np.maximum(0.,np.rint((hi-cw-cb)*1000)),-1.)
            need(dur.max()<2147483647 and hi.max()<2147483647,'Clock overflow')
            cp=raw[pos:end].astype(np.int64)
            has=cp!=-2147483648
            norm=numeric(pc.equal(term,'Normal'),False)
            flag=numeric(pc.equal(term,'Time forfeit'),False)
            for i,(p,q,rat,loss,sign)in enumerate([(u,v,rw,'0-1',1),(v,u,rb,'1-0',-1)]):
                loc=slice(pos*2+i,2*end,2)
                stamp[loc]=time;person[loc]=p;opp[loc]=q;elapsed[loc]=dur;cap[loc]=hi
                elo[loc]=numeric(rat)
                tc[loc]=(base.astype(np.int64)<<32)+inc
                lost=numeric(pc.equal(won,loss),False)
                a=lost&has&(((sign*cp>=-50)&norm)|((sign*cp>0)&flag))
                z=lost&has&(sign*cp<=-300)&norm
                exposure[loc]=a.astype(np.int8)-z.astype(np.int8)
            pos=end
            pulse(d,'game frame',pos)
    need(pos==TOTAL,'Incomplete projection')
    n=len(players)
    del players,raw
    key=(person.astype(np.int64)<<32)+stamp
    order=np.argsort(key,kind='stable')
    del key
    pulse(d,'chronological order',pos)
    counts=adjacency(order,stamp,person,opp,cap,elapsed)
    need(counts[0].min()>0 and np.all(counts[1]<=counts[0]),'Timing support')
    # Private W scratch, irreversibly reduce player keys to local row numbers.
    # No rows, identifiers, group lists or exposure counts enter publication.
    cache={}
    for name,a in [('stamp',stamp),('person',person),('opp',opp),('cap',cap),('elapsed',elapsed),('elo',elo),
                   ('tc',tc),('exposure',exposure),('order',order.astype(np.int32))]:
        k=d/'work'/(name+'.npy')
        with k.open('xb') as out:np.save(out,a,allow_pickle=False)
        cache[name]=sha(k)
    freeze(d/'STRUCTURE.json',dict(players=n,games=TOTAL,eligible=counts.tolist(),cache=cache))
    return dict(structure=sha(d/'STRUCTURE.json'),release=False,human_fold=False)
