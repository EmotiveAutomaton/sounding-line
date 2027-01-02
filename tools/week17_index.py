"""Index Week 17 reports. Preserve previous ledger lines and their document references."""
import csv,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import record_views, r48_reports as rr
from tools.week11_index import replace_section
from runners.stage14.common import read,filehash

ST='results/phase_2_4_stage_15/'
METHOD=ST+'WEEK17/METHODS.md'
TITLE='Week 17 · Voice, social interaction, personality, needs and feedback'


def section(name,text,heading=TITLE):
    p=ROOT/name
    start,end='<!-- Week 17 evidence -->','<!-- End Week 17 evidence -->'
    data=replace_section(p.read_bytes(),start+'\n## '+heading+'\n\n'+text+'\n'+end,start,end)
    if data!=p.read_bytes():p.write_bytes(data)


def build():
    specs={k:s for k,s in read(rr.SPECS).items() if k.startswith('W17-')}
    lines=['# Week 17 methods and released evidence','']
    for k,s in specs.items():
        method = s['method']
        if k == 'W17-R1-DEEP-1000-BANKS':
            method = method.replace(']('+k+'-methods.csv)', '](../../../docs/exchange/r48/'+k+'-methods.csv)')
        lines.extend(['### S15-'+k,'',s['question']+' '+s['prediction'],'',method+' '+s['limit'],'',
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
        if t:
            main=next(v for v in t if v['quantity']==s['headline'])
            note=main['quantity']+' = '+rr.effect(main)+'. '+s['basis']
        else:
            if (k not in {'W17-PERSON-4', 'W17-DERIVE-candor'} or s.get('headline') is not None or s['class']!='S'
                    or rec['scope']!='support' or rec['released_rows']!=0
                    or (k=='W17-DERIVE-candor' and s['verdict']!='Withheld')
                    or rec['table_sha256']!=filehash(rr.OUT/(k+'.csv'))):
                raise ValueError('Unexpected empty Week 17 report')
            note=s['no_headline']+'. '+s['basis']
        kind='run'
        status='No new theoretical claim'
        change='Infrastructure' if rec['scope'] in ('fixture','synthetic','support','replay') else 'Descriptive evidence'
        action='Apply the source and calibration gates before interpretation. Keep the six positions in Holm.'
        if k in ('W17-NONFUNG-3b-esm', 'W17-CHECK17-NONFUNG-3b-esm'):
            change='Infrastructure' if k.startswith('W17-CHECK') else 'Narrows'
            action=('Require new qualifying controls and a separate sample for confirmation. '
                    'Use a direct care measure to test the missing mirror in 0056.')
        elif k=='W17-R1-DEEP-1000-BANKS':
            action='Keep both protected families unchanged. Check support and balance before applying the procedure elsewhere.'
        elif k=='W17-R2-FULL-CHESS-AND-SPEECH-SWEEP':
            action=('Require verified game end times and a qualified control before testing stopping. '
                    'Keep unlinked channels out of speaker comparisons.')
        elif k.startswith('W17-R3-'):
            change='Descriptive evidence'
            action='Keep the site forecasts descriptive and withhold the film estimates pending a safe contributor partition.'
        elif k.startswith(('W17-EXT-', 'W17-R4-')):
            action='Maintain the support, disclosure and control holds. Neither protected family changes.'
        elif k=='W17-PERSON-4':
            action='Require matched questionnaire dates for a usable adjacent interval, then verify the event and comparison group.'
        elif k in ('W17-SOCIAL-2','W17-CHECK17-SOCIAL-2'):
            action='Keep the concurrent description separate. No carry or composite release without safe historical partitions.'
        elif k in ('W17-NONFUNG-1','W17-CHECK17-NONFUNG-1'):
            action='Retain the unsupported position. Require the full measurement design and separate contributor checks for any new comparison.'
        elif k=='W17-DERIVE-candor':
            action='Keep results home-only. Require prospective forms and historical disclosure review for any numerical release.'
        elif k=='W17-DERIVE-emogator':
            action='Preserve the failed synthetic control and the unscored human comparison.'
        elif k=='W17-DERIVE-cremad':
            action='Keep the two resampling axes distinct. Withhold individual modalities together to prevent subtraction.'
        elif k=='W17-SOCIAL-3':
            action='Keep each setting separate. Require evidence of participation for any additional disclosure.'
        elif k=='W17-DERIVE-2':
            action='Keep timescales and observation units separate. Do not use a descriptive ranking to select a protected test.'
        elif k=='W17-PERSON-1-cal' and not rec['decision']['passed']:
            action='File paired control refusals after all sixteen banks. Keep the diary sensitivity separate.'
        elif k=='W17-PERSON-1-shape':
            action='Preserve the original gate and count this sensitivity outside the six tests.'
        elif k in {'W17-NONFUNG-3','W17-NONFUNG-4'}:
            action='Retain descriptive arms only. A protected estimate requires a newly qualified method.'
        elif k=='W17-NONFUNG-2b':
            action='Require an authenticated endpoint or a labelled page join before reopening.'
        elif k.startswith(('W17-CHECK17-NONFUNG-3','W17-CHECK17-NONFUNG-4','W17-CHECK17-addendum-','W17-NONFUNG-3-','W17-NONFUNG-4-','W17-NONFUNG-2b-')):
            action='Keep the separate two-test family and its source, recovery and publication requirements.'
        row=dict(id=cid,at=rec['completed'],card=card,record_kind=kind,estimand=s['question'],
                 estimate=note,outcome=s['verdict'],control_status=s['status'],strongest_rival=s['limit'],
                 scope=s['source'],scope_qualifiers=dict(population=s['sample'],role='Week 17 '+s['verdict']),
                 pursuit=action,warrant=s['method'],public_wording=note,detail='WEEK17/'+k[4:]+'.json',
                 source=dict(file=METHOD,line=lines.index(anchor)+1,anchor=anchor,source_sha256=sha),
                 supersedes=[],superseded_by=[],correction_class=None,theory_tags=['Week 17 '+card],
                 theory_claims=[],activation=[],by_construction=rec['scope'] in ('fixture','synthetic'),
                 curator_rollup=dict(outcome_class=change,result=s['verdict'],next_obligation=action,
                                    public_claim=status,curator_decision='No'))
        rows.append(row)
        evidence.append(json.dumps(dict(id=cid,date=row['at'][:10],question=s['question'],data=s['source'],
                         estimate=note,bar=s['method'],verdict=s['verdict'],limit=s['limit'],claims=[],family=card),ensure_ascii=False))
        details=[anchor,'',s['question']+' '+s['prediction'],'','**Method.** '+s['method'],'',
                 'Selected quantities from the full report. Brackets give the interval where available.','',
                 '| Quantity | Estimate | Size |','|---|---:|---:|']
        if not t:
            details=details[:6]+[s['no_headline']+'.']
        selected=t[:3] if k=='W17-PERSON-1-cal' else t[:4]
        if k=='W17-PERSON-1-shape':
            selected=[r for r in t if '0.22 SD plant' in r['quantity']]
        if k=='W17-NONFUNG-3b-esm':
            selected=[r for r in t if r['reading']=='descriptive' or '+0.15 SD' in r['quantity']]
        if k=='W17-CHECK17-NONFUNG-3b-esm':
            selected=[r for r in t if 'discrepancy' in r['quantity']]
        if k=='W17-R1-DEEP-1000-BANKS':
            details[4] = details[4].replace(']('+k+'-methods.csv)', '](docs/exchange/r48/'+k+'-methods.csv)')
            selected = [r for r in t if r['quantity'].endswith(
                ('-middle-original all','-middle-original estimable only','-preceding-original all','-fatigue-original all'))]
        for r in selected:
            details.append(f"| {r['quantity']} | {rr.effect(r)} | {r['size']} {r['unit']} |")
        details.extend(['',s['verdict'].capitalize()+'. '+s['basis']+' '+s['limit'],'',
                        f"{card} · {change}. {status}. {action} No curator decision is needed. [Report](docs/exchange/r48/{k}.md)."])
        if k=='W17-NONFUNG-3b-esm':
            details[-1]=('**Curator roll-up.** Social needs · Do equally pleasant interactions elicit different actions? '
                         'Narrows. Respect tracked agency while the giving contrast included zero. '
                         'The proposed positive split remains open. '+action+' '+status+
                         '. No curator decision is needed. [Report](docs/exchange/r48/'+k+'.md).')
        if k=='W17-CHECK17-NONFUNG-3b-esm':
            details[-1]=('**Curator roll-up.** Social needs · Can a separate implementation recover the pairs? '
                         'Infrastructure. The two implementations agreed. This checks computation. '
                         'Keep the calibration limits in force. '+status+
                         '. No curator decision is needed. [Report](docs/exchange/r48/'+k+'.md).')
        if k=='W17-R2-FULL-CHESS-AND-SPEECH-SWEEP':
            details[-1]=('**Curator roll-up.** Source coverage · Which recordings support turn attribution? '
                         'Infrastructure. Only 333 meeting channels have the required links. '
                         'The archive supports signal checks without a new behavioral claim. '+action+
                         ' No curator decision is needed. [Report](docs/exchange/r48/'+k+'.md).')
        findings.append('\n'.join(details))
        claim.append(f"| [{cid}](../../docs/exchange/r48/{k}.md) | {s['verdict']} |")
    section('FINDINGS.md','\n\n'.join(findings))
    section(ST+'CLAIMS.md','\n'.join(claim))
    p=ROOT/(ST+'CLAIM_LEDGER.json')
    book=read(p)
    book['rows']=[r for r in book['rows'] if not r['id'].startswith('S15-W17-')]+rows
    book['at']=max(r['at'] for r in book['rows'] if r.get('at'))
    from tools.week8_filing import rebind
    refs=list(record_views.bindings(book))
    rebind({'refs':[r for r in refs if r['file']=='FINDINGS.md']})
    book['source_anchors_checked']=len(refs)
    p.write_bytes((json.dumps(book,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode())
    p=ROOT/'results/EVIDENCE_LEDGER.jsonl'
    old=[line for line in p.read_text(encoding='utf8').splitlines() if line.strip() and not json.loads(line).get('id','').startswith('S15-W17-')]
    p.write_bytes(('\n'.join(old+evidence)+'\n').encode())
    print(len(rows),'Week 17 records')

if __name__=='__main__':build()
