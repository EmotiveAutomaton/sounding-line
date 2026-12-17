"""Index Round 42 released units while keeping their study reports and source receipts authoritative."""
from pathlib import Path
import csv,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from runners.stage14.common import read,filehash
from tools import r48_reports as rr,record_views
from tools.week11_reports import PUBLIC,save
from runners.drive.cards.week11_topup_gear import TOPUP_CARDS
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
        method=s['method'].replace(f']({k}-fields.md)',f'](../../../docs/exchange/r48/{k}-fields.md)')
        lines+=['### S15-'+k,'',s['question']+' '+s['basis'],'',method+' '+s['limit'], '',f'[Report and table](../../../docs/exchange/r48/{k}.md) · [Dated return]({k[4:]}.json)','']
    p=ROOT/METHOD;p.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    # Registrations may contain multiline preflight transcripts. Bind source
    # references to physical Markdown lines in the actual generated file.
    return units,p.read_text(encoding='utf8').splitlines()
def evidence_rows(units,lines):
    result=[]
    for k,s,r,h in units:
        u=k[4:];card=u.split('-')[0];cid='S15-'+k;mean=h['estimate'] if h else None;band=[float(h['lower']),float(h['upper'])] if h and h['lower'] else None
        note=s['basis']+(' '+h['quantity']+' = '+str(mean)+(' ['+h['lower']+', '+h['upper']+']' if band else '')+'.' if h else '')
        anchor='### '+cid
        result.append(dict(id=cid,at=r['completed'],card=card,record_kind='run',estimand=s['question'],estimate=note,outcome=s['verdict'],control_status=s['status'],strongest_rival=s['limit'],scope=s['source'],scope_qualifiers=dict(population=s['sample'],role='registered Round 42 unit'),pursuit='Use the registered comparisons, source-specific calibrations and branches on the Week 11 sheet.',warrant=s['method'],public_wording=note,detail='WEEK11/'+u+'.json',source=dict(file=METHOD,line=lines.index(anchor)+1,anchor=anchor,source_sha256=filehash(ROOT/METHOD)),supersedes=[],superseded_by=[],correction_class=None,theory_tags=[],theory_claims=[],activation=[],by_construction=u.endswith('rehearsal') or card=='CAL4'))
    for row in result:
        unit=row['id'].removeprefix('S15-W11-')
        from runners.drive.cards.week11_ij import UNITS
        if unit in ('AQ7-extra-nulls','AQ13-extra-nulls'):
            row['scope_qualifiers']['role']='Exploratory follow-up to AQ14, simulated controls only'
            row['by_construction']=True
            row['pursuit']='Use fresh simulations to check the fixed cutoffs. Keep the original AQ14 tally unchanged.'
            row['theory_tags']=['Round 44 '+row['card']]
        if unit in UNITS:
            row['scope_qualifiers']['role']='December 16 sheet, amendments IJ to IM'
            row['by_construction']='-cal' in unit
            row['pursuit']='Read alongside the matching calibration and the AQ14 tally. Preserve the limits on retrospective direction selection.'
            row['record_kind']='claim' if unit in ('AQ13-anger-0056','AQ13-cross-0056','AQ10-company-0057','AQ7-even','AQ12-rank-0062') and row['outcome']!='closed by support' else 'run'
            row['theory_tags']=['Round 44 '+row['card']]
        if unit in {f'AQ{number}-bind' for number in (11,8,10,4,12,7,5)}:
            row['scope_qualifiers']['role']='Round 44 amendment IH, source binding only'
            row['warrant']=row['warrant'].split(' See the [field inventory]',1)[0]
            row['pursuit']='Await the later comparison sheet. No outcome comparison is registered here.'
        if unit.startswith(('AQ2-', 'AQ3-')):
            row['scope_qualifiers']['role']='Exploratory follow-up' if '-extra-' in unit else 'December 16 interrupt'
            row['pursuit']='Compare earlier and later reports while preserving the direction and the original pairing.'
            row['record_kind']='texture'
        if unit.startswith('U'):
            row['scope_qualifiers']['role']='registered Round 44 unit'
            row['by_construction']=unit=='U10-qualify' or '-cal' in unit or unit.endswith('-build')
            if unit.startswith(('U11-','U31-','U21-','U13-')) and row['outcome'] in ('met','missed','could not say'):
                row['record_kind']='claim'
                row['theory_tags']=['Round 44 '+row['card']]
            if '<details>' in row['warrant']:
                row['warrant']=row['warrant'].split('<details>',1)[0].rstrip()
            if '~~~text' in row['warrant']:
                row['warrant']=row['warrant'].split('~~~text',1)[0].rstrip()
        if unit.startswith('STR2-second-diary-rehearsal'):
            row['by_construction'] = True
        if row['card'] in TOPUP_CARDS:
            row['scope_qualifiers']['role']='registered Round 43 unit'
            row['by_construction']=row['card']=='T20' or '-cal' in unit
            if unit in ('T21-0056','T21-0057','T42-0057','T31-stress','T31-care-child','T31-care-adult') or unit.startswith(('T23-drift-', 'T91-rank-')):
                row['record_kind']='claim'
                row['theory_tags']=['Round 43 '+row['card']]
        if row['card']=='SOC1':
            row['by_construction']=True
        if unit == 'T92-meter-length-only':
            row['record_kind'] = 'texture'
            row['scope_qualifiers']['role'] = 'exploratory paired comparison on the original pilot roster'
        rollup=unit_rollup(unit)
        if rollup:
            row['theory_claims']=[rollup[0]] if rollup[0] else []
            row['curator_rollup']=dict(outcome_class=rollup[1],result=rollup[2],
                next_obligation=rollup[3],public_claim=rollup[4],curator_decision='No')
    return result


