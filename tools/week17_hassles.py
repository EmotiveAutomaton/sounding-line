"""Verify the public couples instrument and source limits without scoring a contrast.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from runners.drive.cards import week17_bind as b,week17 as w
from runners.stage14.common import read,freeze,filehash,now
from runners.drive.cards.week15 import require
from pathlib import Path
import hashlib,time
import pyreadstat
def check():
    root=b.BASE
    name='DC-20261223-W17-HASSLES'
    p=root/'_handoffs/repo-requests'/name
    pins={}
    for line in (p/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        sha,key=line.split(None,1)
        require(Path(key).name==key and key not in pins and filehash(p/key)==sha,'Handoff checksum')
        pins[key]=sha
    require(set(pins)=={f.name for f in p.iterdir() if f.name!='SHA256SUMS.txt'} and
            {'EVIDENCE.json','RETURN.md'}<=set(pins),'Incomplete manifest')
    doc=read(p/'EVIDENCE.json')
    require((doc['request'],doc['row'],doc['project'])==(name,'W17-NONFUNG-1','https://osf.io/vzd5m/'),'Wrong edition')
    method=doc['method']
    require(hashlib.sha256(method['quotation'].encode()).hexdigest()==method['quotation_utf8_sha256'],'Evidence excerpt')
    for rec in doc['metadata_pins']+doc['records']:
        path=(root/rec['path']).resolve()
        require((path.is_relative_to(b.folder('couples-daily-hassles').resolve()) or path.is_relative_to(p.resolve())
                 or path==(root/'_registry/evidence/DC-20261121-01/couples-daily-hassles.intake.json').resolve())
                and path.stat().st_size==rec['bytes'] and filehash(path)==rec['sha256'],'File integrity')
        if path.suffix.lower()=='.sav':
            _,meta=pyreadstat.read_sav(str(path),metadataonly=True)
            require(meta.column_names==rec['field_names'] and len(meta.column_names)==rec['field_count'],'Fields')
    require(len(doc['records'])==3 and all(r['provider_sha256_matches_intake'] and r['verified'] for r in doc['records']),'Edition')
    require(doc['finding']=='EXTERNAL_HASSLE_NOT_IDENTIFIABLE' and doc['partner_exclusion_documented'] is False
            and all(doc[x] is None for x in ['partner_involvement_field','source_or_domain_field','shared_event_id',
                                             'documented_external_subset_rule']),'Reopen for review')
    decision=dict(handoff=pins,operator=filehash(Path(__file__)),original=filehash(w.STATE/'nonfung-key-proof.json'),
        scope='No exclusion or event-domain key. No substitution. Preserve the separate descriptive tables only.',
        records=len(doc['records']),references=len(doc['metadata_pins']),source='vzd5m',human_estimates=0)
    out=w.STATE/'hassles-disposition.json'
    if not out.exists():
        freeze(out,decision)
    require(read(out)==decision,'Changed evidence')
    print('Verified',len(pins),'handoff records and',decision['records'],'source files plus',decision['references'],'metadata references')

if __name__=='__main__':
    try:
        check()
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),dict(at=now(),
               kind='hassle event attribution review',cpu_seconds=time.process_time()))
