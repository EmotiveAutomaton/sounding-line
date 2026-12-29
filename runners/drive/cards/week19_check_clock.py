"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""CHECK19. Independently parse the move text for the selected game clocks.
No copied PGN, no human estimates and no access to earlier estimates."""
from . import week19_chess_cal as cal,week19_clocks as origin,week19_chess_gate as gate
from .week19_run import read,need,sha,freeze,atomic,now,LOCAL
from .week19_reconcile import local
from .week19_bind import path
import pyarrow as pa
import re
import numpy as np
FILES=cal.FILES+gate.FILES+['week19_chess_gate.py','week19_chess_cal.py']
HUMAN=False
PEAK=3
def review(args):
    need(args==['a1'],'Source')
    ok=local('chess-whole-history')
    need(ok['terminal']=='f64451566d7a8bd4a24ea6f294ee86e0015c4bc087ebffdd4a93d93e9b8db4b5'
         and read(LOCAL/'chess-whole-history'/'RESULT.json')['eligible'],'History')
    return dict(gate=ok['terminal'],pgn=origin.review(args)['source'],matches=cal.PIN,
                method='Regenerate selected opening clocks using a separate text tokenizer')
def extract(line):
    row=np.full(10,-1,np.int32)
    k=-1
    for tok in re.finditer(rb'\{[^}]*\}|[^ \r\n\t]+',line):
        s=tok[0]
        if s.startswith(b'{'):
            q=re.search(rb'\[%clk (\d+):([0-5][0-9]):([0-5][0-9])(?:\.(\d+))?\]',s)
            if q:
                need(0<=k<10,'Clock without move')
                h,m,sec,tick=q.groups()
                row[k]=3600000*int(h)+60000*int(m)+1000*int(sec)+int(((tick or b'')+b'000')[:3])
        elif not (s.endswith(b'.') or s.startswith(b'$') or s in (b'1-0',b'0-1',b'*',b'1/2-1/2')):
            k+=1
            if k>=10:break
    return row
def fixture():
    return extract(b'1. e4 { [%eval 0] [%clk 0:02:15.2] } 1... e5 2. f4 { [%clk 0:00:12] } 1-0').tolist()==[135200,-1,12000]+[-1]*7
def execute(d,rec):
    src=rec['parameters']['pgn']
    n,pairs,_,_=cal.read_frame()
    selected=np.unique(pairs[:,:,[1,3]]//2)
    first=LOCAL/'chess-clocks'
    projection=first/'work'/'first-ten-ms.i4'
    need(sha(projection)==read(first/'RESULT.json')['clock_hash'],'Projection bytes')
    clocks=np.memmap(projection,dtype='<i4',mode='r',shape=(origin.TOTAL,10))
    count=0;matches=0;tail=b''
    with path(src['path']).open('rb',buffering=4<<20)as f:
        reader=origin.ReadOnly(f)
        stream=pa.CompressedInputStream(pa.PythonFile(reader,mode='r'),'zstd')
        while True:
            block=stream.read(16<<20)
            buf=tail+block
            if block:
                end=buf.rfind(b'\n\n[Event ')
                if end<0:
                    need(len(buf)<(32<<20),'PGN boundary')
                    tail=buf
                    continue
                tail=buf[end+2:]
                buf=buf[:end+2]
            games=buf.count(b'[Event "')
            lo,hi=selected.searchsorted([count,count+games])
            if lo<hi:
                entries=buf.split(b'\n\n[Event ')
                need(len(entries)==games,'Entry count')
                for idx in selected[lo:hi]:
                    moves=entries[idx-count].split(b'\n\n',1)[1].split(b'\n',1)[0]
                    need(np.array_equal(extract(moves),clocks[idx]),'Independent opening clock')
                    matches+=1
            count+=games
            atomic(d/'STEP.json',dict(source='a1',at=now(),completed=count))
            if not block:break
        need(reader.count==src['bytes'] and reader.hash.hexdigest()==src['sha256'],'Original PGN')
    need(count==origin.TOTAL and matches==len(selected),'Clock census')
    return dict(human_fold=False,release=False,universe=n,verified_rows=matches,verified_games=count,exact=True)
