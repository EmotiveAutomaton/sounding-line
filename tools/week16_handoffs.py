"""Verify receipt, metadata and promoted files before making a Week 16 unlock eligible.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import json,os,re,hashlib
from pathlib import Path
from runners.drive.cards import week16 as w
from runners.drive.cards.week16_inventory import safe
from runners.stage14.common import freeze,filehash,read,atomic,now
from runners.drive.cards.week15 import require

COMMISSION='DC-20261222-R46'
EXACT={'WASH-urai':['urai-pupil-uncertainty'],'REPAIR-cheng':['cheng-sycophancy-2026'],
       'PERSON-0075':['openesm-0075'],'ROOM-habermas':['habermas-machine-2024'],
       'COOL-costello':['costello-durable-belief-2024']}
HABIT={'hardwick-forced-rt-2019','nodeap-006693-behavior','twostep-planning-ctfzd'}
PHARMA='ds004532 ds003987 vzs63 ds006072 ds005777 ds004725 ds002674 ds002011 ds006480'.split()


def pharmacology(slug):
    return any(code in slug.lower().split('-') for code in PHARMA)


def validate(root,entry):
    slug=entry['slug']
    require(re.fullmatch('[a-zA-Z0-9_-]+',slug) and entry['path']=='open/'+slug and
            entry['state']=='promoted' and entry['ready'] is True and entry['r48_class'] in ('O','P'),
            'Unadmitted source status')
    if pharmacology(slug):
        require(entry.get('licence') in ('CC0 1.0','CC BY 4.0'),'Check permitted licence')
    parent=(root/'open'/slug).resolve()
    require(parent==root/'open'/slug,'Redirected open source')
    def check(ref):
        path=ref['path']
        f=(root/path).resolve()
        require(safe(path) and f==root/path and f.is_relative_to(parent) and f.is_file() and
                f.stat().st_size==ref['bytes'] and filehash(f)==ref['sha256'],'Receipt or input drift')
        return f
    refs={key:check(value) for key,value in entry.items() if isinstance(value,dict) and 'path' in value}
    require({'receipt','manifest','source','schema'}<=refs.keys(),'Missing custody link')
    receipt=read(refs['receipt'])
    require(receipt.get('slug')==slug and receipt.get('readback_utc') and
            receipt['documents']['MANIFEST.json']==entry['manifest'],'Source receipt mismatch')
    for ref in receipt['documents'].values():
        check(ref)
    files=read(refs['manifest'])['files']
    require(files==receipt['files'],'Receipt disagrees with promoted files')
    require(len(files)==entry['files']>0 and sum(x['bytes'] for x in files)==entry['bytes'],'Manifest size')
    require(len({check(x) for x in files})==len(files),'Repeated path')
    return entry['manifest']['sha256']


def relevant(notice):
    require(notice['commission']==COMMISSION and isinstance(notice['ready'],dict) and
            notice['ready']=={e['slug']:e for e in notice['entries']} and
            len(notice['ready'])==len(notice['entries']),'Unverified commission')
    return {slug:e for slug,e in notice['ready'].items() if any(slug in names for names in EXACT.values())
            or slug in HABIT or pharmacology(slug)}


def scan():
    base=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    require(base.is_absolute() and base.is_dir(),'Unresolved archive root')
    root=base.resolve()
    hand=root/'_handoffs/repo-requests'/COMMISSION/'READY.json'
    checks={}
    held={}
    if hand.is_file():
        require(hand.resolve()==hand,'Redirected promotion notice')
        # The provider can append a batch during a long read. Reuse an in-flight
        # verification only for byte-equivalent entries in the final snapshot.
        verified={}
        for iteration in range(5):
            raw=hand.read_bytes()
            selected=relevant(json.loads(raw))
            checks,held={},{}
            for slug,e in selected.items():
                try:
                    if slug not in verified or verified[slug][0]!=e:
                        verified[slug]=(e,validate(root,e))
                    checks[slug]=verified[slug][1]
                except (ValueError,KeyError,OSError,TypeError) as exc:
                    held[slug]=type(exc).__name__+': '+str(exc)[:85]
            latest=hand.read_bytes()
            if selected==relevant(json.loads(latest)):
                before=hashlib.sha256(latest).hexdigest()
                require(filehash(hand)==before,'Receipt changed at final read. Recheck.')
                break
        else:
            raise ValueError('No stable set of required manifests')
    else:
        before=None
    ready=[k for k,slugs in EXACT.items() if all(s in checks for s in slugs)]
    if HABIT<=checks.keys():
        ready.append('WASH-habit-prune')
    if any(pharmacology(s) for s in checks):
        ready.append('WASH-pharmaco')
    leaf=w.REPO/'docs/exchange/NS1/G/dec22a'
    ghost=sorted(p for p in leaf.glob('01-bind*') if p.is_file())
    rec=dict(at=now(),receipt=before,checked=checks,held=held,ghost_review=[filehash(p) for p in ghost],
             after_wave3=[k for k in w.CONDITIONAL if k in ready])
    atomic(w.STATE/'R46.json',rec)
    if before and not (w.STATE/'handoffs'/(before+'.json')).exists():
        freeze(w.STATE/'handoffs'/(before+'.json'),rec)
    return rec


if __name__=='__main__':
    print(scan())
