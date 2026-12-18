"""Week 13 registration probes. Only generated trials and group summaries leave memory."""
from .week13 import REPO, STATE, PUB, require, report, filehash, read, rng, digest
from pathlib import Path
import csv
import json
import itertools
import math
import numpy as np

LOOK = STATE/'source'
CSV = LOOK/'optimal_nudging_changing_costs_data.csv'
BIND = PUB.parent/'WEEK12/CW-bind.json'
COUNTS = {'random':2500,'greedy':2500,'extreme':2500}
RULES = ['uniform','upper left','weight','price','weight then price','Gaussian','ratio','price then weight']

def inputs(u):
    if u=='CW-contract':
        from . import menus_canonical_selection as sel
        return {BIND:None,Path(sel.__file__):None,Path(__file__).with_name('week12_cw.py'):None}
    if u=='GAME-clock':
        from . import week11_ih_7 as aq
        spec=aq.design('U10-AQ7-bind')
        return {**{p:spec['expected'].get(str(p)) for p in spec['inputs']},Path(aq.__file__):None}
    if u in ('LOOK-bind','LOOK-replay'):
        return {CSV:'39e360b5002babf22454031666249507873aec64b9a736e359c2c72fd16f9532',
                LOOK/'task.js':'c47a5443a62cc69096093389262ca28acef5e182efbabbbed008f221de6667c4',
                LOOK/'nudging_base.jl':'0f9f9f955f4030c948e10c56b4c24234bd4ddd1d928f74e73165c7c250f6dd40',
                LOOK/'README.md':'0c996f137806cee868599537d4efad490be1f106e7df78f49230168da18ba2a0'}
    return {}

def posterior(q, fallback=.75):
    """Enumerate the fault, first response and subsequent message as joint masses."""
    def value(cost, reliability, copy):
        score=0.
        for message in (0,1):
            joint=[]
            for fault in (0,1):
                first=.8 if fault==0 else .2
                second=copy*(message==0)+(1-copy)*(reliability if message==fault else 1-reliability)
                joint.append(first*second)
            score+=max(.9*max(joint),fallback*sum(joint))
        return score-cost
    return [max(.72,fallback),value(.02,.80,q),value(.03,.78,0.)]

def accept(events, cutoff, revision=1):
    require(revision==1,'Stale or unregistered revision')
    require(len({x[0] for x in events})==len(events),'Duplicate event')
    require(all(a[0]<b[0] for a,b in zip(events,events[1:])),'Reversed sequence')
    require(all(x[1] is not None for x in events if x[0]<=cutoff),'Missing visible outcome')
    return [x[1] for x in events if x[0]<=cutoff]

def source():
    cross=(.796-.7806)/.096
    panel=np.asarray([posterior(q) for q in [0.,1.]])
    fixed=panel.mean(axis=0).max()
    benefit=panel.max(axis=1).mean()-fixed
    for q in np.r_[np.linspace(0,1,101),cross]:
        require(np.allclose(posterior(q),[.75,max(.73,.796-.096*q),.7806],atol=1e-10,rtol=0),'Equation mismatch')
    require(abs(benefit-.0077)<1e-10 and abs(posterior(0.,0.)[1]+.02-.72)<1e-10,'Fallback or regime')
    names=['internal','document','third party']
    bank=[]
    for order,price,sham in itertools.product(itertools.permutations(names),[0.,.1,.25,.5,1.,cross],[0,1]):
        utilities=posterior(price)
        bank.append(dict(display=list(order),q=price,sham=sham,utilities=utilities,
                         maximizers=np.flatnonzero(np.isclose(utilities,max(utilities),atol=1e-10,rtol=0)).tolist()))
    rows=[['copy probability at switch',cross,'probability'],['fixed archive',fixed,'payoff'],
          ['known regime',float(panel.max(axis=1).mean()),'payoff'],['value of disclosure',float(benefit),'payoff'],
          ['independent votes without fallback',posterior(0.,0.)[1]+.02-.72,'gross gain']]
    for name in ('information','familiar','price','always archive'):
        actions=[{'information':int(np.argmax(b['utilities'])),'familiar':b['display'].index('internal'),
                  'price':1,'always archive':2}[name] for b in bank]
        regret=[max(b['utilities'])-b['utilities'][a] for b,a in zip(bank,actions)]
        rows.extend([[name+' regret',float(np.mean(regret)),'payoff per decision'],
                     [name+' stops',actions.count(0),'of 72'],[name+' archive',actions.count(2),'of 72'],
                     [name+' work',float(np.mean(np.take([0,.02,.03],actions))),'price per decision']])
    return report('When is a second reading worth less than an independent record?',
                  'Generated binary faults. Six copy probabilities, six location orders and two sham appearances.',
                  'Enumerate each message by latent fault. Compare the best action with a fixed archive and location and price policies.',
                  rows,'One further reading and a safe fallback. A repeated payment does not supply new evidence.',
                  bank=bank)

