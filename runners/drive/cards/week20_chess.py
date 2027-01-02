"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from collections import defaultdict,deque
import numpy as np
from .week20_source import BASE, LOCAL, REPO, need, sha, read, freeze, tick, path, pin, entries, history, controls
FILES=BASE
PEAK=6
HUMAN=False
PREV=LOCAL.parents[2]/'WEEK19/private/workstation'
PINS={'chess-layout':'9c81354cbcd97676068e7a842ecc07aa51078f0c6ecca2544568d1d2124b576f',
      'chess-clocks':'ba58934290ccdf89bb90eff59a8806efb86776294d259717b619c19a90aca2b8',
      'chess-match':'1c68ceaaf964f3262b3f3cbe9a8ef69e6514c3eda1178b44a67f0e4f44f8f706',
      'chess-whole-history':'f64451566d7a8bd4a24ea6f294ee86e0015c4bc087ebffdd4a93d93e9b8db4b5'}
TOTAL=89288421
N=1930851
def review(args):
    need(args==['chess'],'Route')
    for tag,ref in PINS.items():
        d=PREV/tag
        t=read(d/'BLOCK_DONE.json')
        need(sha(d/'BLOCK_DONE.json')==ref and t['result']==sha(d/'RESULT.json')
             and t['review']==sha(d/'REVIEW.json') and not t['release'],'Historical bytes')
    need(read(PREV/'chess-whole-history/RESULT.json')['eligible'],'Older history')
    old=read(REPO/'docs/design/stage-15/week19/FORMS.json')['sources']['a1']
    need(old['form']=='summary' and old['target']=='universe','Prior partition')
    doc=REPO/'docs/exchange/r48/W19-SPILL-1-pace.md'
    need('1,930,851' in doc.read_text('utf8'),'Prior denominator')
    raw=read(PREV/'chess-clocks/REVIEW.json')['parameters']['source']
    need(raw['bytes']==path(raw['path']).stat().st_size==29051046504 and
         raw['sha256']=='68738b1c448f051dc8d42db645d5b01749988a3bc1c24981adfe44ea92060dc7','PGN')
    pin(raw['receipt'])
    return dict(prior=PINS,report=sha(doc),pgn=raw['sha256'],side=read(PREV/'chess-layout/REVIEW.json')['parameters']['sidecar'],
                projection=entries('chess')[0]['sha256'])

def match(events,stamp,opp,tc,elo,dec):
    waits=defaultdict(deque)
    used=set()
    pairs=[]
    for idx,(i,prev,a,nxt,ms,strict,_,sign) in enumerate(events):
        if strict!=1 or not 60000<=ms<=1800000 or stamp[prev]//86400!=stamp[a]//86400 or stamp[a]//86400!=stamp[nxt]//86400:continue
        if opp[a]==opp[nxt] or not tc[a]==tc[nxt]==tc[prev] or not 0<tc[a]>>32<=300:continue
        lag=int(np.searchsorted([180000,300000,600000,1080000],ms,side='right'))
        key=(i,stamp[a]//86400,tc[a],int(np.searchsorted(dec,elo[a],side='right')),lag)
        rows={prev,a,nxt}
        if rows & used:continue
        pool=waits[key+(-sign,)]
        for j in list(pool):
            other=set(events[j,1:4])
            if other&used:pool.remove(j);continue
            if other&rows:continue
            pool.remove(j)
            used.update(rows|other)
            pairs.append((idx,j,lag) if sign>0 else (j,idx,lag))
            break
        else:waits[key+(sign,)].append(idx)
    return np.asarray(pairs,dtype=np.int64).reshape(-1,3)

def fixture():
    e=np.array([[1,0,1,2,60000,1,0,1],[1,3,4,5,179999,1,0,-1]])
    x=np.arange(6);tc=np.full(6,180<<32);elo=np.full(6,1200)
    def sample():return match(e,x,x,tc,elo,[1500]).tolist()
    need(sample()==[[0,1,0]],'Pair identity')
    e[1,4]=180000
    need(not sample(),'Exclusive boundary')
    e[1,4]=60000;e[0,5]=0
    need(not sample(),'Clock overlap')
    e[0,5]=1;x[3:]+=86400
    return controls() and not sample()

def execute(d,rec):
    game=PREV/'chess-layout'
    geo=PREV/'chess-match'
    for p in [game,geo]:
        need(sha(p/'STRUCTURE.json')==read(p/'RESULT.json')['structure'],'Geometry receipt')
    layout=geo/'work/layout.npz'
    need(sha(layout)==read(geo/'STRUCTURE.json')['geometry'],'Candidate pin')
    with np.load(layout,allow_pickle=False) as z:
        e=z['events'];dec=z['bounds']
    info=read(game/'STRUCTURE.json')
    need(info['players']==N and info['games']==TOTAL,'Universe')
    data={}
    for key in ('stamp','person','opp','tc','elo','cap','exposure','elapsed'):
        p=game/'work'/(key+'.npy')
        need(sha(p)==info['cache'][key],'Projection altered')
        data[key]=np.load(p,mmap_mode='r',allow_pickle=False)
        tick(d,'verified structural inputs',len(data))
    st=data['stamp'];a=e[:,2];b=e[:,3]
    need(np.array_equal(e[:,5],st[b]-st[a]>data['cap'][a]) and
         np.array_equal(e[:,4],1000*(st[b]-st[a])-data['elapsed'][a]) and
         np.array_equal(e[:,7],data['exposure'][a]) and
         np.all(data['person'][e[:,1:4]]==e[:,0,None]),'Timing or player mismatch')
    p=match(e,st,data['opp'],data['tc'],data['elo'],dec)
    need(np.unique(p[:,:2]).size==2*len(p),'Reused events')
    people=e[p[:,0],0]
    u=frozenset(range(N));m=frozenset(map(int,people[p[:,2]<2]))
    need(m<=u and np.array_equal(people,e[p[:,1],0]),'Mismatch')
    allowed=history(u,[u],[m,u-m],True)
    out=d/'work/pairs.npy'
    np.save(out,p,allow_pickle=False)
    freeze(d/'FORM.json',dict(eligible=allowed,form='coarse',known=['U'],target=['M','U - M'],
              checked=['strict','choose','decide'] if allowed else ['strict'],membership=sha(out),universe=N,
              counts=[len(m),N-len(m)] if allowed else None))
    tick(d,'source checks',0)
    pin(rec['parameters']['side']);pin(entries('chess')[0])
    return dict(human_fold=False,release=False,eligible=allowed,form_hash=sha(d/'FORM.json'),
                mask=sha(out),clock_bound='strict',source='verified complete July PGN predecessor and fresh projection')
