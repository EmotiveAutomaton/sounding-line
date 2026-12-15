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
ROWS['IS27']='rehearsal research'
OPEN={
'GEN3-pws-bind':'Source clock, all six scheduled questions and progress field verified. The binding counts usable mood/rate sequences.',
'GEN3-pws-kernel':'Sounding Line. The native fixture checks variable session lengths, participant resampling and permutations of genuine progress observations. The empirical job follows its source-matched calibration.',
'PSL1 / cleaning-game running and peaked forms':'Sounding Line. The progress clock and eligibility are bound. The next steps are to qualify the within-session running-rate and peak comparisons and apply this game’s margins.',
'CAL4 / cleaning-game calibration':'Sounding Line. Preserve each session length, the mood question’s positions and the contributor shared by repeated sessions. The registered worlds measure recovery at the source’s within-session signal share.',
'STR2 / second diary':'Archive. The Open Play 0075 codebook, Daily rows 29–43, leaves days without a reported event unscored. The Round 42 census has no confirmed second diary with three needs, same-occasion stress and at least twenty days. Resume when a source documents all three.',
'RGE1 / forgiving versus anger':'Sounding Line. Beck 0060 supplies dated anger, sadness and forgivingness ratings and the previously bound loneliness item. Its comparison uses adjacent days. The forgivingness item identifies no specific wrong.',
'MNP2 / independent sample':'Sounding Line. The Rochester OSF v1 export and scoring script are verified. The local comparison uses the three released 2002 scores, one record per person.',
'KIN1 / friendship':'Curator and provider. Provider registration and acceptance of the retained terms. Coverage of standing and closeness on the same pairs remains unverified.',
'Week 10 lines 2.1, 2.7 and 3.2':'For 2.1, diary 0061 lacks a count of people nearby and a rating of willingness to help. For 2.7, MIDUS pairs household income with self-ranked community standing within respondent (wave 2 B1STINC1/B1SE3, wave 3 C1STINC/C1SE3). The [December 13 amendment](../design/stage-15/week11/LINE_2_7_2026-12-13.md) commissioned IS27; its two units are listed above. For 3.2, an admitted second source must link an earlier trait score to daily stressors for the same people. The restricted route also requires the curator’s acceptance of its terms.',
'SHP5, SAD1b, NKY1b, WWR1 and FAD3':'SHP5 awaits the exporter’s missing-value convention for 17 HCP fields. SAD1b and NKY1b await the stored BWR2A response, skip and missing codes. WWR1 and FAD3 await the provider’s rule for repeated platform IDs.'}
def reasons(u,row):
    if u=='STR2-ewhvs':return 'Sounding Line. Awaiting the verified stress-item binding for this diary.'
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
    if u=='LAT2-census':
        crosswalk=STATE/'source-entries/LAT2-field-and-edition-crosswalk-block32.json'
        if crosswalk.is_file():
            review=read(crosswalk)
            return (f"Sounding Line matched {review['dictionary_matches']:,} field and assessment entries to "
                    f"{review['source_dictionary_count']} dictionaries and verified the historical admission receipts "
                    "for five outside-register open diary editions and three sealed MIDUS editions. "
                    "The census still needs the prompt routing and operator eligibility for each diary. "
                    "For 0063 the eleven company labels are documented. Their stored codes, multiple selections and skips remain unresolved.")
    if row=='LAT2' and (STATE/'source-entries/LAT2-known-trait-forms-block31.json').is_file():
        if u=='LAT2-census':
            return ('Sounding Line. The field register covers 35 dictionaries. The five baseline-period feelings in 0010 and '
                    'the activity form in 0056 are bound. Complete the remaining sources and questionnaire routes. '
                    'The archive was asked for the outside-register admission receipts and the encoding of 0063 company choices.')
        if u=='LAT2-cells-0056':
            return ('Sounding Line. Baseline Neuroticism and the activity-form fear, sadness and stress items are bound. '
                    'The source counts and descriptive fit follow the census; a verdict also needs the diary-specific calibration.')
        if u=='LAT2-cells-0010':
            return ('Sounding Line. The baseline score and five first-period feelings are bound. '
                    'The descriptive trait table follows the census. The diary has no need item.')
    if row=='LAT2':
        if u == 'LAT2-census':
            intake = STATE / 'source-entries/LAT2-register-preflight.json'
            if intake.is_file():
                counts = read(intake)['counts']
                return (f"Sounding Line verified {counts['dictionaries']} openESM dictionaries and "
                        f"{counts['registered_fields']:,} entries in the [field register](../../results/phase_2_4_stage_15/WEEK8/ADM3_FIELDS.csv). "
                        "Next, verify which settings and ratings occur together, which traits were measured beforehand, "
                        "and which admitted diaries lie outside that register.")
            return 'Sounding Line. Match the three eligibility rules against each admitted diary.'
        return 'Sounding Line. The census and qualifying source bindings determine which operator calls can contribute.'
    if row=='SET5S':return 'Sounding Line. Confirm the unchanged Week 9 shuffle adapter and use a spare slot after other work. Independent 300,000 CPU-second limit.'
    if row=='WK11T':return 'Sounding Line. Due Saturday December 19 at 04:00 UTC, Friday December 18 at 20:00 Pacific.'
    return 'Sounding Line. The source adapter and its native fixture must qualify.'
