"""Build the first Round 42 return from native evidence, qualified reviews and the publication receipt."""
from pathlib import Path
from datetime import datetime,timezone
import sys,csv
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from runners.drive.cards import week11_gear as g
from runners.stage14.common import read,filehash
from tools.week11_reports import PUBLIC,STATE,RAW,save
from tools import r48_reports as rr
ROWS={
'GEN2':'weights kernel free bands','PSL1':'run peak ends','GEN3':'ugm-kernel ugm-terms','STR2':'bind ewhvs','TRC1':'bind levels needs-row','TRC2':'general','TRS1':'rehearsal research','MNP2':'rehearsal research tus','RGE1':'bind 0057 table-0057 table-0056 0062 0072','ANG1':'bind 0057 feelings 0056','SOC1':'replay grid rules',
'CAL4':'GEN3-ugm TRC1-0057 RGE1-0057 RGE1-0062 RGE1-0072 ANG1-0057 ANG1-0056 MNP2-tus replay TRC1-0056','SEN3':'GEN2-K6 GEN2-K10 GEN2-lobe2 GEN2-lobe4 TRC1-stress TRC1-interactions TRC1-other RGE1-same-day RGE1-upper-half-anger RGE1-respected RGE1-other-connection ANG1-min-cell2 ANG1-other-kind ANG1-first-last-days MNP2-second-episode','HLF3':'each-met-open-verdict','NUL12':'each-met-open-verdict','LAT2':'census cells-0056 cells-0010 remaining-split remaining-closes remaining-cells pooled-setting pooled-closing pooled-trait','SET5S':'0057','WK11T':'closing-table'}
OPEN={
'GEN3-pws-bind':'Source clock, all six scheduled questions and progress field verified. The binding counts usable mood/rate sequences.',
'GEN3-pws-kernel':'Sounding Line. The new binding must quantify comparable progress histories and its own calibration must pass.',
'PSL1 / cleaning-game running and peaked forms':'Sounding Line. Requires the same source binding, qualifying plays and source-matched margins.',
'CAL4 / cleaning-game calibration':'Sounding Line. Requires the real within-play shape and measured signal share from its binding.',
'STR2 / second diary':'Sounding Line and archive. Open Play 0075 has 30 days and conditional stressor-severity ratings. A day without a stressor cannot be assigned a severity. Check eligibility for the registered daily stress measure and calibrate any supported reading.',
'RGE1 / forgiving versus anger':'Sounding Line. Beck 0060 has repeated forgivingness and anger items. Verify the other registered comparison fields on the same occasions. The forgivingness item identifies no specific wrong.',
'MNP2 / independent sample':'Archive. The Rochester release has the three separate scores and independent people. The archive verified provider metadata and export code. Admission needs the pinned eligible files and the terms disposition.',
'KIN1 / friendship':'Curator and provider. Provider registration and acceptance of the retained terms. Coverage of standing and closeness on the same pairs remains unverified.',
'Week 10 lines 2.1, 2.7 and 3.2':'Archive and curator. The Week 10 source and terms requirements stand, including acceptance for the daily stress release on 3.2.',
'SHP5, SAD1b, NKY1b, WWR1 and FAD3':'Archive and provider. The unresolved release, code or source requirements remain those registered in the Week 9 closing record.'}
def reasons(u,row):
    if u=='STR2-ewhvs':return 'Sounding Line. Binding found no separate evening stress item. Closed on this source.'
    if row=='GEN3':return 'Sounding Line. Qualify responder trial-prefix and model adapters on the original UGM1 revision. The kernel requires CAL4-GEN3-ugm for a verdict.'
    if row=='MNP2':return 'Sounding Line. Verify both the seeded one-episode selector and Week 10 cross-fit score adapter. Calibration determines whether a verdict can be read.'
    if row=='RGE1':return 'Sounding Line. The answered-prompt or consecutive-day binding supplies the population, then the corresponding operator adapter must qualify. The 0056 table is descriptive.'
    if row=='ANG1':return 'Sounding Line. Qualify the setting and split-half adapter against the selected activity codes. The requested margins depend on the source-matched simulation.'
    if row=='SOC1':return 'Sounding Line. Qualify the unchanged agent-world replay and the separately registered grid or rule variants.'
    if row=='CAL4':
        if u.endswith('replay'):return 'Sounding Line. Spare slot after waiting primary work. This replay holds no study.'
        if u in ('CAL4-ANG1-0057','CAL4-ANG1-0056'):return 'Sounding Line. The source adapter and invented three-setting fixture passed. The new calibration awaits a measured dispatch with its own immutable runner. No empirical margin is available.'
        if u in ('CAL4-TRC1-0057','CAL4-RGE1-0057'):return 'Sounding Line. The source-shape reader is built and its missing-value fixture passed. The source-specific made world still needs qualification before it can set a verdict margin.'
        if u.endswith('TRC1-0056'):return 'Sounding Line. The LAT2-0056 intake must first file its source shape.'
        return 'Sounding Line. Reproduce the source-specific counts, categories, answer cuts and null-percentile extraction before dispatch.'
    if row=='SEN3':return 'Sounding Line. Qualify the registered sensitivity against the corresponding verified parent and source.'
    if row in ('HLF3','NUL12'):return 'Sounding Line. One unit per met open verdict only. Register each eligible contrast and its fixed sampling or shuffle rule.'
    if row=='LAT2':
        if 'census' in u:return 'Sounding Line. Match the three eligibility rules against every held diary dictionary.'
        return 'Sounding Line. The census and qualifying source bindings determine which operator calls can contribute.'
    if row=='SET5S':return 'Sounding Line. Confirm the unchanged Week 9 shuffle adapter and use a spare slot after other work. Independent 300,000 CPU-second limit.'
    if row=='WK11T':return 'Sounding Line. Due Saturday December 19 at 04:00 UTC, Friday December 18 at 20:00 Pacific.'
    return 'Sounding Line. The source adapter and its native fixture must qualify.'
