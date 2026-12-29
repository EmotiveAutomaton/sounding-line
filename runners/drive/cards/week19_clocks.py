"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
import hashlib
import io
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from numba import njit
from .week19_run import read,need,now,freeze,atomic,sha,LOCAL
from .week19_cal import dependency
from . import week19_bind as b

HUMAN=False
PEAK=3
FILES=b.FILES+['week19_kernel.py','week19_cal.py']
CARD='_handoffs/repo-requests/DC-20261228-R49/W19-SOURCES/'
PIN='00765d6851b0a11e9625fe27cab880e487ea796a6f3584d17ebdd30ace4fe87b'
TOTAL=89288421
def review(args):
    need(args==['a1'],'July 2026')
    p=b.path(CARD+'READY.json')
    need(sha(p)==PIN,'Archive receipt')
    info=read(p)
    for t in ('note','evidence'):b.pinned(info[t])
    src=read(b.path(CARD+'EVIDENCE.json'))['SPILL-1']['retained_original']
    b.pinned(src['receipt'])
    need(src['access']=='read-only original, no copy' and src['bytes']==b.path(src['path']).stat().st_size==29051046504
         and src['sha256']=='68738b1c448f051dc8d42db645d5b01749988a3bc1c24981adfe44ea92060dc7','Original')
    return dict(bind=dependency('spill-rebind','a1'),version=PIN,source=src,generated='first ten post-ply clock readings in ms by source game ordinal')

class ReadOnly(io.RawIOBase):
    def __init__(self,h):
        self.raw=h
        self.hash=hashlib.sha256()
        self.count=0
    def readable(self):return True
    def tell(self):return self.count
    def read(self,n=-1):
        v=self.raw.read(n)
        self.hash.update(v);self.count+=len(v)
        return v
    def readinto(self,v):
        x=self.read(len(v))
        v[:len(x)]=x
        return len(x)

@njit
def decode(buf,n):
    h=0
    while n<len(buf) and 48<=buf[n]<=57:
        h=10*h+buf[n]-48
        n+=1
    if n+6>=len(buf) or buf[n]!=58 or buf[n+3]!=58:raise ValueError('Clock delimiter')
    for t in (1,2,4,5):
        if buf[n+t]<48 or buf[n+t]>57:raise ValueError('Clock digit')
    m=(buf[n+1]-48)*10+buf[n+2]-48
    s=(buf[n+4]-48)*10+buf[n+5]-48
    if m>59 or s>59:raise ValueError('Clock range')
    total=1000*(3600*h+60*m+s)
    n+=6
    if buf[n]==46:
        n+=1
        step=100
        while n<len(buf) and 48<=buf[n]<=57:
            total+=step*(buf[n]-48)
            step//=10
            n+=1
    if n>=len(buf) or buf[n]!=93:raise ValueError('Clock terminator')
    return total

@njit
def parse(buf,size):
    out=np.full((size,11),-1,dtype=np.int32)
    n=len(buf)
    pos=0; game=0
    while pos<n:
        if buf[pos]==10:
            pos+=1
            continue
        if game>=size or buf[pos]!=91:raise ValueError('Header start')
        while pos<n and buf[pos]==91:
            while pos<n and buf[pos]!=10:pos+=1
            pos+=1
        if pos>=n or buf[pos]!=10:raise ValueError('Header break')
        pos+=1
        plies=0
        while pos<n and buf[pos]!=10:
            if buf[pos]==32:
                pos+=1
            elif buf[pos]==123:
                pos+=1
                while pos<n and buf[pos]!=125:
                    if 0<plies<=10 and pos+5<n and buf[pos]==37 and buf[pos+1]==99 and buf[pos+2]==108 and buf[pos+3]==107 and buf[pos+4]==32:
                        out[game,plies]=decode(buf,pos+5)
                    pos+=1
                if pos>=n:raise ValueError('Incomplete comment')
                pos+=1
            else:
                prior=pos
                while pos<n and buf[pos]>32:pos+=1
                if pos==prior:raise ValueError('Invalid token')
                if buf[prior] in (42,48,49) and (pos-prior==1 or buf[prior+1] in (45,47)):continue
                if buf[pos-1]==46 or buf[prior]==36:continue
                if 48<=buf[prior]<=57:raise ValueError('Move number')
                plies+=1
        out[game,0]=plies
        game+=1
    if game!=size:raise ValueError('Game boundary')
    return out