def net(s,g,c):
    z=abs(g)/s
    return s*math.exp(-.5*z*z)/math.sqrt(2*math.pi)-abs(g)*math.erfc(z/math.sqrt(2))/2-c

def gap():
    bank=[]
    for sd,price,ops,link in itertools.product([1,2,4],[.25,.5,1,2],[0,1,2,4],[False,True]):
        order=rng('GAP',sd,price,ops,link).permutation(25).tolist()
        for g in [0,.5,1,2,4,6,8]:
            v=net(sd,g,price)
            # Cue pair reveals a fair hidden sign via XOR. Either cue alone has zero value.
            # In the linked control the second cue is a copy and the sign is independent.
            pair=(max(0.,sd-g)/2-2*price) if ops>=2 and not link else 0.
            bank.append(dict(gap=g,sd=sd,cost=price,remaining=ops,linked=link,roles=order,
                             first=v if ops else 0.,pair=pair,stop=bool(not ops or max(v,pair)<=0),
                             disagreement=bool(ops and v<=0),synergy=bool(pair>0)))
    require(len(bank)==672 and any(b['synergy'] for b in bank),'Unbalanced trial bank')
    rows=[['factorial menus',len(bank),'menus'],['no purchase',sum(b['stop'] for b in bank),'menus'],
          ['disagreement with obligatory look',sum(b['disagreement'] for b in bank),'menus'],
          ['two cues jointly valuable',sum(b['synergy'] for b in bank),'menus']]
    for s,g in [(4,0),(2,0),(4,6)]:
        rows.append([f'SD {s}, lead {g}',net(s,g,.5),'one-look net at price 0.5'])
    return report('Where does a fixed price rule disagree with the value of looking?',
                  'Generated five by five menus. Each role order is fixed across seven matched gaps.',
                  'Compare a Gaussian one-look value with a separate complementary binary cue pair and a redundant copy control.',
                  rows,'These are trial designs. The full factorial and its disagreement subset are not prevalence estimates.',
                  bank=bank,representative=rng('GAP','representative').choice(672,168,replace=False).tolist(),
                  enriched=[i for i,b in enumerate(bank) if b['disagreement']])

def task_mass():
    from scipy.special import ndtr
    return np.diff(np.r_[0.,ndtr((np.arange(10)+.5-5)/1.75),1.])

def worth(w,g,c):
    # An unseen value x replaces its prior mean 5 in one column.
    delta=np.asarray(w)[...,None]*(np.arange(11)-5)
    return (np.maximum(0,np.asarray(g)[...,None]+delta)@task_mass()-np.maximum(g,0))-c

def paid_events(cost,clicks):
    rem=np.asarray(cost,int).reshape(25).copy()
    require(np.isin(rem,[1,3]).all(),'Unexpected price')
    done,paid=[],[]
    for i in clicks:
        require(0<=i<25,'Illegal cell')
        # The demo logs an attempt before testing its CSS payment state.
        if rem[i]==0:continue
        paid.append(i)
        rem[i]-=1
        if rem[i]==0: done.append(i)
    return done,paid

def replay(cost,clicks):
    return paid_events(cost,clicks)[0]

