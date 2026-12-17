"""AQ14. Reconcile recorded comparisons without fitting or rerating any study.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: Under the null a directional call may still occur. Under the
alternative the published reading still controls. The direction of failure is as follows. dropping
unresolved lines or counting descriptions as tests inflates the favourable count.
Verdict bands per arm, exhaustive: each registered reading keeps its original word
including void. A description has no vote. Never impute a missing alarm rate.
Use all named records. A missing interval or changed report stops assembly.
"""
from pathlib import Path
import csv
from collections import Counter
from runners.stage14.common import filehash,read
from . import week11_ij as ij
from .week11_r44_common import check

ROOT=ij.SHEET.parents[4]
PUBLIC=ROOT/'results/phase_2_4_stage_15/WEEK11'
R=ROOT/'docs/exchange/r48'
SOURCES='T91-rank-0057 T91-rank-0056 T21-0057 T21-0056 U13-0057 U13-0056 U11-N-anxious U11-N-anxious-0056 U11-E U11-A U11-C U11-N-bad U11-N-bad-0056 U21-work U21-home U21-0056-work U21-0056-home U28-before U28-after U28-mirror RGE1-0057 RGE1-0062 RGE1-0072 RGE1-table-0056 RGE1-table-0057 RGE1-forgiving-0060 SEN3-RGE1-other-connection SEN3-RGE1-respected SEN3-RGE1-same-day SEN3-RGE1-upper-half-anger AQ2-all AQ2-clean AQ2-other AQ2-extra-middle AQ3-next AQ3-extra-balance AQ13-anger-0056 AQ13-cross-0056 AQ10-company-0057 AQ7-even'.split()
CALS='T91-cal-0057 T91-cal-0056 T21-cal-0057 T21-cal-0056 U13-cal U11-cal-A U11-cal-C U11-cal-E U11-cal-N-anxious U21-cal-home U21-cal-work AQ13-cal-0056 AQ10-cal-company AQ7-cal'.split()
def base(t):return R/('W11-'+t+'.md')
def record(t):return read(PUBLIC/(t+'.json'))
def design(unit):
    if ij.key(unit)!='AQ14-tally':raise ValueError(unit)
    pins={}
    for t in sorted(set(SOURCES+CALS+[u for u in ij.UNITS if u!='AQ14-tally' and not u.startswith('AQ12-') or u in ('AQ12-cal-0062','AQ12-rank-0062')])):
        for p in [base(t),base(t).with_suffix('.csv'),PUBLIC/(t+'.json')]:
            pins[p]=filehash(p)
    if ij.cells('AQ12-cal-0062')['opens'] or ij.cells('AQ11-next')['both']>=100:
        raise ValueError('Roster changed. Include the newly opened readings.')
    needs=[]
    for t in ij.UNITS:
        if t=='AQ14-tally' or t.endswith('-0076') and t.startswith('AQ12-'):continue
        a=record(t)
        if a['attempt']:
            if not (ij.c.ROOT/a['attempt']/'COMPLETE.json').is_file():raise ValueError(t)
            needs.append(t)
        elif a['decision']!='closed by support':raise ValueError('Unfinished reading '+t)
    return ij.design_for(unit,'Week 11 aggregate reports and attached calibration receipts',pins,needs,cap=450,peak=1.3)

def count(rows):
    words=Counter(x['word'] for x in rows if x['registered'])
    if not set(words)<=set(['met','missed','could not say','void']):raise ValueError('Unknown word')
    if len({(x['unit'],x['question']) for x in rows})!=len(rows):raise ValueError('Duplicate reading')
    return dict(words)

def fixture():
    z=[dict(registered=i<4,word=w,unit=str(i),question='Q') for i,w in enumerate(['met','missed','could not say','void','met'])]
    assert count(z)=={'met':1,'missed':1,'could not say':1,'void':1}
    try:count(z+z[:1])
    except ValueError:pass
    else:raise AssertionError('Duplicate counted')
    return dict(excludes_descriptions=True,void_kept=True,duplicate_refused=True)