def fixture():
    a=b'[Event "test"]\n\n1. e4 { [%clk 0:03:00] } 1... e5 { [%clk 0:02:59.5] } 2. Nf3 Nc6 { [%clk 0:00:00.123] } 1-0\n\n'
    b0=b'[Event "test"]\n\n1. d4 d5 2. Nf3 e5 3. a3 a5 4. b3 h5 5. c3 f5 { [%clk 0:00:09] } 6. c4 { [%clk 0:00:08] } *\n\n'
    v=parse(np.frombuffer(a+b0,np.uint8),2)
    return bool(v[0,:5].tolist()==[4,180000,179500,-1,123] and (v[0,5:]==-1).all() and v[1,0]==11 and v[1,10]==9000)

def execute(d,rec):
    src=rec['parameters']['source']
    idx=0;tail=b'';matched=0
    projection=b.one('a1')
    columns=['game_idx','n_plies','final_clk_white_s','final_clk_black_s']
    pf=pq.ParquetFile(projection)
    it=iter(pf.iter_batches(batch_size=65536,columns=columns,use_threads=False))
    cur=None
    offset=0
    out=d/'work'/'first-ten-ms.i4'
    with b.path(src['path']).open('rb',buffering=4194304)as f,out.open('xb')as target:
        source=ReadOnly(f)
        input_stream=pa.CompressedInputStream(pa.PythonFile(source,mode='r'),'zstd')
        while True:
            data=input_stream.read(32*1024*1024)
            buf=tail+data
            if data:
                cut=buf.rfind(b'\n\n[Event ')
                if cut<0:
                    need(len(data)<32*1024*1024,'Game bounds')
                    tail=buf
                    continue
                buf,tail=buf[:cut+2],buf[cut+2:]
            size=buf.count(b'[Event "')
            if not size:
                need(not buf.strip(),'Trailing data')
                break
            arr=parse(np.frombuffer(buf,dtype=np.uint8),size)
            n=0
            while n<size:
                if cur is None or offset==len(cur[0]):
                    frame=next(it)
                    cur=[frame.column(i).to_numpy(zero_copy_only=False)for i in range(4)]
                    offset=0
                take=min(size-n,len(cur[0])-offset)
                block=arr[n:n+take]
                ids,plies,white,black=(c[offset:offset+take]for c in cur)
                need(np.array_equal(ids,np.arange(idx+n,idx+n+take))and
                     np.array_equal(plies,block[:,0]),'Game index and ply match')
                for side,clocks in [(1,white),(0,black)]:
                    last=plies-(plies%2!=side)
                    seen=(last>0)&(last<=10)
                    true_ms=np.rint(np.where(np.isfinite(clocks[seen]),clocks[seen]*1000,-1))
                    need(np.array_equal(true_ms,block[np.flatnonzero(seen),last[seen]]),'Overlapping clocks')
                    matched+=int(seen.sum())
                offset+=take
                n+=take
            target.write(arr[:,1:].astype('<i4',copy=False).tobytes())
            idx+=size
            if not data:break
            atomic(d/'STEP.json',dict(source='a1',at=now(),games=idx,compressed=source.count))
        need(source.count==src['bytes'] and source.hash.hexdigest()==src['sha256'],'PGN bytes')
    need(idx==TOTAL==pf.metadata.num_rows and out.stat().st_size==TOTAL*40 and matched>0,'Stream coverage')
    return dict(human_fold=False,release=False,source='a1',games=idx,checks=matched,clock_hash=sha(out))
