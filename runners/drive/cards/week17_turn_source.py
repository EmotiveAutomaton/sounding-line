"""Authentic immediate-predecessor coverage for the registered speech pair.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null skipping interruptions
can increase apparent accommodation. Under the alternative misplaced
clocks lower support. Require agreement on all candidate identities.
Verdict bands per arm, exhaustive: reject drift and inconsistent timing,
hold unresolved contexts, retain source eligibility only. No estimates.
"""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from runners.stage14.common import REPO, read, now, filehash, freeze, atomic
from .week15 import require, digest
from . import week17 as w, week17_pitch_source as prior, week17_turn_chain as chain

PARENTS=prior.PARENTS
activity=prior.activity
UNITS=['W17-ICSI-turn-'+str(n) for n in range(1,6)]
BLOCK=w.STATE/'blocks/1798139039032511200'
KEY='3e2a3345d54d8f6b5cc415a828852796a184a89eca335af5f6a0344a240f4df9'
JOIN=w.STATE/'inspections/pitch-verification-1798139664798586100.json'


def original():
    prior.original()
    plan=read(BLOCK/'PLAN.json')
    end=read(BLOCK/'BLOCK_DONE.json')
    evidence=read(JOIN)
    require(filehash(JOIN)=='400a7a51d1555bcdada71c6b6f6db9616bc3db5040fc7d52bca4540e8a9a8a27'
            and plan['approval']==digest(plan['items'])==evidence['approval']==KEY
            and end['plan']==filehash(BLOCK/'PLAN.json') and evidence['block']==filehash(BLOCK/'BLOCK_DONE.json')
            and end['states']==dict.fromkeys(prior.UNITS,'complete'),'Prior release changed')


def inputs(u):
    i=UNITS.index(u)
    item=read(BLOCK/'PLAN.json')['items'][i]
    d=w.RAW/item['attempt']
    signed=w.STATE/'reviews'/item['review']
    receipt=read(d/'COMPLETE.json')
    require(item['unit']==prior.UNITS[i] and filehash(signed)==receipt['review']==item['hash']
            and receipt['verified'] and read(JOIN)['runs'][i]['complete']==filehash(d/'COMPLETE.json')
            and read(d/'CHECKS.json')['files']=={'cell-pitchsupport.json':filehash(d/'cell-pitchsupport.json')}
            and prior.assemble(item['unit'],d,item['hash'],True)==read(d/'RESULT.json'),'Previous partition')
    return [*prior.inputs(item['unit']),JOIN,BLOCK/'PLAN.json',BLOCK/'BLOCK_DONE.json',signed,
            *(d/name for name in ('RESULT.json','COMPLETE.json','CHECKS.json','COST.json','cell-pitchsupport.json')),
            Path(prior.__file__),Path(chain.__file__),w.DESIGN/'ICSI_TURN_ORDER.md',
            REPO/'tools/week17_turn_source.py',REPO/'tests/test_week17_turn_source.py']


def fixture(u):
    require(u in UNITS,'Unknown group')
    s=chain.pitch.Span
    t=[s('r',i,p,0,1000*i,1000*i+990) for i,p in enumerate('abba')]
    frames=[chain.pitch.Frame('r',x.person,x.start+11*j,x.start+11*j+10,160+j)
            for x in t for j in range(11)]
    require(chain.paired(t,frames,[True]*4,[])==([(0,1),(2,3)],4),'Complete turns')
    require(chain.paired(t,frames,[True,False,True,True],[(2991,3000)])[0]==[],'Unknown or interruption')
    require(chain.paired(t,[f for f in frames if not 1000<=f.start<2000],[True]*4,[])[0]==[(2,3)],'Bridged pitch')
    return dict(missing=True,blocked=True,release=False)


def room_check(z,room,tracks,actors,masks,tick):
    length=min(clock[0] for _,_,_,clock in tracks)
    people={}
    ordered=[]
    breaks=list(masks)
    missing=0
    for track,path,item,clock in tracks:
        person=actors[tuple(Path(track).name.split('.')[:2])]
        require(person not in people and clock[1]==chain.HZ,'Identity or source clock')
        events,words,uncertain,bad=chain.source(z,track,person,length)
        people[person]=(events,words,path,item,clock)
        ordered.extend(events)
        breaks.extend(uncertain)
        missing+=bad
    ordered.sort(key=lambda x:x[:3])
    valid=[h is not None for a,b,key,h in ordered]
    turns=[chain.pitch.Span(room,j,key,0,a,b) for j,(a,b,key,h) in enumerate(ordered)]
    frames=[]
    for key,(events,words,path,item,clock) in people.items():
        samples,rate=activity.cc.native.decode_sphere(path,item,activity.cc.DECODER)
        require((len(samples),rate)==clock,'Signal length')
        proposed=chain.grid.extract(samples,rate,[h for _,_,_,h in events if h],masks)
        del samples
        others=[v for who,row in people.items() if who!=key for v in row[1]]
        frames.extend(chain.pitch.Frame(room,key,i,i+chain.grid.FRAME,hz)
                      for i,hz in chain.grid.uncontested(proposed,others))
        tick()
    pairs,covered=chain.paired(turns,frames,valid,breaks)
    flags=chain.faults(room,length)
    flagged=sum(chain.touching(flags,turns[i].start,turns[j].stop) for i,j in pairs)
    return dict(rooms=1,ordered=len(turns),unplaced=missing,covered=covered,pairs=len(pairs),
                warning=int(bool(flags)),review=flagged)


def measure(u,d):
    original()
    rooms,parts=activity.layout()
    cluster=parts[UNITS.index(u)]
    totals=Counter(decoded=0,rooms=0)
    def progress():
        totals['decoded']+=1
        atomic(d/'WORK.json',dict(at=now(),reviewed=totals['decoded'],meetings=totals['rooms']))
    with ZipFile(activity.ch.transcript_archive()) as source:
        masks=chain.grid.redactions(source.read('doc/all.blp'))
    with ZipFile(activity.ch.CORE) as z:
        persons=activity.ch.sources.speakers(z,False)
        for room in cluster:
            totals.update(room_check(z,room,rooms[room],persons,masks.get(room,[]),progress))
    ref=read(w.RAW/prior.UNITS[UNITS.index(u)]/'cell-pitchsupport.json')['data']
    require(digest(cluster)==ref['group'] and digest(parts)==ref['partition']
            and all(totals[k]==ref['counts'][k] for k in ('rooms','decoded'))
            and totals['warning']==ref['counts']['notes'],'Population')
    return dict(counts=dict(totals),group=digest(cluster),partition=digest(parts))


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Unknown group')
    p=d/'cell-turnchain.json'
    if not replay:
        data=measure(u,d)
        freeze(p,dict(unit=u,token=token,data=data,seal=digest(data),public=False))
    item=read(p)
    data=item['data']
    c=data['counts']
    require(item['unit']==u and item['token']==token and item['public'] is False and digest(data)==item['seal']
            and set(data)=={'counts','group','partition'} and
            set(c)=={'rooms','decoded','ordered','unplaced','covered','pairs','warning','review'}
            and all(type(v) is int and v>=0 for v in c.values()) and 0<c['rooms']*2<=c['decoded']<=333
            and c['decoded']==read(d/'WORK.json')['reviewed'] and c['ordered']>0 and c['warning']<=3
            and c['review']<=c['pairs']<=c['covered']<=c['ordered'],'Invalid receipt')
    return dict(unit=u,sample=c['decoded'],rows=[dict(checked=True,release=False)],
                limit='Source order only. No inferred roles, corrected clocks, partner effect or release.')
