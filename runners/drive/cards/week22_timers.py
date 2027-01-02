"""Stage 15 Week 22, OS–OX. Blinded controls only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""
import numpy as np
from . import week20_source as src, week22_bank as b, week22_model as m
from .week22_bank import rng, need, sha, read

FILES=[*src.BASE,'week22_model.py','week20_frames.py']
HUMAN=False
PEAK=3
SIZE=100000

def review(args):
    need(args==['speed'],'Timer scope')
    return dict(n=SIZE,universe=1015341,source=src.entries('rt')[0]['sha256'],
                codebook='56aac37ecf1c54531b6e9f85ad69fbb8e104fc8ff7853570fb25742839a85322',
                instrument='IPIP proxy. Within-person speed on high keyed responses, separate from literal BFAS.',
                order=['AGR','CSN','EXT','OPN','EST'],
                first_sister=[[1,2,3,4,5],[1,5,8,9,10],[1,2,3,4,5],[1,2,4,8,9],[2,5,6,7,8,9]],
                note='Social groups stay fixed. None of these assignments implies a literal BFAS scale.')

def setup(n):
    from .week20_frames import KEY
    q=review(['speed'])
    signs=np.array([1 if i in KEY[k]else -1 for k in q['order']for i in range(1,11)])
    # Stability is keyed towards emotional stability, and is interpreted in that direction.
    ix=np.array([2*j+int(i not in members) for j,members in enumerate(q['first_sister']) for i in range(1,11)])
    return signs,ix,rng('ipip','folds').permutation(n)%5

def velocity(signed,speed,sg):
    # Matched direction within a person and the three non-social domains.
    # Separate negative-key rejection from positive-key agreement. Exclude
    # the opposite end of each scale from this contrast.
    out=[]
    for j in m.TEST:
        sl=slice(j*10,j*10+10)
        y=speed[:,sl]
        a=signed[:,sl]>0
        cols=[a&(sg[sl]==v) for v in (-1,1)]
        # Exposure-weighted speed contributions. Unendorsed events contribute
        # zero to the sum. Denominators count all opportunities on each side.
        centered=y-y.mean(1,keepdims=True)
        out.append((centered*cols[0]).sum(1)/np.sum(sg[sl]<0)-
                   (centered*cols[1]).sum(1)/np.sum(sg[sl]>0))
    return np.column_stack(out)

def complete_plan(ix,sign):
    plus=m.candidates(ix,sign,'speed')
    out=[]
    for j in m.TEST:
        weights=np.zeros(plus.shape)
        for k in (-1,1):
            idx=np.flatnonzero((ix//2==j)&(sign==k))
            z=plus[idx].astype(float)
            weights[idx]=.25*(z/z.sum(0)-(1-z)/(1-z).sum(0))
        out.append(weights)
    return np.stack(out)

def rank(sums,weights):
    """Exact complete-item moment contraction. No dense N by 100 matrix."""
    tot=sum(sums)
    w=weights.reshape(-1,50,100)
    def z(M):
        n=M[0,0]
        cov=M[1:,1:]-np.outer(M[1:,0],M[0,1:])/n
        xy=w.transpose(0,2,1)@cov[:50,50:]
        xx=((cov[:50,:50]@w)*w).sum(1)
        yy=cov.diagonal()[50:]
        need(np.min(xx)>0 and np.min(yy)>0,'Timer variance')
        return (np.sqrt(n-1)*xy/np.sqrt(xx[:,:,None]*yy)).reshape(3,100,-1,3)
    score=sum((z(a)*z(tot-a)).sum((0,3)) for a in sums)/5
    return ((score[1:]>=score[0]).sum(0)<2)&(abs(z(tot)[:,0]).max((0,2))>2.8)

def simulate(i,sg,ix,folds,weights):
    r=rng('OS','timer',i)
    side=1-2*(ix%2)
    order=np.arange(50).reshape(10,5).T[[1,2,0,4,3]].ravel()/50
    grams=np.zeros((5,66,66))
    hx=r.uniform(-.30,.30,size=(1,50))
    hy=r.uniform(-.35,.35,(1,3))
    for a in range(0,len(folds),5000):
        fold=folds[a:a+5000]
        n=len(fold)
        d=r.normal(size=(n,5))
        u=r.normal(size=(n,5))
        h=r.normal(size=(n,1))
        x=d[:,ix//2]+.55*u[:,ix//2]*side+.35*sg*r.normal(size=(n,1))
        x+=r.normal(size=x.shape)*np.where(side>0,.70,1.15)+h*hx
        # Item direction keys the sign of a speed shift conditional on a
        # high keyed response. Include a pure order and extremity confound.
        signed=np.rint(x).clip(-2,2)
        rt=r.normal(size=x.shape)+r.normal(size=(n,1))*order+.15*abs(signed)
        contrast=velocity(signed,rt,sg)
        base=.65*d[:,m.TEST]+contrast+h*hy
        alt=base+.32*u[:,[0,2,0]]
        delta=velocity(signed,-.5*sg*u[:,ix//2],sg)
        v=np.column_stack([np.ones(n),signed,base,alt,*[alt+t*delta for t in m.DOSES]])
        for f in range(5):
            z=v[fold==f]
            grams[f]+=z.T@z
    return rank(grams,weights)

def fixture():
    sg,ix,f=setup(120)
    w=complete_plan(ix,sg)
    r=rng('clock-test')
    x=r.normal(size=(len(f),50))
    y=r.normal(size=(len(f),5,3))
    ref=(np.ones_like(x,bool),sg,ix,np.ones((len(f),3),bool),f)
    plans=m.contrast_plan(ref[0],ix,sg,'speed')
    for j,cells in enumerate(plans):
        need(np.allclose(x@w[j],m.contrast(x,ref[0],cells)[0],atol=1.e-12,rtol=0),'Timer equivalence')
    v=np.column_stack([np.ones(len(f)),x,y.reshape(len(f),-1)])
    s=rank([v[f==k].T@v[f==k] for k in range(5)],w)
    need(np.array_equal(s,m.statistic(x,y,ref,plans)),'Timer rank')
    return b.fixture()

def execute(d,rec):
    sg,ix,f=setup(SIZE)
    weights=complete_plan(ix,sg)
    return b.bank(d,'speed',['broad','rotation_order','d15','d25','d35'],
                  lambda i:simulate(i,sg,ix,f,weights),3,rec['parameters'])
