"""Empirical support and matched generated calendars.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a matched measurement
cancels a common shift. Under the alternative a focal pulse remains.
Failure direction: a delayed reference can create a false positive.
A leaked focal response in the reference biases recovery downwards.
Exclude overlapping forms to avoid the opposite direction of error in held loss.
Verdict bands per arm, exhaustive: reject invalid clocks or receipt mismatch.
Count scarce support. At least 21 false hits or below 160 recoveries holds
a synthetic screen. Otherwise describe a calibration only. No human verdict.
"""
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.stats import binomtest
from . import week13_pair as pair, week14_calendar as cal, week14_role as role
from .week14 import REPO, DESIGN, report, require, rng, read
from .week14_common import interval, means

ORIG = REPO/'results/phase_2_4_stage_15/WEEK13/LEARN-pair.json'
ih = role.ih


def inputs(u):
    p = {DESIGN/'PAIRED_SUNDAY.md':None,Path(pair.__file__):None,Path(pair.w.__file__):None,
         **pair.inputs('LEARN-pair'), **{REPO/('tools/week14_'+k+'.py'):None for k in
         ('reserve','sunday','revisions','spans','decisions','paired')}}
    if u.startswith('CHECK'):
        p[ORIG]='7a930a400dc7ebe8c784988333d4d729c6e011c82b5ace0d77bc10822b0bd4e2'
    elif 'calendar' in u:
        p.update(cal.inputs(u))
        p[Path(cal.__file__)]=None
    else:
        p.update(role.inputs(u))
        p[Path(role.__file__)]=None
    return p


def fixture(u):
    out = pair.fixture('LEARN-pair')
    y = pair.tail.pulse(pair.T,0)
    require(y@pair.weight()>0 and (y-y)@pair.weight()==0 and -y@pair.weight()<0,'Sign')
    if 'calendar' in u:
        cal.fixture(u)
    elif not u.startswith('CHECK'):
        role.fixture(u)
    return dict(controls=out,orientation=True)


def replay(d):
    r = pair.run('LEARN-pair',d)
    a = read(ORIG)['aggregate']
    require(all(r[k]==a[k] for k in ('rows','sizes','intervals')),'Original counts or intervals')
    rows = [['Matched quantities',len(a['rows']),'rows']]
    for method,target in zip(('matched','attenuated','late'),(11,198,200)):
        prefix = '1678 '+method+' audit '
        x = {k[len(prefix):]:v for k,v,_ in r['rows'] if k.startswith(prefix)}
        worst = max(v for k,v in x.items() if k not in ('0.025','0.05','0.1'))
        require(worst==target and (method!='matched' or x['0.05']==200),'Reference')
        rows.extend([[method+' pulse',x['0.05'],'panels'],[method+' worst rival',worst,'panels']])
    return report('Do the earlier shared-clock counts reproduce with the original seeds?',
        'Generated Week 13 paired-clock layouts. Recheck both sizes and summarize the 1,678-person layout.',
        'Repeat LEARN-pair under its original unit key. Require the entire table, sample sizes and binomial limits to agree. Compare 200 panels per arm.',
        rows,'Same implementation and seeds. Reproduction on invented data does not validate a reference item in a diary.')