def unit_rollup(unit):
    if unit in {f'AQ{number}-bind' for number in (11,8,10,4,12,7,5)}:
        return (None,'Infrastructure','The source inventory records coverage and available fields.',
                'Wait for the registered comparison before reading outcomes.','unchanged')
    if unit.startswith(('AQ2-', 'AQ3-')):
        if unit.endswith('-bind'):
            return (None,'Infrastructure','The source check fixes the eligible pairs and people.',
                    'Keep the direction-specific samples separate.','unchanged')
        return (None,'Narrows','The comparison describes the observed reports.',
                'Retain the reverse-time estimate beside the forward one.','descriptive only')
    if unit=='UNUL-W9-SET2-phone-recovered-FM':
        return (None,'Narrows','The gain for returning players remains inconclusive.',
                'Keep the frequent-player subset separate from the primary comparison.','unchanged')
    if unit.startswith('T91-rank-'):
        return (None,'Narrows','More than two patterns recurred in held-out diary respondents.',
                'Carry the measured feature and feeling loadings. The comparison leaves the underlying needs and possible nonlinear readouts open.',
                'scoped to the tested feature and feeling ratings')
    if unit.startswith('T91-cal-'):
        return (None,'Infrastructure','The rank test recovered the largest planted third pattern reliably.',
                'Use the margin and recovery counts for this diary when reading its rank test.','calibration only')
    if unit=='T91-cond-0057':
        return (None,'Narrows','Interaction features added predictive information after accounting for the two sliders.',
                'Keep this as a description because a noisy slider can produce a gain with just two dimensions.','descriptive')
    if unit=='PSL1-pws-pairs':
        return ('G237','Narrows','Adding earlier average cleaning pace worsened mood prediction in held-out sessions on both models. The distance from that average remained inconclusive.',
                'Keep the player intervals and distinguish the phone-game reference gain from the cleaning-game lag calibration.','unchanged')
    if unit in ('HLF3-GEN2-K6-shorter-memory','NUL12-GEN2-K6-shorter-memory'):
        return ('G237','Narrows','The control tests the shorter memory found in the six-lag prediction-error fit on the phone game.',
                'Read it with the original eight-lag result and distinguish the participant halves from the within-play shuffle.','unchanged')
    if unit=='MNP2-rochester':
        return ('G313','Narrows','At the 2002 Rochester wave, generativity and purpose tracked one another more closely in the lowest third of mastery.',
                'Keep the rank contrast, the raw lifts, and their source-specific limits with this cohort.','unchanged')
    if unit.startswith('CAL4-'):
        family=unit.split('-')[1]
        groups={'TRC1':'G285','ANG1':'G309','RGE1':'G309','MNP2':'G313'}
        if family in groups:
            return (groups[family],'Infrastructure','The simulation quantifies the detection limit at the source’s own shape.',
                    'Apply the calibrated margin, null pass rate and smallest-plant recovery to this source.','unchanged')
    if unit in ('TRC1-levels','TRC1-needs-row','TRC2-general'):
        return ('G285','Narrows','This diary supplies descriptive trait associations and leaves personal need weights unresolved.',
                'Keep each comparison with its source-matched calibration and report Agreeableness separately.','unchanged')
    if unit.startswith('SEN3-TRC1-'):
        return ('G285','Narrows','Changing the stress measure or the prompt population left the proposed ranking of trait associations unresolved.',
                'Read the observed and reliability-corrected estimates with their prompt coverage, shared items and shuffle checks.','unchanged')
    if unit=='SEN3-MNP2-second-episode':
        return ('G313','Narrows','The second draw checks sensitivity to the choice of a time-use episode in the same respondents.',
                'Read each rank comparison with its calibrated sensitivity and empirical shuffles.','unchanged')
    if unit=='MNP2-tus':
        return ('G313','Narrows','The rank contrast clears overlapping bands in the same time-use sample.',
                'Keep the shuffle and top-heavy response results beside the rank contrast.','unchanged')
    if unit in ('ANG1-0057','ANG1-0056'):
        return ('G309','Narrows','The dominant-setting criterion missed at its calibrated threshold.',
                'Compare the registered feelings and report whether the person-side shuffle was informative.','newly licensed for reported anger by activity')
    if unit=='ANG1-feelings':
        return ('G309','Narrows','The share attributable to activity was larger for anger than sadness in this interaction diary.',
                'Keep the estimate with its paired person interval and observed-scale limitation.','unchanged')
    if unit.startswith('SEN3-ANG1-'):
        return ('G309','Narrows','The sensitivity study changed one assumption about how occasions or settings were grouped.',
                'Read this comparison at the original margins and keep its within-person shuffle count beside it.','unchanged')
    if unit=='GEN3-ugm-kernel':
        return ('G237','Narrows','The primary actual-offer stream missed the registered older-event reversal.',
                'Keep the expectation-adjusted companion separate from the primary result.','newly licensed for computer offers in this responder sample')
    if unit=='GEN3-ugm-terms':
        return ('G237','Infrastructure','A single play per responder leaves the registered paired comparison void.',
                'Keep the gain and weights unestimated on these records.','unchanged')
    if unit.startswith('SEN3-GEN2-'):
        return ('G237','Narrows','The sensitivity comparison isolates one change to the memory window on the original game.',
                'Retain the primary memory window and identify the changed setting in its report.','unchanged')
    if unit in ('RGE1-table-0056','RGE1-table-0057'):
        return ('G309','Narrows','The two sets of descriptive matrices compare reported feelings across adjacent interactions.',
                'Keep the partial 0056 table separate from the 0057 table with connection.','unchanged')
    if unit=='RGE1-forgiving-0060':
        return ('G309','Narrows','The daily estimates concern self-reported forgivingness and anger. The diary does not tie either rating to redress for a particular wrong.',
                'Keep complete-pair support and the loneliness coding with the descriptive estimates.','unchanged')
    if unit in ('RGE1-0057','RGE1-0062','RGE1-0072'):
        return ('G309','Narrows','The source-sized simulation leaves the specificity and carry comparisons descriptive.',
                'Read each contrast at the margin and recovery rate for its own source.','unchanged')
