"""Index Week 12 reports. Preserve previous ledger lines and their document references."""
import csv,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import record_views, r48_reports as rr
from tools.week11_index import replace_section
from runners.stage14.common import read,filehash

ST='results/phase_2_4_stage_15/'
METHOD=ST+'WEEK12/METHODS.md'
TITLE='Round 45 · Week 12'


def section(name,text,heading=TITLE):
    p=ROOT/name
    start,end='<!-- Week 12 evidence -->','<!-- End Week 12 evidence -->'
    data=replace_section(p.read_bytes(),start+'\n## '+heading+'\n\n'+text+'\n'+end,start,end)
    if data!=p.read_bytes():p.write_bytes(data)


def build():
    specs={k:s for k,s in read(rr.SPECS).items() if k.startswith('W12-')}
    lines=['# Week 12 methods and released evidence','']
    for k,s in specs.items():
        lines.extend(['### S15-'+k,'',s['question']+' '+s['prediction'],'',s['method']+' '+s['limit'],'',
                      f"[Report and table](../../../docs/exchange/r48/{k}.md) · [Receipt]({k[4:]}.json)",''])
    (ROOT/METHOD).write_text('\n'.join(lines),encoding='utf8',newline='\n')
    sha=filehash(ROOT/METHOD)
    findings=[]
    rows=[]
    evidence=[]
    claim=['One line per released estimate, check or inventory.','',
           '| Report | Disposition |','|---|---|']
    for k,s in specs.items():
        cid='S15-'+k
        anchor='### '+cid
        rec=read(ROOT/s['record'])
        card=k.split('-')[1]
        with (rr.OUT/(k+'.csv')).open(encoding='utf8',newline='') as f:
            t=list(csv.DictReader(f))
        main=next(v for v in t if v['quantity']==s['headline'])
        note=main['quantity']+' = '+rr.effect(main)+'. '+s['basis']
        kind='claim' if k in ('W12-EXPO-one','W12-EXPO-any') and s['verdict']!='description' else 'run'
        action={'X23':'Compare false calls and recovery separately at each length.',
                'EXPO':'Keep the report-only sensitivity separate and test exposure in independent measurements.',
                'HARD':'Retain failures of reproduction and sign changes alongside the original.',
                'X21':'Partner identity requires a source with person-level partner keys.',
                'CW':'A forecast rerun would need separate authorization.'}[card]
        change='Strengthens' if kind=='claim' and s['verdict']=='met' else 'Narrows' if kind=='claim' else 'Infrastructure'
        status='Association within this diary' if kind=='claim' else 'No new theoretical claim'
        if '-extra-' in k and card in ('EXPO','X21','X23'):
            if card=='X23':
                action='A new detector would need to distinguish gradual learning from one jump before another duration comparison.'
            else:
                change='Narrows'
                status='Exploratory description of human diary reports'
                action=('Separate encounter selection from reporting with an independent record of contact.' if card=='EXPO'
                        else 'Partner identities are needed to distinguish a return to the same person from a return to the same role.')
        row=dict(id=cid,at=rec['completed'],card=card,record_kind=kind,estimand=s['question'],
                 estimate=note,outcome=s['verdict'],control_status=s['status'],strongest_rival=s['limit'],
                 scope=s['source'],scope_qualifiers=dict(population=s['sample'],role='Round 45 '+s['verdict']),
                 pursuit=action,warrant=s['method'],public_wording=note,detail='WEEK12/'+k[4:]+'.json',
                 source=dict(file=METHOD,line=lines.index(anchor)+1,anchor=anchor,source_sha256=sha),
                 supersedes=[],superseded_by=[],correction_class=None,theory_tags=['Round 45 '+card],
                 theory_claims=[],activation=[],by_construction=card=='X23' or k=='W12-EXPO-cal',
                 curator_rollup=dict(outcome_class=change,result=s['verdict'],next_obligation=action,
                                    public_claim=status,curator_decision='No'))
        rows.append(row)
        evidence.append(json.dumps(dict(id=cid,date=row['at'][:10],question=s['question'],data=s['source'],
                         estimate=note,bar=s['method'],verdict=s['verdict'],limit=s['limit'],claims=[],family=card),ensure_ascii=False))
        details=[anchor,'',s['question']+' '+s['prediction'],'','**Method.** '+s['method'],'',
                 'Selected quantities from the full report. Brackets give the interval where available.','',
                 '| Quantity | Estimate | Size |','|---|---:|---:|']
        for r in t[:4]:
            details.append(f"| {r['quantity']} | {rr.effect(r)} | {r['size']} {r['unit']} |")
        details.extend(['',s['verdict'].capitalize()+'. '+s['basis']+' '+s['limit'],'',
                        f"{card} · {change}. {status}. {action} No curator decision is needed. [Report](docs/exchange/r48/{k}.md)."])
        findings.append('\n'.join(details))
        claim.append(f"| [{cid}](../../docs/exchange/r48/{k}.md) | {s['verdict']} |")
    section('FINDINGS.md','\n\n'.join(findings))
    section(ST+'CLAIMS.md','\n'.join(claim))
    p=ROOT/(ST+'CLAIM_LEDGER.json')
    book=read(p)
    book['rows']=[r for r in book['rows'] if not r['id'].startswith('S15-W12-')]+rows
    book['at']=max(r['at'] for r in book['rows'] if r.get('at'))
    from tools.week8_filing import rebind
    refs=list(record_views.bindings(book))
    rebind({'refs':[r for r in refs if r['file']=='FINDINGS.md']})
    book['source_anchors_checked']=len(refs)
    p.write_bytes((json.dumps(book,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode())
    p=ROOT/'results/EVIDENCE_LEDGER.jsonl'
    old=[line for line in p.read_text(encoding='utf8').splitlines() if line.strip() and not json.loads(line).get('id','').startswith('S15-W12-')]
    p.write_bytes(('\n'.join(old+evidence)+'\n').encode())
    print(len(rows),'Week 12 records')

if __name__=='__main__':build()
