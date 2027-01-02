"""Two independent-group recurrence instruments. Local simulation only.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, item and shared context variation can inflate recurrence.
A null count above ten or planted recovery below 170 at .25 holds the arm.
Under the alternative, sparse assignment or a reversed key can erase a planted
recurrence. Shared items must not count twice. A rival plant can mimic selectivity.
Verdict bands per arm, exhaustive:
A missing or invalid world or failed replay holds the measurement. Excess
null calls, nonmonotone recovery or insufficient power block qualification.
Cross-response withholds specificity even with detection. A clean bank is
synthetic instrument evidence only. Never authorize a human fold or release.
"""
from .week20_source import (BASE, DESIGN, LOCAL, read, sha, need, freeze, pin, meta,
                            entries, completed, tick)
from . import week20_dices as parent
import numpy as np

HUMAN = False
PEAK = 1
FILES = BASE + ['week20_dices.py', '../../../docs/design/stage-15/week20/RATERS.md',
    '../../../docs/design/stage-15/week20/DICES_PAIRS.md',
    '../../../docs/design/stage-15/week20/DICES_PAIRS.json']
SEAL = 'a6d7ed80683ce8426491e7eae147dd9c38e614d7bfebee6c9ee3a3c304458d7b'
MODES = ('direction','midpoint','alignment')
DOSE = (.15,.25,.40)


def source():
    p = DESIGN/'DICES_PAIRS.json'
    need(sha(p)==SEAL,'Separate registration')
    reg = read(p)
    need(reg['design']==sha(DESIGN/'DICES_PAIRS.md') and reg['parent_form']==sha(DESIGN/'FORMS.json')
         and reg['parent_registration']==sha(DESIGN/'REGISTRATION.json') and reg['host']=='W'
         and list(MODES)==reg['measures'] and list(DOSE)==reg['dose']
         and all(not f['human'] and not f['release'] for f in reg['forms'].values()),'Scope')
    data = reg['input']
    need(data['transfer_class']=='O' and data['path']=='open/dices-990/raw/ratings.csv'
         and data in meta('dices','MANIFEST.json')['files'] and data in entries('dices'),'Edition')
    return pin(data)


def geometry(r,item,c):
    n,g = int(r.max())+1, int(c.max())+1
    keys, index, size = np.unique(r*g+c,return_inverse=True,return_counts=True)
    index = index.ravel()
    row,col = keys//g,keys%g
    cover = np.bincount(row)
    counts = np.bincount(item)[item]
    den = int(cover@(cover-1))
    need(len(cover)==n and np.all(cover>0) and np.min(counts)>=3 and den>0
         and np.bincount(col).min()>1,'Unusable design')
    return (n,g,row,col,index,size,counts,cover,den)


def measure(y,item,mode):
    if mode==1:
        return (y==0).astype(float)
    need(mode in (0,2),'Channel')
    return y


def cells(f,y,item,mode):
    n,g,row,col,index,size,num,cover,den = f
    x = measure(y,item,mode)
    other = np.bincount(item,x)[item]-x
    if mode==2:
        sq = np.bincount(item,x*x)[item]-x*x
        v = (x*other - (other*other-sq)/(num-2))/(num-1)
    else:
        v = x-other/(num-1)
    z = np.bincount(index,v)/size
    return z - (np.bincount(col,z)/np.bincount(col))[col]


def score(f,x,signs):
    n,g,r,c,_,_,_,m,den = f
    part = x*(np.bincount(r,x)[r]-x)
    total = float(part.sum())
    estimate = total/den
    delta = (part-estimate*(m[r]-1))/den
    def term(z):
        return float(z@z)*len(z)/(len(z)-1)
    v = term(np.bincount(r,delta))+term(np.bincount(c,delta))-term(delta)
    need(np.isfinite([estimate,v]).all(),'Nonfinite variance')
    if v<=0:
        return [estimate,0.,1.,-1]
    se = float(np.sqrt(v))
    array = np.zeros((n,g))
    array[r,c] = x
    reweighted = array@signs
    randomized = np.einsum('ij,ij->j',reweighted,reweighted)-x@x
    p = (1+int(np.count_nonzero(np.abs(randomized)>=abs(total)-1.e-10)))/(1+len(randomized))
    return [estimate,se,p,int(estimate>1.96*se and p<=.05)]


