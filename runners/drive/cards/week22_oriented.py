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
from . import week22_model as m, week22_cross as c, week22_bank as b
from .week22_bank import need, rng
HUMAN=False
PEAK=1
FILES=c.FILES+['week22_cross.py']
ANCHORS={'sun':(1,2),'bri':(10,4)}

def review(args):
    k,=args
    need(k in ANCHORS,'Independent anchor')
    return dict(key=k,mask=m.review([k]),axes=['E','A'],anchors=list(ANCHORS[k]),
                rotation='proper orthogonal alignment of standardized E,A to agency, affiliation',
                sensitivity='correlation singular value > .10 and angle error < 15 degrees')

def support(k,ref):
    mask,sg,ix,obs,folds=ref
    return np.logical_and.reduce([mask[:,ix==j].any(1) for j in (4,5,0,1)])&obs[:,ANCHORS[k]].all(1)

def orient(a):
    # Positive angle carries the first person axis toward the second anchor.
    z=(a-a.mean(-2,keepdims=True))/a.std(-2,keepdims=True).clip(min=1.e-12)
    mat=z[...,:2].swapaxes(-1,-2)@z[...,2:]/a.shape[-2]
    x=mat[...,0,0]+mat[...,1,1]
    y=mat[...,0,1]-mat[...,1,0]
    score=np.linalg.svd(mat,compute_uv=False)[...,-1]*np.sign(np.linalg.det(mat))
    return np.arctan2(y,x),score

def delta(r):
    return np.arctan2(np.sin(r),np.cos(r))

def panel(k,i,n,stress=False):
    r=rng('social',k,i)
    a=r.normal(size=(n,2))
    b=r.normal(size=(n,2))
    if stress:a=np.digitize(a+.25*r.standard_t(3,a.shape),[-1.5,-.7,.1,.85])
    theta=.47
    rot=np.array([[np.cos(theta),np.sin(theta)],[-np.sin(theta),np.cos(theta)]])
    x=a@rot+.8*b
    v=np.stack([np.column_stack([a,y]) for y in (b,x[:,::-1],x)])
    angles,g=orient(v)
    return [g[0]>.1,g[1]>.1,(g[2]>.1)&(abs(delta(angles[2]-theta))<np.pi/12)]

def fixture():
    z=np.array([[1,0],[0,-1],[-1,0],[0,1]])
    theta,g=orient(np.c_[z,-z[:,1],z[:,0]])
    need(abs(theta-np.pi/2)<1.e-12 and g>.99,'Orientation sign')
    need(orient(np.c_[z,z[:,::-1]])[1]<0,'Reflection')
    need(abs(delta(2*np.pi+.31)-.31)<1e-12,'Wrap')
    return b.fixture()

def execute(d,rec):
    k=rec['args'][0]
    n=int(support(k,c.layout(k)).sum())
    return b.bank(d,'angle-'+k,['independent','reflection','positive'],lambda i:panel(k,i,n),2,
                  dict(**rec['parameters'],people=n))
