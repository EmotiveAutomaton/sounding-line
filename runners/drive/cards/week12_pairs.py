"""Fresh estimates of paired timing, within-rater choice, and pauses.

DESIGN CHECK. LESSONS sections 3 through 5 and CONTROLS section 1.
Under exact replay the point rounds to the same third decimal. Under a
changed estimator it can differ in either direction. Intervals and sign
checks are descriptive only. A different support count stops that unit.
"""
from collections import defaultdict
import gzip
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd


NOTES={
 'CRV1-timing':('Rosslund et al. (2024), paired parental speech.',
     'Compute visit means by register. Subtract adult-directed from infant-directed speech within a matched visit. Average differences first by parent, then equally across parents.',
     'The recordings are paired within a visit. Differences in material or delivery remain possible.'),
 'W9-SPD1-keyed':('Columbia Speed Dating Experiment. The original eligible raters.',
     'Standardize attractiveness and shared interest inside each rater with sample standard deviations. Fit yes on both ratings together after removing the rater means. Compute their difference from the joint fit.',
     'These are ratings made for the same date as the decision. A coefficient is not a causal weight.'),
 'S15-W6-WLG1-20261121':('CoAuthor writers with both kinds of boundary.',
     'For single-character insertions compute the median sentence-start pause divided by the median word-start pause for each writer. Report the median ratio across writers minus one.',
     'Typing, editing and planning can all affect a boundary pause.')}


def family(name):
    return name.split('-c')[0]


def input_file(pins,filename):
    path,=[p for p in pins if p.name==filename]
    return path


def paired_visit(frame,vowel):
    keys=['id_parent','session','register']
    f=frame.copy()
    for k in keys:
        f[k]=f[k].str.strip()
        f=f[~f[k].str.lower().isin(['','na','nan'])]
    f['register']=f.register.str.upper()
    if not set(f.register).issubset({'IDS','ADS'}):raise ValueError('Unknown register')
    length=pd.to_numeric(f['vowel_dur' if vowel else 'phonation_time_ms'],errors='coerce')
    valid=length.gt(0)&np.isfinite(length)
    f['value']=length
    if not vowel:
        n=pd.to_numeric(f.n_syllables,errors='coerce')
        valid &= n.ge(0)&n.mod(1).eq(0)
        f['value']=1000*n/length.where(valid)
    pairs=f[valid].groupby(keys).value.mean().unstack('register').dropna()
    by=(pairs.IDS-pairs.ADS).groupby(level=0).mean()
    return by.index.to_list(),by.to_numpy(),len(pairs)


def rating_stats(frame):
    f=frame.dropna().copy()
    f=f[f.dec.isin([0,1]) & f.attr.between(1,10) & f.shar.between(1,10)]
    keys,mat,n=[],[],0
    for key,g in f.groupby('iid'):
        if len(g)<2:continue
        x=g[['attr','shar']].to_numpy(float)
        y=g.dec.to_numpy(float)
        sd=x.std(0,ddof=1)
        if not np.all(sd>0):continue
        z=(x-x.mean(0))/sd
        keys.append(int(key))
        mat.append(np.c_[z.T@z,z.T@(y-y.mean())])
        n+=len(g)
    return keys,np.stack(mat),n


def coefficients(blocks):
    a=blocks.sum(0)
    b=np.linalg.solve(a[:,:2],a[:,2])
    return np.array([b[0],b[1],b[0]-b[1]])

def pause_stats(f):
    groups=defaultdict(lambda:[[],[]])
    decoder=json.JSONDecoder()
    txt=f.read(262144).strip()
    if not txt.startswith('['):raise ValueError('Not a session array')
    txt=txt[1:].lstrip()
    while True:
        if not txt:txt=f.read(262144).lstrip()
        if txt.startswith(']'):
            if (txt[1:]+f.read()).strip():raise ValueError('Trailing data')
            break
        try:
            session,end=decoder.raw_decode(txt)
        except json.JSONDecodeError:
            piece=f.read(262144)
            if not piece or len(txt)>16*1024**2:raise
            txt+=piece
            continue
        for row in session['intervals']:
            if row['target']!='single_character_insert':continue
            label=row['location']
            if label not in ('before_sentence','before_word'):continue
            value=float(row['interval_seconds'])
            if not np.isfinite(value) or value<=0:raise ValueError('Invalid pause')
            groups[session['writer']][int(label=='before_word')].append(value)
        txt=txt[end:].lstrip()
        if not txt:txt=f.read(262144).lstrip()
        if txt.startswith(','):txt=txt[1:].lstrip()
        elif not txt.startswith(']'):raise ValueError('Session separator missing')
    keys,ratios,n=[],[],0
    for key,(sent,word) in groups.items():
        if sent and word:
            keys.append(key)
            ratios.append(np.median(sent)/np.median(word)-1)
            n+=len(sent)+len(word)
    return keys,np.array(ratios),n


