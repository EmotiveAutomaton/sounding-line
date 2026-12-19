"""Index Week 13 reports. Preserve previous ledger lines and their document references."""
import csv,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import record_views, r48_reports as rr
from tools.week11_index import replace_section
from runners.stage14.common import read,filehash

ST='results/phase_2_4_stage_15/'
METHOD=ST+'WEEK13/METHODS.md'
TITLE='Week 13 · Information purchases and stopping'


def section(name,text,heading=TITLE):
    p=ROOT/name
    start,end='<!-- Week 13 evidence -->','<!-- End Week 13 evidence -->'
    data=replace_section(p.read_bytes(),start+'\n## '+heading+'\n\n'+text+'\n'+end,start,end)
    if data!=p.read_bytes():p.write_bytes(data)


def build():
    specs={k:s for k,s in read(rr.SPECS).items() if k.startswith('W13-')}
    lines=['# Week 13 methods and released evidence','']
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
        kind='run'
        status='No new theoretical claim'
        change='Infrastructure'
        action={'SOURCE':'Separate the price of rereading from the chance of independent evidence.',
                'CW':'Keep targets and donors fixed while comparing the two reconstructions.',
                'GAME':'Compare timing and choice separately with strictly earlier outcomes.',
                'LOOK':'Retain silent trials and isolate the effect of the incremental value term.',
                'LEARN':'Test signed feedback against the single-jump mimic on fresh draws.',
                'RELEASE':'Require credible release and a costly private choice before testing transfer.',
                'GAP':'Compare appearances on gap-matched trial pairs.',
                'CHECK':'Reconcile independent calculations before interpreting the contrast.'}[card]
        if k=='W13-LOOK-resolution':
            action='Keep the original recovery failure and test four intermediate sizes under LOOK-bracket.'
        if k=='W13-LOOK-bracket':
            action='Use the observed resolution limits in a separate prospective trial with independent assignments.'
        if k=='W13-SOURCE-stress':
            action='Verify the independence of any proposed comparison source separately from its accuracy.'
        if k=='W13-LEARN-shifts':
            action='Require independent timing evidence and reject displaced permanent changes before applying the detector.'
        if k in ('W13-LEARN-tail','W13-LEARN-clock','W13-LEARN-pair'):
            action='Validate the timing, scale and signal isolation of a comparison measure before any human test.'
        if k in ('W13-LOOK-transfer','W13-CHECK-transfer'):
            action='Withhold the primary transfer reading. Any new test needs an independently validated exchange.'
        row=dict(id=cid,at=rec['completed'],card=card,record_kind=kind,estimand=s['question'],
                 estimate=note,outcome=s['verdict'],control_status=s['status'],strongest_rival=s['limit'],
                 scope=s['source'],scope_qualifiers=dict(population=s['sample'],role='Sunday leg '+s['verdict']),
                 pursuit=action,warrant=s['method'],public_wording=note,detail='WEEK13/'+k[4:]+'.json',
                 source=dict(file=METHOD,line=lines.index(anchor)+1,anchor=anchor,source_sha256=sha),
                 supersedes=[],superseded_by=[],correction_class=None,theory_tags=['Sunday leg '+card],
                 theory_claims=[],activation=[],by_construction=card in ('GAP','SOURCE','RELEASE','LEARN')
                     or k in ('W13-LOOK-made','W13-LOOK-resolution','W13-LOOK-bracket'),
                 curator_rollup=dict(outcome_class=change,result=s['verdict'],next_obligation=action,
                                    public_claim=status,curator_decision='No'))
        rows.append(row)
        evidence.append(json.dumps(dict(id=cid,date=row['at'][:10],question=s['question'],data=s['source'],
                         estimate=note,bar=s['method'],verdict=s['verdict'],limit=s['limit'],claims=[],family=card),ensure_ascii=False))
        details=[anchor,'',s['question']+' '+s['prediction'],'','**Method.** '+s['method'],'',
                 'Selected quantities from the full report. Brackets give the interval where available.','',
                 '| Quantity | Estimate | Size |','|---|---:|---:|']
        selected=t[:4]
        if k in ('W13-LOOK-resolution','W13-LOOK-bracket'):
            selected=[r for r in t if r['quantity'].endswith(' audit clears')] or selected
        if k=='W13-LOOK-transfer':
            selected=[r for r in t if r['quantity'].endswith((' value gain',' control passes',' exchangeable'))]
        if k=='W13-LEARN-shifts':
            selected=[r for r in t if ' audit ' in r['quantity']]
        if k in ('W13-LEARN-tail','W13-LEARN-clock','W13-LEARN-pair'):
            selected=[t[0]]+[r for r in t if ' audit ' in r['quantity'] and
                              ('0.05' in r['quantity'] or r['quantity'].endswith('plateau'))]
        if k=='W13-CHECK-transfer':
            selected=[r for r in t if r['quantity'].endswith(('reproduced','absolute difference','control gain'))]
        for r in selected:
            details.append(f"| {r['quantity']} | {rr.effect(r)} | {r['size']} {r['unit']} |")
        details.extend(['',s['verdict'].capitalize()+'. '+s['basis']+' '+s['limit'],'',
                        f"{card} · {change}. {status}. {action} No curator decision is needed. [Report](docs/exchange/r48/{k}.md)."])
        findings.append('\n'.join(details))
        claim.append(f"| [{cid}](../../docs/exchange/r48/{k}.md) | {s['verdict']} |")
    section('FINDINGS.md','\n\n'.join(findings))
    section(ST+'CLAIMS.md','\n'.join(claim))
    p=ROOT/(ST+'CLAIM_LEDGER.json')
    book=read(p)
    book['rows']=[r for r in book['rows'] if not r['id'].startswith('S15-W13-')]+rows
    book['at']=max(r['at'] for r in book['rows'] if r.get('at'))
    from tools.week8_filing import rebind
    refs=list(record_views.bindings(book))
    rebind({'refs':[r for r in refs if r['file']=='FINDINGS.md']})
    book['source_anchors_checked']=len(refs)
    p.write_bytes((json.dumps(book,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode())
    p=ROOT/'results/EVIDENCE_LEDGER.jsonl'
    old=[line for line in p.read_text(encoding='utf8').splitlines() if line.strip() and not json.loads(line).get('id','').startswith('S15-W13-')]
    p.write_bytes(('\n'.join(old+evidence)+'\n').encode())
    print(len(rows),'Week 13 records')

if __name__=='__main__':build()
