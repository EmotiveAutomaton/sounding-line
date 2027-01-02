"""Workstation-only structural bind. No result, label, or participant export.
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2, 3 and 5 and CONTROLS §6.
Gates, null/alternative/direction: under the null leakage or reuse can give a false gain.
Under the alternative a broken join or collapsed fit can erase the planted gain.
Test each control in its own direction, exhaust the bank and preserve failures.
Verdict bands per arm, exhaustive: missing support holds that arm, a failed control
voids its dependent comparison, otherwise require independent verification before release.
"""
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path
import zipfile

D = Path(__file__).resolve().parents[3]/'docs/design/stage-15/week18'
REG = json.loads((D/'REGISTRATION.json').read_text(encoding='utf-8'))
ORDER = REG['holm']+['DERIVE-2','MODEL-3','RLHF-1']
ALIASES = {'hauser-catecholamine-5727351':'hauser-5727351',
           'jones-hormone-face':'jones-hormone-face-preference'}
REQUEST = '_handoffs/repo-requests/DC-20261226-R48/READY.json'
PROMOTIONS = {
 'WASH-degee-atomoxetine': ['degee-catecholamine-pupil-16779024','lehmann-pupil-oneshot-rl-4979354'],
 'MODEL-bfas-infoseek': ['smillie-bfas-bfi2-infoseek-5fxay','deyoung-nguyen-4wave-bfas-fyaeg',
                         'kuper-back-trait-behavior-57z4k'],
 'DERIVE-vivae-subesco': ['emogator-rich-acoustics-v2','vivae-intensity-vocal-bursts-wav',
                           'subesco-emotional-speech-wav'],
 'ROOMS-multiparty-r48': ['werewolf-among-us-multiparty','stac-catan-multiparty','lichess-2026-07'],
 'RLHF-helpsteer': ['nvidia-helpsteer2-3']
}


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def under(root, rel):
    p=(root/rel).resolve()
    if not p.is_relative_to(root) or '..' in Path(rel).parts or Path(rel).is_absolute():
        raise ValueError('Outside archive')
    return p


def source(slug):
    scope='private' if slug.startswith(('candor','midus','pandora')) else 'open'
    return scope+'/'+ALIASES.get(slug,slug)


def slugs(unit):
    extra={'ROOMS-2':['repository-lichess','repository-rutledge'],
           'ROOMS-1':['ami-close-talk']}
    return REG['units'][unit]['slugs']+extra.get(unit,[])


def root():
    if os.name!='nt':
        raise RuntimeError('Workstation-only bind')
    return Path(os.environ['SOUNDING_LINE_DATA_ROOT']).resolve(strict=True)


def intake():
    p=under(root(),REQUEST)
    if not p.is_file():
        return {'verified_manifest':False}
    b=p.read_bytes()
    t=json.loads(b.decode('utf-8-sig'))
    if t['commission']!='DC-20261226-R48':
        raise ValueError('Wrong handoff')
    available=set(t.get('slugs',()))
    return dict(receipt=hashlib.sha256(b).hexdigest(),pending_review={
        k:[s for s in v if s in available] for k,v in PROMOTIONS.items()},
        scientific_admission=False)


def receipts(unit):
    base=root()
    pins={}
    for slug in slugs(unit):
        d=source(slug)
        if slug=='candor-w17-words':
            d='private/_handoffs/DC-20261223-W17-CANDOR-WORDS'
            names=['READY.json','SCHEMA.json']
        elif slug=='candor-w16-acoustics':
            names=['SOURCE.json']
        else:
            names=['SOURCE.json','SCHEMA.json','REPORTING_R48.md']
        pins[slug]={}
        for name in names:
            rel=d+'/'+name
            p=under(base,rel)
            pins[slug][rel]=sha(p) if p.is_file() else None
    return pins


def checked(base,rel,item):
    p=under(base,rel)
    if p.stat().st_size!=item['bytes'] or sha(p)!=item['sha256']:
        raise ValueError('Raw file mismatch')
    return p


def digest_files(s, schema):
    candidates=[]
    for d in (s.get('local_files'),schema.get('files')):
        if isinstance(d,list):
            candidates += [x for x in d if isinstance(x,dict) and {'sha256','bytes'}<=x.keys()]
    return candidates


def file_for(base,slug,leaf,entries):
    rel=source(slug)+'/raw/'+leaf
    e=[x for x in entries if x.get('path')==rel or x.get('file')==leaf]
    if len({(x['sha256'],x['bytes']) for x in e})!=1:
        raise ValueError('Ambiguous raw file version')
    return checked(base,rel,e[0])


