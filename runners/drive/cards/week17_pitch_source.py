"""Join the original ICSI recording grid to word-linked speech acts for SOCIAL-1.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, mixing other speakers
can increase estimated variability. Under the alternative a wrong channel
or a truncated signal can lower measured support. Test both failure modes.
Verdict bands per arm, exhaustive: reject source drift, hold uncertain
intervals, count independently reconstructed support only. No contrast.
"""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from runners.stage14.common import REPO, read, now, filehash, freeze, atomic
from .week15 import require, digest
from . import week17 as w, week17_quiet as previous, week17_pitch_grid as grid
from . import week17_pitch as primary, week17_pitch_audit as check

PARENTS=previous.PARENTS
activity=previous.activity
UNITS=['W17-ICSI-pitch-'+str(n) for n in range(1,6)]
READY='b867554ecd9f63533a4b12b3e0c2cf5882e1d5647f74e47831257679bd827280'
CUSTODY=w.STATE/'inspections'/('archive-speech-'+READY+'.json')
BLOCK=w.STATE/'blocks/1798137855742961300'
KEY='3c1be73a0bfcc1e718167367a2a72273350115d4f8aa9d23e3e15d84afc2cddb'
JOIN=w.STATE/'inspections/quiet-verification-1798138520196960900.json'


def archive():
    root=activity.ch.bind.BASE/'_handoffs/repo-requests/DC-20261224-W17-SPEECH'
    f=root/'READY.json'
    expected=read(CUSTODY)
    require(expected['ready']==filehash(f)==READY,'Metadata revision')
    doc=read(f)
    require(doc['metadata_only'] and not doc['roster_change'] and not doc['scientific_admission']
            and doc['unit']=='W17-SOCIAL-1' and doc['items']['ICSI']['additional_meetings_admitted']==0,
            'Recheck scope')
    files=[f,CUSTODY]
    for name in ('COVERAGE.json','EVIDENCE.json','RETURN.md'):
        path=root/name
        require(filehash(path)==expected['items'][name],'Changed source evidence')
        files.append(path)
    return files


def prior(u):
    plan=read(BLOCK/'PLAN.json')
    end=read(BLOCK/'BLOCK_DONE.json')
    evidence=read(JOIN)
    require(plan['approval']==digest(plan['items'])==evidence['approval']==KEY
            and end['plan']==filehash(BLOCK/'PLAN.json') and evidence['block']==filehash(BLOCK/'BLOCK_DONE.json')
            and end['states']==dict.fromkeys(previous.UNITS,'complete'),'Previous block changed')
    i=UNITS.index(u)
    item=plan['items'][i]
    d=w.RAW/item['attempt']
    signed=w.STATE/'reviews'/item['review']
    receipt=read(d/'COMPLETE.json')
    require(item['unit']==previous.UNITS[i] and filehash(signed)==receipt['review']==item['hash']
            and receipt['verified'] and evidence['runs'][i]['complete']==filehash(d/'COMPLETE.json')
            and read(d/'CHECKS.json')['files']=={'cell-quiet.json':filehash(d/'cell-quiet.json')}
            and previous.assemble(item['unit'],d,item['hash'],True)==read(d/'RESULT.json'),'Unverified partition')
    return [JOIN,BLOCK/'PLAN.json',BLOCK/'BLOCK_DONE.json',signed,
            *(d/name for name in ('RESULT.json','COMPLETE.json','CHECKS.json','COST.json','cell-quiet.json'))]


def original():
    previous.original()
    archive()
    for u in UNITS:
        prior(u)


def inputs(u):
    require(u in UNITS,'Unknown group')
    return [*prior(u),*archive(),*previous.inputs(previous.UNITS[UNITS.index(u)]),
            *(Path(mod.__file__) for mod in (previous,grid,primary,check)),w.DESIGN/'SOCIAL_PITCH.md',
            w.DESIGN/'ICSI_PITCH.md',REPO/'tools/week17_pitch_source.py',
            REPO/'tests/test_week17_pitch_source.py',Path(__file__).with_name('week17_voice_readout.py')]


