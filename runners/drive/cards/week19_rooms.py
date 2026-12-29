"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Workstation support check. No waveform, utterance or survey outcome in output."""
from pathlib import PurePosixPath
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from collections import defaultdict, Counter
import numpy as np
import csv
from .week19_run import R,STAGE,need,freeze,atomic,now,read,sha
from .week19_bind import one,path
from .week19_cal import dependency
PEAK=3
HUMAN=False
FILES=['week19_bind.py','week19_run.py','week19_cal.py','week19_kernel.py']
MRT='_registry/evidence/DC-20261122-01/ICSI_original_transcripts.zip'
OLD=STAGE.parent/'raw/drive-week17-20261223'
CLOCK={'clock':'bac7650e713551f446d36fedf34789de9787b158ee1abf8ee7dbd5ed37afd4f8',
       'channel':'b4cb4592db186653fb27bf51e3737cf8ecc43a6eb14095c58aec8735af71be2a'}
def review(args):
    src,=args
    deps={'ami':['ami'],'icsi':['ami','icsi'],'candor':['candor','ac']}[src]
    meta={k:dependency('room-rebind',k) for k in deps}
    if src=='icsi':
        for a,digest in CLOCK.items():
            folder=OLD/('W17-ICSI-'+a+'-audit')
            t=read(folder/'COMPLETE.json')
            need(t['verified'] and sha(folder/'COMPLETE.json')==digest and
                 all(sha(folder/(item.upper()+'.json'))==t[item+'_sha256']
                     for item in ['result','cost','checks']) and read(folder/'RESULT.json')['sample']==75,'Clock provenance')
            meta[a]=digest
        meta['transcript']='9db98ebdd61a085b4f45f24f46e9c9f6c6f26c3c9cd41643a3b9e74362c85de7'
    return dict(dependencies=meta,source=src,scope='Speaker graph, annotation clocks, schema, time support only')
def graph(rooms):
    byperson=defaultdict(set)
    for m,ids in rooms.items():
        need(ids and all(ids),'Unidentified participant')
        for p in ids:byperson[p].add(m)
    g={}
    for m in sorted(rooms):
        if m in g:continue
        i=1+max(g.values(),default=-1)
        todo=[m]
        while todo:
            k=todo.pop()
            if k in g:continue
            g[k]=i
            for p in rooms[k]:todo.extend(byperson[p]-g.keys())
    return g
def timing(a,b):
    if not np.isfinite([a,b]).all() or b<a or a<0:return False
    return True
def fixture():
    x=graph(dict(a={'A','B'},b={'C','D'},c={'A','D'},d={'X'}))
    need(x['a']==x['b']==x['c']!=x['d'],'Transitive speaker group')
    return bool(timing(.1,.4) and not timing(.4,.3) and not timing(-1,2))
def pulse(d,src,n):
    atomic(d/'STEP.json',dict(source=src,at=now(),completed=n))
def finish(d,g,counts,extras):
    cells=[(g[r],n)for r,n in sorted(counts.items())]
    n=max(g.values())+1
    need(len(g)>=len(cells) and len(cells)>0 and min(x[1]for x in cells)>=0,'Counts')
    data=dict(components=n,rooms=len(g),included=len(cells),opportunities=cells,
              active_components=len(set(i for i,j in cells if j)),**extras)
    freeze(d/'STRUCTURE.json',data)
    return dict(release=False,human_fold=False,structure=sha(d/'STRUCTURE.json'),
                geometry=data['active_components']>=11,full_component_count=n)
def ami(d):
    with ZipFile(one('ami','AMI.zip'))as f:
        ontology={e.get('{http://nite.sourceforge.net/}id'):e.get('name') for e in ET.fromstring(f.read('ontologies/da-types.xml')).iter()}
        need(all(ontology['ami_da_'+str(k)]==v for k,v in [(6,'sug'),(9,'ass'),(14,'be.pos'),(15,'be.neg')]),'DA dictionary')
        rows=list(ET.fromstring(f.read('corpusResources/meetings.xml')))
        rooms={row.attrib['observation']:{e.attrib['global_name'].strip() for e in row}for row in rows}
        g=graph(rooms)
        need(len(g)==len(rows)==171 and len(set(g.values()))==34,'All meetings first')
        counts={}; bad=0
        for row in rows:
            room=row.attrib['observation']
            if sorted(s.get('role','')for s in row)!=['ID','ME','PM','UI']:continue
            need(len(rooms[room])==4,'Four speakers')
            count=0
            for speaker in row:
                stem=room+'.'+speaker.attrib['nxt_agent']+'.'
                need('dialogueActs/'+stem+'dialog-act.xml' in f.namelist(),'DA layer')
                for event in ET.fromstring(f.read('words/'+stem+'words.xml')).iter('vocalsound'):
                    if event.get('type')!='laugh':continue
                    if timing(float(event.get('starttime','nan')),float(event.get('endtime','nan'))):count+=1
                    else:bad+=1
            counts[room]=count
            if len(counts)%10==0:pulse(d,'ami',len(counts))
    need(len(counts)==138 and sum(counts.values())>0,'Scenario roster')
    return finish(d,g,counts,dict(xml_only=True,missing_time=bad,role_is_not_recipient=True))
