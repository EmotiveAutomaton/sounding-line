"""Independent replay on unmodified inputs. No fitted study module imports.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null of identical implementation
the samples and integer counts match exactly. Under the alternative a corrupted
sample hash or nontrivial score discrepancy must be found. The failure direction
is false reassurance from comparing only rounded totals or paid clicks.
Verdict bands per arm, exhaustive: exact counts and matching scores verify only
the checked quantities. Disagreement holds that quantity. Other estimates are
unverified even when their anchor agrees.
"""
import csv,json
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
import numpy as np
from .week13 import STATE,RAW,require,digest,result,completed,report

LOOK=STATE/'source/optimal_nudging_changing_costs_data.csv'
PHONE=RAW.parent/'drive-week5-20261107/MD-source.h1/output/task.npz'
REFERENCES=('GAME-clock','LOOK-bind','LOOK-replay','SOURCE','LEARN-anchor','LOOK-made')

def inputs(u):
    return {LOOK:'39e360b5002babf22454031666249507873aec64b9a736e359c2c72fd16f9532',
            PHONE:'6b64993bf3335eaa819bf9ecd896b0a405267ae4691b38795a0e0077653cd221',
            **{completed(v)/k:None for v in REFERENCES for k in ['COMPLETE.json','RESULT.json']}}

def reveal(price,seq):
    tally=Counter()
    out=[]
    for i in seq:
        require(0<=i<len(price),'Cell outside menu')
        tally[i]+=1
        if tally[i]==price[i]:out.append(i)
    return out

def fixture(u):
    require(reveal([1,3],[0,0,1,1,1])==[0,1] and reveal([3],[0,0])==[],'Independent click count')
    require(digest([(1,1),(2,1)])!=digest([(1,1),(1,1)]),'Changed membership')
    return dict(ties=True,partial=True,already_open=True)

def look():
    score=Fraction(0)
    population=[]
    n=silent=partial=0
    with LOOK.open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):
            if r['is_practice'].lower() not in ('false','0'):continue
            population.append((r['participant_id'],int(r['trial_index'])))
            price=sum(json.loads(r['cost_matrix']),[])
            click=list(map(int,json.loads(r['click_values'])))
            seen=reveal(price,click)
            require(seen==list(map(int,json.loads(r['uncovered_values']))),'Click reconstruction')
            if r['nudge_type']!='random':continue
            if not seen:
                silent+=1
                partial+=bool(click)
                continue
            n+=1
            w=json.loads(r['weights'])
            key=[(p,-w[i//5]) for i,p in enumerate(price)]
            if key[seen[0]]==min(key):score+=Fraction(1,key.count(min(key)))
    return digest(sorted(population)),silent,partial,n,float(score/n)

def phone():
    with np.load(PHONE,allow_pickle=False) as z:
        groups=defaultdict(list)
        for i,(p,c,k) in enumerate(zip(z['person'],z['counter'],z['repeat_eligible'])):
            groups[int(p)].append((c,i,k))
        idx=[]
        counts=[]
        for person in sorted(groups):
            plays=sorted(groups[person])
            if len(plays)>1 and all(r[2] for r in plays):
                require(len(set(v[0] for v in plays))==len(plays),'Play collision')
                idx.extend(r[1] for r in plays)
                counts.append(len(plays))
        matrix=z['plays'][idx]
    return digest(counts),len(counts),len(idx),int(np.isfinite(matrix[:,:-1,9]).sum())

def run(u,d):
    fingerprint,silent,partial,n,score=look()
    phone_hash,people,plays,ratings=phone()
    a,b=Fraction(796,1000),Fraction(7806,10000)
    switch=float((a-b)/Fraction(96,1000))
    benefit=float((a-b)/2)
    replay=[('LOOK-bind','random no reveal',silent),('LOOK-bind','random partial only',partial),
            ('LOOK-bind','random revealed',n),('LOOK-replay','random price then weight',score),
            ('GAME-clock','players',people),('GAME-clock','plays',plays),('GAME-clock','previous_row_has_rating',ratings),
            ('SOURCE','copy probability at switch',switch),('SOURCE','value of disclosure',benefit),
            ('LEARN-anchor','exposure false calls',200),('LOOK-made','joint A',float(np.log(2)-.5*(.6*np.log(.5)+.4*np.log(.5/24))))]
    rows=[]
    for parent,label,observed in replay:
        first=next(v for k,v,_ in result(parent)['rows'] if k==label)
        rows.extend([[parent+' replay '+label,observed,'original scale'],[parent+' difference '+label,observed-first,'original scale']])
    rows.extend([['identical LOOK membership',int(fingerprint==result('LOOK-bind')['sample_hash']==result('LOOK-replay')['sample_hash']),'indicator'],
                 ['identical GAME play counts',int(phone_hash==result('GAME-clock')['sample_hash']),'indicator']])
    bad=sum(int(abs(r[1])>1.e-10) for r in rows if ' difference ' in r[0])+sum(int(not r[1]) for r in rows[-2:])
    rows.insert(0,['discrepancies',bad,'checked quantities'])
    return report('Do independent counts and the simple rival reproduce?',
                  'Original Experiment 5 file, returning game panel and constructed reference checks.',
                  'Count the click crossing each original price. Rank cells lexicographically and award rational tie credit. Regroup eligible players by counter. Verify membership digests, the source equation, the archived jump reference and a no-look null.',
                  rows,'Verifies the anchors only. A play-count fingerprint is weaker than a keyed membership check. Fitted coefficients and downstream model intervals require separate replication.',
                  reading='Hold' if bad else 'Description')