def assemble():
    out=[]
    for t in SOURCES:
        lines=base(t).read_text('utf8').splitlines()
        text=next(x for x in lines if x.startswith('**Verdict'))
        limit=next(x for x in lines if x.startswith('**Limit.** ')).split('**Limit.** ',1)[1]
        limit=limit.split('. ',1)[0].rstrip('.')+'.'
        with base(t).with_suffix('.csv').open(encoding='utf-8-sig') as fp:
            data={r['quantity']:r for r in csv.DictReader(fp)}
        def add(question,quantities,word=None,size='Not calibrated',alarm=None,scope='unavailable',note=None):
            figures={}
            for lab,q in quantities.items():
                z=data[q]
                figures[lab]=dict(est=float(z['estimate']),lo=float(z['lower']),hi=float(z['upper']))
                if figures[lab]['lo']>figures[lab]['hi']:raise ValueError(q)
            out.append(dict(unit=t,question=question,registered=word is not None,word=word or 'description',
                         figures=figures,size=size,alarm=alarm,scope=scope,limit=limit,note=note or ''))
        def original():
            return text.split('**')[1].split(' — ')[1].rstrip('.')
        k=t[-4:]
        if t.startswith('T91-'):
            a=record('T91-cal-'+k)['aggregate']
            rate=max(v for z,v in a['recovery'].items() if not z.startswith('THIRD'))
            add('Do more than two patterns connect reported events to feelings?',{'Excess share':'Rank test / share'},
                original(),a['detection'].replace('THIRD_',''),round(rate*12)/12,'largest recorded null rate')
        elif t.startswith('T21-'):
            a=record('T21-cal-'+k)['aggregate']
            for lab,name,q,ask in [('split','split repeat','repeat_split','Do personal feature weights repeat across days?'),
                                   ('gain','held-out gain','gain','Do personal weights predict pleasure better than common weights?')]:
                prefix='all-features / '+name+' '
                word=text.split(prefix,1)[1].split('.',1)[0]
                rows=[r.split(chr(9)) for r in a['table_lines'] if chr(9)+'met at margin'+chr(9)+'NOTHING' in r]
                rate=max(float(r[r.index(lab)+1]) for r in rows)
                add(ask,{lab:'all-features / int_pleasure / '+q},word,'0.25 split' if lab=='split' else 'No separate gain threshold',rate,'largest recorded null rate')
        elif t.startswith('U13-'):
            a=record('U13-cal')['aggregate']['cells'][k]
            cell=a['cells']['1-0']
            add('Are links within the same need stronger than links across needs?',{'Within less across':'Within minus across'},original(),
                str(a['smallest']),cell['passes']/cell['worlds'],'common weight control')
        elif t.startswith('U11-'):
            name=t[4:].removesuffix('-0056')
            ask={'A':'Does agreeableness strengthen the link between comfort and pleasure?',
                 'E':'Does extraversion strengthen the link between respect and success?',
                 'C':'Does conscientiousness strengthen the link between success and pleasure?',
                 'N-anxious':'Does negative emotionality amplify anxiety after adverse interactions?',
                 'N-bad':'Does negative emotionality amplify unpleasant feelings after adverse interactions?'}[name]
            if original()=='void':
                add(ask,{},'void','Screen failed',note='Weak underlying slopes')
            else:
                a=next(iter(record(t)['aggregate']['cells'].values()))
                lines2=record(a['calibration'])['table_lines']
                rate=float(next(x for x in lines2 if 'largest share above where' in x).split(chr(9))[2])
                add(ask,{'Relative slope':'Target minus comparison steepening'},original(),str(a['smallest'])+(' proxy' if name=='N-bad' else ''),
                    rate if name!='N-bad' else None,'upper bound before margin' if name!='N-bad' else 'proxy only')
        elif t.startswith('U21-'):
            place=t.split('-')[-1]
            ask='Does higher partner standing at '+place+' weaken anger after criticism more than sadness and shame?'
            values={'Share contrast':'Anger minus sadness and shame, difference of shares'}
            if '0056' in t:add(ask,values)
            else:
                a=record('U21-cal-'+place)
                rate=float(next(x for x in a['table_lines'] if x.startswith('# B') and 'largest share read below' in x).split(chr(9))[2])
                add(ask,values,original(),str(a['aggregate']['smallest']),rate,'upper bound before margin')
        elif t.startswith('U28-'):
            kind=t[4:]
            ask={'before':'Does distress predict later comfort?','after':'Does comfort predict later distress?',
                 'mirror':'How does the comfort slope change if reports trade places?'}[kind]
            f={'before':'cells / selection / fit / coef / int_{}','after':'cells / int_{} / forward / coef / comfort',
               'mirror':'cells / int_{} / forward_minus_mirror / ordered'}[kind]
            add(ask,{lab:f.format(z) for lab,z in [('Anxiety','anxious'),('Sadness','sad')]})
        elif t.startswith('RGE1-table'):
            qs={z:'all / next feeling slope / int_angry with '+z for z in ('respect','status_criticised','status_ignored')}
            if t.endswith('0057'):qs['connection']='all / next feeling slope / int_angry with connection'
            add('Which social ratings accompany a change in anger?',qs,note='Anger row shown. Full matrix in source.')
        elif t.startswith('RGE1-forgiving'):
            add('Does forgivingness accompany less anger the next day?',{'Level':'angry / forgiving / next-day slope','Carry':'angry / forgiving / change in carry'})
        elif 'RGE1-' in t:
            label={'other-connection':'with another connection item','respected':'with another respect item',
                    'same-day':'on same-day pairs','upper-half-anger':'after higher initial anger'}.get(t.split('RGE1-')[1],'on this diary')
            qs={'All':'all / angle','Carry':'all / angle_carry'}
            if 'episode / angle' in data:qs['Episode']='episode / angle'
            add('Is the fall in anger specific to respect '+label+'?',qs,size='Insufficient recovery')
        elif t.startswith('AQ2-'):
            if t=='AQ2-extra-middle':
                add('Do the time contrasts persist at a shared middle report?',{z:z+' / ordered / earlier less later' for z in ['Anger','Exclusion']})
            else:
                if 'neither' not in text:raise ValueError('Check original cut')
                cut={'all':'all pairs','clean':'quiet follow-ups','other':'different partner groups'}[t[4:]]
                add('Do criticism and ignoring reverse their order for anger and exclusion on '+cut+'?',
                    {z:z+' / criticised less ignored / ordered / forward less mirror' for z in ['anger','exclusion']},note='Neither leg')
        elif t.startswith('AQ3-'):
            qs={s.split(' / ')[0]:s for s in data if ' / company / forward less mirror / ' in s and 'the band' in s}
            assert len(qs)==2
            add('At equal happiness, does the kind of distress predict company next?' if t=='AQ3-next' else 'Does the company contrast survive tighter matching?',
                qs,note='Shuffle bands. Adjusted fit uses log odds, matching uses share differences.')
        elif t.startswith('AQ13-'):
            a=record('AQ13-cal-0056')['aggregate']['cells']['bounds']
            if 'anger' in t:
                add('Does anger repeat the criticism versus ignoring asymmetry?',{'Time contrast':'anger / anger / results / int angry / criticised less ignored / difference'},original(),a['Q1']['size'],scope='same simulations set the floor')
            else:
                add('Do anger and shame differ on sidelining versus ignoring?',{'Joint contrast':'cross / cross / joint / sidelined less ignored'},original(),a['Q2d']['size'],scope='same simulations set the floor')
        elif t.startswith('AQ10-'):
            a=record('AQ10-cal-company')['aggregate']['cells']
            add('Does company follow loneliness and shame in opposite directions?',{z:'int '+z+' / forward' for z in ['lonely','ashamed']},
                original(),'No recovery threshold' if a['size'] is None else str(a['size']),scope='incomplete null fits',note='Calibration held on skipped prompts')
        elif t.startswith('AQ7-'):
            a=record('AQ7-cal')['aggregate']['cells']
            add('Is gambling more likely below the starting total after allowing for recent outcomes?',{'Step':'fifths / 1 / behind'},original(),str(a['size']),scope='same simulations set the ceiling')
        else:raise ValueError(t)
    if {x['unit'] for x in out}!=set(SOURCES):raise ValueError('Missing source')
    return out

def run(unit,d,mode):
    rows=assemble()
    words=count(rows)
    measured=[r for r in rows if r['registered'] and r['alarm'] is not None and 'bound' not in r['scope']]
    bounds=[r for r in rows if r['registered'] and r['alarm'] is not None and 'bound' in r['scope']]
    total=sum(words.values())
    v=dict(registered=total,descriptions=len(rows)-total,words=words,readings=rows,
           measured=len(measured),expected=sum(r['alarm'] for r in measured),
           upper_count=len(bounds),upper_sum=sum(r['alarm'] for r in bounds),
           no_rate=total-len(measured)-len(bounds))
    ij.finish(d,unit,v,'description')
