"""Index the filed Round 41 reports while retaining their original per-unit anchors."""
from pathlib import Path
import csv
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import atomic,read
from tools import record_views
from tools.week8_filing import rebind
from runners.drive.cards import week10_gear as gear
PUBLIC=gear.ROOT.parent.parent/'WEEK10'
from tools import r48_reports as reports


def append(path,text):
    if text:
        with path.open('ab+') as f:
            if f.tell():
                f.seek(-1,2)
                if f.read(1)!=b'\n' or path.suffix=='.md':
                    f.write(b'\n')
            f.write(('\n'.join(text)+'\n').encode('utf8'))


def index():
    specs=read(reports.SPECS)
    stage=PUBLIC.parent
    ledger=read(stage/'CLAIM_LEDGER.json')
    ids={r['id'] for r in ledger['rows']}
    logs={k:[] for k in ('findings','claims','evidence')}
    seen=set()
    for key,spec in specs.items():
        if spec["week"]!=10 or not key.startswith("W10-"):
            continue
        unit=key[4:]
        cid="S15-"+key
        card='CAL1' if unit.endswith('-cal') else unit.split("-")[0]
        if cid in ids:
            continue
        seen.add(cid)
        s=specs[key];rec=read(ROOT/s['record'])
        link='docs/exchange/r48/'+key+'.md'
        with (reports.OUT/(key+'.csv')).open(newline='',encoding='utf8') as stream:
            cells=list(csv.DictReader(stream))
        primary=next((v for v in cells if v['quantity']==s.get('headline')),None)
        band=[float(primary['lower']),float(primary['upper'])] if primary and primary['lower'] else None
        note=s['basis']
        if primary:
            note+=f" {primary['quantity']} = {primary['estimate']}"+(f" [{primary['lower']}, {primary['upper']}]" if band else '')+'.'
        anchor='### '+cid
        logs['findings'].append(anchor+'\n\n'+s['question']+' '+note+'\n\n'+s['method']+' '+s['limit']+' [Report and table]('+link+').\n')
        logs['claims'].append('| '+cid+' | '+card+' | '+s['verdict']+' | '+s['basis']+' |')
        logs['evidence'].append(json.dumps(dict(id=cid,date=(rec.get('finished') or rec['completed'])[:10],question=s['question'],
            data=s['source'],estimate=note,interval=band,bar=s['prediction'],verdict=s['verdict'],
            limit=s['limit'],claims=[],family=card),ensure_ascii=False))
        claim=card=='GAP1' or unit in ('OWN1-all-heldback-b2', 'MNP1-research', 'TRN1-research', 'TRN3-research', 'GEN1-rate', 'SPM1-0039', 'SPM1-0040')
        ledger['rows'].append(dict(id=cid,at=rec['finished'] if 'finished' in rec else rec['completed'],card=card,record_kind='claim' if claim else 'run',estimand=s['question'],
            estimate=note,outcome=s['verdict'],control_status=s['status'],strongest_rival=s['limit'],
            scope=s['source'],scope_qualifiers=dict(population=s['sample'],role='registered Round 41 unit'),
            pursuit='Apply the registered row and branch rules in the Week 10 sheet.',warrant=s['method'],
            public_wording=note,detail='WEEK10/'+unit+'.json',source=dict(file='FINDINGS.md',line=0,anchor=anchor,source_sha256=''),
            supersedes=[],superseded_by=[],correction_class=None,theory_tags=[],
            theory_claims=[],activation=[],by_construction=card=='CAL1' or unit.endswith('rehearsal')))
    if not seen:
        return
    append(ROOT/'FINDINGS.md',logs['findings'])
    append(stage/'CLAIMS.md',logs['claims'])
    append(ROOT/'results/EVIDENCE_LEDGER.jsonl',logs['evidence'])
    refs=list(record_views.bindings(ledger))
    rebind({'refs':[r for r in refs if r['file']=='FINDINGS.md']})
    ledger.update(source_anchors_checked=len(refs),at=max(r['at'] for r in ledger['rows'] if r.get('at')))
    atomic(stage/'CLAIM_LEDGER.json',ledger)
    print(len(seen),'Round 41 evidence rows indexed')


if __name__=='__main__':
    index()

