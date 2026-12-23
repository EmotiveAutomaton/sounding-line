"""Project reviewed R46 descriptive tables, keeping the native files local.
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

from runners.drive.cards import week16 as w, week16_r46 as core
from runners.drive.cards.week15 import require
from runners.stage14.common import read, filehash
from . import week16_pairs
from .week11_reports import field


TEXT={
    'WASH-urai':dict(
        question='Does a larger pupil response after feedback predict a weaker tendency to repeat or alternate choices?',
        short='Does pupil response predict weaker choice history?',
        prediction='A larger response should predict less repetition in repeaters and more repetition in alternators.',
        source='Urai, Braun and Donner (2017), [version 8](https://doi.org/10.6084/m9.figshare.4300043.v8), '
               '[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived estimates.',
        sample='All 27 participants contribute. Observations are adjacent trial pairs in the same session and block '
               'with positive response times at both ends.',
        method='Fit repeat probability separately by person and session parity. Adjust for evidence, prior response '
               'and accuracy, timing, pupil measures and session. Use the opposite half to orient each slope. '
               'A negative oriented slope means weaker history per within-session standard deviation. The last '
               'human row gives the fraction with consistent directions.',
        basis='Residualizing feedback independently checks the regression. Invented choice histories check sign and timing.',
        withheld='Exclude pairs touching nonpositive times without bridging the gaps. Release no trial or participant rows.'),
    'REPAIR-cheng':dict(
        question='How does randomized affirmation change stated repair intentions and the replies that people receive?',
        short='Does affirmation change repair intentions?',
        prediction='Affirmation should reduce stated intentions to repair and the frequency of suggestions for action.',
        source='Cheng and colleagues, [Studies 2 and 3](https://osf.io/smvw7/), archived MIT terms. '
               'The aggregates use no redistributed logs or provider code.',
        sample='One response per study participant, analyzed separately by study. Observations count respondents. '
               'Assignment labels are specific to each study.',
        method='Subtract comparison from affirmation on the original score, fractions or count. Weight each scenario '
               'by its share of the sample, also stratifying Study 2 by the anthropomorphic condition. Resample '
               'people within arm and stratum. Score an action marker in the supplied reply or first assistant '
               'turn after submission. Three replies means at least three assistant turns.',
        basis='Two calculations of the standardized difference agree. The reply measures describe exposure after assignment.',
        withheld='The companion trust scores stay local to avoid disclosing small missing-response groups by subtraction. '
                 'Do not release any dialogue or individual record.'),
    'WASH-habit-prune':dict(
        question='Does less preparation favor the old response, and what do separate devaluation and planning tasks measure?',
        short='Do short preparations favor the old response?',
        prediction='With less preparation, expect more old responses on switched targets. Separately expect a relative '
                   'pleasantness decline after devaluation and a larger win effect on staying after common transitions.',
        source='Hardwick and Haith [3fjez](https://osf.io/3fjez/) (MIT), [yf394](https://osf.io/yf394/) and '
               'Liu et al. [NODEAP](https://doi.org/10.5281/zenodo.17236831) (CC BY 4.0 for both), '
               'Ding et al. [two-step](https://osf.io/ctfzd/) (CC BY-NC-SA 4.0, noncommercial research). '
               'Derived summaries only. The protocol includes attribution and licence links.',
        sample='Use switched and unchanged trials in Experiment 2 sessions 25 and 26, two separate timing samples, '
               'the odor ratings and independent two-step files. Observations count rows within each source. '
               'One two-step file represents one verified source key.',
        method='Compare the 300–600 ms band with times over 600 ms within person. Report probability differences '
               'for buttons, accuracy and on-time responses. Compare change in pleasantness at IfDevalue 1 versus 0 '
               'in scale units. Compare win minus no-win stay fractions after common and rare transitions. '
               'Average each task separately.',
        basis='Switched and unchanged targets provide a timing comparison. The other tasks have distinct outcomes.',
        withheld='Experiment 1 lacks a consistent grouping key. The two timing samples lack usable accuracy, '
                 'and the odor choice clock is unresolved. No trial, person, or source file is redistributed.'),
    'PERSON-0075':dict(
        question='How do satisfaction and frustration move together and predict the next recorded day for each need?',
        short='Does satisfaction predict frustration one day later?',
        prediction='Expect negative same-day correlations and negative cross-lag slopes after accounting for persistence.',
        source='Ballou and colleagues, [openESM 0075](https://doi.org/10.5281/zenodo.21495794). '
               'Modified CC0 with no reidentification or identity linkage.',
        sample='Each person provides at least six fully observed next-day pairs on the 1 to 7 scales. '
               'Use the same pairs for all three needs. Observations count links.',
        method='Average centered within-person covariances and regress each next-day measure on both current measures. '
               'Slopes use scale points per point. The error rival allows ten percent measurement noise and a '
               'same-day error correlation of −0.10. Compare absolute co-fluctuation in squared points against '
               '200 Gaussian panels matched on each person’s linked sample size and covariance.',
        basis='A second linear solver checks both cross-lags. Matching covariance makes the linear comparisons '
              'insufficient to separate the Gaussian rival.',
        withheld='Skip missed days and incomplete links. Release no person-level trajectories.'),
    'ROOM-habermas':dict(
        question='How well does the ranking made by peers as a group anticipate one member’s pairwise preferences?',
        short='Does the group anticipate a member better than a single peer?',
        prediction='Compare the other members’ mean ranks with single peers. No directional threshold is set.',
        source='DeepMind Technologies Limited (2024), [Habermas Machine](https://github.com/google-deepmind/'
               'habermas_machine/tree/7923b71966c14136077c78d7841bc9e1a182dfe0), '
               '[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived summaries of rankings and surveys.',
        sample='Complete rooms with three to five distinct workers and the same candidate set. Select at most one '
               'room per round with no worker reused. Ranking observations count members. Survey observations '
               'count valid responses in a separate sample that may overlap.',
        method='Exclude the focal member, compare each pair of candidates and give half credit for peer ties. '
               'Average within member and then room. The difference subtracts single-peer agreement. '
               'Separately average survey indicators within worker before computing worker means. All are fractions.',
        basis='Aligned candidate IDs and a direct pair count check the ranking. The survey describes self-reports separately.',
        withheld='Skip incomplete and mock ratings. No free text, identifiers or room-level votes are released.'),
    'WASH-pharmaco':dict(
        question='How do classified responses and choice shares differ between each active condition and placebo?',
        short='How do recorded responses differ across conditions within person?',
        prediction='Estimate paired differences without a directional decision or a pooled treatment effect.',
        source='Cavanagh et al. [ds003987](https://openneuro.org/datasets/ds003987/versions/1.0.0) and '
               'Cavanagh and Frank [ds004532](https://openneuro.org/datasets/ds004532/versions/1.2.0), both CC0. '
               'Chakroun et al., [OSF vzs63](https://osf.io/vzs63/), CC BY 4.0. Derived paired summaries.',
        sample='Use complete numbered assignments and classified events in all required visits for each measure. '
               'Observations count classified events or block rows across the conditions required for inclusion. '
               'Sources may overlap and are never pooled.',
        method='Subtract the person’s placebo proportion from each active proportion in percentage points. '
               'For amphetamine use explicit feedback, Go and NoGo outcomes. For cabergoline use labeled choices '
               'and feedback. For the bandit task average six block percentages within condition from Figure 5.',
        basis='Visit mapping checks include a reversed order. The three Figure 5 choice shares sum to 100 in each block.',
        withheld='Hold Figure 2 because a labeled percentage exceeds 100. Hold the hormone, pupil and oxytocin '
                 'comparisons for absent trial data, absent pupil measures or an unresolved treatment key respectively. '
                 'No visit or participant rows are released.')
}
CELLS={
    'WASH-urai':('history',),
    'REPAIR-cheng':('study2','study3'),
    'WASH-habit-prune':('forced','devaluation','remapping','pleasant','twostep'),
    'PERSON-0075':('autonomy','competence','relatedness'),
    'ROOM-habermas':('rank','survey'),
    'WASH-pharmaco':('amphetamine','cabergoline','bandit')
}


def project(op,data):
    require(set(data)=={'rows','panels','sample','limit','retain'},'Unexpected fields')
    rows=data['rows']
    u=op.UNIT
    core.validate(rows,op.LABELS)
    require(data['retain'] is False and data['limit']==op.LIMIT and data['sample']==core.B==2000
            and set(data['panels'])==set(CELLS[u]) and tuple(r['label'] for r in rows)==op.LABELS,
            'Unexpected descriptive roster')
    out=[]
    for row in rows:
        label=row['label']
        if u=='REPAIR-cheng' and label.endswith('trust_score'):
            continue
        unit='people'
        if u=='ROOM-habermas' and label in op.RANK:
            unit='rooms'
        if u=='WASH-habit-prune' and label.startswith('Two-step'):
            unit='files'
        out.append(field(label,row['estimate'],row['clusters'],row['lower'],row['upper'],
                         obs=row['observations'],unit=unit))
    for name in CELLS[u]:
        c=data['panels'][name]
        hits=c['recovery']
        grid=c['grid']
        require(set(c)=={'panels','grid','recovery','null','s_min'} and c['panels']==200
                and grid==[0,.1,.25,.5,1.,2.] and len(hits)==len(grid)
                and hits==sorted(hits) and all(type(n)==int and 0<=n<=200 for n in hits)
                and c['null']==hits[0] and hits[-1]>=160
                and c['s_min']==next(s for s,n in zip(grid,hits) if n>=160),'Panel check')
        out.append(field(name+' · null calls',c['null'],200,kind='control',unit='panels'))
        out.append(field(name+' · first shift with at least 160 calls (SD)',c['s_min'],200,
                         kind='control',unit='panels'))
    return out


def register(u,rec):
    require(u in w.WHILE_CANDOR and u in TEXT,'Unknown R46 row')
    op=importlib.import_module('runners.drive.cards.week16_'+u.lower().replace('-','_'))
    d=w.completed(u)
    term=read(d/'COMPLETE.json')
    pins=read(w.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])['pins']
    plan=w.DESIGN/(u+'.md')
    for path in (Path(core.__file__),Path(op.__file__),core.PLAN,plan):
        require(filehash(path)==pins[str(path.resolve())],'Protocol changed')
    checks=read(d/'CHECKS.json')
    data=rec['data']
    require(op.UNIT==u and term['verified'] and term['unit']=='W16-'+u
            and filehash(d/'CHECKS.json')==term['checks_sha256'] and checks['replayed']
            and filehash(d/'RESULT.json')==term['result_sha256'] and data==read(d/'RESULT.json')
            and set(checks['files'])=={'cell-'+name+'.json' for name in CELLS[u]},'Replay mismatch')
    rows=[]
    for name in CELLS[u]:
        path=d/('cell-'+name+'.json')
        saved=read(path)
        value=saved['value']
        require(filehash(path)==checks['files'][path.name] and saved['sha']==core.digest(value)
                and value['control']==data['panels'][name],'Checkpoint changed')
        rows.extend(value['rows'])
    require(rows==data['rows'],'Inconsistent source cells')
    projection=project(op,data)
    spec=dict(TEXT[u],week=16,limit=op.LIMIT,status='Aggregate release',verdict='description')
    spec['class']='P'
    spec['source']+=' See the [study protocol](../../design/stage-15/week16/'+u+'.md).'
    spec['method']+=(' Use 2,000 whole-cluster draws '
                     'for 95% percentile intervals. For each source or domain, 200 synthetic normal panels '
                     'check averaging at the first contrast’s cluster count. Count positive lower bounds at '
                     'zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.')
    spec['basis']+=(' The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. '
                    'Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.')
    week16_pairs.save_projection(u,rec,spec,projection,'description',
        dict(protocol=filehash(plan),common=filehash(core.PLAN),operator=filehash(Path(op.__file__)),
             checks=term['checks_sha256']))