def calendars(u):
    k = u[-4:]
    a,b,lo,hi,_,_ = cal.FIELDS[k]
    cal.run(u,None)
    frame = cal.lattice.diary.get(k,['id','day',a,b]).dropna(subset=['id','day',a,b])
    days = frame[['id','day']].drop_duplicates()
    day = (days.day-days.groupby('id').day.transform('min')).to_numpy(int)
    person, p = np.unique(days.id,return_inverse=True)
    t = pair.T
    mask = np.zeros((len(person),len(t)),bool)
    keep = day<len(t)
    mask[p[keep],day[keep]] = True
    require(mask.all(0)[0] and mask.any(0).all() and len(t)==13 and t[4]==0,'Observed calendar')
    v = pair.weight()
    pulse = .05*pair.tail.pulse(t,0)
    def world(label):
        g = rng(u,label)
        z = g.normal(size=(200,*mask.shape))
        w = g.normal(size=z.shape)
        return .5+.16*z, .5+.16*(.5*z+np.sqrt(.75)*w)
    def measure(x):
        return np.rint(np.clip(x,0,1)*(hi-lo))/(hi-lo)
    def score(x,y,m=mask):
        n = m.sum(axis=-2)
        require(np.all(n>0),'Unsupported day')
        return (((measure(x)-measure(y))*m).sum(axis=-2)/n)@v
    bound = np.quantile(score(*world('stable-cal')), .95,method='higher')
    rows = [['People',len(person),'people'],['Observed calendar cells',int(mask.sum()),'person days'],
            ['Fewest contributors',int(mask.sum(0).min()),'people']]
    sizes, cis = {},{}
    def hits(label,scores):
        n = int((scores>bound).sum())
        rows.append([label,n,'panels'])
        sizes[label] = 200
        cis[label] = [float(v*200) for v in binomtest(n,200).proportion_ci()]
        return n
    x,y = world('response')
    target = score(x+pulse,y)
    recovered = hits('Pulse',target)
    artifact = score(x+pulse.copy(),y)
    require(np.array_equal(target,artifact),'Nonidentification')
    hits('Reporting twin',artifact)
    hits('Stable',score(x,y))
    hits('Delayed pulse',score(x+.05*pair.tail.pulse(t,1),y))
    hits('Half leakage',score(x+pulse,y+.5*pulse))
    m = mask & ((rng(u,'missing').random(x.shape)>.5) | (t<0) | (t>2))
    hits('Pulse with selective loss',score(x+pulse,y,m))
    worst = Counter()
    for key in (-2,-1,0,1,2,'plateau','trend'):
        x,y = world('common'+str(key))
        def shift(s):
            return .005*s if key=='trend' else pair.shift(s,key)
        z = shift(t)
        for tag,r in [('Matched',z),('Lower',.8*z),('Higher',1.2*z),('Late',shift(t-1))]:
            worst[tag]=max(worst[tag],hits(tag+' '+str(key),score(x+z,y+r)))
    for tag,n in sorted(worst.items()):
        rows.extend([[tag+' maximum',n,'panels'],[tag+' held',int(n>=21 or recovered<160),'indicator']])
    return report('How sensitive is the paired test to a shifted or mismeasured common change on calendar '+k+'?',
        'Generated ratings on the first 13 calendar days from each person’s first joint OpenESM record. Actual item values do not enter the simulated responses.',
        'Keep absent dates. Add correlated noise, clip and round to the item grid, then apply the frozen detrended pulse contrast. Calibrate on 200 separate panels and count 200 trials per condition with exact binomial limits. Hold at 21 false calls or fewer than 160 recoveries.',
        rows,'The reporting twin is observationally identical. Observed dates alone cannot identify a real event, its onset or an unaffected item.',sizes=sizes,intervals=cis)


def help_forecast(u):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    cols = ['beh_help','int_angry','int_sad','status_respected','status_criticised']
    f = ih.sequence('0057',ih.KINDS+cols)
    f['created'] = f.created_esm.map(ih.clock.clock.seconds)
    target = f.beh_help.shift(-1)
    next_role = f.interaction.shift(-1)
    prior = f.interaction.eq(1) & ih.clock.pairs(f).shift(-1,fill_value=False)
    ok = prior & next_role.isin([1,2]) & (f.created.shift(-1)>f.answered)
    observed = next_role.eq(1) & target.isin(range(1,7))
    require(int(f.interaction.eq(1).sum())==38458,'Roster')
    rows = [['Same day prior interactions',int(prior.sum()),'pairs'],['Nonoverlap with known route',int(ok.sum()),'pairs'],
            ['Next form without interaction',int((ok & next_role.eq(2)).sum()),'pairs'],
            ['Next help observed',int((ok & observed).sum()),'pairs']]
    sizes, cis = {},{}
    role_code = f[ih.KINDS].bfill(axis=1).iloc[:,0]
    features = [role_code.eq(k).fillna(False).to_numpy(float) for k in range(1,12)]
    for name in ('beep','day',*cols):
        features.extend((f[name].fillna(0).to_numpy(float),f[name].isna().to_numpy(float)))
    x = np.column_stack(features)
    for key,sub,outcome,levels in [('Availability',ok,observed.astype(int),2),('Help code',ok & observed,target-1,6)]:
        ids,p = np.unique(f.loc[sub,'id'],return_inverse=True)
        y = outcome[sub].to_numpy(int)
        z = x[sub]
        rows.append([key+' contributors',len(ids),'people'])
        if len(ids)<20 or len(np.unique(y))!=levels:
            continue
        for rep in (0,1):
            fold = (rng(u,key,rep).permutation(len(ids))%5)[p]
            losses = np.zeros((len(y),2))
            for j in range(5):
                tr,te = fold!=j,fold==j
                for col,width in enumerate((17,z.shape[1])):
                    scaler = StandardScaler().fit(z[tr,:width])
                    model = LogisticRegression(max_iter=1000).fit(scaler.transform(z[tr,:width]),y[tr])
                    require(len(model.classes_)==levels and max(model.n_iter_)<1000,'Training support')
                    l = model.predict_log_proba(scaler.transform(z[te,:width]))
                    losses[te,col] = -l[np.arange(len(l)),y[te]]
            dif = means(losses[:,0]-losses[:,1],p)
            label = key+(' repeat gain' if rep else ' gain')
            rows.append([label,float(dif.mean()),'nats per pair'])
            if not rep:
                sizes[label] = len(ids)
                cis[label] = interval(dif,u+key)
                for j,k in enumerate((' rival',' augmented')):
                    rows.append([key+k,float(means(losses[:,j],p).mean()),'nats per pair'])
    return report('Do earlier appraisals help anticipate the next help rating beyond role and earlier behavior?',
        'OpenESM 0057. Use ordered answered forms on one day with the first submitted before the second was created. Keep noninteraction in availability only.',
        'Separate availability from the six recorded help codes. Compare clock, role and earlier help with the same controls plus anger, sadness, respect and criticism. Fit ridge logits within five participant folds twice. Resample 2,000 participant means for the first split.',
        rows,'Form order does not establish episode onset. This forecasts reports on two different supports. Earlier behavior and selection can both contribute.',sizes=sizes,intervals=cis)