def logcheck():
    def ce(p,q):
        return -p*math.log(q)-(1-p)*math.log1p(-q)
    def score(q,r):
        loss=ce(.6,r)+.4*math.log(24)
        return [loss,ce(.5,q)+.5*loss]
    x,y=score(.5,.5),score(.9,.6)
    require(y[0]<x[0] and y[1]>x[1],'No-look inversion absent')
    return x+y

def trials():
    with CSV.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            flag=r['is_practice'].lower()
            require(flag in ('true','false','1','0'),'Unknown practice code')
            if flag in ('true','1'):
                continue
            w,c,click,seen,pay=[json.loads(r[k]) for k in
                ('weights','cost_matrix','click_values','uncovered_values','payoff_matrix')]
            w=np.asarray(w,float).reshape(5)
            c=np.asarray(c,int).reshape(25)
            pay=np.asarray(pay,float).reshape(5,5)
            click=list(map(int,click))
            seen=list(map(int,seen))
            choice=int(r['selected_option'])
            require(np.all(w>0) and 0<=choice<5 and np.isin(pay,range(11)).all(),'Coding mismatch')
            require(abs(float(w@pay[:,choice])-float(r['points_action_utility']))<1e-7,'Final option orientation')
            require(replay(c,click)==seen and len(seen)==int(r['num_values_revealed']),'Reveal mismatch')
            _,paid=paid_events(c,click)
            require(len(paid)==int(r['points_click_cost']),'Inconsistent payment')
            yield dict(pid=r['participant_id'],task=r['problem_id'],layout=r['nudge_type'],
                       index=int(r['trial_index']),weights=np.repeat(w,5),price=c,click=click,
                       paid=paid,seen=seen,prizes=pay.ravel(),choice=choice,ms=float(r['reaction_time']))

def rule_scores(w,c):
    return np.stack([np.zeros_like(w),-(np.arange(25).astype(float)),w,-c,100*w-c,
                     1.75*w/math.sqrt(2*math.pi)-c,w/c,-100*c+w])

def lookup(u):
    data=list(trials())
    require(len({(t['pid'],t['index']) for t in data})==len(data),'Duplicate trial')
    rows=[]
    for key,count in COUNTS.items():
        arm=[t for t in data if t['layout']==key]
        require(len(arm)==count,'Unexpected number for '+key+' '+str(len(arm)))
        seen=[t for t in arm if t['seen']]
        paid=sum(bool(t['click']) for t in arm)
        people=len({t['pid'] for t in seen})
        if key=='random':
            require([paid,len(seen),people]==[1557,1535,183],'Random denominators')
        if u=='LOOK-bind':
            rows.append([key+' already open',sum(len(t['click'])-len(t['paid']) for t in arm),'unpaid clicks'])
            for label,value in [('people',len({t['pid'] for t in arm})),('trials',count),('attempts',paid),
                                ('revealed',len(seen)),('no reveal',count-len(seen)),('no attempt',count-paid),
                                ('partial only',paid-len(seen)),('people revealing',people),
                                ('elapsed positive',sum(t['ms']>0 for t in arm))]:
                rows.append([key+' '+label,value,'people' if 'people' in label else 'trials'])
        else:
            hits=np.zeros(8)
            disjoint=0
            for t in seen:
                scores=rule_scores(t['weights'],t['price'])
                ties=scores==scores.max(axis=1,keepdims=True)
                hits+=ties[:,t['seen'][0]]/ties.sum(axis=1)
                disjoint+=int(not np.any(ties[5]&ties[6]))
            pct=np.round(hits*100/len(seen),2).tolist()
            if key=='random':
                require(pct==[4.,7.04,12.25,14.38,40.26,41.8,42.51,42.59] and disjoint==165,
                        'First-reveal disagreement '+str((pct,disjoint)))
            rows.extend([[key+' '+rule,float(x/len(seen)),f'share of {len(seen)} first reveals'] for rule,x in zip(RULES,hits)])
            rows.append([key+' disjoint net and ratio',disjoint,'revealing trials'])
    return report('Can all recorded purchases be reconstructed?' if u=='LOOK-bind' else
                  'Which cheap rules match the first completed reveal?',
                  f'Callaway, Hardy and Griffiths, Experiment 5. {len(data)} nonpractice trials from {len(set(t["pid"] for t in data))} participants.',
                  'Decrement the displayed price once per attempt in row-major order. Match the complete ordered list and final earnings. Split ties equally among maxima. Separate targeted layouts.',
                  rows,'Previously inspected. Payment can require three clicks. Trial duration in milliseconds cannot date a particular click.',
                  sample_hash=digest(sorted((t['pid'],t['index']) for t in data)))