def roster_status(asof,working,queued):
    from datetime import datetime,timezone
    marker=STATE/'ROSTER_DRY.json'
    if working or queued:
        return False,None,f'The Week 11 roster has not run dry. The current block has {len(working)} running and {len(queued)} queued as of {asof[:10]} at {asof[11:16]} UTC.'
    if not marker.is_file():
        return False,None,f'The block is empty as of {asof[:10]} at {asof[11:16]} UTC. Section 5 requires checking the remaining builds, source arrivals, census, second sources and rehearsals before declaring the roster dry.'
    r=read(marker)
    phases=('section_3','arrivals','lattice','undecided_second_sources','waiting_rehearsals')
    if r.get('campaign')!=g.CAMPAIGN or not all(r.get('evidence',{}).get(k) for k in phases):raise ValueError('Roster exhaustion has no complete section 5 review')
    for k in phases:
        entry=r['evidence'][k];path=(ROOT/entry['path']).resolve()
        if not path.is_relative_to(ROOT) or filehash(path)!=entry['sha256']:raise ValueError('Roster exhaustion evidence differs for '+k)
    when=datetime.fromisoformat(r['last_runnable_finished']).astimezone(timezone.utc)
    if when<g.OPEN or when>datetime.fromisoformat(asof):raise ValueError('Invalid hour for roster exhaustion')
    return True,when.isoformat(),f'The Week 11 roster ran dry on {when:%Y-%m-%d} at {when:%H:%M} UTC. All five steps of the dry-roster review are recorded.'

