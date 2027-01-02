"""Non-scoring workstation bindings for the four newly promoted groups.
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction: under the null, duplication can inflate precision.
Under the alternative, conflating an aggregate and a list can erase disagreement.
The failure direction is false support from repeated copies or lost genuine variation.
Reject changed files in either world and hold unmatched contributors.
Verdict bands per arm, exhaustive: missing provenance or failed support holds
that branch. Failed control bars scoring. Success still needs independent replay.
"""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import zipfile
from runners.drive.cards import week18_bind as b

GROUPS = dict(zip(list(b.PROMOTIONS)[:4], (('C1','C1b'), ('C2','C2b','C2c'),
                                           ('A2','C3','C3b'), ('B5','C4','A1'))))
SLOTS = {slot:slug for k,slots in GROUPS.items() for slot,slug in zip(slots,b.PROMOTIONS[k],strict=True)}
SLOTS['A2']='emogator-wav-projection'
META = {'source':'SOURCE','manifest':'MANIFEST','schema':'SCHEMA','clocks':'CLOCK_CHECKS','receipt':'READY'}
INDEX='04d5e4763201be58692d6b2a8f9b2cb7e1123683a50758eb8e2af6ad2dee72b6'


def require(ok, guard):
    if not ok:
        raise ValueError(guard)


def review(frozen=None):
    base=b.root()
    index=b.under(base,b.REQUEST)
    if frozen is None:
        require(b.sha(index)==INDEX,'New index needs review')
    doc=b.load(index)
    require(doc['commission']=='DC-20261226-R48' and
            doc['aliases']['emogator-rich-acoustics-v2']==SLOTS['A2'],'Edition')
    selected={}
    for slot,slug in SLOTS.items():
        e,=[i for i in doc['entries'] if i['slot']==slot]
        rel='open/'+slug
        require(doc['ready'][slug]==e and e['slug']==slug and e['path']==rel and e['ready'] is True
                and e['transfer_class']==e['r48_class']=='P' and e['scientific_admission'] is False,
                'Source or access drift')
        folder=Path(rel)/{'A2':'v2','B5':'w-only'}.get(slot,'')
        for role,stem in META.items():
            f=e[role]
            require(Path(f['path'])==folder/(stem+'.json'),'Unexpected metadata path')
            p=b.under(base,f['path'])
            require(p.stat().st_size==f['bytes'] and b.sha(p)==f['sha256'],'Metadata bytes')
        files=b.load(b.under(base,e['manifest']['path']))['files']
        require(len(files)==len({x['path'] for x in files})==e['files'] and
                sum(x['bytes'] for x in files)==e['bytes'],'Incomplete manifest')
        require(all(Path(x['path']).is_relative_to(rel) and '..' not in Path(x['path']).parts
                    for x in files),'Unexpected archive member')
        selected[slot]={key:e[key] for key in ('slug','revision','licence','files','bytes',*META)}
    if frozen is not None:
        require(selected==frozen,'Selected source drift')
    return selected


