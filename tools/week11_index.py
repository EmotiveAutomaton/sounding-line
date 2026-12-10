"""Index Round 42 released units while keeping their study reports and source receipts authoritative."""
from pathlib import Path
import csv,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from runners.stage14.common import read,filehash
from tools import r48_reports as rr,record_views
from tools.week11_reports import PUBLIC,save
METHOD=(PUBLIC/'METHODS.md').relative_to(ROOT).as_posix(); ST='results/phase_2_4_stage_15/'
def records():
    out=[]
    for k,s in sorted(read(rr.SPECS).items()):
        if not k.startswith('W11-'):continue
        rec=read(ROOT/s['record'])
        with (rr.OUT/(k+'.csv')).open(encoding='utf8',newline='') as f:table=list(csv.DictReader(f))
        first=next((r for r in table if r['quantity']==s.get('headline')),None)
        out.append((k,s,rec,first))
    return out
def details():
    units=records();lines=['# Week 11 methods and released evidence','','The figures, limits and controls for each registration are in its seven-part report. A gate refusal releases no scientific estimate.','']
    for k,s,r,h in units:
        lines+=['### S15-'+k,'',s['question']+' '+s['basis'],'',s['method']+' '+s['limit'], '',f'[Report and table](../../../docs/exchange/r48/{k}.md) · [Dated return]({k[4:]}.json)','']
    p=ROOT/METHOD;p.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    return units,lines
def evidence_rows(units,lines):
    result=[]
    for k,s,r,h in units:
        u=k[4:];card=u.split('-')[0];cid='S15-'+k;mean=h['estimate'] if h else None;band=[float(h['lower']),float(h['upper'])] if h and h['lower'] else None
        note=s['basis']+(' '+h['quantity']+' = '+str(mean)+(' ['+h['lower']+', '+h['upper']+']' if band else '')+'.' if h else '')
        anchor='### '+cid
        result.append(dict(id=cid,at=r['completed'],card=card,record_kind='run',estimand=s['question'],estimate=note,outcome=s['verdict'],control_status=s['status'],strongest_rival=s['limit'],scope=s['source'],scope_qualifiers=dict(population=s['sample'],role='registered Round 42 unit'),pursuit='Use the registered comparisons, source-specific calibrations and branches on the Week 11 sheet.',warrant=s['method'],public_wording=note,detail='WEEK11/'+u+'.json',source=dict(file=METHOD,line=lines.index(anchor)+1,anchor=anchor,source_sha256=filehash(ROOT/METHOD)),supersedes=[],superseded_by=[],correction_class=None,theory_tags=[],theory_claims=[],activation=[],by_construction=u.endswith('rehearsal') or card=='CAL4'))
    return result
def replace_section(b,body,start,end):
    previous=b.decode('utf8')
    if start in previous:
        a=previous.index(start);z=previous.index(end,a)+len(end);return (previous[:a]+body+previous[z:]).encode()
    return (previous.rstrip('\r\n')+'\n\n'+body+'\n').encode()
def transform(name,raw,rows):
    header='<!-- Round 42 released units -->';end='<!-- End Round 42 released units -->'
    if name==ST+'CLAIM_LEDGER.json':
        j=json.loads(raw);j['rows']=[r for r in j['rows'] if not r['id'].startswith('S15-W11-')]+rows
        j['at']=max(x['at'] for x in j['rows'] if x.get('at'));j['source_anchors_checked']=len(list(record_views.bindings(j)))
        return (json.dumps(j,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    if name=='results/EVIDENCE_LEDGER.jsonl':
        original=[l for l in raw.decode('utf8').splitlines() if l.strip() and not json.loads(l).get('id','').startswith('S15-W11-')]
        for row in rows:
            original.append(json.dumps(dict(id=row['id'],date=row['at'][:10],question=row['estimand'],data=row['scope'],estimate=row['estimate'],bar=row['warrant'],verdict=row['outcome'],limit=row['strongest_rival'],claims=[],family=row['card']),ensure_ascii=False))
        return ('\n'.join(original)+'\n').encode()
    if name=='FINDINGS.md':
        text='## Round 42 · Week 11\n\n'+ '\n\n'.join('### '+r['id']+'\n\n'+r['estimand']+' '+r['public_wording']+' '+r['strongest_rival']+' [Method and released figures](docs/exchange/r48/'+r['id'][4:]+'.md).' for r in rows)
    elif name==ST+'CLAIMS.md':text='## Round 42 · Week 11\n\n| Evidence | Filed outcome |\n|---|---|\n'+'\n'.join('| ['+r['id']+'](../../docs/exchange/r48/'+r['id'][4:]+'.md) | '+r['outcome']+' |' for r in rows)
    else:
        isdocs=name.startswith('docs/')
        ptr='exchange/WEEK11_RETURN.md' if isdocs else 'docs/exchange/WEEK11_RETURN.md'
        if name=='docs/TOOLS.md':text='## Round 42 operator qualification\n\nAll eight supplied operators passed their native selftests. The two sealed entries passed their invented-data rehearsals. Each source-specific margin still requires its own calibration. [Opening record]('+ptr+').'
        elif name=='SCOREBOARD.md':text='## Round 42 released evidence\n\n[Per-unit reports and current roster]('+ptr+'). Counts and controls are carried on each report. A withheld row adds no direction to the model.'
        else:text='## Current campaign · Round 42\n\nWeek 10 is closed. [Week 11 return and unit roster]('+ptr+'). Spark has returned both empirical calls without a releasable table. Local jobs continue under the Week 11 gear.'
    return replace_section(raw,'\n'.join((header,text,end)),header,end)
NAMES=['FINDINGS.md',ST+'CLAIMS.md',ST+'CLAIM_LEDGER.json','results/EVIDENCE_LEDGER.jsonl','docs/TOOLS.md','SCOREBOARD.md','docs/STATE.md','TODO.md']
def run():
    units,lines=details();rows=evidence_rows(units,lines)
    for n in NAMES:
        p=ROOT/n
        if not p.is_file():continue
        old=p.read_bytes();new=transform(n,old,rows)
        if new!=old:p.write_bytes(new)
    print(len(rows),'Week 11 evidence records indexed')
if __name__=='__main__':run()