def render():
    from tools import week11_block as block
    snap=block.snapshot();active=read(STATE/'active.json')['block'];bd=STATE/('block-'+str(active));plan=read(bd/'plan.json')
    lives={i['unit']:i['state'] for i in snap['blocks'][str(active)]['units']}
    first=read(STATE/'SELFTESTS.json');specs={k[4:]:v for k,v in read(rr.SPECS).items() if k.startswith('W11-')};proof=STATE/'PUBLISHED.json'
    pub=read(proof).get('reports',{}) if proof.exists() else {}
    census_file=PUBLIC/'LAT2-census.json'
    census_units=[v['unit'] for v in read(census_file)['aggregate']['source_order']] if census_file.exists() and 'LAT2-census' in pub else []
    def status(u,row):
        if u in pub and u in specs and filehash(rr.OUT/('W11-'+u+'.md'))==pub[u]:return 'landed','[Filed report](r48/W11-'+u+'.md) · '+specs[u]['verdict']+'.'
        if u == 'STR2-ewhvs' and 'STR2-bind' in pub:
            report = rr.OUT/'W11-STR2-bind.md'
            if filehash(report) == pub['STR2-bind'] and read(PUBLIC/'STR2-bind.json')['aggregate']['admitted_stress_items'] == 0:
                return 'landed','Closed by the [source check](r48/W11-STR2-bind.md). The diary had no separate evening stress item. No fit ran. The second-diary branch remains open.'
        if census_units and u.startswith('LAT2-remaining-'):
            branch=u.rsplit('-',1)[-1]
            children=[n for n in census_units if n.startswith('LAT2-'+branch+'-')]
            if not children:
                return 'landed','[Source census](r48/W11-LAT2-census.md). No additional diary bound this comparison.'
            if all(n in pub for n in children):
                return 'landed',f'All {len(children)} census-named comparisons are filed on their individual lines below.'
        if census_units and u.startswith('LAT2-pooled-') and not (STATE/'reviews'/(u+'.json')).exists():
            return 'blocked','Sounding Line. Assemble the end-of-lattice table from the filed primary and LAT2 reports. The final trait interpretation also requires the 0056 calibration.'
        actual={'TRC1-bind':'TRC1-bind-clock2','RGE1-bind':'RGE1-bind-answered-h1'}.get(u,u)
        if u=='SET5S-0057':
            for attempt in ('SET5S-0057-resume2','SET5S-0057-resume1'):
                if (STATE/'reviews'/(attempt+'.json')).is_file():
                    actual=attempt
                    break
        if u in specs:return 'blocked','Sounding Line. [Local report and table](r48/W11-'+u+'.md) prepared. Publication and remote verification are pending.'
        d=RAW/actual
        if u in ('RGE1-0062','RGE1-0072') and (d/'COMPLETE.json').is_file() and 'CAL4-'+u not in specs:
            return 'blocked','Sounding Line. The measured daily fit is complete. Its source-sized calibration '+('CAL4-'+u)+' precedes numerical filing.'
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
            if actual not in {i['unit'] for i in plan['units']}:
                successor=bd/'first-successor.json'
                if successor.is_file():
                    first=read(successor)
                    if first['item']['unit']==actual and first['item']['review_sha256']==filehash(review):
                        return 'runnable','Sounding Line. First local study registered for the next block handoff. Its source, constructed checks and workstation route are qualified.'
                return 'runnable','Sounding Line. Source and fixture are qualified for the next block.'
            return 'runnable','Pinned review and fixture present. The dispatcher starts it when the shared resource floors permit.'
        return 'blocked',reasons(u,row)
    rows=[]
    for family,names in ROWS.items():
        units=[family+'-'+suffix for suffix in names.split()]
        if family=='LAT2':
            units=list(dict.fromkeys(units+census_units))
        if family in ('HLF3','NUL12'):
            reviewed=sorted(p.stem for p in (STATE/'reviews').glob(family+'-*.json'))
            if reviewed:
                units=reviewed
        for u in units:
            state,why=status(u,family);rows.append((family,u,state,why))
    extra=[]
    measured={'GEN3-pws-bind':'GEN3-pws-bind','GEN3-pws-kernel':'GEN3-pws-kernel','CAL4 / cleaning-game calibration':'CAL4-GEN3-pws',
              'RGE1 / forgiving versus anger':'RGE1-forgiving-0060','MNP2 / independent sample':'MNP2-rochester',
              'PSL1 / cleaning-game running and peaked forms':'PSL1-pws-pairs'}
    for name,why in OPEN.items():
        if name in measured:
            actual=measured[name]
            state,reason=status(actual,actual.split('-')[0])
            if actual=='PSL1-pws-pairs' and state=='runnable' and (STATE/'start-holds'/actual).is_file():
                state,reason='blocked','The workstation fixture passed. The next block needs explicit authorization to start this study.'
            if state=='blocked' and not (STATE/'reviews'/(actual+'.json')).is_file():
                reason=why
        else:
            state,reason='blocked',why
        extra.append((name,state,reason))
    rates=round(max(0,snap['nominal_slot_minutes_since_open']-snap['week11_slot_minutes_since_open'])/60,2)
    charge=round(sum(snap['charged_cpu_seconds_by_row'].values()),2)
    working=[k for k,v in lives.items() if v in ('running','starting')];ready=[k for k,v in lives.items() if v=='queued']
    asof=snap['as_of'];h=asof[11:16]
    dry,dry_at,first_line=roster_status(asof,working,ready)
    if working and not ready and all(i['filler'] for i in plan['units']):
        markers = sorted(STATE.glob('block-*/done-record.json'), key=lambda path: int(path.parent.name.split('-')[-1]), reverse=True)
        last = next((read(path) for path in markers if int(path.parent.name.split('-')[-1]) < active), None)
        if last and last.get('states'):
            ended = datetime.fromisoformat(last['at'])
            first_line = (f'The last listed block finished on {ended:%Y-%m-%d} at {ended:%H:%M} UTC. '
                          f'The ready list is empty. The workstation continues {", ".join(working)} in a spare slot.')
    from tools import codex_watch as watcher
    local_gear = 1 if (STATE/'LOCAL_GEAR1.json').is_file() else 2
    watch_plan=watcher.status().get('wake_plan') or {}
    wake_at=datetime.fromtimestamp(watch_plan['due'],timezone.utc).isoformat() if watch_plan.get('due') else None
    output=[first_line+' Spark has no eligible research retry.','',f'# Round 42 · Week 11 return, Block {active}','',
    'Week 11 opened with its own gear on December 10 at 13:09:47 UTC. The shared limit is eight CPU slots and 3,700,000 CPU-seconds. The row limits sum to 2,905,000. MNP2 and TRS1 each have three sealed calls at up to 20,000 CPU-seconds per call. Four calls were used. GPU use and demographic columns are outside this sheet. SET5S may use up to 300,000 CPU-seconds in a spare slot. The [Week 10 closing table](WEEK10_CLOSING_TABLE.md) accounts for 165 reports, 166 settled reservations and the withdrawal of the old CAL1 short-diary simulators.','',
    '| Pinned input | SHA-256 |','|---|---|',f'| [Round 42 sheet](../design/stage-15/week11/SHEET_2026-12-09.md) | `{g.PACKET_SHA256}` |',f'| [Round 42 preflight bundle](../design/stage-15/week11/PREFLIGHT_2026-12-09_SL.zip) | `{g.BUNDLE_SHA256}` |','',
    'The current-sheet line in AGENTS.md reads as follows.','',next(l for l in (ROOT/'AGENTS.md').read_text('utf8').splitlines() if 'Current sheet: Week 11' in l),'',
    '## Operator qualification','',first['lines'][0]+'.','','| Supplied operator | Result |','|---|---|',*['| '+l.split(':')[0]+' | Passed |' for l in first['lines'][1:]],'',
    ('The [workstation replay](r48/W11-CAL4-replay.md) records the comparison for every table.' if 'CAL4-replay' in specs
     else 'The full-table replay is registered for a spare slot. The supplied historical replay table is distinct from this installation’s selftests.'),'',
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
    '## Accounting and next wake','',f'{charge:,.2f} CPU-seconds had settled when this snapshot was taken. {snap["sealed_calls_used"]} of {snap["sealed_calls_used"]+snap["sealed_calls_available"]} sealed calls were charged. Measured idle capacity since the first block was armed was {rates:.2f} nominal slot-hours. This includes qualification time and periods when memory admission protected other workloads. A free nominal slot can still lack enough operating-system commit headroom. The workstation is in Gear {local_gear}. Spark remains in Gear 2.','',
    f'The next owner deadline is {wake_at[:16].replace("T"," ")+ " UTC" if wake_at else "under inspection"}. Block completion or a genuine interrupt triggers an earlier inspection. The closing table is due December 19 at 04:00 UTC. The start freeze, drain and final filing are December 21 at 16:00, 18:00 and 19:00 UTC.','',
    '[All released reports and numerical tables](HELD_RESULTS_DIGEST.md) · [Week 11 method index](../../results/phase_2_4_stage_15/WEEK11/METHODS.md)']
    if (PUBLIC/'BLOCK_13_RECONCILIATION.md').is_file():
        output+=['','[Block 13 receipt and report reconciliation](../../results/phase_2_4_stage_15/WEEK11/BLOCK_13_RECONCILIATION.md) · [Current machine-readable roster](../../results/phase_2_4_stage_15/WEEK11/CURRENT.json)']
    if (PUBLIC/'BLOCK_14_15_RECONCILIATION.md').is_file():
        output+=['', '[Block 14 and 15 reports, measured costs and receipt reconciliation](../../results/phase_2_4_stage_15/WEEK11/BLOCK_14_15_RECONCILIATION.md)']
    if (PUBLIC/'BLOCK_16_20_RECONCILIATION.md').is_file():
        output+=['', '[Blocks 16–20 reports, measured costs and verified receipts](../../results/phase_2_4_stage_15/WEEK11/BLOCK_16_20_RECONCILIATION.md)']
    (ROOT/'docs/exchange/WEEK11_RETURN.md').write_text('\n'.join(output)+'\n',encoding='utf8',newline='\n')
    state_file = 'OPENING.json' if not (PUBLIC/'OPENING.json').exists() else 'CURRENT.json'
    save(PUBLIC/state_file,dict(as_of=asof,opened=g.OPEN.isoformat(),ceiling=g.CEILING,rows=g.ROW_LIMITS,source_sheet=g.PACKET_SHA256,source_bundle=g.BUNDLE_SHA256,selftests=first['lines'],used_sealed_calls=snap['sealed_calls_used'],available_sealed_calls=snap['sealed_calls_available'],block=active,host_gears={'workstation':local_gear,'Spark':2},next_block_deadline=plan['deadline'],next_owner_deadline=wake_at,settled_cpu_seconds=charge,idle_slot_hours=rates,roster_dry=dry,roster_dry_at=dry_at,units=[dict(row=f,unit=u,state=st,evidence=ev) for f,u,st,ev in rows],conditional=[dict(unit=u,state=st,evidence=ev) for u,st,ev in extra]))
    if 'named_filler' in plan or (STATE/'reviews/T20-qualify.json').is_file():
        from tools.week11_topup_return import overlay
        path=ROOT/'docs/exchange/WEEK11_RETURN.md'
        body,roster=overlay(asof,plan,read(PUBLIC/state_file),pub,path.read_text(encoding='utf8'))
        rehearsal = 'STR2-second-diary-rehearsal-ledger2'
        if rehearsal in pub and filehash(rr.OUT/('W11-'+rehearsal+'.md')) == pub[rehearsal]:
            body = body.replace('## Unit roster', 'The second-diary stress comparison passed its two invented-file checks. The human comparison awaits a diary with stress and at least three needs measured together across twenty or more days. This rehearsal is outside the main-roster count. [Rehearsal report](r48/W11-'+rehearsal+'.md).\n\n## Unit roster', 1)
        meter_followup = 'T92-meter-length-only'
        if meter_followup in pub and filehash(rr.OUT/('W11-'+meter_followup+'.md')) == pub[meter_followup]:
            body = body.replace('## Unit roster', 'The [length-only T92 follow-up](r48/W11-'+meter_followup+'.md) is filed separately from the 295 commissioned units.\n\n## Unit roster', 1)
        path.write_text(body,encoding='utf8',newline='\n')
        save(PUBLIC/state_file,roster)
    print(len(rows),'unit and rule states;',len(extra),'conditional branches;',len(working),'active;',len(ready),'queued')
if __name__=='__main__':render()