def fixture(u):
    require(u in UNITS,'Unknown source')
    x=(np.sin(np.arange(16000)*2*np.pi/80)*9500).astype('<i2')
    signal=grid.extract(x,16000,[(0,len(x))],[(6400,9600)])
    require(len(signal)>20 and all(i+660<=6400 or i>=9620 for i,hz in signal)
            and all(abs(hz-200)<6 for i,hz in signal),'Masked tone')
    require(not grid.extract(x*0,16000,[(0,len(x))],[]),'Silence')
    first=primary.Span('r',0,'p',0,0,16000)
    second=primary.Span('r',1,'q',0,0,6400)
    frames=[primary.Frame('r','p',i,i+640,hz) for i,hz in signal]
    n,k,usable=grid.verify([first,second],frames)
    require(n==2 and 10<=k<len(signal) and usable==1,'Ownership')
    return dict(clear=k,masked=True,release=False)


def measure(u,d):
    original()
    rooms,parts=activity.layout()
    cluster=parts[UNITS.index(u)]
    totals=Counter(rooms=0,decoded=0,acts=0,frames=0,usable=0,masks=0,notes=0)
    with ZipFile(activity.ch.transcript_archive()) as source:
        redactions=grid.redactions(source.read('doc/all.blp'))
    with ZipFile(activity.ch.CORE) as z:
        who=activity.ch.sources.speakers(z,False)
        for room in cluster:
            tracks=rooms[room]
            length=min(clock[0] for _,_,_,clock in tracks)
            require(all(clock[1]==grid.HZ for _,_,_,clock in tracks),'Mixed clock')
            people={}
            turns=[]
            for track,path,item,clock in tracks:
                name=who[tuple(Path(track).name.split('.')[:2])]
                require(name and name not in people,'Duplicate actor')
                acts,words=grid.intervals(z,track,name,length)
                people[name]=(acts,words,path,item,clock)
                turns.extend((a,b,name) for a,b in acts)
            timeline=[primary.Span(room,i,person,0,a,b) for i,(a,b,person) in enumerate(sorted(turns))]
            frames=[]
            mask=redactions.get(room,[])
            totals['masks']+=len(mask)
            totals['notes']+=int(room in ('Bmr001','Bmr002','Bmr023'))
            for name,(acts,_,path,item,clock) in people.items():
                samples,rate=activity.cc.native.decode_sphere(path,item,activity.cc.DECODER)
                require((len(samples),rate)==clock,'Source changed')
                proposed=grid.extract(samples,rate,acts,mask)
                del samples
                others=[pair for ident,fields in people.items() if ident!=name for pair in fields[1]]
                frames.extend(primary.Frame(room,name,i,i+grid.FRAME,hz)
                              for i,hz in grid.uncontested(proposed,others))
                totals['decoded']+=1
                atomic(d/'WORK.json',dict(at=now(),reviewed=totals['decoded'],meetings=totals['rooms']))
            n,k,usable=grid.verify(timeline,frames)
            totals.update(rooms=1,acts=n,frames=k,usable=usable)
    ref=read(w.RAW/previous.UNITS[UNITS.index(u)]/'cell-quiet.json')['data']
    require(digest(cluster)==ref['group'] and digest(parts)==ref['partition']
            and all(totals[k]==ref['counts'][k] for k in ('rooms','decoded')),'Population')
    return dict(counts=dict(totals),group=digest(cluster),partition=digest(parts))


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Unknown group')
    p=d/'cell-pitchsupport.json'
    if not replay:
        data=measure(u,d)
        freeze(p,dict(unit=u,token=token,data=data,seal=digest(data),public=False))
    item=read(p)
    data=item['data']
    c=data['counts']
    require(item['unit']==u and item['token']==token and item['public'] is False and digest(data)==item['seal']
            and set(data)=={'counts','group','partition'} and set(c)=={'rooms','decoded','acts','frames','usable','masks','notes'}
            and all(type(v) is int and v>=0 for v in c.values()) and 0<c['rooms']*2<=c['decoded']<=333
            and c['decoded']==read(d/'WORK.json')['reviewed'] and c['acts']>0 and c['usable']<=c['acts']
            and c['usable']*10<=c['frames'] and c['notes']<=3,'Pitch receipt')
    return dict(unit=u,sample=c['decoded'],rows=[dict(checked=True,release=False)],
                limit='Source support only. Unresolved alignment and unknown contexts. No rating or effect.')
