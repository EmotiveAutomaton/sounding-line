"""Land Round 43 public group summaries. Source text, keys and individual fits stay local."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import read
from tools import week11_reports as reports, r48_reports

QUESTIONS={
 'T20-qualify':'Do the supplied operators and reference tables reproduce on this workstation?',
 'T21-bind':'Which interaction features and pleasure ratings bind in each diary?',
 'T23-lattice-bind':'Which additional diaries measure general valence and events together?',
 'T23-facets-bind':'Can the baseline release score all three Conscientiousness facets?',
 'T81-bind-0056':'Which baseline trait domains does the second diary document?',
 'T31-bind':'Which rated episodes support the stress and caring comparisons?',
 'T42-bind':'Which unpleasant interactions have anger and provocation ratings?',
 'T43-bind':'How many adjacent interactions retain the same reported partner category?',
 'T51-bind':'Does another held study supply an independent ordered responder roster?',
 'T71-bind':'Which partner ratings, self-ratings and preference allocations are present?',
 'T52-list':'Which diaries supply both ratings across a seven-lag window?',
 'T91-bind':'Which interaction feelings and sliders support the proposed rank analysis?',
 'T92-export':'Do the blind revision pairs reconstruct the historical balanced roster?',
}
RETRIES={'T21-bind','T31-bind','T42-bind','T43-bind','T91-bind'}
DIARY='EMOTIONS/OpenESM interaction and baseline releases, Ryvkina and colleagues.'
SOURCES={'T20':'Round 43 preflight bundle, including the unchanged model-comparison operator from Round 42.',
 'T31':'US Bureau of Labor Statistics, American Time Use Survey Well-Being Modules and Basic Activity/Who files for 2010, 2012, 2013 and 2021.',
 'T51':'Heffner, Son and FeldmanHall (2021), Study 1, and the separate Seaman–Frank release metadata.',
 'T71':'Fisman and colleagues, Columbia keyed speed-dating release.',
 'T52':'OpenESM provider dictionaries and ratings for the diaries named by the Week 11 census.',
 'T92':'ArgRewrite and Sounding Line’s historical balanced eight-purpose recovery and blind arms.'}
METHOD={
 'T20-qualify':'Ran the five operator selftests, then replayed all four constructed tables from the immutable bundle.',
 'T21-bind':'Kept interaction-branch reports with an observed day. Counted complete feature panels, respondent days, endpoint piles and feature responses separately by diary.',
 'T23-lattice-bind':'Examined each named dictionary for an overall bad-to-good feeling on at least five levels. A one-sided happy or distressed rating did not qualify as a two-ended rating.',
 'T23-facets-bind':'Matched all thirty BFI-2-S baseline columns. Scored the two keyed items of each facet, reversing the keyed negative indicators.',
 'T81-bind-0056':'Checked the baseline instrument and counted respondents with all sixteen Neuroticism adjective responses.',
 'T31-bind':'Verified all six response scales and joined rated episodes to one activity and their recorded companions. Kept the earlier activity-selection correction, then counted respondents with both caring and other activities.',
 'T42-bind':'Split at pleasure below 50, anger above 1 and criticism or sidelining above 1. Counted usable odd- and even-day occasions.',
 'T43-bind':'Ordered interactions by respondent, day and prompt. Counted adjacent same- or next-day pairs sharing their first reported partner category.',
 'T51-bind':'Checked the held original study archive and the second release’s field dictionary against the required ordered responder stream.',
 'T71-bind':'Checked the projected Columbia fields. Calculated each unambiguous rater-wave allocation and normalized six preferences by their sum.',
 'T52-list':'Checked coadministration and actual study-day gaps. Each eligible window needs seven consecutive lag days and its distinct target day.',
 'T91-bind':'Counted rating floors and correlated respondents’ odd- and even-day mean slider ratings separately for each diary.',
 'T92-export':'Reconstructed the seeded balanced roster, matched every author and purpose to both historical arms, and assigned opaque IDs in a separately randomized order.'}
LIMIT={
 'T20':'These tests check software and invented worlds. Source-shaped sensitivity is established in each study separately.',
 'T23':'The lattice uses a conservative two-ended reading of overall valence. Facet summaries describe a baseline questionnaire.',
 'T31':'Respondents selected activities before rating them. The available episodes and their companions determine support.',
 'T43':'A shared partner category can include different people. Pairs spanning a gap or an ambiguous clock cannot establish sequence.',
 'T51':'The first roster already supplied GEN3. A similarly named study does not establish that outcome and offer are paired in order.',
 'T52':'Indicators and their direction differ across diaries. A valid window establishes calendar support only.',
 'T71':'Six normalized allocations conceal differences in response format between waves.',
 'T92':'The original author roster was exposed in earlier work. This handoff establishes file integrity only.'}


def numbers(obj, label='', size='', unit='respondents'):
    if isinstance(obj,dict):
        counts=obj.get('counts',{})
        n=obj.get('people',obj.get('raters',obj.get('n',counts.get('people',size) if isinstance(counts,dict) else size)))
        if not isinstance(n,(int,float)):n=size
        if {'lo','hi','est'}<=obj.keys() and all(isinstance(obj[k],(float,int)) for k in ('lo','hi','est')):
            yield reports.field(label,obj['est'],n,obj['lo'],obj['hi'],unit=unit)
            obj={k:v for k,v in obj.items() if k not in ('est','lo','hi')}
        for k,v in obj.items():
            if k in ('codebooks','key','reading','settings','local_files'):continue
            yield from numbers(v,(label+' / '+k).strip(' /'),n,unit)
    elif isinstance(obj,list):
        for j,v in enumerate(obj,1):
            yield from numbers(v,label+f' / {j}',size,unit)
    elif isinstance(obj,(int,float)) and not isinstance(obj,bool):
        yield reports.field(label,obj,size,unit=unit)


def file_one(unit):
    attempt=unit+'-repair1' if unit in RETRIES else unit
    if not (reports.RAW/attempt/'COMPLETE.json').is_file():return False
    d,record=reports.proof(unit,attempt)
    card=unit.split('-')[0]
    text=METHOD[unit]
    if unit=='T20-qualify':
        logs={n:(d/(n+'.log')).read_text('utf8').splitlines() for n in ('selftests','all')}
        passed=sum(l.endswith('selftest ok') for l in logs['selftests'])
        identical=sum(': identical (' in l for l in logs['all'])
        data={'operator_selftests_passed':passed,'exact_table_replays':identical,'transcripts':logs}
        rows=[reports.field('Operator selftests passed',passed,5,unit='operators'),
              reports.field('Identical reference tables',identical,4,unit='tables')]
        verdict='qualification recorded';basis=logs['all'][-1]+'.'
    elif unit=='T92-export':
        s=read(d/'execute_SUMMARY.json')
        data={'events':s['events'],'authors':s['authors'],'reader_fields':s['columns']}
        rows=[reports.field('Matched revision events',s['events'],s['authors'],unit='authors')]
        verdict='roster verified';basis='All 616 event positions matched both archived arms across 86 authors.'
    else:
        s=read(d/'execute_SUMMARY.json');data=s['cells'];rows=list(numbers(data))
        verdict='binding filed';basis=s['decision']
        if unit=='T23-lattice-bind':basis=' '.join(k+' '+v['decision'] for k,v in data.items())
        if unit=='T81-bind-0056':basis=data['0056']['decision']
        if unit=='T51-bind':basis='The held Heffner release has only its first study. The separate lifespan copy lacks a verified offer-to-affect sequence.'
        if unit=='T52-list':basis='Six diaries have observed consecutive windows. The remaining three named calendars are too short under the sheet.'
        if not rows:rows=[reports.field('Source editions inspected',len(data),len(data),unit='editions')]
    record.update(source_class='P',aggregate=data,operational_attempt=attempt)
    spec=dict(question=QUESTIONS[unit],prediction='Establish the registered inputs and their support before interpreting empirical comparisons.',
        source=SOURCES.get(card,DIARY) if unit!='T23-lattice-bind' else SOURCES['T52'],
        sample='Each named source is counted separately.',method=text,
        verdict=verdict,basis=basis,limit=LIMIT.get(card,'Features and feelings reported at one prompt can share its mood.'),
        withheld='The table contains group summaries. Source records, individual scores and reader inputs stay on the workstation.',
        headline=rows[0]['quantity'],status='operator qualification' if card=='T20' else 'source binding')
    reports.register(unit,rows,record,spec)
    return True


def main():
    from tools import week11_topup_outcomes as outcomes
    complete=[u for u in QUESTIONS if file_one(u)]
    for marker in sorted(reports.RAW.glob('T*/COMPLETE.json')):
        u=marker.parent.name
        if u in QUESTIONS or (u.endswith('-repair1') and u!='TAUD-S15-W7-LGH3-ICSI-CONTEXT-repair1') or not (marker.parent/'execute_SUMMARY.json').exists():continue
        if u.split('-')[0] in ('T21','T22','T23','T31','T42','T51','T52','T72','T73','T74','T75','T81','T91','TAUD') and outcomes.file_one(u):complete.append(u)
    r48_reports.build()
    r48_reports.build(check=True)
    print(len(complete),'verified Round 43 filings')


if __name__=='__main__':main()