def rows(p,fields,n):
    opener=gzip.open if p.suffix=='.gz' else open
    total=0
    with opener(p,'rt',encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        require(len(reader.fieldnames)==len(fields) and set(reader.fieldnames)==set(fields),'CSV field set')
        for row in reader:
            require(None not in row and None not in row.values(),'Ragged CSV')
            total+=1
            yield row
    require(total==n,'CSV population')


def csvrows(paths,s,name):
    q=s[name]
    return rows(paths[name],q['columns'],q['n_rows'])


def ordered(last,k,idx):
    require(k and all(str(x).strip() for x in k),'Empty key')
    require(k not in last or idx>last[k],'Unordered key')
    last[k]=idx


def wash(slot,paths,s):
    last={}
    if slot=='C1':
        pairs=set()
        for r in csvrows(paths,s,'df.csv'):
            ordered(last,(r['subject_id'],r['session_id'],r['run_id']),int(float(r['trial_id'])))
            pairs.add((r['subject_id'],r['drug']))
        summary=[(r['subject_id'],r['drug']) for r in csvrows(paths,s,'df_physio.csv')]
        require(len(last)==462 and len({p[0] for p in pairs})==19,'Trial keys')
        require(len(summary)==len(set(summary)) and {p[0] for p in pairs}=={p[0] for p in summary},'Summary identity')
        return dict(blocks=len(last),supported_summaries=len(pairs.intersection(summary)),
                    missing_summaries=len(pairs.difference(summary)),trial_hr=False)
    import numpy as np
    episodes=set()
    for r in csvrows(paths,s,'events.csv.gz'):
        k=r['condition_file'],r['record_key']
        ordered(last,k,int(r['event_ordinal']))
        episodes.add((*k,int(float(r['episodeCount']))))
    a=np.load(paths['pupil_samples.npy'],allow_pickle=False,mmap_mode='r')
    require(a.size==s['pupil_samples.npy']['n_rows'] and a.dtype==np.dtype('<f8'),'Sample array')
    supported=set()
    ranges=[]
    for r in csvrows(paths,s,'pupil_index.csv.gz'):
        i,n=int(r['offset0']),int(r['sample_count'])
        require(0<=i<=i+n<=a.size,'Sample bounds')
        ranges.append((i,i+n))
        supported.add((r['condition_file'],r['record_key'],int(float(r['episodeCount']))))
    end=0
    for left,right in sorted(ranges):
        require(left==end,'Gap or overlap')
        end=right
    require(end==a.size and len(last)==88,'Sample coverage')
    return dict(records=len(last),indexed=len(ranges),matched=len(supported & episodes),
                extra=len(supported-episodes),missing=len(episodes-supported),relative_time_order=False)


def model(slot,paths,s):
    if slot=='C2':
        aspects=set(s['coverage']['bfas_aspects'])
        require(len(aspects)==10,'Aspect key')
        n=[]
        for name in sorted(k for k in paths if k.endswith('.csv')):
            require(aspects<=set(s[name]['columns']),'Coverage')
            keys=[r['release_column_1'] for r in csvrows(paths,s,name)]
            require(len(set(keys))==len(keys) and all(keys),'Within-file locator')
            n.append(len(keys))
        require(sorted(n)==[377,667],'Cohorts')
        return dict(cohorts=n,person_linkage=False)
    if slot=='C2c':
        count=sum(1 for _ in csvrows(paths,s,'data.csv'))
        require(count==88,'Within-row measures')
        return dict(records=count,external_join=False)
    waves=[]
    for wave in range(1,5):
        ids=[r['ID'] for r in csvrows(paths,s,f'selfw{wave}.csv')]
        peers=[r['ID'] for r in csvrows(paths,s,f'peerw{wave}.csv')]
        require(len(set(ids))==len(ids) and all(ids),'Self keys')
        waves.append(dict(targets=len(ids),peer_rows=len(peers),covered=len(set(peers)&set(ids)),
                          peer_only=len(set(peers)-set(ids))))
    return dict(waves=waves,link_peers_over_time=False)


def acoustic(slot,paths,s):
    if slot=='A2':
        import numpy as np
        keys=set()
        for r in rows(paths['features_v2_spectral16.csv'],s['fields'],s['n']):
            keys.add(tuple(r[k] for k in s['primary']))
        require(len(keys)==s['n'] and len({k[0] for k in keys})==s['speakers'],'V2 keys')
        with np.load(paths['features_v2_spectral16.npz'],allow_pickle=False) as data:
            require(data['features'].shape==(s['n'],16),'V2 array')
            require(list(data['feature_names'].astype(str))==s['fields'][3:],'V2 feature order')
        return dict(speakers=s['speakers'],unique=len(keys),coordinates=16)
    people=set()
    speakers=defaultdict(set)
    members=set()
    levels=set()
    with zipfile.ZipFile(paths['waveforms.zip']) as archive:
        for r in rows(paths['wav_manifest.csv'],s['schema'],s['records']):
            m=r['member']
            require(m not in members and archive.getinfo(m).file_size==int(r['bytes']),'Wave map')
            members.add(m)
            with archive.open(m) as file:
                require(hashlib.file_digest(file,'sha256').hexdigest()==r['sha256'],'Wave bytes')
            speakers[r['sha256']].add(r['speaker_token'])
            people.add(r['speaker_token'])
            if r['intensity']:
                levels.add(r['intensity'])
        require(len(members)==len([x for x in archive.infolist() if not x.is_dir()]),'Wave coverage')
    require(len(people)==s['speakers'] and len(levels)==s['intensity_categories'],'Speaker or intensity')
    return dict(speakers=len(people),levels=len(levels),duplicate_groups=len(members)-len(speakers),
                cross_speaker_duplicates=sum(len(v)>1 for v in speakers.values()))


def room(slot,paths,s):
    games=set()
    turns=0
    if slot=='B5':
        for name,counts in s['per_file'].items():
            games_file=b.load(paths[name])
            require(len(games_file)==counts['games'],'Game coverage')
            for g in games_file:
                require(g['game_key'] not in games,'Game reuse')
                games.add(g['game_key'])
                order=[int(r['turn_idx']) for r in g['Dialogue']]
                require(order==sorted(set(order)),'Ordinal reversal')
                turns+=len(order)
        require(len(games)==199 and turns==26911,'Game totals')
        return dict(games=len(games),turns=turns,text_exports=False)
    for name,p in paths.items():
        spec=s[name]
        n=0
        with gzip.open(p,'rt',encoding='utf-8-sig') as stream:
            for line in stream:
                r=json.loads(line)
                require(set(r)==set(spec['columns']),'JSONL fields')
                if name=='situated_turns.jsonl.gz':
                    games.add(r['game_key'])
                    turns+=1
                n+=1
        require(n==spec['rows'],'Dialogue coverage')
    require(len(games)==45 and turns==34075,'Situated turns')
    return dict(games=len(games),turns=turns,emitter_is_seat=False)


def audit(slot,pin):
    require(slot!='A1','Use existing A1 process')
    base=b.root()
    paths={}
    m=b.load(b.under(base,pin['manifest']['path']))
    for spec in m['files']:
        p=b.under(base,spec['path'])
        require(p.is_file() and p.name not in paths and p.stat().st_size==spec['bytes']
                and b.sha(p)==spec['sha256'],'Full source bytes')
        paths[p.name]=p
    s=b.load(b.under(base,pin['schema']['path']))['schema']
    method={'C1':wash,'C1b':wash,'C2':model,'C2b':model,'C2c':model,
            'A2':acoustic,'C3':acoustic,'C3b':acoustic,'B5':room,'C4':room}[slot]
    result=method(slot,paths,s)
    require(all(b.sha(paths[Path(f['path']).name])==f['sha256'] for f in m['files']),'Data drift')
    return result


def fixture():
    last={}
    ordered(last,('trial','a'),1)
    ordered(last,('trial','b'),1)
    for k,n in [(('trial','a'),1),(('trial','b'),0),(('',),2)]:
        try:
            ordered(last,k,n)
        except ValueError:
            continue
        raise AssertionError('Adverse clock passed')
    require(len(SLOTS)==11 and len(GROUPS)==4 and len(set(SLOTS.values()))==11,'Registration')
    return dict(sources=11,groups=4,bad_clocks_rejected=3)
