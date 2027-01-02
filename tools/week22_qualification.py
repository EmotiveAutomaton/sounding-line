"""Build the Week 22 instrument reports and read back the aggregate evidence."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results/phase_2_4_stage_15/WEEK22'
DESIGN = ROOT / 'docs/design/stage-15/week22'
OUT = ROOT / 'docs/exchange/r48'
REG = 'df79b2f190021c779fe2ae44504580578562639ae2aacb7a6b2c42f36e851ed8'
LINKS = ('[Reviewed table](../../../results/phase_2_4_stage_15/WEEK22/STAGE0_VERIFIED.json) · '
         '[Qualification log](../../design/stage-15/week22/STAGE0_QUALIFICATION.md) · '
         '[Generator](../../../tools/week22_qualification.py).')
FRAMES = {
    'os-bri':'Original ESCS behavior mask', 'os-bri-common':'ESCS common contributor mask',
    'os-sun':'Combined Sun samples', 'os-life':'LIFE criteria', 'os-tzjgat':'TZJGAT item holdouts',
    'os-c2b':'Cross-informant C2b', 'os-timers':'IPIP item times',
    'os-identify-bri':'ESCS structural comparison', 'os-identify-life':'LIFE structural comparison',
    'decision-c1':'C1 treatment and signed choice', 'decision-urai':'Pupil and signed choice',
    'ot-0019':'0019 expanded time windows', 'ot-0019-bound':'0019 registered interval',
    'ot-0036-long':'0036 long report intervals', 'ot-c1':'C1 continuous-outcome simulation',
    'ot-urai':'Pupil continuous-outcome simulation', 'ou-floor-repair1':'Split quiet reference',
    'ov-tears':'Recalled episodes', 'ow-care':'0046 shared occasion',
    'ow-boundary':'RAVDESS, VIVAE and Daunay idealized layouts',
    'ow-volume':'Idealized speech and burst layouts',
    'layout-c3-positive':'VIVAE matched positive expression',
    'layout-c3b-spoken':'SUBESCO matched speech', 'layout-crema-spoken':'CREMA-D matched speech',
    'layout-ravdess-positive':'RAVDESS calm and happy', 'layout-ravdess-rest':'RAVDESS calm and neutral',
    'layout-ravdess-spoken':'RAVDESS matched speech',
    'ext-angle-bri':'ESCS rotation', 'ext-angle-sun':'Sun rotation',
    'ext-cross-bri':'ESCS cross-key transfer', 'ext-cross-sun':'Sun cross-key transfer',
    'ext-cross-c2b':'C2b cross-key transfer', 'ext-cross-tzjgat':'TZJGAT cross-key transfer',
}
MODEL='MODEL-5PLUS5'
LEAK='NE-MEANING-LEAK'
FLOOR='BOREDOM-SEEK0'
TEARS='TEARS-FALSIFY'
VOICE='FEELINGS-ACOUSTIC-SOCIAL'
TYPES = {
    'os': (MODEL,'Can sister traits be distinguished from broad traits and the social plane?',
           'Polarity-balanced sister differences should beat the shuffles when a true split predicts the criterion.'),
    'os-identify': (MODEL,'Can the comparison identify the mechanism that generated the observations?',
           'Each planted mechanism should be distinguishable from its rivals.'),
    'ot': (LEAK,'Can the instrument distinguish two-sided persistence from negative carryover or drift?',
           'Both signed effects and the variance response must be recoverable together.'),
    'decision': (LEAK,'Can the choice component recover both signed interactions?',
           'A loss-only effect or a scale change should fail the joint test.'),
    'ou': (FLOOR,'Can the instrument recover loss of interest relative to quiet rest?',
           'The split quiet baseline should separate the planted hinge from scale and extra-channel alternatives.'),
    'ov': (TEARS,'Can the tears instrument separate surrender from sadness or arousal?',
           'The planted joint rule should be detected without mistaking either rival for it.'),
    'ow-volume': (VOICE,'Can the volume test detect opposite speech and burst effects?',
           'An expression difference should survive the recording-gain control.'),
    'ow-boundary': (VOICE,'Can the distance test distinguish strong from mild positive expression?',
           'The separation should be recoverable within each artificial layout.'),
    'ow-care': (VOICE,'Can the interaction be separated from a shared occasion effect?',
           'The planted trait effect should survive a strong common halo.'),
    'layout': (VOICE,'Can the speaker contrast survive the available label and intensity pattern?',
           'The planted contrast should be recovered after matching and actor separation.'),
    'ext-cross': ('EXT-POLARITY-TRANSFER','Can a common association transfer between opposite item keys?',
                  'It should transfer both ways and reject a sign reversal.'),
    'ext-angle': ('EXT-CIRCUMPLEX-ANGLE','Can a social rotation be distinguished from reflection or chance?',
                  'A directed rotation should be stable against independent axes and reflections.'),
}

def require(test):
    if not test:raise ValueError('Week 22 filing mismatch')

def read(path,expected=None):
    raw=path.read_bytes()
    require(expected is None or hashlib.sha256(raw).hexdigest()==expected)
    return json.loads(raw)

def bank(tag,v):
    kind=max((k for k in TYPES if tag==k or tag.startswith(k+'-')),key=len)
    family,question,prediction=TYPES[kind]
    key='W22-'+family+'-cal-'+tag
    n=v['panels']
    names,values=v['names'],v['counts']
    require(n==200 and len(values)==len(names) and all(type(x)==int and 0<=x<=n for x in values))
    verdict='Qualified' if v['status']=='pass' else 'Held'
    def passing(start,mids):
        a,b=values[start:start+2]
        return max(a,b)<=10 and a+b<=18 and min(values[i]for i in mids)>=185
    require(passing(0,[2,3,4] if kind=='os-identify' else [v['mid']])==(v['status']=='pass'))
    extra=''
    if tag=='os-bri':
        verdict='Superseded'
        extra=' The initial mask did not preserve the same contributor set. Only the common-support revision continues.'
    if tag=='ot-0019':extra=' The expanded window is a diagnostic. The narrower registered interval has its own check.'
    if tag=='ow-boundary':
        require(passing(3,[5]) and not passing(6,[8]))
        verdict='Partial'
        extra=' RAVDESS and VIVAE pass the artificial layout. Daunay falls short. Actual labels require their own check.'
    if kind=='os-identify':extra=' Every proposed mechanism must meet the recovery threshold separately.'
    if tag=='ou-floor-repair1':extra=' The incomplete first attempt remains in the log. Only the repaired split-reference bank counts.'
    if tag=='ot-0036-long':extra=' The two short clock screens have no usable consecutive pairs.'
    summary=', '.join(f'{a.replace("_"," ")} {b}' for a,b in zip(names,values))+f' per {n} panels.'
    bar='At most 10 detections per null, at most 18 combined and at least 185 recoveries at the designated plant.'
    limit='This checks the measurement method. Human eligibility requires its own source, support and disclosure checks.'
    reason={'Qualified':'The designated controls and planted response met the thresholds.',
            'Superseded':'Recovery passed but contributor eligibility changed across shuffles.',
            'Partial':'The layouts differ in recovery.',
            'Held':'At least one required count missed its threshold.'}[verdict]
    sections=[question+' '+prediction,
              FRAMES[tag]+f'. Constructed outcomes only, {n} panels per condition. No person scored. Source rows and licensed material stay on W.',
              'Detection counts in the registered order, with the first two entries of each series serving as null controls. '+summary+' '+bar,
              verdict+'. '+reason+extra,limit,
              'All constructed counts are shown. Human figures require the ordered checks and independent release review.', LINKS]
    return key,sections,dict(question=question,disposition=verdict,summary=FRAMES[tag]+'. '+summary,
                             limit=limit+extra, family=family,bar=bar)

def bind(reg,table):
    bk=read(DESIGN/'BRI_KEY_RECEIPT.json')
    a=read(DESIGN/'BRI_400_BLIND_KEY.json',bk['key'])
    n=len(a['items'])
    count=sum(1 for _,cat,_ in a['items'] if cat in a['scales'])
    require(n==400 and len(a['scales'])==12 and count==95 and not bk['respondent_matrix_opened_in_W22'])
    floor=min(d['minimum'] for panel in reg['eligible'].values() for d in panel['history'].values())
    require(floor>=11 and len(reg['eligible'])==7)
    summary=f'{count} of {n} labels mapped to {len(a["scales"])} groups. The smallest approved joint cell contained {floor} contributors.'
    question='Which source frames can proceed to an outcome check?'
    limit='The shared SAPA history and several literal endpoints remain unverified.'
    bar='Require every nonempty joint intersection and complement to cover at least eleven people.'
    return 'W22-BIND',[question+' Eligibility requires verified keys, timing and contributor history.',
        'Source dictionaries and design masks on W. Classification used English descriptions before respondent access. No human outcome scored.',
        summary+' '+bar,
        'Partial. The available frames cover the ESCS and Sun questionnaires, two choice tasks and three voice sources.',
        limit,'Only aggregate checks are shown. Changing the SAPA hold requires a certified contributor frame and literal criteria keys.',
        LINKS+' [Key receipt](../../design/stage-15/week22/BRI_KEY_RECEIPT.json) · [Frames](../../design/stage-15/week22/REGISTRATION.json).'],dict(
        question=question,disposition='Partial',summary=summary,limit=limit,family='BIND',bar=bar)

def holding(key,question,expect,source,why,reopen):
    sections=[question+' '+expect,source+' Class P design review on W. The full contrast has no eligible sample. No individual material is released.',
              'The full effect and interval are unavailable. Its reserved probability is one where the lead family applies.',
              'Withheld. '+why,
              'A missing comparison cannot distinguish a failed prediction from an unmeasured effect.',
              reopen+' Subcomponents retain separate dispositions.',LINKS+' [Design](../../design/stage-15/week22/DESIGN.md).']
    return 'W22-'+key,sections,dict(question=question,disposition='Withheld',summary=why,
                        limit=reopen,family=key,bar=expect)

def reports():
    reg=read(DESIGN/'REGISTRATION.json',REG)
    table=read(BASE/'STAGE0_VERIFIED.json',reg['stage0_digest'])
    require(not table['human_fold'] and table['banks']==len(FRAMES)==33)
    yield bind(reg,table)
    for tag,entry in table['attempts'].items():
        if entry.get('panels'):yield bank(tag,entry)
    yield holding(LEAK,'Do positive and negative experiences both persist longer under lower arousal?',
                  'Both interactions and wider conditional dispersion must occur together.',
                  'Diary windows 0019 and 0036 and two choice-task layouts.',
                  'The eligible diary windows lacked recovery. Binary choices supply no independent dispersion test.',
                  'A validated clock, joint signed endpoints and a qualified dispersion measure are needed.')
    yield holding(FLOOR,'Does interest fall from a positive quiet baseline to zero during boredom?',
                  'The prediction requires a stable quiet reference and separate emergency channels.',
                  'Experience-sampling dictionaries and an artificial reference layout.',
                  'No verified panel supplied the complete channel set and reference. Diary 0037 lacks disgust.',
                  'An eligible joint panel with reliable split baselines would enable a new check.')
    yield holding(TEARS,'Does loss of effort predict tears across emotions?',
                  'The surrender account must survive sadness and arousal controls.',
                  'ISEAR and enVENT instruments.',
                  'The synthetic plant did not recover sufficiently. The joint crying, striving and status measure is missing.',
                  'An independently qualified instrument measuring the full conjunction is required.')
    yield holding(VOICE,'Does disgust change vocal energy differently in speech and wordless bursts?',
                  'The prediction needs a spoken contrast and a matched burst contrast.',
                  'CREMA-D, SUBESCO, RAVDESS, VIVAE, Daunay and diary 0046.',
                  'Neither burst reference supplies the required matched disgust control. The shared-occasion social check also fell short.',
                  'A qualified wordless reference and independently calibrated social measurement are required for their respective tests.')
    yield holding('EXT-NEUROTICISM-VOLATILITY','Does trait neuroticism change how people discount routine surprise?',
                  'The trait should predict less adaptation when background noise rises.',
                  'Two-step, C1 and diary designs.',
                  'No certified participant frame links the required traits to an independent volatility schedule.',
                  'A verified joint schedule and trait assessment would enable calibration.')

def render():
    data={}
    records=[]
    pages={}
    for key,body,values in reports():
        require(key not in data and len(body)==7 and len(values['question'].split())<=15)
        text='\n'.join([f'# {key} • {values["disposition"]}','']+[f'{i}. {s}' for i,s in enumerate(body,1)])+'\n'
        pages[key]=text.encode('utf8')
        data[key]={k:values[k]for k in ('question','summary','limit','disposition')}
        data[key]['source']=hashlib.sha256(pages[key]).hexdigest()
        records.append(dict(id='S15-'+key,date='2027-01-01',question=values['question'],data=body[1],
                 estimate=values['summary'],bar=values['bar'],verdict=values['disposition'],
                 limit=values['limit'],claims=[],family=values['family']))
    require(len(data)==39)
    return pages,data,records

def main(check):
    pages,data,_=render()
    index=BASE/'PREFLIGHT_REPORTS.json'
    if index.exists():
        current=read(index)
        require(not (data.keys()&current.keys()) or all(current.get(k)==v for k,v in data.items()))
    else:current={}
    for key,blob in pages.items():
        p=OUT/(key+'.md')
        if not check and not p.exists():
            with p.open('xb')as f:f.write(blob)
        require(p.read_bytes()==blob)
    if not check and not index.exists():
        with index.open('x',encoding='utf8',newline='\n') as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
            f.write('\n')
    saved=read(index)
    require(all(v==saved[k]for k,v in data.items()))
    print(f'{len(data)} local reports verified. No human scores.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    main(parser.parse_args().check)