def data(name,pins):
    tag=family(name)
    if tag=='W9-SPD1-keyed':
        with ZipFile(input_file(pins,'speed-dating-experiment-v1.zip')) as z,z.open('Speed Dating Data.csv') as f:
            frame=pd.read_csv(f,usecols=['iid','attr','shar','dec'],encoding='latin1')
        return rating_stats(frame)
    if tag=='CRV1-timing':
        v=name.endswith('-c1')
        fields=['vowel_dur'] if v else ['n_syllables','phonation_time_ms']
        raw=input_file(pins,'vowel_duration.csv' if v else 'pitch_pitch_range_articulation_rate.csv')
        source=pd.read_csv(raw,dtype=str,keep_default_na=False,encoding='utf-8-sig',
                           usecols=['id_parent','session','register',*fields])
        return paired_visit(source,v)
    if tag=='S15-W6-WLG1-20261121':
        with gzip.open(input_file(pins,'PP1_INTERVALS.json.gz'),'rt',encoding='utf8') as f:
            return pause_stats(f)
    raise ValueError('Unknown fit')


def fixture():
    from io import StringIO
    visit=pd.DataFrame(dict(id_parent=['a']*5,session=list('11123'),register=['IDS','IDS','ADS','ADS','IDS'],
                            vowel_dur=['5','3','1','20','90']))
    k,x,n=paired_visit(visit,True)
    assert n==1 and k==['a'] and x[0]==3
    g=pd.DataFrame(dict(iid=[11]*4+[8]*2,attr=[1,1,3,3,5,5],shar=[1,3,1,3,2,4],dec=[0,0,1,1,0,1]))
    keys,mat,n=rating_stats(g)
    assert keys==[11] and n==4 and np.allclose(coefficients(mat),[1/np.sqrt(3),0,1/np.sqrt(3)])
    rec=[dict(writer='a',intervals=[dict(target='single_character_insert',location='before_'+k,
                                         interval_seconds=s) for k,s in [('word',.5),('sentence',1.5)]])]
    keys,r,n=pause_stats(StringIO(json.dumps(rec)))
    assert keys==['a'] and n==2 and r[0]==2
    return dict(paired_visits=True,constant_excluded=True,known_coefficient=True,pause_ratio=True)


def run(bound,u,d,half,classify,summary):
    name,leg,fit,ref,pins,_,_=bound
    keys,x,n=data(name,pins)
    if len(set(keys))!=len(x) or len(x)!=ref['people'] or n!=ref['observations']:
        raise ValueError('The original eligible sample did not reproduce')
    tag=family(name)
    sample,method,limit=NOTES[tag]
    fn=np.mean if tag=='CRV1-timing' else np.median
    if tag=='W9-SPD1-keyed':
        fn=lambda z:coefficients(z)[fit['component']]
    old=ref['estimate']
    details=[dict(label='Filed estimate',val=old,n=len(keys),iv=ref['interval'],obs=n)]
    if leg=='replay':
        point=fn(x)
        rng=np.random.default_rng(451)
        dist=[fn(x[rng.integers(0,len(x),size=len(x))]) for _ in range(2000)]
        if not np.isfinite([point,*dist]).all():raise ValueError('Nonfinite replay')
        details.append(dict(label='Independent replay',val=point,n=len(x),obs=n,iv=np.quantile(dist,[.025,.975])))
        decision='reproduces' if classify(point,old,False) else 'differs'
        basis='The point must agree to three decimal places. The new interval uses 2,000 whole-person draws and does not decide agreement.'
    elif leg=='halves':
        pieces=np.array([half(k) for k in keys])
        for side in (0,1):
            xs=x[pieces==side]
            if not len(xs):raise ValueError('Empty half')
            details.append(dict(label='Person half '+str(side),val=fn(xs),n=len(xs)))
        decision='sign kept' if all(np.sign(r['val'])==np.sign(old) for r in details[1:]) else 'sign changed'
        basis='Membership is set by the first byte of the SHA-256 digest. Only direction is compared.'
    else:raise ValueError('No day split for this source')
    summary(d,u,source=fit['source'],sample=sample,method=method+' The recorded comparison is '+ref['name']+'.',
            decision=decision,basis=basis,quantities=details,limit=limit)
