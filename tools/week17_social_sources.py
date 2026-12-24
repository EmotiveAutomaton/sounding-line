"""Outcome-blind SOCIAL-1 source and linked-speaker audit. No released rows.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, training leakage can create a false
positive. Under the alternative, a broken join or an omitted cluster can hide a gain
in either direction. Verify support, fold separation, control decisions and replay.
Verdict bands per arm, exhaustive: hold an invalid control, mark inadequate support,
otherwise require independent agreement and the six-place Holm check before a reading.
"""
from collections import Counter,defaultdict
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
from xml.etree import ElementTree as XML
import io
import json
import hashlib
import time
from runners.stage14.common import filehash,freeze,read,now
from runners.drive.cards import week17 as w,week17_bind as bind
from runners.drive.cards.week15 import require,digest


def source_files():
    public=bind.LOCAL/'week5_laughter'
    return {**{k:public/(k+'.zip') for k in ('AMI','ICSI-core')},
            **{k:bind.one(k+'-corpus','*.zip') for k in ('iq2','switchboard','tennis')}}


def voice_graph(edges):
    """Sessions with any recurring study speaker share a fold. Verify by independent traversal."""
    import networkx as nx
    roots={}
    def root(v):
        while v!=roots.setdefault(v,v):
            roots[v]=roots[roots[v]]
            v=roots[v]
        return v
    links=nx.Graph()
    for room,who in sorted(edges):
        require(room and who,'Missing identifier')
        a,b=('room',room),('person',who)
        links.add_edge(a,b)
        x,y=root(a),root(b)
        if x!=y:
            roots[max(x,y)]=min(x,y)
    components={v:min(c) for c in nx.connected_components(links) for v in c}
    require(all(root(k)==v for k,v in components.items()),'Graph disagreement')
    clusters={room:root(('room',room)) for room,_ in edges}
    folds,sizes=bind.alloc(Counter(clusters.values()))
    return clusters,dict(rooms=len(clusters),people=len({p for _,p in edges}),
        connected=len(set(clusters.values())),room_folds=sizes,
        link_digest=digest([[r,folds[t]] for r,t in sorted(clusters.items())]))


def canonical(z,name):
    """Reject divergent aliases. The two IQ2 directories are two copies of the same content."""
    options=sorted(p for p in z.namelist() if p.split('/')[-1]=='utterances.jsonl' and not p.startswith('__MACOSX'))
    if name=='iq2':
        require(options==['iq2-corpus/utterances.jsonl','iq2_corpus/utterances.jsonl'],'IQ2 aliases changed')
        for part in ['conversations.json','utterances.jsonl']:
            require(len({hashlib.sha256(z.read(p.replace('utterances.jsonl',part))).digest() for p in options})==1,
                    'IQ2 release aliases differ')
        return options[1]
    require(len(options)==1,'Conversation archive')
    return options[0]


def transcript_stats(path,name):
    edges=set()
    clocks=total=0
    participants=defaultdict(set)
    with ZipFile(path) as z:
        source=canonical(z,name)
        with z.open(source) as fh:
            for line in fh:
                row=json.loads(line)
                total+=1
                who=row.get('user',row.get('speaker'))
                if isinstance(who,dict):
                    who=who.get('name')
                room=row.get('root',row.get('conversation_id'))
                require(who is not None and room is not None,'Missing room or speaker')
                if name=='iq2' and row['meta']['speakertype'] not in ('for','against'):
                    continue
                if name=='tennis' and str(who).upper() in {'REPORTER','QUESTIONER','INTERVIEWER'}:
                    continue
                if isinstance(row.get('timestamp'),(float,int)):
                    clocks+=1
                edges.add((str(room),str(who)))
                participants[str(who)].add(str(room))
    groups,counts=voice_graph(edges)
    require(total=={'iq2':26562,'switchboard':122646,'tennis':163948}[name],'Transcript count')
    return dict(counts,records=total,timestamped=clocks,repeat_speakers=sum(len(v)>1 for v in participants.values()))


