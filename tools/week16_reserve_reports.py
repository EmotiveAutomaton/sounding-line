"""Check and release only the prescribed aggregate views of the December 23 studies.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
import importlib
from pathlib import Path
from runners.drive.cards import week16 as w, week16_reserve as ctl
from runners.drive.cards.week15 import require
from runners.stage14.common import read,filehash
from . import week16_pairs
from .week11_reports import field

CELLS={'COOL-costello':('month2','day10','early'),
       'R1-PERSON-aspects':('bfas','sd7sve','gu70ev'),
       'R2-WASH-diurnal-atus':('atus','films'),
       'R3-SPEECH-chunk-overwriting':('stories','revisions')}
TEXT={
    'COOL-costello':dict(
        short='Do belief reductions persist?',
        question='How far below initial belief are respondents two months after a conversation?',
        prediction='More people in the treatment group should remain below their starting rating.',
        source='Costello, Pennycook and Rand, [corrected Dryad release](https://doi.org/10.5061/dryad.v6wwpzh4h), CC0.',
        sample='The corrected release contains 2,094 unique response keys. Apply its inclusion rule. '
               'Only Study 1 contributes delayed responses. Studies 2a and 2b contribute separate immediate comparisons.',
        method='Subtract control from treatment reductions in confidence on a 0 to 100 scale. '
               'Match immediate and later responses on people. Count sustained declines among all matched '
               'people at zero and ten point margins. The bounds put every missing later rating at opposite '
               'extremes by arm. Resample intact trajectories within arm.',
        basis='Invented trajectories checked ties, zero, missing ratings, direction and persistence.',
        withheld='Release no conversation, response or individual history. Keep the corrected sample throughout.'),
    'R1-PERSON-aspects':dict(
        short='Do separate aspects predict better than their domains?',
        question='Does distinguishing two aspects within each personality domain improve prediction in the other sample?',
        prediction='Separate moderators should improve transfer. Within-aspect item halves should agree more closely.',
        source='Sun, Kaufman and Smillie, [BFAS](https://osf.io/6pjy9/). SAPA '
               '[SD7SVE](https://doi.org/10.7910/DVN/SD7SVE) and [GU70EV](https://doi.org/10.7910/DVN/GU70EV), CC0.',
        sample='Use complete BFAS observations in both transfer directions. For each SAPA contrast require both '
               'aspect halves and the sister score from the same respondent.',
        method='Compare held-out log scores for separate and paired moderators with the same main effects. '
               'Drop one moderator at a time. Resample the held-out people within sample. In SAPA subtract '
               'the average sister correlation from the correlation between alternating signed item halves.',
        basis='Planted opposition checked the transfer calculation. Known correlations checked the subtraction. '
              'Both SAPA catalogues matched on 696 identifiers.',
        withheld='Omit unkeyed item mappings, demographics, individual answers and item text.'),
    'R2-WASH-diurnal-atus':dict(
        short='How do ratings and film responses vary with time?',
        question='How do ratings vary with clock time and waking, and how closely do physiological changes follow film ratings?',
        prediction='The time terms may separate on common activity support. Surprise should align more closely '
                   'with subsequent than preceding conductance rises.',
        source='[BLS ATUS](https://www.bls.gov/tus/), public domain. OpenNeuro '
               '[ds004892](https://openneuro.org/datasets/ds004892) and [ds004872](https://openneuro.org/datasets/ds004872), CC0.',
        sample='Start from 121,644 positive-weight episodes with valid meaning and happiness ratings. '
               'Require observed early sleep and common support for all four ratings. Film observations count '
               'matched viewer and film sessions passing both clock checks.',
        method='Use episode weights with equal years. Remove year by activity by company means. '
               'Fit 24-hour harmonics and saturating time awake. Resample linearized whole-diary scores. '
               'For each film fit standardized rises before and after surprise adjusting for anxiety and drift. '
               'Regress log pulse RMSSD on two anxiety blocks, its own preceding value and drift. '
               'Report one minus the 30-second lag coefficient. Give each viewer equal weight.',
        basis='Known coefficients, a rise delayed by two seconds, flat pulse, broken clocks and '
              'equal sample clocks tested the reader. Two film clocks check timing sensitivity.',
        withheld='Omit unobserved wake times, thin strata, unmatched sessions and unusable pulse blocks. '
                 'Keep individual responses and signals local.'),
    'R3-SPEECH-chunk-overwriting':dict(
        short='Do phrase overlap and isolated shared words predict different retention?',
        question='Do writers keep distinctive details more often after a familiar phrase than after isolated overlapping words?',
        prediction='Phrase coverage should predict more retention and unpaired overlap less retention.',
        source='[Hippocorpus](https://allenai.org/data/hippocorpus), V3 and [CoAuthor](https://coauthor.stanford.edu/), '
               'original research logs. Only aggregate comparisons are released.',
        sample='Use unambiguous same-writer retellings and revision bursts touching at least two existing clauses. '
               'Observations count eligible clauses within a passage or burst.',
        method='For each ten percentage points of coverage in the prior clause, estimate how often words and '
               'adjacent pairs unique to the current clause survive. Distinguish exact phrases from leftover '
               'shared words. Include lag three, length, position and unique word fraction. Remove passage or '
               'burst means. Refit both outcomes on whole-writer resamples.',
        basis='Constructed changes verified order, survival of distinctive details, UTF-16 boundaries and opposite slopes.',
        withheld='Use only the verified timing roster of 1,399 CoAuthor sessions across 61 writers. '
                 'Exclude ambiguous matches and short passages. Release no writing, session links or individual coefficients.')
}


def register_deep(rec):
    import csv
    import math
    from runners.drive.cards import week16_r4_deep_banks as op
    from .week16_return import verified
    u=op.UNIT
    home=w.completed(u)
    term=read(home/'COMPLETE.json')
    review=read(w.STATE/'reviews'/read(home/'RESERVATION.json')['review']['review'])
    plan=w.DESIGN/(u+'.md')
    ref=op.REPO/'docs/exchange/r48/W15-F22-OVERLAY-precision.csv'
    for path in (Path(op.__file__),Path(op.bank.__file__),plan,ref):
        require(filehash(path)==review['pins'][str(path.resolve())],'R4 source or plan changed')
    data=rec['data']
    require(data==op.assemble('W16-'+u,home,term['review'],True) and data['retain'] is False and
            data['sample']==6000 and tuple(s['bank'] for s in data['rows'])==op.BANKS,'R4 verification')
    passed=sum(int(summary['qualified']) for summary in data['rows'])
    aggregate=[field('Calibration banks still passing',passed,len(data['rows']),kind='control',unit='banks')]
    for summary in data['rows']:
        name=summary['bank']
        op0=op.module(name)
        require([r['arm'] for r in summary['rows']]==list(op0.NULLS)+list(op0.DOSES),'R4 arm order')
        aggregate.append(field(name+' · passes at 1000',int(summary['qualified']),1000,kind='control',unit='panels'))
        for r in summary['rows']:
            require(r['panels']==1000 and 0<=r['calls']<=1000 and math.isfinite(r['mean']),'R4 count')
            label=name+' · '+r['arm']
            for k in ('calls','mean','limit'):
                if r[k] is not None:
                    aggregate.append(field(label+' · '+k,r[k],1000,kind='control',unit='panels'))
    with ref.open(encoding='utf8') as f:
        before=list(csv.DictReader(f))
    audit=data['history']
    require(len(before)==len(audit['rows'])==15,'History shape')
    mismatches=0
    for old,(key,x,unit) in zip(before,audit['rows'],strict=True):
        require(key==old['quantity'] and unit==old['unit'] and math.isfinite(x),'History quantity')
        size=audit['sizes'].get(key,'')
        interval=audit['intervals'].get(key,['',''])
        require(str(size)==old['size'] and (size==781 or size=='' and interval==['','']),'Player support')
        actual=[x]+interval if size else [x]
        expected=[old['estimate'],old['lower'],old['upper']] if size else [old['estimate']]
        mismatches+=int(any(abs(float(left)-float(right))>1e-10 or
                             (float(left)>0)!=(float(right)>0) or (float(left)<0)!=(float(right)<0)
                             for left,right in zip(actual,expected,strict=True)))
        aggregate.append(field('History · '+key,x,size,*interval,kind='control',unit=unit))
    aggregate.append(field('History · mismatches with F22',mismatches,15,kind='control',unit='quantities'))
    history={label:value for label,value,_ in audit['rows']}
    require(all(history[k+' signs agree'] in (0,1) for k in ('Default','Tight')),'History comparisons')
    signs=['agree' if history[k+' signs agree'] else 'disagree' for k in ('Default','Tight')]
    agreement=(f'All {len(before)} quantities match the earlier precision audit.' if not mismatches else
               f'{mismatches} of {len(before)} quantities differ from the earlier precision audit.')
    spec=dict(week=16,short='Do the original controls hold over a thousand panels?',
        question='Do the six passing controls still qualify at 1,000 panels each, and can we reproduce the earlier game comparison?',
        prediction='The same controls should pass at the larger size. Both numerical paths should reproduce the precision audit.',
        source='[R4 protocol](../../design/stage-15/week16/R4-DEEP-BANKS.md), the '
               '[original simulations](../../design/stage-15/week16/CALIBRATION.md) and '
               '[archived game comparison](W15-F22-OVERLAY-precision.md). Public game source, aggregate reporting under R48.',
        sample='Six sets of 1,000 simulated panels each. The timing probes and the four initially '
               'failed sets are excluded. The history comparison retains 781 players with opposed decisions.',
        method='Reuse each initial 200 and add 800 new seeds. Retain the original null proportions and '
               'dose rules. Where required, the target dose must reach 800 detections with nondecreasing counts. '
               'Repeat two game fits at tolerances of 1e-7 and 1e-11. Average the difference in log loss '
               'between donor and personal histories within each player. Resample whole players 2,000 times. Flag changes of sign '
               'or absolute differences above 1e-10 in estimates or interval endpoints versus F22.',
        basis=f'{passed} of {len(data["rows"])} controls still qualify. {agreement} The two implementations {signs[0]} in sign '
              f'at the default tolerance and {signs[1]} at the tighter tolerance. Keep both original history comparisons '
              'on hold. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these calibration tasks. '
              'This diagnostic cannot establish an individual mechanism in Art or ToMpathy.',
        withheld='Only aggregates are released. Keep player predictions, individual records and all panel files local.',
        status='Calibration and replay',verdict='description',limit=op.LIMIT)
    spec['class']='P'
    week16_pairs.save_projection(u,rec,spec,aggregate,'replay',
        dict(protocol=filehash(plan),operator=filehash(Path(op.__file__)),checks=term['checks_sha256'],
             parts={p:verified(p)['terminal_sha256'] for p in op.PARTS}))


def register(u,rec):
    if u==w.RESERVE[-1]:
        return register_deep(rec)
    require(u in w.BEFORE_ATTENTION and u in TEXT,'Unexpected reserve')
    op=importlib.import_module('runners.drive.cards.week16_'+u.lower().replace('-','_'))
    d=w.completed(u)
    term=read(d/'COMPLETE.json')
    pins=read(w.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])['pins']
    plan=w.DESIGN/(u+'.md')
    common=w.DESIGN/'RESERVE.md'
    for p in (Path(ctl.__file__),Path(ctl.core.__file__),Path(op.__file__),common,plan):
        require(filehash(p)==pins[str(p.resolve())],'Reserve protocol changed')
    checks=read(d/'CHECKS.json')
    data=rec['data']
    require(op.UNIT==u and term['verified'] and term['unit']=='W16-'+u
            and filehash(d/'CHECKS.json')==term['checks_sha256'] and checks['replayed']
            and filehash(d/'RESULT.json')==term['result_sha256'] and data==read(d/'RESULT.json')
            and set(checks['files'])=={'cell-'+name+'.json' for name in CELLS[u]},'Replay mismatch')
    require(set(data)=={'rows','panels','sample','limit','retain'} and data['sample']==2000
            and data['limit']==op.LIMIT and data['retain'] is False and set(data['panels'])==set(CELLS[u])
            and tuple(r['label'] for r in data['rows'])==op.LABELS,'Unsupported aggregate')
    ctl.core.validate(data['rows'],op.LABELS)
    rows=[]
    controls=[]
    for name in CELLS[u]:
        path=d/('cell-'+name+'.json')
        saved=read(path)
        value=saved['value']
        c=data['panels'][name]
        require(filehash(path)==checks['files'][path.name] and saved['token']==term['review']
                and saved['sha']==ctl.digest(value) and value['check']==c and
                c==ctl.core.panel_check([u,name],min(value['rows'][0]['clusters'],512)),'Changed checkpoint')
        rows.extend(value['rows'])
        controls.extend([field(name+' · null calls',c['null'],200,kind='control',unit='panels'),
                         field(name+' · first shift with at least 160 calls (SD)',c['s_min'],200,
                               kind='control',unit='panels')])
    require(rows==data['rows'],'Source cells disagree')
    projection=[field(r['label'],r['estimate'],r['clusters'],r['lower'],r['upper'],
                      obs=r['observations'],unit='people') for r in rows]+controls
    spec=dict(TEXT[u],week=16,limit=op.LIMIT,status='Aggregate release',verdict='description')
    spec['class']='P'
    spec['source']+=' See the [study protocol](../../design/stage-15/week16/'+u+'.md).'
    spec['method']+=(' Use 2,000 whole-person draws for 95% percentile intervals. For each source '
                     'use 200 synthetic normal panels with up to 512 clusters. Count positive lower bounds at '
                     'zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.')
    spec['basis']+=(' The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. '
                    'Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.')
    week16_pairs.save_projection(u,rec,spec,projection,'description',
        dict(protocol=filehash(plan),common=filehash(common),operator=filehash(Path(op.__file__)),
             checks=term['checks_sha256']))
