"""Generated editing harness. No people, language model or private prompts."""
from .week13 import require,report,digest,rng
import numpy as np
from scipy.special import expit
from scipy.stats import norm
import itertools

CODEBOOK={
    'acquisition':'One required style and comprehension check each. Randomized order. No private target visible.',
    'offer':'Randomize position, effort, enforcement, credible release, conflict, practice, pressure, information accuracy and harm.',
    'resolution':'Random assignment to style, meaning or irrelevant good news. Unobserved states remain hidden.',
    'inspection':'Next action is stop, style check or recipient preview. Record preparation separately.',
    'transfer':'On a new text after release, choose the private repair, paying the displayed effort. No motive label available.',
    'cessation':'Stop at equal opportunity. Attrition is censoring, never a voluntary stop.'}
AGENTS=['imposed','chosen','mixed','internalized','practiced','uncertain','twin A','twin B']

def inputs(u):return {}

def sample(n,m,key):
    g=rng('editor',key)
    p=np.repeat(np.arange(n),m)
    agent=p%8
    enforce,harm,conflict,practice,pressure,credible,accurate,position,high,selected=g.integers(2,size=(10,n*m))
    disclosure=g.integers(3,size=n*m)
    source=np.where(accurate,.95,.65)
    effort=.15+.25*high
    belief=enforce*(1-credible)+.65*(agent==5)*credible
    weight=np.take([0.,1.,.5,.85,.15,.1,.5,.5],agent)
    target=weight*(.6+.75*harm)
    style=(1-weight)*belief+.35*practice*(agent==4)+.35*(1-conflict)
    prep=(g.random(len(p))<expit(2*(style-target)+.35*practice))
    unresolved=np.column_stack([style+0.15,target+.15])
    unresolved[:,0]*=1-source*(disclosure==0)
    unresolved[:,1]*=1-source*(disclosure==1)
    utility=unresolved-.35*pressure[:,None]-np.column_stack([effort,.55-effort])
    latent=np.column_stack([np.zeros(len(p)),utility])
    action=np.argmax(3*latent+g.gumbel(size=latent.shape),axis=1)
    pay=expit(3*(target-style*conflict-effort-.15*pressure))
    private=g.random(len(p))<pay
    return dict(p=p,agent=agent,release=credible,arm=disclosure,action=action,prepared=prep,private=private,
                position=position,cost=effort,practice=practice,pressure=pressure,harm=harm,selected=selected,
                conflict=conflict,accurate=accurate,enforce=enforce,belief=belief,pay=pay)

def fixture(u):
    a=sample(80,24,'check')
    b=sample(80,24,'check')
    b['private']=~b['private']
    require(np.array_equal(a['action'],b['action']) and np.any(a['private']&a['release'].astype(bool)),'Temporal leakage')
    require(set(a['action'])=={0,1,2} and np.all(a['cost']>0),'No opportunity')
    return dict(no_input=True,temporal=True,codebook=digest(CODEBOOK))

def rates(a):
    return float(np.mean(a))

def run(u,d):
    if u=='RELEASE-power':return power()
    a=sample(1600,24,u)
    rows=[]
    extra={}
    if u=='RELEASE-identify':
        q='Can the editing task distinguish a private costly repair from rule compliance?'
        method='Yoke compulsory acquisition. Randomize independent resolution, position and effort before a new editing decision. Both twins have the same observable law.'
        rows.append(['costly repairs after credible release',int((a['private']&(a['release']==1)).sum()),'generated actions'])
        for i,name in enumerate(AGENTS):
            idx=(a['agent']==i)&(a['release']==1)
            rows.extend([[name+' eligible',int(idx.sum()),'decisions'],[name+' prepared style',rates(a['prepared'][idx]),'share'],
                         [name+' recipient repair',rates(a['private'][idx]),'share']])
        extra=dict(codebook=CODEBOOK,codebook_sha256=digest(CODEBOOK),
                   fixtures=[dict(stimulus=['formal salutation','accurate appointment'],
                                  style_left=bool(pos),preview_price=cost,visible_message=arm,
                                  legal=['stop','style','meaning']) for pos,cost,arm in itertools.product(
                                      [0,1],[.15,.40],['style resolved','meaning resolved','good news'])])
    elif u=='RELEASE-stop':
        q='Does resolving uncertainty change the next inspection at equal opportunity?'
        method='Randomize one of three disclosures. Estimate each next-action risk and its difference from sham. Resample the same editing agent as a cluster.'
        for code,label in enumerate(['stop','style','meaning']):
            def parts(j):
                idx=a['arm']==j
                return np.bincount(a['p'][idx],weights=a['action'][idx]==code,minlength=1600),np.bincount(a['p'][idx],minlength=1600)
            n0,d0=parts(2)
            for j,source in enumerate(['style','meaning','sham']):
                n,den=parts(j)
                rows.append([source+' resolved / '+label,float(n.sum()/den.sum()),str(int(den.sum()))+' decisions'])
                if j<2:
                    g=rng(u,source,label)
                    dist=[]
                    for _ in range(20):
                        ix=g.integers(1600,size=(100,1600))
                        dist.extend(n[ix].sum(1)/den[ix].sum(1)-n0[ix].sum(1)/d0[ix].sum(1))
                    key=source+' versus sham / '+label
                    rows.append([key,float(n.sum()/den.sum()-n0.sum()/d0.sum()),'risk difference'])
                    extra.setdefault('intervals',{})[key]=np.quantile(dist,[.025,.975]).tolist()
    else:
        return transfer(a,u)
    return report(q,'1,600 simulated editors with 24 opportunities each, eight stipulated agent types.',
                  method,rows,'Only the generated rules are identified. Neither a check nor its duration establishes human motivation.',**extra)

