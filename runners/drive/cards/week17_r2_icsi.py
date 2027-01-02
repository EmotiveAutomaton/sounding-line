"""W17 R2. Whole-channel coverage and speech measurements on the assigned turns.
DESIGN CHECK (2026-12-27)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null replacement tones could
inflate resonance counts. Under the alternative a broken channel link can
bias coverage in the negative direction. Reject false attribution and keep
unmatched microphones separately from the strict speech population.
Verdict bands per arm, exhaustive: halt on source or replay disagreement.
Keep unsupported spans and unlinked channels separate. No scored outcome.
"""
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from scipy.signal import resample_poly

from runners.stage14.common import read, now, freeze, atomic, filehash
from . import week17_r2_base as base, week17_r2_signal as lab
from . import week17_activity as history, week17_pitch_grid as grid
from .week15 import require, digest

ch, cc = history.ch, history.cc
UNITS = ['W17-R2-icsi-'+str(i) for i in range(1,5)]
PARENTS = base.PARENTS + ['SOCIAL-1']
RAM, FORECAST = 4, 6000
PIN = 'cce924a6d44bab16e77735133631e44a7a3a0a74b64c5c16a3e121b076af35c6'


def partition(items):
    groups = defaultdict(list)
    for row in items:
        groups[row['meeting']].append(row)
    require(len(groups)==75 and len(items)==len({v['path'] for v in items})==624
            and sum(v['assigned_in_annotation_metadata'] for v in items)==468,'Recording counts')
    scope = [[] for _ in UNITS]
    sizes = [0]*len(scope)
    for key in sorted(groups,key=lambda k:(-sum(v['bytes'] for v in groups[k]),k)):
        j = sizes.index(min(sizes))
        scope[j].append(key)
        sizes[j] += sum(v['bytes'] for v in groups[key])
    require(len({k for a in scope for k in a})==sum(map(len,scope))==75,'Roster split')
    return scope, groups


def inputs(u):
    require(u in UNITS and filehash(ch.MANIFEST)==PIN and
            filehash(ch.CORE)=='cf4860245b9ca9c9ed11a66e5a74cfea2a99a686a52f7580aa0a6bc2225895a9',
            'Source drift')
    cc.decoder_proof()
    partition(read(ch.MANIFEST)['local_files'])
    return [*base.pins('R2_ICSI.md'),ch.MANIFEST,ch.PRIOR,ch.CORE,ch.transcript_archive(),cc.DECODER,
            *(Path(m.__file__) for m in (ch,cc,history,cc.native,cc.sound,ch.sources,
                                          lab,grid,grid.ptr,ch.bind))]


def fixture(u):
    require(u in UNITS,'Group unknown')
    rows=[dict(meeting=str(i%75),path=str(i),assigned_in_annotation_metadata=i<468,bytes=1)
          for i in range(624)]
    require(partition(rows)[0]==partition(rows[::-1])[0],'Order-dependent split')
    return lab.fixture()


def channel(path, row, spans, omit):
    pcm, hz = cc.native.decode_sphere(path,row,cc.DECODER)
    require(hz==16000 and pcm.ndim==1 and pcm.dtype==np.dtype('<i2'),'Source clock')
    blocked = [(lo//2,(hi+1)//2) for lo,hi in omit]
    samples = resample_poly(pcm.astype(np.float64)/32768.,1,2)
    clips = np.flatnonzero((pcm==-32768)|(pcm==32767))//2
    if spans is None:
        times = [(0,len(samples))]
    else:
        times = [((a+1)//2,b//2) for a,b in spans if (a+1)//2 < b//2]
    return lab.measure(samples,times,blocked,clips)


def run(u,d,token):
    chunks, groups = partition(read(ch.MANIFEST)['local_files'])
    selected = chunks[UNITS.index(u)]
    rooms,_ = history.layout()
    with ZipFile(ch.transcript_archive()) as z:
        masks=grid.redactions(z.read('doc/all.blp'))
    n=0
    planned=sum(len(groups[k]) for k in selected)
    with ZipFile(ch.CORE) as z:
        who=ch.sources.speakers(z,False)
        for j,room in enumerate(selected):
            assigned={}
            if room in rooms:
                length=min(clock[0] for _,_,_,clock in rooms[room])
                for track,path,item,clock in rooms[room]:
                    name=who[tuple(Path(track).name.split('.')[:2])]
                    require(name and path not in assigned and clock[1]==16000,'Speaker clock')
                    assigned[path]=grid.intervals(z,track,name,length)
            counts=Counter()
            for row in sorted(groups[room],key=lambda x:x['path']):
                path=(ch.bind.BASE/row['path']).resolve()
                require(path.is_relative_to((ch.ROOT/'raw').resolve()) and path.suffix=='.sph'
                        and path.parent.name==room and row['format']=='NIST SPHERE','Audio scope')
                banned=list(masks.get(room,[]))
                if path in assigned:
                    require(row['assigned_in_annotation_metadata'],'Unallocated speaker')
                    kind='turn'
                    acts=assigned[path][0]
                    banned.extend(x for p,(_,words) in assigned.items() if p!=path for x in words)
                else:
                    kind='unresolved' if row['assigned_in_annotation_metadata'] else 'unassigned'
                    acts=None
                values=channel(path,row,acts,banned)
                counts.update({kind+'_'+k:v for k,v in values.items()})
                n+=1
                atomic(d/'WORK.json',dict(at=now(),decoded=n,planned=planned,groups=j))
            require(counts['turn_signals']==len(assigned),'Incomplete turn join')
            data=dict(index=j,token=token,roster=digest(sorted(r['sha256'] for r in groups[room])),
                      counts=dict(counts))
            freeze(d/f'cell-{j:03d}.json',dict(data=data,checksum=digest(data)))
    require(n==planned,'Coverage')


def assemble(u,d,token,replay=False):
    if not replay:
        run(u,d,token)
    chunks,groups=partition(read(ch.MANIFEST)['local_files'])
    totals=Counter()
    selected=chunks[UNITS.index(u)]
    require(len(list(d.glob('cell-*.json')))==len(selected),'Incomplete files')
    for j,room in enumerate(selected):
        receipt=read(d/f'cell-{j:03d}.json')
        row=receipt['data']
        require(row['token']==token and row['index']==j and receipt['checksum']==digest(row)
                and row['roster']==digest(sorted(v['sha256'] for v in groups[room])),'Bad receipt')
        c=Counter(row['counts'])
        for tag in ('turn','unresolved','unassigned'):
            require(0<=c[tag+'_triples']<=c[tag+'_active']<=c[tag+'_candidate']
                    and c[tag+'_active_spans']<=c[tag+'_spans'],'Frame accounting')
        require(c['turn_signals']+c['unresolved_signals']==sum(x['assigned_in_annotation_metadata'] for x in groups[room])
                and c['turn_signals']+c['unresolved_signals']+c['unassigned_signals']==len(groups[room]),'Lost recording')
        totals.update(c)
    return dict(unit=u,sample=sum(len(groups[k]) for k in selected),rows=[dict(checked=True,release=False)],
                coverage=dict(totals),partition=digest(chunks),limit='Channel checks are separate from assigned utterances.')
