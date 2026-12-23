"""Week 16 parent binding. Hash manifests without treating them as per-record data.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
import os
from runners.drive.cards import week16 as w
from runners.drive.cards.week15 import digest, require
from runners.stage14.common import REPO, filehash, freeze, read

SOURCES = {
    "SPEECH": "seamless-interaction-tables seamless-interaction-transcript-vad-annotations seamless-interaction-audio ravdess-audio-validation hilton-moser-vocalizations emo-film-annotations repository-goemotions en-de-isear openesm-0057 openesm-0056 openesm-0040 private/candor repo/coauthor",
    "WASH": "openesm-0014 schultheiss-wirth-stanton-2004 jones-hormone-face-preference jones-hormone-disgust mmash openesm-0017 kossakowski-239-day-esm hansen-receptor-atlas horikawa-2020-emotion-video private/hcp-s1200-task-maps-inbox canlab-public-maps neurosynth-v7",
    "PERSON": "sun-kaufman-smillie-bfas private/hcp-ya-open-behavioral openesm-0057 openesm-0076 seamless-interaction-tables",
    "ROOM": "deli-corpus repository-ami-icsi gap-corpus",
    "REPAIR": "conversations-gone-awry-corpus change-my-view persuasion-for-good"
}
AUDIO = 'seamless-interaction-audio'
ANNOT = 'seamless-interaction-transcript-vad-annotations'


def safe(p):
    path = str(p).replace(chr(92),'/')
    return bool(path) and not path.startswith('/') and ':' not in path and all(
        v not in ('', '.', '..','__MACOSX') and not v.startswith('._') for v in path.split('/'))


def locate(key):
    require(safe(key) and key in set(' '.join(SOURCES.values()).split()),'Unregistered source')
    if key.startswith('repo/'):
        root = REPO/'corpora'
        part = key[5:]
    else:
        root = Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
        require(root.is_absolute(),'Absolute configured root required')
        part = key if '/' in key else 'open/'+key
    p = (root/part).resolve()
    require(p.is_relative_to(root.resolve()) and p.is_dir(),'Archive scope or availability')
    return p


def manifest(k):
    p = locate(k)
    if k=='repo/coauthor':
        return sorted(f for f in (p/'coauthor-v1.0').glob('*.jsonl') if safe(f.name))
    source = 'MANIFEST_20261204_T35.json' if k==AUDIO else ('MANIFEST.json' if (p/'MANIFEST.json').is_file() else 'SOURCE.json')
    return [p/source]+[p/n for n in ['REPORTING_R48.md','SCHEMA.json'] if (p/n).is_file()]


def inputs(u):
    return [f for k in sorted(set(' '.join(SOURCES.values()).split())) for f in manifest(k)]


def fixture(u):
    require(all(not safe(s) for s in ('../p','/p','xx/._resource','x/__MACOSX/y','a:/p')) and
            safe('raw/d/file.tsv') and list(SOURCES)==w.FAMILIES,'Archive canary')
    return dict(escape_rejections=5,families=len(SOURCES),distinct=len(set(' '.join(SOURCES.values()).split())))


def assemble(u,d,token,replay=False):
    records={}
    for k in sorted(set(' '.join(SOURCES.values()).split())):
        target=d/('cell-'+k.replace('/','-')+'.json')
        if not replay:
            files=manifest(k)
            require(files and all(x.is_file() and x.stat().st_size>0 for x in files),'Empty manifest '+k)
            hashes={f.relative_to(locate(k)).as_posix():filehash(f) for f in files}
            freeze(target,dict(token=token,source=k,count=len(files),hash=digest(hashes),pins=hashes))
        c=read(target)
        require(c['token']==token and c['source']==k and c['hash']==digest(c['pins']) and
                len(c['pins'])==c['count'],'Archive checkpoint')
        records[k]=c['hash']
    parent=read(w.STATE/'T0.json')
    return dict(sample=len(records),rows=[dict(family=f,manifests=len(names.split()),
                sha256=digest({k:records[k] for k in names.split()})) for f,names in SOURCES.items()],
                receipt_utc=parent['receipt_utc'],anchor=parent['anchor'],slots=parent['slots'],
                limit='Manifest identity establishes source custody only. Each adapter must verify the actual inputs it consumes.')
