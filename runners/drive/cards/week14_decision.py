"""Independent click accounting and prefix-only offers.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the same legal path has
identical payments and stops. Under the alternative informative public
offers should lower the held log loss compared with issue counts alone.
Failure direction: treating a free attempt as a payment biases the count
upwards. Leaking a private label makes the held loss too low and creates
a false positive. Verify each prefix with the original accounting.
Verdict bands per arm, exhaustive: mismatches stop the analysis, missing
support is counted and every finite comparison is descriptive only.
"""
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path
import numpy as np
from . import week14_casino as casino, week14_look as look
from .week14 import DESIGN, REPO, read, result, require, report, rng
from .week14_common import means, interval

L = look.L


def inputs(u):
    base = casino if u=='DYAD-live-offers' else look
    return {**base.inputs(u), Path(base.__file__):None, DESIGN/'DECISIONS.md':None,
            REPO/'tools/week14_decisions.py':None, REPO/'tools/week14_reserve.py':None,
            **{REPO/('tools/week14_'+k+'.py'):None for k in ('sunday','revisions','spans')}}


def events(price,clicks,weights,prizes,terminal,tally):
    paid = [0]*25
    options = [0.]*5
    last = -1
    for cell in list(clicks)+[-1]:
        require(-1<=cell<25,'Cell')
        if cell<0:
            if not terminal:
                tally['missing'] += 1
                return
        elif paid[cell]==price[cell]:
            tally['free'] += 1
            continue
        yield cell,[a-b for a,b in zip(price,paid)],options[:],last
        if cell<0:
            return
        paid[cell] += 1
        if paid[cell]==price[cell]:
            options[cell%5] += weights[cell//5]*(prizes[cell]-5)
        last = cell


def prefix(log, target):
    mentions = [0]*3
    latest = [0]*3
    cumulative = [0]*3
    rejected = [0]*3
    activity = proposals = refusals = 0
    for j,z in enumerate(log):
        if z['id']!=target:
            continue
        activity += 1
        for k,issue in enumerate(casino.issues):
            mentions[k] += len(re.findall(r'\b'+issue+r'\b',z['text'].lower()))
        if z['text']=='Submit-Deal':
            latest = [int(z['task_data']['issue2youget'][i.title()]) for i in casino.issues]
            cumulative = [a+b for a,b in zip(cumulative,latest)]
            proposals += 1
        if z['text']=='Reject-Deal':
            require(j and log[j-1]['text']=='Submit-Deal' and log[j-1]['id']!=target,'Rejection link')
            rejected = [int(log[j-1]['task_data']['issue2theyget'][i.title()]) for i in casino.issues]
            refusals += 1
    return [len(log),activity,*mentions,proposals,*latest,*cumulative,*rejected,refusals]


def fixture(u):
    tally = Counter()
    rows = list(events([1,3]+[1]*23,[0,0,1],[1]*5,[5]*25,True,tally))
    require([r[0] for r in rows]==[0,1,-1] and rows[-1][1][1]==2 and tally['free']==1,'Partial')
    require(len(set(rows[-1][2]))==1 and not list(events([1]*25,[],[],[],False,tally)),'Tied or missing stop')
    a = {'Food':3,'Water':2,'Firewood':1}
    b = {'Food':0,'Water':1,'Firewood':2}
    log = [dict(text='Submit-Deal',id='x',task_data=dict(issue2youget=a,issue2theyget=b)),
           dict(text='Reject-Deal',id='y')]
    require(prefix(log,'x')[6:9]==[3,2,1] and prefix(log,'y')[-4:]==[0,1,2,1],'Actor')
    require(prefix(log[:1],'y')==prefix((log+[dict(text='food',id='y')])[:1],'y') and not any(prefix(log[:1],'y')[1:]),'Suffix')
    return dict(identity=True, distinct_payment=True, missing_stop=True, rejection=True)


def bargaining(u):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    data = read(casino.source())
    require(len({s['dialogue_id'] for s in data})==len(data)==1030,'Dialogues')
    x,y,group = [],[],[]
    for i,s in enumerate(data):
        turns = s['chat_logs']
        require(len(turns)>4 and turns[-1]['text'] in ('Accept-Deal','Walk-Away'),'Cutoff')
        for role, rec in sorted(s['participant_info'].items()):
            for j in range(4,len(turns)):
                x.append(prefix(turns[:j],role))
                y.append(casino.issues.index(rec['value2issue']['High'].lower()))
                group.append(i)
    x,y,group = map(np.asarray,(x,y,group))
    fixed = x[:,0]==4
    require(fixed.sum()==2060,'Fixed support')
    rows = [['Dialogues',len(data),'dialogues'],['Role prefixes',len(y),'prefixes'],
            ['No earlier rejection at four',int(sum(fixed & (x[:,-1]==0))),'roles'],
            ['With own proposal',int(sum(x[:,5]>0)),'prefixes']]
    sizes,cis = {},{}
    for rep in range(2):
        fold = (rng(u,rep).permutation(len(data))%5)[group]
        ll = np.full((len(y),3),np.nan)
        for f in range(5):
            tr = fold!=f
            te = ~tr
            prior = (np.bincount(y[tr],minlength=3)+1)/(tr.sum()+3)
            ll[te,0] = -np.log(prior[y[te]])
            for k,cols in enumerate((5,x.shape[1]),1):
                scale = StandardScaler().fit(x[tr,:cols])
                model = LogisticRegression(max_iter=1500).fit(scale.transform(x[tr,:cols]),y[tr])
                require(max(model.n_iter_)<1500 and list(model.classes_)==[0,1,2],'Fit')
                pred = model.predict_log_proba(scale.transform(x[te,:cols]))
                ll[te,k] = -pred[np.arange(len(pred)),y[te]]
        require(np.isfinite(ll).all(),'Loss')
        for name,ix in [('All',np.ones(len(y),bool)),('At four',fixed)]:
            dif = means(ll[ix,1]-ll[ix,2],group[ix])
            label = name+(' repeated gain' if rep else ' offer gain')
            rows.append([label,float(dif.mean()),'nats per role prefix'])
            if not rep:
                sizes[label]=len(dif)
                cis[label]=interval(dif,u+name)
                for j,key in enumerate(('Prior','Mentions','With offers')):
                    rows.append([name+' '+key+' loss',float(means(ll[ix,j],group[ix]).mean()),'nats per role prefix'])
    return report('Do earlier proposals help predict the other negotiator’s highest priority beyond literal issue counts?',
        'Chawla et al., CaSiNo (CC BY 4.0). Start at four public records. Keep both roles and all subsequent prefixes through the last preterminal state.',
        'Use a training prior, multinomial ridge on length, activity and mentions, then proposal totals, latest requests and rejected quantities. Hold out dialogues in five folds and repeat. Average within dialogue. Resample 2,000 dialogue means. The four-record slice uses the same models.',
        rows,'Records differ in length and offer opportunities. Repeated people cannot be separated. No randomization, welfare or strategic inference.',sizes=sizes,intervals=cis)


def run(u,d):
    if u=='DYAD-live-offers':
        return bargaining(u)
    require(u=='CHECK14-look-path','Scope')
    old = {(t['pid'],t['index']):t for t in L.setup() if t['layout']=='random'}
    require(len(old)==2500,'Trial key')
    n = Counter()
    coef = sum((i-5)*mass for i,mass in enumerate(L.h.task_mass()) if i>5)
    require(abs(coef-.687609)<1e-5,'Opening')
    with L.h.CSV.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['is_practice'].lower() in ('true','1') or r['nudge_type']!='random':
                continue
            t = old.pop((r['participant_id'],int(r['trial_index'])))
            prices,clicks,weights,prizes = [json.loads(r[k]) for k in ('cost_matrix','click_values','weights','payoff_matrix')]
            prices = np.asarray(prices,int).ravel().tolist()
            prizes = np.asarray(prizes,float).ravel().tolist()
            terminal = math.isfinite(t['ms']) and t['ms']>0
            rebuilt = list(events(prices,list(map(int,clicks)),np.ravel(weights),prizes,terminal,n))
            original = list(L.states(t))
            require(len(original)==len(rebuilt),'Path length')
            seen = []
            first = False
            n['entries'] += 1
            n['no pay'] += int(not t['paid'])
            for (act,rem,scores,last),(k,i,c,s,lead,prior) in zip(rebuilt,original):
                require(act==i and last==prior and rem==c.tolist() and np.allclose(scores,s,atol=1e-10,rtol=0),'Path')
                n['opps'] += 1
                partial = any(0<a<b for a,b in zip(rem,prices))
                if not seen:
                    n['before'] += 1
                    require(np.max(np.abs(L.h.worth(t['weights'],0,c)-(coef*t['weights']-c)))<1e-8,'Entry projection')
                else:
                    n['after'] += 1
                    switch = act>=0 and act%5!=last%5
                    n['continuations'] += int(act>=0)
                    n['switches'] += int(switch)
                    n['stops'] += int(act<0)
                    n['incomplete stops'] += int(act<0 and partial)
                    n['clean continuations'] += int(act>=0 and not partial)
                    n['clean switches'] += int(switch and not partial)
                    pair = sorted(scores)[-2:]
                    n['ties'] += int(pair[0]==pair[1])
                    if pair[1]>pair[0] and not first:
                        first=True
                        n['leads'] += 1
                        n['lead switches'] += int(switch)
                if act>=0 and rem[act]==1:
                    if seen:
                        n['reveal transitions'] += 1
                        n['reveal switches'] += int(act%5!=seen[-1]%5)
                    seen.append(act)
            require(seen==list(map(int,json.loads(r['uncovered_values']))),'Disclosure order')
    require(not old and [n[k] for k in ('entries','opps','before','after','leads')]==[2500,14561,3037,11524,1287],'Census')
    original = {k:v for k,v,_ in result('LOOK-switch')['rows']}
    require(n['switches']==original['Other option'] and n['stops']==original['Stop'],'Partition')
    rows = [['Verified opportunities',n['opps'],'states'],['Entries',n['entries'],'trials'],
            ['First leads',n['leads'],'trials'],['No payment',n['no pay'],'trials'],
            ['Missing final clocks',n['missing'],'trials'],['Free attempts',n['free'],'attempts']]
    for key in ('before','after','ties','continuations','switches','stops','incomplete stops','clean continuations','clean switches','reveal transitions','reveal switches','lead switches'):
        rows.append([key.capitalize(),n[key],'events'])
    for name,num,den in [('Ordinary','switches','continuations'),('No partial','clean switches','clean continuations'),
                         ('Successive revelations','reveal switches','reveal transitions')]:
        if n[den]:
            rows.append([name+' switch share',n[num]/n[den],'fraction'])
    for label,count in [('Lower',0),('Upper',n['entries']-n['leads'])]:
        rows.append([label+' support bound',(n['lead switches']+count)/n['entries'],'fraction'])
    return report('How does switch coverage change when unfinished purchases are removed?',
        'Callaway et al., Experiment 5. All nonpractice random-price trials including stops without a purchase.',
        'Count payments from logged attempts by cell and rebuild visible option totals. Compare every state to the original route. Count moves across options at paid continuations, without open purchases and at successive disclosures. Assign all trials outside first-lead support to each extreme for the bounds.',
        rows,'Same exposed trials. Completed disclosures condition on later activity. Bounds describe missing support and do not estimate an intervention.')