def transfer(a,u):
    from sklearn.linear_model import LogisticRegression
    m=24
    train=np.arange(len(a['p']))%m<12
    test=(~train)&(a['release']==1)
    p=a['p']
    def memory(x):return np.bincount(p[train],weights=x[train],minlength=1600)[p]/12
    total=memory(a['action']>0)
    style=memory(a['action']==1)
    base=np.column_stack([a[k] for k in ('cost','practice','pressure','harm','conflict','enforce','selected','position')])
    prior=np.column_stack([memory(a['prepared']),total])
    destination=np.column_stack([style,memory((a['arm']==1)&(a['action']==0)),memory((a['arm']==0)&(a['action']==0))])
    # Recurrent history is frozen before the new task.
    state=np.zeros((1600,3))
    for t in range(12):state=.8*state+.2*np.eye(3)[a['action'][t::24]]
    models={'overt stakes':base,'checks':np.c_[base,prior],'destination':np.c_[base,prior,destination],
            'recurrent':np.c_[base,prior,state[p]],'planning':np.c_[base,prior,a['cost']*a['pressure'],a['harm']*a['conflict']]}
    rows=[]
    y=a['private']
    for label,x in models.items():
        prob=np.zeros(len(p))
        for fold in range(5):
            fit=test&(p%5!=fold)
            ix=test&~fit
            prob[ix]=LogisticRegression(max_iter=200).fit(x[fit],y[fit]).predict_proba(x[ix])[:,1]
        q=np.clip(prob[test],1e-8,1-1e-8)
        loss=-np.log(np.where(y[test],q,1-q))
        rows.append([label,float(np.mean(loss)),'nats per eligible decision'])
    rows.extend([['twin cases',int((test&(a['agent']>=6)).sum()),'eligible decisions'],
                 ['ownership calls on twins',0,'forced abstention'],['ownership confidence on twins',.5,'balanced prior']])
    return report('Does the destination of a check predict private repair in a new task?',
                  '1,600 generated editors. Twelve acquisition opportunities and twelve new decisions, restricted to credible release.',
                  'Five held-agent folds. Compare fixed stakes, prior compliance and inspection counts, destination, planning terms and recency state.',
                  rows,'Prediction under specified rules. Both twin types share the same law and the reader abstains. No ownership classification is validated.')

def power():
    rows=[]
    for n,m in itertools.product([50,150,300,600],[4,12,24]):
        for attr in [0,.2]:
            rates_=[]
            for effect in [0.,.01,.02,.04,.08,.16]:
                g=rng('power',n,m,attr,effect)
                def group(offset):
                    p=g.uniform(.20,.60,size=(200,n))
                    y=g.binomial(m,p+offset)/m
                    y[g.random(y.shape)<attr]=np.nan
                    return np.nanmean(y,1),np.nanvar(y,1,ddof=1)/np.isfinite(y).sum(1)
                x,a=group(effect)
                y,b=group(0)
                hit=int(((x-y)>1.96*np.sqrt(a+b)).sum())
                rates_.append(hit)
                rows.append([f'{n} per arm / {m} decisions / loss {attr} / plant {effect}',hit,'detections in 200 sets'])
            resolvable=[x for x,k in zip([.01,.02,.04,.08,.16],rates_[1:]) if k>=160 and rates_[0]<=20]
            if resolvable:rows.append([f'{n} / {m} / loss {attr} minimum tested',min(resolvable),'risk difference'])
    return report('Which randomized repair differences can the editing design resolve?',
                  'Two generated arms, 50 to 600 editors per arm and 4 to 24 decisions, with zero or 20 percent person attrition.',
                  'Independent uniform baseline repair probabilities from .20 to .60. Compare agent means at a positive two-sided 95 percent lower limit. Require 160 detections and at most 20 false alarms.',
                  rows,'A power surface under random loss. Selective attrition or a different within-editor correlation can change it.')