def room_layout(p,slug):
    with zipfile.ZipFile(p) as z:
        with z.open(slug+'/conversations.json') as h:
            rooms=json.load(h)
        with z.open(slug+'/utterances.jsonl') as h:
            counts=Counter()
            for line in h:
                row=json.loads(line)
                rid=str(row['conversation_id'])
                if rid not in rooms:
                    raise ValueError('Unknown room')
                if not {'speaker','meta','text','id'}<=row.keys():
                    raise ValueError('Turn schema')
                counts[rid]+=1
        if set(rooms)!=set(counts) or len(counts)!={'deli-corpus':500,'gap-corpus':28}[slug]:
            raise ValueError('Room coverage')
        keys=['team_performance','performance_change','sol_tracker_all'] if slug=='deli-corpus' else ['Group_TE']
        if not all(set(keys)<=v.get('meta',v).keys() for v in rooms.values()):
            raise ValueError('Group outcome schema')
        return dict(rooms=len(counts),turns=sum(counts.values()),initial_meter='verify pre-chat timing')


def table_layout(path,keys,group,sep=','):
    counts=Counter()
    with path.open('r',encoding='utf-8-sig',newline='') as f:
        rows=csv.DictReader(f,delimiter=sep)
        if not set(keys+[group])<=set(rows.fieldnames):
            raise ValueError('Table schema')
        for row in rows:
            if not row[group] or None in row:
                raise ValueError('Missing group or malformed row')
            counts[row[group]]+=1
    ans=dict(groups=len(counts),rows=sum(counts.values()))
    if group=='speaker_token':
        try:
            parity=Counter(int(k)%2 for k in counts)
            ans['numeric_split']=(parity[0],parity[1])==(179,178)
        except ValueError:
            ans['numeric_split']=False
        ans['need_frozen_rank_map']=not ans['numeric_split']
    return ans


def audit(base,slug,pins):
    if None in pins.values():
        return {'state':'missing receipt'}
    sources={Path(k).name:load(under(base,k)) for k in pins if k.endswith('.json')}
    if slug=='candor-w17-words':
        r=sources['READY.json']
        if r['access']!='class S private only' or r['schema']['sha256']!=next(
                v for k,v in pins.items() if k.endswith('SCHEMA.json')):
            raise ValueError('Private delivery')
        for name in ('sides','turns','words'):
            e=r['files'][name]
            if e['path']!=source(slug)+'/'+name+'.parquet':
                raise ValueError('Wrong edition')
            checked(base,e['path'],e)
        return {'state':'private hashes checked, joint history required'}
    s=sources['SOURCE.json']
    if s.get('slug') not in (None,ALIASES.get(slug,slug)):
        raise ValueError('Slug mismatch')
    if slug=='candor-w16-acoustics':
        rel=source(slug)+'/prosody_seconds.parquet'
        e,=[x for x in s['local_files'] if x['path']==rel]
        checked(base,rel,e)
        return {'state':'private hashes checked, joint history required'}
    if s.get('status')!='held':
        return {'state':'unresolved source admission'}
    if source(slug).startswith('private/'):
        return {'state':'sealed receipts only, joint history required'}
    entries=digest_files(s,sources['SCHEMA.json'])
    out=dict(state='manifest checked, arm qualification pending',hashes_present=bool(entries))
    if slug in ('deli-corpus','gap-corpus'):
        out.update(room_layout(file_for(base,slug,slug+'.zip',entries),slug))
    elif slug=='emogator-wav-projection':
        out.update(table_layout(file_for(base,slug,'features.csv',entries),
                                ['category_code','repetition','duration_s'],'speaker_token'))
    elif slug=='emotions-everyday-life':
        out.update(table_layout(file_for(base,slug,'Emotion in everyday life_open.csv',entries),
                                ['Ofense','Embarassment','Pride','Anger'],'id'))
    elif slug=='urai-pupil-uncertainty':
        out.update(table_layout(file_for(base,slug,'2ifc_data_allsj.csv',entries),
                                ['sessionnr','blocknr','trialnr','feedback_pupil','baseline_pupil'],'subjnr'))
    elif slug=='openesm-0057':
        out.update(table_layout(file_for(base,slug,'0057_ryvkina_ts.tsv',entries),
                                ['int_pleasure','int_success','comfort','day','beep'],'id','\t'))
    return out


def bind(unit,frozen):
    base=root()
    result={}
    for slug, manifest in frozen.items():
        if any(v and sha(under(base,k))!=v for k,v in manifest.items()):
            raise ValueError('Receipt changed')
        try:
            result[slug]=audit(base,slug,manifest)
        except (ValueError,KeyError,OSError,zipfile.BadZipFile,csv.Error) as exc:
            result[slug]=dict(state='needs inspection',error=type(exc).__name__)
    if len(result)!=len(slugs(unit)):
        raise ValueError('Coverage mismatch')
    return dict(unit='W18-'+unit+'-bind',sources=result,human_fold=False,release=False)


def fixture():
    assert len(ORDER)==len(set(ORDER))==8 and len(REG['holm'])==5
    assert all(source(x).startswith('private/') for x in ['candor','candor-w17-words','midus-m2-joined','pandora'])
    try:
        under(D,'../outside')
    except ValueError:
        pass
    else:
        raise AssertionError('Path escape')
    assert all(len(slugs(u))==len(set(slugs(u))) for u in ORDER)
    return 'workstation binding v1'