def icsi(d,rec):
    p=path(MRT)
    need(sha(p)==rec['parameters']['dependencies']['transcript'],'Transcript edition')
    rooms={};counts={};assigned={};unassigned=0
    with ZipFile(p)as f:
        for name in f.namelist():
            key=PurePosixPath(name)
            if key.suffix.lower()!='.mrt' or key.stem.lower()=='preambles':continue
            tree=ET.fromstring(f.read(name))
            m=tree.get('Session')
            need(m==key.stem,'Session drift')
            people={e.get('Name'):e.get('Channel') for e in tree.iter('Participant') if e.get('Name')}
            need(rooms.setdefault(m,set(people))==set(people),'Ambiguous roster')
            assigned[m]={p for p,v in people.items() if v}
            count=0
            for seg in tree.iter('Segment'):
                hits=sum('laugh' in e.get('Description','').lower() for e in seg.iter('VocalSound'))
                if not hits:continue
                if seg.get('Participant') not in assigned[m]:unassigned+=hits;continue
                if timing(float(seg.get('StartTime','nan')),float(seg.get('EndTime','nan'))):count+=hits
            need(counts.setdefault(m,count)==count,'MRT conflict')
            if len(counts)%10==0:pulse(d,'icsi',len(counts))
    need(len(rooms)==75,'ICSI edition')
    coverage={}
    for source in ['ICSI-core','ICSI-plus']:
        with ZipFile(one('ami',source))as f:
            flags=Counter()
            for name in f.namelist():
                if name.endswith('.dialogue-acts.xml') and name.split('/')[1]=='DialogueActs':
                    flags.update(e.get('type')for e in ET.fromstring(f.read(name)).iter('dialogueact'))
            coverage[source]={k:int(flags[k])for k in ['j','bd','df','ar']}
    return finish(d,graph(rooms),counts,dict(annotations=coverage,unassigned=unassigned,
                 segment_only=True,clock_scope='Sample bounds. Additional speaker and span linkage required.'))
def candor(d):
    import pyarrow.parquet as pq
    rooms=defaultdict(set)
    with pq.ParquetFile(one('ac'))as f:
        need(set(['f0','onset_strength','jitter','shimmer','log_energy','timedelta'])<=set(f.schema_arrow.names),'Voice columns')
        for batch in f.iter_batches(columns=['conversation_id','user_id'],use_threads=False):
            for k,v in zip(*[a.to_pylist()for a in batch.columns]):rooms[k].add(v)
    need(len(rooms)==1656 and all(len(v)==2 for v in rooms.values()),'Side coverage')
    g=graph(rooms)
    counts={};tags=set()
    def head(f,name):
        return set(next(csv.reader([f.open(name).readline().decode('utf-8-sig')])))
    with ZipFile(one('candor'))as f:
        for n in f.namelist():
            if not n.endswith('/transcript_backbiter.csv'):continue
            folder=n.rsplit('/',1)[0]
            m=folder.split('/')[-1]
            need(m in rooms and m not in counts,'Cross-modal identity')
            h=head(f,n);v=head(f,folder+'/audio_video_features.csv');q=head(f,folder+'/survey.csv')
            need({'start','stop','speaker','backchannel','overlap','turn_id','questions'}<=h and
                 {'prob_face_happiness','prob_face_contempt','smile','spectral_flatness','prob_face_fear'}<=v and
                 {'BFNE_score','shared_reality','i_think_your_status','i_think_my_status','i_am_playful'}<=q,'Span schema')
            tags.update(x for x in h|v if 'laugh' in x.lower())
            # Read timing columns only. Do not infer a laugh from affect or a survey item.
            import pyarrow.csv as pc
            with f.open(n)as stream:
                t=pc.read_csv(stream,read_options=pc.ReadOptions(use_threads=False),
                    convert_options=pc.ConvertOptions(include_columns=['start','stop']))
            a,b=[np.asarray(col,dtype=float)for col in t.columns]
            counts[m]=int(((a>=0)&(b>a)&np.isfinite(b)).sum())
            if len(counts)%50==0:pulse(d,'candor',len(counts))
    need(set(counts)==set(rooms),'Call coverage')
    return finish(d,g,counts,dict(timed_laugh_fields=len(tags),turns_only=True,
                   permitted_survey_columns=True,subsecond_marker_verified=False))
def execute(d,rec):
    src=rec['args'][0]
    if src=='ami':return ami(d)
    if src=='icsi':return icsi(d,rec)
    return candor(d)
