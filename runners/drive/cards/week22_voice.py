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
from . import week22_bank as b, week22_stats as st
from .week22_bank import need, rng

HUMAN=False
PEAK=2
FILES=['week22_stats.py']
SPEECH={'crema':(91,7404),'ravdess':(24,1439),'subesco':(20,6998)}
BURST={'vivae':(11,1085),'daunay':(49,382)}
POSITIVE={'ravdess':(24,1439),**BURST}

def review(args):
    need(args in [['volume'],['boundary']],'Voice route')
    scope={**SPEECH,**BURST} if args[0]=='volume' else POSITIVE
    return dict(layout={k:list(v) for k,v in scope.items()},scope='artificial provision of all labels',
                measurements=['RMS dB','rate','tilt','F1','F2','spectral slope'],
                signed='burst minus spoken' if args[0]=='volume' else 'strong minus mild distance',
                unit='speaker',external='MESS held until independent label and gain checks')

def features(n,clips,r):
    i=np.arange(clips)
    g=i%n
    code=(i//n)%4
    voice=r.normal(size=(n,6))[g]
    script=r.normal(size=(7,6))[(i//(4*n))%7]
    return g,code,voice+.4*script+r.normal(size=voice.shape)*.6

def normalize(g,x):
    u=x-st.mean(g,x)[g]
    sd=np.sqrt(st.mean(g,u*u))
    need(sd.min()>1.e-10,'Speaker scale')
    return u/sd[g]

def classify(g,f,x,j):
    # Equal class prior, covariance estimated only from training actors.
    # Return balanced accuracy separately for each held-out actor.
    take=j<2
    a=x[take]
    y=j[take]
    group=g[take]
    fold=f[take]
    right=np.zeros(len(a))
    for t in range(5):
        tr=fold!=t
        centers=st.mean(y[tr],a[tr])
        z=a[tr]-centers[y[tr]]
        w=np.linalg.solve(z.T@z/len(z)+np.eye(z.shape[1])*.1,centers[1]-centers[0])
        predicted=(a[~tr]-centers.mean(0))@w>0
        right[~tr]=predicted==y[~tr]
    return st.mean(2*group+y,right).reshape(-1,2).mean(1)

def volume(g,f,x,j):
    z=normalize(g,x)
    avg=st.mean(4*g+j,z[:,0]).reshape(-1,4)
    return np.column_stack([avg[:,1]-avg[:,0],classify(g,f,z,j),avg[:,2:].mean(1)-avg[:,1]])

def distance(a,b):
    den=np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)
    need(den.min()>1.e-12,'No angle')
    return 1-(a*b).sum(1)/den

def boundary(g,f,x,j):
    # Categories 0,1,2,3 are reference, calm, mild, strong.
    z=normalize(g,x)
    a=st.mean(4*g+j,z).reshape(-1,4,z.shape[1])
    vals=a[:,1:]-a[:,:1]
    calm,mild,strong=vals.transpose(1,0,2)
    angle=distance(calm,strong)-distance(calm,mild)
    def accuracy(h):
        y=np.where(j==1,0,np.where(j==h,1,2))
        return classify(g,f,z,y)
    return np.column_stack([angle,accuracy(3)-accuracy(2)])

def compare(burst,speech):
    x,y=np.concatenate(burst),np.concatenate(speech)
    se=np.sqrt(x[:,:2].var(0,ddof=1)/len(x)+y[:,:2].var(0,ddof=1)/len(y))
    return bool(np.all(x[:,:2].mean(0)-y[:,:2].mean(0)>1.96*se)
                and st.ztest(y[:,2]) and st.ztest(-y[:,0]))

def panel(i,arm):
    r=rng('OW',arm,i)
    out=[{} for _ in range(3)]
    sources={**SPEECH,**BURST} if arm=='volume' else POSITIVE
    for k,(N,n) in sources.items():
        g,j,x=features(N,n,r)
        f=st.folds(g,k)
        # A recording-wide gain or colour shift is constant within speaker.
        shift=np.where(g[:,None]%2,1.,-1.)*np.array([3.,0.,.7,0.,0.,0.])
        for world in range(3):
            raw=x.copy()
            if world:raw+=shift
            if arm=='volume':
                raw[j>=2,0]+=1.2
                if world==2:
                    raw[j==1]+=np.array([1.6,.5,-1.,.6,.5,.3] if k in BURST else [-.25,.1,.1,.1,.1,.2])
                elif world==1:
                    raw[j==1,0]+=.25
                out[world][k]=volume(g,f,raw,j)
            else:
                raw[j==1,1]+=.95
                raw[j>=2,1]+=.95
                if world==2:
                    raw[j==3,2]+=1.7
                out[world][k]=boundary(g,f,raw,j)
    if arm=='volume':
        return [compare([v[k] for k in BURST],[v[k] for k in SPEECH]) for v in out]
    return [bool(np.all(st.ztest(v['ravdess']))) for v in out] + [
        bool(np.all(st.ztest(v[k]))) for k in BURST for v in out]

def fixture():
    r=rng('voice','fixture')
    g,j,x=features(12,144,r)
    q=normalize(g,x)
    need(np.allclose(q,normalize(g,x+6*g[:,None]),rtol=0,atol=1.e-12),'Speaker gain')
    need(np.max(abs(st.mean(g,q)))<1.e-12,'Center')
    need(np.allclose(distance(q,-q),2.),'Angular sign')
    return b.fixture() and st.fixture()

def execute(d,rec):
    arm=rec['args'][0]
    names=['exchangeable','gain','signal']
    if arm=='boundary':
        names=[k+'-'+name for k in POSITIVE for name in names]
    out=b.bank(d,arm,names,lambda i:panel(i,arm),2,rec['parameters'])
    if arm=='boundary':
        out['qualifications']={k:b.passes(out['counts'][i*3:i*3+3],2) for i,k in enumerate(POSITIVE)}
    return out
