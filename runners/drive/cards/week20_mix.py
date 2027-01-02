"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_controls import *
from .week20_controls import fixture as basics
from scipy.signal import lfilter
from scipy.special import softmax
FILES=FILES+['../../../docs/design/stage-15/week20/CONTROL_RULES.md','../../../docs/design/stage-15/week20/BLEND_TIMING.md']
HUMAN=False
PEAK=3
DOSES=(.20,.30,.45)
# Signed joystick coordinates, pulse, PPG, skin, respiration, temperature
# and the three muscle channels. Opposites are distinct motor programs.
CORNERS=np.array([[1,1],[-1,1],[-1,-1],[1,-1]],float)
CUES=np.array([[1,1,.7,.4,1,.7,-.3,1,-.5,.5],
               [-1,1,.6,-.5,1,.7,-.5,-.5,1,.7],
               [-1,-1,-.4,-.6,-.6,-.3,.1,-.5,.6,-.3],
               [1,-1,-.5,.5,-.8,-.6,.3,.65,-.6,-.2]])
def review(args):
    need(args in [['case'],['case','mix-case']],'Route')
    return dict(bind=admissible('case'),layout=completed('clock02')['layout'],dose=list(DOSES))
def smooth(x,r):
    return lfilter([1-r],[1,-r],x,axis=1)
def latent(r,kind,blocks=18,seconds=36):
    n=30*blocks;t=seconds*20
    # Draw at 20 Hz. Independent stimuli and histories by person.
    innovations=r.normal(size=(n,t,10))
    base=smooth(innovations,.93)*np.sqrt(1.93/.07)
    baseline=r.normal(size=(30,1,10)).repeat(blocks,axis=0)*.25
    if kind=='step':
        base=base*.6+(np.arange(t)[None,:,None]>=t//2)*r.normal(size=(n,1,10))
    base[:,:,:2]=smooth(base[:,:,:2],.86)
    v=np.zeros_like(base)
    if kind=='switch':
        ix=r.integers(4,size=(n,seconds*4))
        flip=r.random(ix.shape)<.18;flip[:,0]=True
        ix=np.take_along_axis(ix,np.maximum.accumulate(flip*np.arange(ix.shape[1]),1),1)
        v=np.repeat(CUES[ix],5,axis=1)
        for i in range(2,7):
            idx=np.arange(i-2,n,5)
            v[idx]=smooth(v[idx],np.exp(-.05/i))
    if kind=='chord':
        x=smooth(r.normal(size=(n,t,4)),.96)*7
        p=softmax(x,axis=2)
        keep=p.argmax(2)
        # Only neighboring channels can normally coexist, brief high
        # uncertainty exceptions at the arousal spikes.
        active=np.arange(4)[None,None,:]!=(keep[:,:,None]+2)%4
        active|=base[:,:,4:5]>1.5
        p*=active;p/=p.sum(2,keepdims=True)
        v=p@CUES
    return base+baseline,v
def reduce(z):
    # Each epoch uses only its five observed samples and predicts the next.
    return z.reshape(len(z),-1,5,10).mean(2)
def states(z):
    # One quiet bin on either edge. Hold the first five ticks for history.
    x=z[:,1:-2];prev=z[:,:-3];y=z[:,2:-1]
    d=x-prev
    b=np.concatenate([np.ones(x.shape[:2]+(1,)),x,d],axis=2)
    alternatives=[b]
    # Exponential one-step filters over the registered time constants.
    for tau in [1.5,2.,4.,6.,10.,12.]:
        decay=np.exp(-.25/tau)
        proxy=x+(decay/(1.-decay))*d
        weight=softmax((proxy@CUES.T)/np.sqrt(10.),axis=2)
        # Markov transition retaining the current channel with high probability.
        pred=(.82*weight+.18/4)@CUES
        alternatives.append(np.concatenate([b,pred,weight.max(2,keepdims=True)],axis=2))
    p=np.maximum(x@CUES.T/10.,0.)
    p=p/(p.sum(2,keepdims=True)+1.e-8)
    gate=(d[:,:,4:5]>0)&(np.linalg.norm(d[:,:,:2],axis=2,keepdims=True)>.5)
    penalty=p*np.roll(p,2,axis=2)*(~gate)
    h=np.maximum(p-penalty,0.)
    alternatives.append(np.concatenate([b,h@CUES,penalty,gate],axis=2))
    return alternatives,y
def sufficient(x,y):
    z=np.concatenate([x,y],axis=2).reshape(30,-1,x.shape[-1]+10)
    return z.transpose(0,2,1)@z
def loss(stats,train,te):
    n=stats.shape[-1]-10
    s=stats[train].sum(0)
    beta=np.linalg.solve(s[:n,:n]+np.eye(n)*s[0,0]*.0001,s[:n,n:])
    res=np.vstack([-beta,np.eye(10)])
    c=res.T@s@res/s[0,0]+np.eye(10)*1.e-6
    inv=np.linalg.inv(c)
    w=res@inv@res.T
    return .5*(np.einsum('ijk,jk->i',stats[te],w)/stats[te,0,0]+np.linalg.slogdet(c)[1])
def evaluate(z):
    x,y=states(z)
    data=[sufficient(t,y) for t in x]
    out=np.zeros((30,4))
    fold=np.arange(30)%5
    for held in range(5):
        tr=np.flatnonzero(fold!=held);te=np.flatnonzero(fold==held)
        errors=np.zeros(len(data))
        for inner in range(5):
            if inner==held:continue
            ix=tr[fold[tr]!=inner];val=tr[fold[tr]==inner]
            errors+=[loss(s,ix,val).sum()for s in data]
        m=1+errors[1:-1].argmin();pick=m if errors[m]<=errors[-1]else -1
        smooth0=loss(data[0],tr,te);a=loss(data[m],tr,te);c=loss(data[-1],tr,te)
        out[te]=np.column_stack([smooth0-loss(data[pick],tr,te),smooth0-a,smooth0-c,c-a])
    return out
def fixture():
    r=rng('case fixture')
    x=r.normal(size=(30,50,10));a,b=states(x)
    y=x.copy();y[:,20:]+=2
    alt,_=states(y)
    need(all(np.array_equal(v[:,:19],t[:,:19])for v,t in zip(a,alt)),'Future leakage')
    return bool(basics() and np.all(np.isfinite(evaluate(x))) and CORNERS.shape==(4,2))
def execute(d,rec):
    p=LOCAL/'clock02/work/layout.npz'
    need(sha(p)==rec['parameters']['layout'],'Clock')
    with np.load(p)as z:
        need(len(z.files)==30 and sum(np.count_nonzero(np.diff(z[k][1])) for k in z.files)==510,'Stimuli')
    def panel(i):
        results=[]
        for kind in ['ou','step','switch','chord']:
            x,s=latent(rng('case',i,kind),kind)
            for dose in DOSES if kind in ('switch','chord')else (0.,):
                v=evaluate(reduce(x+s*dose))
                call=compare(v[:,0],.015)
                if kind=='switch':call=call and compare(v[:,1]) and v[:,3].mean()>0
                if kind=='chord':call=call and compare(v[:,2]) and v[:,3].mean()<0
                results.append(call)
            del x,s
        return results
    return bank(d,'case',panel,180,DOSES,2,start=rec['args'][1] if len(rec['args'])==2 else None)