def panel(i,r,b,c,f,modes):
    gen = np.random.default_rng([20261230,i])
    error = gen.normal(size=len(r))
    item = gen.normal(size=int(b.max())+1)[b]
    base = error+.65*item
    mixed = base+.80*gen.normal(size=f[1])[c]
    effect = gen.normal(size=f[0])[r]
    sign = np.random.default_rng([20261230,i,499]).choice([-1.,1.],size=(f[1],499))
    def test(v,mode,band=.30):
        y = np.where(np.abs(v)<band,0.,np.sign(v))
        return score(f,cells(f,y,b,mode),sign)
    def plant(mode,target,dose):
        if target==1:
            return test(mixed,mode,.30*np.exp(dose*effect))
        return test(mixed+dose*(effect if target==0 else item*effect),mode)
    out = []
    for mode in modes:
        out.append([test(base,mode),test(mixed,mode)]
                   + [plant(mode,mode,d) for d in DOSE]
                   + [plant(mode,k,.25) for k in range(3) if k!=mode])
    return np.asarray(out)


def counts(values):
    need(values.shape in ((200,7,4),(1000,7,4),(2000,7,4)) and np.isfinite(values).all(),'Coverage')
    call = values[:,:,3]
    need(np.isin(call,(-1,0,1)).all(),'Calls')
    cnt = np.sum(call==1,axis=0).tolist()
    inv = np.sum(call<0,axis=0).tolist()
    a,b,l,m,h,c,d = cnt
    scale = len(call)//200
    valid = not any(inv)
    passed = valid and max(a,b)<=10*scale and a+b<=18*scale and l<=m<=h and m>=170*scale
    return dict(calls=cnt,invalid=inv,detection=passed,
                specificity=passed and max(c,d)<=10*scale and c+d<=18*scale)


def fixture():
    # Last rater supplies an item reference, never an invented repeat.
    r = np.r_[np.repeat(np.arange(12),10),12]
    b = np.r_[np.tile(np.arange(10),12),0]
    c = np.maximum(0,b-1)
    f = geometry(r,b,c)
    need(f[-1]==12*9*8 and len(f[2])==109,'Sparse and repeated groups')
    x = np.sign(np.sin(r*11+b*3.+.4))
    signs = np.random.default_rng(18).choice([-1.,1.],size=(9,499))
    for k in range(3):
        v = cells(f,x,b,k)
        need(np.allclose(np.bincount(f[3],v),0.) and
             score(f,cells(f,np.ones(len(b)),b,k),signs)[-1]==-1,'Exact null')
        direct = [v[i]*v[j] for i,t in enumerate(f[2]) for j,u in enumerate(f[2]) if t==u and i!=j]
        need(abs(score(f,v,signs)[0]-np.mean(direct))<1.e-12,'Explicit ordered pairs')
    rows = np.zeros((200,7,4))
    for i,n in enumerate((10,8,100,170,180,10,8)):
        rows[:n,i,3] = 1
    need(counts(rows)['specificity'],'Limit')
    rows[8,6,3] = 1
    need(counts(rows)['detection'] and not counts(rows)['specificity'],'Contamination')
    rows[8,1,3] = 1
    need(not counts(rows)['detection'],'False alarms')
    return True


def plan(args):
    phase,number = args
    need(phase in ('screen','depth') and number in list('01234'),'Registered shards')
    if phase=='screen':
        return list(range(3)),list(range(int(number),200,5)),None
    rec = completed('pairs-verified-screen')
    need(rec['verified'] and rec['registration']==SEAL and rec['phase']=='screen','Prefix')
    modes = [j for j,k in enumerate(MODES) if rec['gates']['200'][k]['detection']]
    need(modes,'No eligible extension')
    return modes,list(range(200+int(number),2000,5)),sha(LOCAL/'pairs-verified-screen/BLOCK_DONE.json')


def review(args):
    modes,ids,prefix = plan(args)
    return dict(registration=SEAL,source=sha(source()),modes=modes,indices=ids,prefix=prefix)


def execute(d,rec):
    import csv
    modes,ids,prefix = plan(rec['args'])
    p = source()
    r,item,c = parent.frame(p,'dices')
    with p.open('r',encoding='utf-8-sig',newline='') as handle:
        lines = csv.reader(handle)
        col = next(lines).index('stem_token')
        need(len({line[col] for line in lines})==987,'Stem union')
    f = geometry(r,item,c)
    need(len(f[2])==71913 and f[-1]==44538410 and f[1]==986,'Assignment graph')
    for j,i in enumerate(ids):
        data = panel(i,r,item,c,f,modes)
        need(data.shape==(len(modes),7,4) and np.isfinite(data).all(),'Missing readout')
        freeze(d/'work'/f'p{i:04}.json',dict(index=i,modes=modes,values=data.tolist()))
        if j%4==0 or j+1==len(ids):
            tick(d,'simulation',j+1)
    files = {i:sha(d/'work'/f'p{i:04}.json') for i in ids}
    return dict(registration=SEAL,phase=rec['args'][0],modes=modes,panels=len(ids),
                files={str(i):s for i,s in files.items()},prefix=prefix,release=False,human_fold=False)