def replace_section(b,body,start,end):
    previous=b.decode('utf8')
    if start in previous:
        a=previous.index(start);z=previous.index(end,a)+len(end);return (previous[:a]+body+previous[z:]).encode()
    return (previous.rstrip('\r\n')+'\n\n'+body+'\n').encode()
def transform(name,raw,rows):
    header='<!-- Round 42 released units -->';end='<!-- End Round 42 released units -->'
    if name==ST+'CLAIM_LEDGER.json':
        j=json.loads(raw);j['rows']=[r for r in j['rows'] if not r['id'].startswith('S15-W11-')]+rows
        from tools.week8_filing import rebind
        refs=list(record_views.bindings(j))
        rebind({'refs':[ref for ref in refs if ref['file']=='FINDINGS.md']})
        j['at']=max(x['at'] for x in j['rows'] if x.get('at'));j['source_anchors_checked']=len(refs)
        return (json.dumps(j,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    if name=='results/EVIDENCE_LEDGER.jsonl':
        original=[l for l in raw.decode('utf8').splitlines() if l.strip() and not json.loads(l).get('id','').startswith('S15-W11-')]
        for row in rows:
            original.append(json.dumps(dict(id=row['id'],date=row['at'][:10],question=row['estimand'],data=row['scope'],estimate=row['estimate'],bar=row['warrant'],verdict=row['outcome'],limit=row['strongest_rival'],claims=row['theory_claims'],family=row['card']),ensure_ascii=False))
        return ('\n'.join(original)+'\n').encode()
    if name=='FINDINGS.md':
        entries=[]
        for r in rows:
            body=r['estimand']+'\n\n**Method.** '+r['warrant']+'\n\n'+r['public_wording']+' '+r['strongest_rival']
            if r['card'] in ('AQ2','AQ3'):
                with (rr.OUT/(r['id'][4:]+'.csv')).open(encoding='utf8',newline='') as f:
                    selected=list(csv.DictReader(f))[:4]
                body+='\n\nSelected quantities from the linked full table. Brackets show the interval when available.\n\n| Quantity | Estimate | Size |\n|---|---:|---:|'
                for x in selected:
                    body+=f"\n| {x['quantity']} | {rr.effect(x)} | {x['size']} {x['unit']} |"
            if r['id']=='S15-W11-UNUL-W9-SET2-phone-recovered-FM':
                panel=read(PUBLIC/(r['id'][8:]+'.json'))['aggregate']['cells']
                fits={c['name']:c for c in panel}
                body+='\n\nThe surprise-only model matches the simulation. Positive gain means less error on withheld ratings. The repeat and frequent groups overlap.\n\n'
                body+='| Players | People | Gain [95% interval] | Simulated margin | Reading |\n|---|---:|---:|---:|---|'
                for key,label in [('repeat','Returning'),('four_or_more','At least four plays'),('heldout_first','First play')]:
                    c=fits[key+'_surprise']
                    lo,hi=c['interval']
                    body+=f"\n| {label} | {c['people']:,} | {c['estimate']:.3f} [{lo:.3f}, {hi:.3f}] | {c['margin']:.6f} | {c['reading']} |"
            if r['id']=='S15-W11-PSL1-pws-pairs':
                with (rr.OUT/'W11-PSL1-pws-pairs.csv').open(encoding='utf8',newline='') as f:
                    gains=[x for x in csv.DictReader(f) if x['quantity'].endswith(' / held-out gain')]
                assert len(gains)==4
                body+='\n\nChange in held-out mood prediction across 327 players, 925 sessions and 3,748 ratings. Intervals resample players.\n\n| Added term | Base model | Skill change [95% interval] |\n|---|---|---:|'
                for x in gains:
                    term,comparison,_=x['quantity'].split(' / ')
                    basis='Four lags and a tail, slope and bend' if comparison.startswith('fsb') else 'Level, slope and bend'
                    label='Earlier average pace' if term=='run' else 'Distance from earlier average pace'
                    body+=f"\n| {label} | {basis} | {float(x['estimate']):.4f} [{float(x['lower']):.4f}, {float(x['upper']):.4f}] |"
            if v:=r.get('curator_rollup'):
                group=', '.join(r['theory_claims']) or 'Interaction features and feelings'
                body+='\n\n'+group+' · '+v['outcome_class']+'. '+v['result']+' '+v['next_obligation']+' Public claim '+v['public_claim']+'. No curator decision is needed.'
            entries.append('### '+r['id']+'\n\n'+body+' [Method and released figures](docs/exchange/r48/'+r['id'][4:]+'.md).')
        text='## Round 42 · Week 11\n\n'+'\n\n'.join(entries)
    elif name==ST+'CLAIMS.md':text='## Round 42 · Week 11\n\n| Evidence | Filed outcome |\n|---|---|\n'+'\n'.join('| ['+r['id']+'](../../docs/exchange/r48/'+r['id'][4:]+'.md) | '+r['outcome']+' |' for r in rows)
    else:
        isdocs=name.startswith('docs/')
        ptr='exchange/WEEK11_RETURN.md' if isdocs else 'docs/exchange/WEEK11_RETURN.md'
        if name=='docs/TOOLS.md':
            text='## Round 42 operator qualification\n\nAll eight supplied operators passed their native selftests. The two sealed entries passed their invented-data rehearsals. Each source-specific margin still requires its own calibration. [Opening record]('+ptr+').'
            filed={r['id'] for r in rows}
            if 'S15-W11-SET5S-0057' in filed:
                text+=' On diary 0057 the four usual-level decisions recurred in all 200 within-person shuffles. The control preserves personal feeling distributions and cannot establish timing-specific need weights. [Shuffle report](exchange/r48/W11-SET5S-0057.md).'
            if 'S15-W11-SOC1-replay' in filed:
                text+='\n\nTwo native runs of the social model reproduced all 80 supplied rows after normalizing line endings. [Replay and comparison](exchange/r48/W11-SOC1-replay.md).'
            if 'S15-W11-SOC1-grid' in filed:
                text+=' The extended grid covers 92 conditions, including 12- and 96-agent groups and the 24-agent zero-spread check. The ranges describe variation across invented worlds. [Population grid](exchange/r48/W11-SOC1-grid.md).'
            if 'S15-W11-SOC1-rules' in filed:
                text+=' The four single-rule changes use the original 80 model conditions and matched random seeds. The report lists which comparisons reversed. [Social-world rule comparisons](exchange/r48/W11-SOC1-rules.md).'
            if 'S15-W11-CAL4-replay' in filed:
                text+=' The full bundle replay records each table’s agreement with its reference. [Workstation replay](exchange/r48/W11-CAL4-replay.md).'
        elif name=='SCOREBOARD.md':text='## Round 42 released evidence\n\n[Per-unit reports and current roster]('+ptr+'). Counts and controls are carried on each report. A withheld row adds no direction to the model.'
        else:text='## Current campaign · Round 42\n\nWeek 10 is closed. [Week 11 return and unit roster]('+ptr+'). Spark has returned both empirical calls without a releasable table. Local jobs continue under the Week 11 gear.'
    if name in ('TODO.md','docs/STATE.md') and any(r['id']=='S15-W11-SET5S-0057' for r in rows):
        text+=' The 200-shuffle diary control is complete. [Result]('+('exchange/' if isdocs else 'docs/exchange/')+'r48/W11-SET5S-0057.md).'
    if any(r['scope_qualifiers']['role']=='registered Round 43 unit' for r in rows):
        if name=='docs/TOOLS.md':
            text+='\n\nRound 43 adds four calibrated operators. The carried model comparison also passed its selftest. All four simulator tables reproduced their reference values. [Five selftests and replay](exchange/r48/W11-T20-qualify.md).'
            if {'S15-W11-T91-cal-0057','S15-W11-T91-cal-0056'}<=filed:
                text+='\n\nThe rank test recovered a planted third pattern of size 0.4 in 11 of 12 simulated diaries shaped like 0057 and 10 of 12 shaped like 0056. At size 0.2 it recovered 6 and 4 of 12 respectively. [0057 calibration](exchange/r48/W11-T91-cal-0057.md) · [0056 calibration](exchange/r48/W11-T91-cal-0056.md).'
        elif name in ('TODO.md','docs/STATE.md') and any(r['id']=='S15-W11-T91-rank-0056' for r in rows):
            text=text.replace('Round 42','Rounds 42–43')+'\n\nThe two diary rank tests, their source-sized calibrations and the descriptive slider comparison are filed. Continue the older-study audits in sheet order. The blind revision meter opens when the workstation reader returns its keyed scores. [Diary comparison](%s).' % ('theory/README.md#round-43--can-two-dimensions-account-for-interaction-feelings' if isdocs else 'docs/theory/README.md#round-43--can-two-dimensions-account-for-interaction-feelings')
        else:
            text=text.replace('Round 42 · Week 11','Rounds 42–43 · Week 11').replace('Current campaign · Round 42','Current campaign · Rounds 42–43').replace('Round 42 released evidence','Rounds 42–43 released evidence')
    if name in ('docs/STATE.md', 'TODO.md') and any(r['id'] == 'S15-W11-T92-meter' for r in rows):
        prefix = 'exchange/' if isdocs else 'docs/exchange/'
        text = text.replace('The blind revision meter opens when the workstation reader returns its keyed scores.',
                            'The [revision purpose meter]('+prefix+'r48/W11-T92-meter.md) is filed.')
    section='\n'.join((header,text,end))
    # Keep later dated updates above the earlier generated section.
    return replace_section(raw,section,header,end)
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