def render():
    from tools import week11_block as block
    snap=block.snapshot();active=read(STATE/'active.json')['block'];bd=STATE/('block-'+str(active));plan=read(bd/'plan.json')
    lives={}
    for lane in ('local','Spark'):
        f=bd/(lane+'-status.json')
        if f.is_file():lives.update(read(f).get('states',{}))
    first=read(STATE/'SELFTESTS.json');specs={k[4:]:v for k,v in read(rr.SPECS).items() if k.startswith('W11-')};proof=STATE/'PUBLISHED.json'
    pub=read(proof).get('reports',{}) if proof.exists() else {}
    def status(u,row):
        if u in pub and u in specs and filehash(rr.OUT/('W11-'+u+'.md'))==pub[u]:return 'landed','[Filed report](r48/W11-'+u+'.md) · '+specs[u]['verdict']+'.'
        actual={'TRC1-bind':'TRC1-bind-clock2','RGE1-bind':'RGE1-bind-answered-h1'}.get(u,u)
        if u in specs:return 'blocked','Sounding Line. Final study report prepared. Publication or verification pending.'
        d=RAW/actual
        if (d/'COMPLETE.json').exists() or (d/'FAILED.json').exists():return 'blocked','Sounding Line. Native attempt ended. Verify and file the disposition.'
        a=lives.get(actual)
        if a in ('running','starting'):return 'running','Local CPU process has a native start or a current reservation.'
        if a in ('held','orphan'):return 'blocked','Sounding Line. Inspect the recorded admission stop or process owner.'
        review=STATE/'reviews'/(actual+'.json')
        if review.is_file():
            dependencies=[v for v in read(review).get('requires',[]) if not (RAW/v/'COMPLETE.json').exists()]
            if dependencies:return 'blocked','Sounding Line dispatcher. The tested unit waits for '+', '.join(dependencies)+'.'
            filler=next((i['filler'] for i in plan['units'] if i['unit']==actual),False)
            if filler and any(i['lane']=='local' and not i['filler'] and lives.get(i['unit']) not in block.queue.FINAL_STATES for i in plan['units']):return 'blocked','Sounding Line dispatcher. Qualified filler. Listed primary work still takes precedence.'
            return 'runnable','Pinned review and fixture present. The dispatcher starts it when the shared resource floors permit.'
        return 'blocked',reasons(u,row)
    rows=[]
    for family,names in ROWS.items():
        for suffix in names.split():
            u=family+'-'+suffix;state,why=status(u,family);rows.append((family,u,state,why))
    extra=[]
    for name,why in OPEN.items():
        state,reason=status(name,name.split('-')[0]) if name=='GEN3-pws-bind' else ('blocked',why)
        extra.append((name,state,reason))
    rates=round(max(0,snap['nominal_slot_minutes_since_open']-snap['week11_slot_minutes_since_open'])/60,2)
    charge=round(sum(snap['charged_cpu_seconds_by_row'].values()),2)
    working=[k for k,v in lives.items() if v in ('running','starting')];ready=[k for k,v in lives.items() if v=='queued']
    asof=snap['as_of'];h=asof[11:16]
    output=[f'The Week 11 roster has not run dry. The current block has {len(working)} running and {len(ready)} queued as of {asof[:10]} at {h} UTC. Spark has no eligible research retry.','','# Round 42 · first Week 11 return','',
    'Week 11 opened with its own gear on December 10 at 13:09:47 UTC. The shared limit is eight CPU slots and 3,700,000 CPU-seconds. The row limits sum to 2,905,000. MNP2 and TRS1 each have three sealed calls at up to 20,000 CPU-seconds per call. Four calls were used. GPU use and demographic columns are outside this sheet. SET5S may use up to 300,000 CPU-seconds in a spare slot. The [Week 10 closing table](WEEK10_CLOSING_TABLE.md) accounts for 165 reports, 166 settled reservations and the withdrawal of the old CAL1 short-diary simulators.','',
    '| Pinned input | SHA-256 |','|---|---|',f'| [Round 42 sheet](../design/stage-15/week11/SHEET_2026-12-09.md) | `{g.PACKET_SHA256}` |',f'| [Round 42 preflight bundle](../design/stage-15/week11/PREFLIGHT_2026-12-09_SL.zip) | `{g.BUNDLE_SHA256}` |','',
    'The current-sheet line in AGENTS.md reads as follows.','',next(l for l in (ROOT/'AGENTS.md').read_text('utf8').splitlines() if 'Current sheet: Week 11' in l),'',
    '## Operator qualification','',first['lines'][0]+'.','','| Supplied operator | Result |','|---|---|',*['| '+l.split(':')[0]+' | Passed |' for l in first['lines'][1:]],'',
    'CAL4-replay has no new full-table replay return yet. The supplied historical replay table is distinct from this installation’s selftests.','',
    '## What the four bindings found','']
    for u in ('TRC1-bind','RGE1-bind','ANG1-bind','STR2-bind'):
        if u=='TRC1-bind':desc='The original codebook and corrected date binding support nine primary marks and fourteen additional feeling marks. The report tabulates branch coverage, four-answer support and odd/even-day reliability. Helping is a reported act.'
        elif u=='ANG1-bind':desc='The original activity field qualified separately on 0057 and 0056. Both have three common categories. The report gives counts and labels for both candidates.'
        elif u=='STR2-bind':desc='The evening dictionary lists no separate stress rating. The five coded negative items were verified against Thompson’s Table 2. The fit closes on Neubauer Study 2.'
        elif u in specs:desc=specs[u]['basis']+' Exact pair and episode counts appear in the report.'
        else:desc='The literal prompt-number route could not supply a valid pair-count return. An independently fixtured binding uses the previously verified creation and answer timestamps. No missing share is treated as zero. The 0056 connection field is absent.'
        output+=['- **'+u+'**. '+desc+(' [Coverage table](r48/W11-'+u+'.md).' if u in specs else '')]
    output+=['','## Sealed lane','','Both rehearsals passed on invented data. Both original-roster research calls ended with native code 12 and no releasable form. No estimate, interval, count or shuffle rate was released from either research job. No further call in either form is scheduled. These outcomes do not decide a scientific claim.','',
    '## State of every commissioned unit','',f'Snapshot taken at {h} UTC. The report link on each landed line carries the estimate, interval, analytical count, applicable margin and calibration, shuffle count and limit. A completed execution with an outstanding report is shown as blocked on filing. Parameterized rows identify the condition that creates each unit.','',
    '| Row | Unit or rule | State | Evidence, dependency or owner |','|---|---|---|---|']+['| '+' | '.join(x)+' |' for x in rows]+['',
    '## Source-dependent branches','','| Unit | State | Input or owner |','|---|---|---|']+['| '+' | '.join(x)+' |' for x in extra]+['',
    '## Accounting and next wake','',f'{charge:,.2f} CPU-seconds had settled when this snapshot was taken. Four of six sealed calls were charged. Measured idle capacity since the first block was armed was {rates:.2f} nominal slot-hours. This includes qualification time and periods when memory admission protected other workloads. A free nominal slot can still lack enough operating-system commit headroom. Both native dispatchers remain assigned to Gear 2.','',
    'Block completion, the registered six-hour deadline or a genuine interrupt triggers the next inspection. The closing table is due December 19 at 04:00 UTC. The start freeze, drain and final filing are December 21 at 16:00, 18:00 and 19:00 UTC.','',
    '[All released reports and numerical tables](HELD_RESULTS_DIGEST.md) · [Week 11 method index](../../results/phase_2_4_stage_15/WEEK11/METHODS.md)']
    (ROOT/'docs/exchange/WEEK11_RETURN.md').write_text('\n'.join(output)+'\n',encoding='utf8',newline='\n')
    save(PUBLIC/'OPENING.json',dict(as_of=asof,opened=g.OPEN.isoformat(),ceiling=g.CEILING,rows=g.ROW_LIMITS,source_sheet=g.PACKET_SHA256,source_bundle=g.BUNDLE_SHA256,selftests=first['lines'],used_sealed_calls=snap['sealed_calls_used'],available_sealed_calls=snap['sealed_calls_available'],block=active,next_block_deadline=plan['deadline'],settled_cpu_seconds=charge,idle_slot_hours=rates,roster_dry=False,units=[dict(row=f,unit=u,state=st,evidence=ev) for f,u,st,ev in rows],conditional=[dict(unit=u,state=st,evidence=ev) for u,st,ev in extra]))
    print(len(rows),'unit and rule states;',len(extra),'conditional branches;',len(working),'active;',len(ready),'queued')
if __name__=='__main__':render()