def estimate(x,y,ids,seed):
    # A person resampled twice contributes two copies of the centered cross-products.
    g = rng(seed)
    pooled = np.linalg.lstsq(np.column_stack([np.ones(len(x)),x]),y,rcond=None)[0]
    idx = np.argsort(ids)
    n = x.shape[1]
    chunks = np.split(np.column_stack([x,y])[idx],np.flatnonzero(np.diff(ids[idx]))+1)
    parts = np.asarray([(z-z.mean(0)).T@(z-z.mean(0)) for z in chunks])
    def solve(a):
        return np.linalg.solve(a[...,:n,:n],a[...,:n,n:])[...,-2:,:]
    point = solve(parts.sum(0))
    draws = []
    for j in range(20):
        weight = g.multinomial(len(parts),np.full(len(parts),1/len(parts)),size=100)
        resampled = weight@parts.reshape(len(parts),-1)
        draws.append(solve(resampled.reshape(100,*parts.shape[1:])))
    return pooled[-2:],point,np.quantile(np.concatenate(draws),[.025,.975],axis=0)


def within(u):
    cols = ['int_angry','int_sad','status_criticised','status_respected','comfort']
    f = ih.sequence('0057',ih.KINDS+cols)
    f['created'] = f.created_esm.map(ih.clock.clock.seconds)
    f['role'] = f[ih.KINDS].bfill(axis=1).iloc[:,0]
    p = ih.paired(f,['created','answered','role',*cols])
    ih.check_prior(p)
    timed = p[p.b_created>p.a_answered]
    covered = timed.dropna()
    same = covered.a_role.eq(covered.b_role)
    keep = same.groupby(covered.id).transform('nunique').eq(2)
    z = covered[keep]
    s = same[keep].to_numpy(float)
    people,ids = np.unique(z.id,return_inverse=True)
    rows = [['Original pairs',len(p),'pairs'],['Strict clock',len(timed),'pairs'],['Complete pairs',len(covered),'pairs'],
            ['Both role types',len(z),'pairs'],['Both role types contributors',len(people),'people'],
            ['Same role retained',int(s.sum()),'pairs']]
    sizes,cis = {},{}
    if len(people)>=20:
        gap = np.log1p((z.b_created-z.a_answered).to_numpy(float)/60)
        for key,a,b in [('Forward','a_','b_'),('Reverse','b_','a_')]:
            anger,sad,crit = [z[a+c].to_numpy(float) for c in cols[:3]]
            y1,y2,current,respect,comfort = [z[b+c].to_numpy(float) for c in cols]
            x = np.column_stack([anger,sad,crit,current,respect,comfort,gap,s,respect*s,comfort*s])
            pooled,point,bounds = estimate(x,np.column_stack([y1,y2]),ids,u+key)
            for i,term in enumerate(('respect','comfort')):
                for j,feeling in enumerate(('anger','sadness')):
                    name = ' '.join((key,term,feeling))
                    rows.append([name+' pooled',float(pooled[i,j]),'rating slope difference'])
                    rows.append([name,float(point[i,j]),'rating slope difference'])
                    sizes[name]=len(people)
                    cis[name]=bounds[:,i,j].tolist()
    return report('Does a role-dependent association survive comparison within the same respondent?',
        'OpenESM 0057. Same-day consecutive interaction reports. Require a strict submission gap and contributors with both changed and repeated role categories.',
        'Compare pooled and person-centered repeated-role interactions with respect and comfort. Adjust earlier anger, sadness and criticism, current criticism, timing and main effects. Reverse report roles as a diagnostic. Bootstrap 2,000 whole-person cross-products.',
        rows,'The same category can contain different people. Concurrent appraisals, selection and event overlap limit the interpretation. The reverse analysis is a timing diagnostic only.',sizes=sizes,intervals=cis)


def run(u,d):
    if u.startswith('CHECK'):
        return replay(d)
    if u.startswith('PARAGON'):
        return help_forecast(u)
    if 'calendar' in u:
        return calendars(u)
    require(u=='REPAIR-role-within','Scope')
    return within(u)