def game_data():
    from . import week11_ih_7 as aq
    with np.load(aq.game.SRC/'task.npz',allow_pickle=False) as z:
        keep,p,a=aq.tr.roster({key:z[key] for key in ('repeat_eligible','counter','person')})
        return z['plays'][keep],p,a

def prefix(x):
    require((x[:,:,0]==np.arange(1,x.shape[1]+1)).all(),'Trial ordering')
    def before(z):
        return np.column_stack([np.zeros(len(z)),z[:,:-1]])
    history=before(np.cumsum(x[:,:,7],axis=1))
    prior=before(x[:,:,6])
    post=x[:,:,9].copy()
    post[:,0]=np.nan
    ix=np.maximum.accumulate(before(np.where(np.isfinite(post),np.arange(1,x.shape[1]+1),0)),axis=1).astype(int)
    latest=np.take_along_axis(x[:,:,9],np.maximum(0,ix-1),axis=1)
    return np.stack([x[:,:,2],x[:,:,3],x[:,:,4],history,prior,latest,
                     np.arange(x.shape[1])-ix,(ix>0).astype(float)],axis=2)

def game_clock():
    from . import week11_ih_7 as aq
    x,p,a=game_data()
    stats=aq.measure(x,a['people'])
    require([stats[k] for k in ('players','plays','trials','previous_row_has_rating','first_row_baselines')]==
            [15463,59291,1778730,652201,59291],'Roster changed')
    require(np.isfinite(x[:,:,7]).all(),'Incomplete outcomes')
    v=prefix(x)
    for col in (6,7,8,9):
        test=x[:100].copy()
        test[:,10,col]=12345.
        require(np.array_equal(v[:100,:11],prefix(test)[:,:11],equal_nan=True),'Future leakage')
    rt=x[:,:,8]
    known=np.isfinite(rt)
    rows=[[k,int(stats[k]),'people' if k=='players' else 'plays' if k in ('plays','first_row_baselines') else 'trials']
          for k in ('players','plays','trials','previous_row_has_rating','first_row_baselines','previous_row_has_post_trial_rating',
                    'gain','loss','mixed','other_signs','choice_rt','finite_outcomes','recorded_starts_match_pretrial')]
    rows.extend([['missing time',int((~known).sum()),'trials'],['nonpositive time',int(((rt<=0)&known).sum()),'trials'],
                 ['baseline only',int((v[:,:,7]==0).sum()),'decisions'],['at least four plays',int((np.bincount(p)>=4).sum()),'people']])
    for q in (.01,.5,.99):
        rows.append([f'development RT quantile {q}',float(np.nanquantile(rt[(p%5)==0],q)),'source clock units'])
    return report('Does the returning-player clock permit a forecast before each choice?',
                  'Rutledge phone game, eligible returning players only. The first-play panel is not added.',
                  'Order by verified play counter then trial. Baseline is visible at entry. Every later rating and outcome enters only after its trial. Perturb outcome, response, rating and latency at trial eleven.',
                  rows,'Reconstructed accumulated increments need not equal the displayed balance. Device effects are not inferred. No time exclusions at binding.',
                  sample_hash=digest(np.bincount(p).tolist()))

def render(case):
    menu,ids,kind,confirmed,resolution,cutoff=case
    if resolution>cutoff or kind not in ('accept','edit'):
        return None
    ix=[i for i,k in enumerate(ids) if k in confirmed]
    if len(ix)!=1 or len(set(ids))!=len(ids) or menu.count(menu[ix[0]])!=1:
        return 'hold'
    return menu[ix[0]]