def speakers(z,ami):
    mapped=defaultdict(set)
    if ami:
        for meeting in XML.fromstring(z.read('corpusResources/meetings.xml')):
            for person in meeting:
                if person.get('global_name') and person.get('nxt_agent'):
                    mapped[meeting.get('observation'),person.get('nxt_agent')].add(person.get('global_name'))
    else:
        for p in sorted(x for x in z.namelist() if x.startswith('ICSI/DialogueActs/') and x.endswith('.xml')):
            for node in XML.fromstring(z.read(p)):
                if not node.get('participant'):
                    continue
                for child in node:
                    if child.tag.rsplit('}',1)[-1]!='child':
                        continue
                    filename=PurePosixPath(child.get('href','').split('#')[0].replace('\\','/')).name
                    parts=filename.split('.')
                    if len(parts)>=3:
                        mapped[parts[0],parts[1]].add(node.get('participant'))
    return {key:next(iter(v)) for key,v in mapped.items() if len(v)==1}


def meeting_stats(path,name):
    with ZipFile(path) as z:
        people=speakers(z,name=='AMI')
        tracks=[tuple(Path(n).name.split('.')[:2]) for n in z.namelist() if n.endswith('.words.xml')]
        links={(room,people[room,actor]) for room,actor in tracks if (room,actor) in people}
        _,counts=voice_graph(links)
        require(len(tracks)==(687 if name=='AMI' else 494),'Meeting track count')
        return dict(counts,tracks=len(tracks),unmapped=len(set(tracks)-set(people)))


def fixture():
    graph,support=voice_graph({('a','p'),('b','p'),('b','q'),('c','r')})
    require(graph['a']==graph['b']!=graph['c'] and support['connected']==2,'Joined session')
    for same in [True,False]:
        raw=io.BytesIO()
        with ZipFile(raw,'w') as z:
            for i,part in enumerate(['iq2-corpus','iq2_corpus']):
                z.writestr(part+'/conversations.json',b'{}')
                z.writestr(part+'/utterances.jsonl',b'{}' if same or i==0 else b'[]')
        try:
            with ZipFile(raw) as z:
                canonical(z,'iq2')
        except ValueError:
            if same:
                raise
        else:
            require(same,'Different aliases accepted')


def main():
    start=time.process_time()
    fixture()
    bank=w.completed('SOCIAL-bind')
    inputs=source_files()
    records={k:(meeting_stats if k in ('AMI','ICSI-core') else transcript_stats)(p,k) for k,p in inputs.items()}
    # Size only. The oversize archive is never opened.
    source=bind.folder('private/candor')
    folder=bind.BASE/'_handoffs/repo-requests/DC-20261223-W17-CANDOR-WORDS'
    sizes=[p.stat().st_size for p in (source/'processed/data/no_media.zip',
           source/'processed/transcripts/transcript_audiophile.parquet',
           source/'processed/surveys/survey.parquet',bind.folder('private/candor-w16-acoustics')/'prosody_seconds.parquet')]
    record=dict(at=now(),bound=filehash(bank/'COMPLETE.json'),operator=filehash(Path(__file__)),
                keys={k:filehash(v) for k,v in inputs.items()},layouts=records,sizes=sizes,
                request_received=folder.is_dir(),sealed_payload_reads=0,contrast=False)
    out=w.STATE/'inspections'/('social-sources-'+str(time.time_ns())+'.json')
    freeze(out,record)
    print(out.name,flush=True)
    for k,row in records.items():
        print(k,{p:v for p,v in row.items() if p!='link_digest'})
    print('Delivery directory present',record['request_received'])
    freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
           dict(at=now(),kind='SOCIAL source verification',cpu_seconds=time.process_time()-start))


if __name__=='__main__':
    main()
