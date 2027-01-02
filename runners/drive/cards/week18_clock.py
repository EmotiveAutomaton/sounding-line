"""Clock ownership, support and pre-decision evaluation coverage. No human scoring.
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2, 3 and 5 and CONTROLS §6.
Gates, null/alternative/direction: under the null leakage or reuse can give a false gain.
Under the alternative a broken join or collapsed fit can erase the planted gain.
Test each control in its own direction, exhaust the bank and preserve failures.
Verdict bands per arm, exhaustive: missing support holds that arm, a failed control
voids its dependent comparison, otherwise require independent verification before release.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime
import re

from runners.drive.cards import week18_queue as w

HOUSE=w.REPO/'corpora/store/external/week5_chess'
ROOT_SHA='037b69da25349f2de5c610f83708cafddd5431bca9be69d6868dd2713dfc0936'
MONTHS=('2017-05','2017-06')
HEAD=re.compile(rb'^\[(Result|UTCDate|UTCTime|TimeControl|Termination|FEN|SetUp) "([^"]*)"\]$')
STAMP=re.compile(rb'\[%clk (\d+):([0-5]\d):([0-5]\d(?:\.\d+)?)\]')
EVAL=re.compile(rb'\[%eval (?:[+-]?\d+(?:\.\d+)?|#-?\d+)(?:,\d+)?\]')
PART=re.compile(rb'\{[^{}]*\}|[^{}\s]+')
MOVE=re.compile(rb'(?:[KQRBN]?[a-h]?[1-8]?x?[a-h][1-8](?:=[QRBN])?|O-O(?:-O)?)[+#]?[?!]*')
NUMBER=re.compile(rb'(\d+)\.(\.\.)?')
CONTROL=re.compile(rb'(\d+)\+(\d+)')


def sources():
    w.require(w.filehash(HOUSE/'SOURCE.json')==ROOT_SHA,'Chess source manifest')
    files=w.read(HOUSE/'SOURCE.json')['sources']
    check=w.read(HOUSE/'RETRIEVAL_CHECK.json')['files']
    out={}
    for month in MONTHS:
        item=files[month]
        p=w.REPO/item['path']
        w.require(p.resolve()==HOUSE/('lichess_db_standard_rated_'+month+'.pgn.zst')
                  and p.stat().st_size==item['bytes']==int(check[month]['bytes'])
                  and item['sha256']==check[month]['sha256'],'Wrong edition')
        out[month]=item
    return out


def games(stream):
    meta=None
    moves=[]
    for line in stream:
        line=line.strip()
        if line.startswith(b'[Event "'):
            if meta is not None:
                yield meta,b' '.join(moves)
            meta={}
            moves=[]
        elif line.startswith(b'[') and meta is not None:
            m=HEAD.fullmatch(line)
            if m:
                key,value=m.groups()
                if key in meta:
                    meta[b'bad']=b'1'
                meta[key]=value
        elif line and meta is not None:
            moves.append(line)
    if meta is not None:
        yield meta,b' '.join(moves)


def parse(text,result):
    if b'(' in text or b')' in text or text.count(b'{')!=text.count(b'}'):
        raise ValueError('Unsupported variation')
    ply=0
    ended=False
    last=[None,None]
    covered=[False,False]
    position=False
    mate=False
    current=False
    for m in PART.finditer(text):
        token=m.group()
        if ended:
            raise ValueError('After result')
        if token==result:
            ended=True
            continue
        if token.startswith(b'{'):
            if not current:
                raise ValueError('Detached annotation')
            side=(ply-1)%2
            found=STAMP.findall(token)
            if token.count(b'[%clk')!=len(found) or len(found)>1 or (found and last[side] is not None):
                raise ValueError('Clock grammar')
            if found:
                h,minute,sec=found[0]
                last[side]=int(h)*3600+int(minute)*60+float(sec)
            position=position or bool(EVAL.search(token))
            continue
        number=NUMBER.fullmatch(token)
        if number:
            if int(number[1])!=1+ply//2 or bool(number[2])!=bool(ply%2):
                raise ValueError('Ply order')
            current=False
            continue
        if not MOVE.fullmatch(token) or mate:
            raise ValueError('Move syntax')
        side=ply%2
        covered[side]=position
        position=False
        last[side]=None
        mate=b'#' in token
        ply+=1
        current=True
    if not ended or not ply:
        raise ValueError('Unfinished game')
    loser=int(result==b'1-0')
    if mate and (ply-1)%2==loser:
        raise ValueError('Mate result mismatch')
    return last[loser],covered[loser],mate


def classify(meta,text):
    if b'bad' in meta or b'FEN' in meta or b'SetUp' in meta:
        return 'header',False
    result=meta.get(b'Result')
    if result not in (b'1-0',b'0-1'):
        return 'nondecisive',False
    base=CONTROL.fullmatch(meta.get(b'TimeControl',b''))
    if not base or int(base[1])<=0:
        return 'no_time_control',False
    if not (re.fullmatch(rb'\d{4}\.\d{2}\.\d{2}',meta.get(b'UTCDate',b'')) and
            re.fullmatch(rb'(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d',meta.get(b'UTCTime',b''))):
        return 'no_utc',False
    try:
        datetime.fromisoformat(meta[b'UTCDate'].decode().replace('.','-')+'T'+meta[b'UTCTime'].decode())
        clock,prior,mate=parse(text,result)
    except ValueError:
        return 'unparsed',False
    terminal=meta.get(b'Termination')
    if terminal==b'Time forfeit':
        return ('contradictory' if mate else 'flag'),prior
    if terminal!=b'Normal':
        return 'unsupported_end',prior
    if clock is None:
        return 'missing_loser_clock',prior
    if mate:
        return ('fight' if clock>15 else 'mate_low'),prior
    voluntary=4*clock>=int(base[1])
    if clock<=5:
        return ('overlap' if voluntary else 'scramble'),prior
    return ('voluntary' if voluntary else 'intermediate'),prior


def fixture():
    import pyarrow as pa
    import io
    pa.set_cpu_count(1)
    pa.set_io_thread_count(1)
    header=(b'[Event "Rated"]\n[UTCDate "2017.05.01"]\n[UTCTime "12:21:34"]\n'
            b'[TimeControl "60+0"]\n[Result "1-0"]\n[Termination "Normal"]\n\n')
    # Black has five seconds while the final mover (White) has fifty.
    moves=b'1. e4 { [%eval 0.3] } 1... e5 { [%clk 0:00:05] } 2. Nf3 { [%clk 0:00:50] } 1-0'
    stream=pa.CompressedInputStream(pa.BufferReader(pa.compress(header+moves,codec='zstd')),'zstd')
    with io.BufferedReader(stream) as f:
        (a,t),=list(games(f))
    assert classify(a,t)==('scramble',True)
    assert classify(a,t.replace(b':05]',b':15]'))==('voluntary',True)
    assert classify(a,t.replace(b'[%clk 0:00:05]',b''))==('missing_loser_clock',True)
    assert classify(a,t.replace(b'1...',b'2...'))==('unparsed',False)
    assert classify(a,t.replace(b':05]',b':99]'))==('unparsed',False)
    assert classify(a,t.replace(b'[%eval 0.3]',b''))==('scramble',False)
    assert classify(a,t.replace(b'Nf3 ',b'Nf3# ').replace(b':05]',b':16]'))==('fight',True)
    assert classify({**a,b'TimeControl':b'20+0'},t)==('overlap',True)
    assert classify({**a,b'Termination':b'Time forfeit'},b'1. e4 1-0')==('flag',False)
    assert classify({**a,b'Result':b'0-1'},t.replace(b'1-0',b'0-1'))==('voluntary',False)
    return pa.__version__


def audit(folder):
    import io
    import pyarrow as pa
    result={}
    for m,src in sources().items():
        p=w.REPO/src['path']
        w.require(w.filehash(p)==src['sha256'],'Compressed archive checksum')
        total=Counter()
        prior=Counter()
        n=0
        with pa.OSFile(str(p),'rb') as raw, pa.CompressedInputStream(raw,'zstd') as inp:
            with io.BufferedReader(inp,buffer_size=2**20) as h:
                for meta,body in games(h):
                    kind,covered=classify(meta,body)
                    total[kind]+=1
                    if covered:
                        prior[kind]+=1
                    n+=1
                    if n%10000==0:
                        w.atomic(folder/'SCAN.json',dict(at=w.now(),month=m,games=n))
        w.require(n>0 and sum(total.values())==n and w.filehash(p)==src['sha256'],'Final verification')
        result[m]=dict(games=n,groups=dict(total),prior_evaluation=dict(prior),source=src['sha256'])
        w.freeze(folder/(m+'.json'),result[m])
    return dict(months=result,release=False,paired=False,human_fold=False)