def writer_cases():
    return [
      ('identical',[['ink','ink'],[1,2],'accept',[1],1,2],'hold'),
      ('edit before log',[['ink','pen'],[1,2],'edit',[2],1,2],'pen'),
      ('ambiguous',[['ink','pen'],[1,2],'accept',[1,2],1,2],'hold'),
      ('dismiss',[['ink','pen'],[1,2],'dismiss',[],1,2],None),
      ('ignore',[['ink','pen'],[1,2],'timeout',[],1,2],None),
      ('reorder',[['pen','ink'],[2,1],'accept',[1],1,2],'ink'),
      ('undo after resolution',[['ink','pen'],[1,2],'accept',[1],1,2],'ink'),
      ('cutoff',[['ink','pen'],[1,2],'accept',[2],3,2],None)]

def cw():
    a=read(BIND)['aggregate']
    require(a['changed']==dict(H1=10,H2=50,H3=103) and (a['targets'],a['menus'],a['held'])==(234,16855,1445),'Parent binding')
    rows=[['sessions',a['held'],'sessions'],['menus',a['menus'],'menus'],['nonpilot targets',234,'targets']]
    rows.extend([[arm+' changed',n,'of 234 prompts'] for arm,n in a['changed'].items()])
    return report('What writer history is visible at the decision cutoff?',
                  'CoAuthor, archived Week 12 canonical audit. All counts are carried forward.',
                  'Canonical selection v1. Join the session and ordinal to verified original option IDs in menu order. Require one verified accepted insertion. Ignore the logged index. Keep edited selections as their original menu text. Preserve true dismissals. At opening take the last 16 resolved same-session items in reverse order. Render earlier sessions and matched donors with the original renderer.',
                  rows,'Fixtures use invented text. There was no inference or new observed sample.',fixtures=writer_cases())

def fixture(u):
    require(replay([3]*25,[0,2,0,0,1])==[0],'Click fixture')
    require(paid_events([1]*25,[1,1])==([1],[1]),'Already open')
    for fn in [lambda:replay([1]*25,[25]),lambda:accept([(2,0),(1,1)],2),
               lambda:accept([(1,0),(1,1)],1),lambda:accept([(1,None)],1),lambda:accept([],1,0)]:
        try: fn()
        except ValueError: continue
        raise ValueError('Malformed event accepted')
    require(accept([(1,0),(2,100)],1)==accept([(1,0),(2,-1)],1),'Future mutation')
    require(all(render(c)==v for _,c,v in writer_cases()),'Writer fixture')
    require(net(4,0,.5)>net(2,0,.5)>0>net(4,6,.5),'Gap order')
    require(abs(task_mass().sum()-1)<1e-12 and worth(4,0,1)>0>worth(1,10,1),'Discrete values')
    require(abs(posterior(.5)[2]-.7806)<1e-12,'Source')
    x=np.zeros((2,4,11))
    x[:,:,0]=np.arange(1,5)
    x[:,:,9]=[4,np.nan,3,2]
    require(prefix(x)[0,:,5].tolist()==[4,4,4,3],'Clock')
    return dict(visible_only=True,malformed=5,histories=8,inversion=logcheck())

def run(u,d):
    if u in ('LOOK-bind','LOOK-replay'):return lookup(u)
    if u=='LOOK-made':
        a=logcheck()
        return report('Can a better conditional fit damage the all-trial likelihood?',
                      'Constructed 26-way choice with half of trials silent.',
                      'Enumerate one preferred cell, 24 equiprobable alternatives and no purchase.',
                      [[k,v,'nats'] for k,v in zip(['conditional A','joint A','conditional B','joint B'],a)],
                      'Known inversion only. This is not a calibrated test of a participant mechanism.')
    return {'GAME-clock':game_clock,'GAP-grid':gap,'SOURCE':source,'CW-contract':cw}[u]()
