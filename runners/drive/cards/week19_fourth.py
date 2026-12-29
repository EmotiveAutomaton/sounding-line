"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Fourth reserve and whole-package report parity, local only."""
import json,re,subprocess
from pathlib import Path
import numpy as np
from . import week19_reserve_checks as checks,week19_grid_release as grids,week19_deep_report as deep
from .week19_release import STAGE,LOCAL,PUB,REPO,read,sha,install,need,rc,F,b
from .week19_run import R,now
R4='W19-R4-GPT-EXTENSIONS-AND-R49-OPENERS'
DUPE='W19-OPT-virgin-openesm-nonfung'
GHOST='W19-OPT-ghost-v42-bridge'
VOICE='W19-OPT-daunay-8context-laughs'
VOTES='W19-OPT-dices990-multipico'
EDGE='W19-EXT-CLOCK-EDGE'
RAY='W19-EXT-RAY-SCALE'
LEAK='W19-EXT-NEED-LEAK'
PREV=LOCAL.parent/'local-review-02/REPLAY.json'
LABELS={'edge':'Paired clock rule','daunay':'Laughter production','dices':'Safety judgments','multi':'Irony judgments'}
FORMATS={
 RAY:('Ray scaling','Does multiplying a centered vector by a positive number change its direction-only gain?',
 'EmoGator and VIVAE. Only the existing control records enter. No audio transfer.',
 'Neither source passed its instrument gate. On constructed vectors, the checker preserved direction under positive scaling and detected reversal. No human fit was eligible.',
 'A positive rescaling leaves a nonzero normalized vector unchanged in exact arithmetic. This fact cannot validate a fitted instrument.'),
 LEAK:('Hold out the matched items','Could matching on the response itself alter a diary contrast?',
 'The bwr2a diary remains subject to the complete baseline roster and the verified response dictionary.',
 'The original audit bank missed its gate. A constructed item example confirmed that withholding the response changes the matching set. Missing and skip codes remain unverified.',
 'A fear-only match cannot give an unbound item a direction.'),
 DUPE:('Additional diary editions','Did the intake add an independent interaction diary?',
 'All six proposed openESM releases were checked against the archive intake receipt.',
 'The incoming tables duplicate existing editions. No new cohort entered a bank.',
 'Another filename cannot clear a historical disclosure partition.'),
 GHOST:('Public simulation comparison','Is a V42 public summary available to compare with these results?',
 'Only the published results/v42 directory of the companion project qualifies.',
 'No public JSON was present on the verified main revision. No private or intermediate summary was read.',
 'Reopen only on a published, attributable V42 summary.'),
 EDGE:('Clock sensitivity','How much does the July early contrast change under the stricter clock rule?',
 'Lichess, July 2026, CC0 1.0. The paired difference uses the original lead decision and all player accounts.',
 'The strict grid missed its control gate. The constructed check verified zero change for identical rules and detected an excluded-only perturbation.',
 'Players select their own return times. This measures sensitivity to eligibility rules.'),
 VOTES:('Consistency across conversations','Does a disagreement with peers recur on independent content?',
 'DICES-990, Google LLC and Aroyo et al., and MultiPICo, Casola et al. Both CC BY 4.0. The projections omit conversation text and demographics. Keep all released raters, including quality flags. No individual scores.',
 'DICES uses the release-specific 172-rater panel, including twelve flagged keys. Its overview mentions 173. MultiPICo documents annotator keys without certifying repeat participation across language pools. Preserve that grouping hold.',
 'Rater consistency would be conditional on the sampled content. Neither corpus measures a stable personal trait.'),
 VOICE:('Eight laughter contexts','Does relative duration vary consistently across eight prompted social contexts?',
 'Daunay et al. (2025), Zenodo 15120255, CDLA-Sharing 1.0. W only. Use the single unfiltered projection with ancillary metadata removed. No recordings or listener responses are shared.',
 'The eight-context layout supports simulation. The provider names production speakers but does not certify person grouping across recording occasions. Listener-session identifiers cannot fill that gap.',
 'A scripted production contrast cannot establish spontaneous laughter, recognition by a partner or recipient intent.')
}
def ghost(head):
    need(re.fullmatch('[a-f0-9]{40}',head),'Public revision')
    path=REPO.parents[1]/'AI and Intentionality/Ghost Scale Simulation/ghost-scale-sim'
    def git(*args):
        return subprocess.check_output(['git','-C',str(path),*args],text=True).strip()
    need(git('rev-parse','origin/main')==head,'Remote reference changed')
    listing=git('ls-tree','-r','--name-only',head,'--','results/v42').splitlines()
    need(not any(x.lower().endswith('.json') for x in listing),'Review new published inventory')
    return head
def measure(k):
    prefix='edge' if k=='edge' else 'dices'
    results=[];terminals={}
    for ending in ('primary','check'):
        name=prefix+'-'+ending
        root=LOCAL/name
        terminals[name]=rc.local(name)['terminal']
        need(read(root/'REVIEW.json')['module']==prefix+'_'+ending,'Reader')
        results.append(read(root/'RESULT.json'))
    a,c=results
    n=read(STAGE/'SPILL_PACE.json')['verified']['early']['n']if k=='edge' else 172
    need(all(v['target']=='universe' and v['n']==n and not v['release'] and v['human_fold'] for v in results),'Target')
    if k=='edge':need(a['adjusted']==c['adjusted'],'Pretrend')
    x,y=[np.array(f['summary'])for f in results]
    need(x.shape==y.shape==(3,) and np.isfinite([x,y]).all() and (np.sign(x)==np.sign(y)).all()
         and x[1]<=x[2] and y[1]<=y[2] and max(abs(x-y))<1e-8,'Parity')
    u=frozenset(range(n));prior=(u,)if k=='edge'else ()
    need(b.gate.strict(u,prior,[u]),'Whole population disclosure')
    v=dict(n=n,estimate=float(x[0]),lower=float(x[1]),upper=float(x[2]))
    with b.gate.support() as (_,other,forms):
        row=[(1,'summary',[other.Entry(v,u)])]
        primary=forms.choose(dict(fine=[],coarse=[],summary=row),u,prior)
        second,_=other.decide(row,u,prior)
        need(primary==second and primary.get('summary')==[v],'Summary parity')
    return dict(row=v,terminals=terminals)
def earlier():
    need(sha(PREV)=='ea5e2f10f79293a5f596041a6deaccdf5f0977680628bce8a51bedc70ce35158','Primary audit')
    old=read(PREV)
    need(sha(STAGE/'HOLM.json')==old['holm'] and len(old['covered'])==29,'Protected family')
    for root,key in [(PUB,'reports'),(STAGE,'inputs')]:
        need(all(sha(root/file)==value for file,value in old[key].items()),'Changed prior '+key)
    need(len(old['reports'])==14,'Primary reports')
    return old

def examples():
    # Unit tests, never synthetic pass decisions or human observations.
    x=np.asarray([[1.,2.,4.],[-5.,3.,7.],[.2,-.75,1.]])
    centered=x-x.mean(axis=1,keepdims=True)
    normalize=lambda a:a/np.linalg.norm(a,axis=1,keepdims=True)
    y=centered*np.array([[.01],[3.],[1000.]])
    need(np.allclose(normalize(centered),normalize(y),rtol=0,atol=1.e-12),'Direction perturbation')
    need(not np.allclose(normalize(centered),normalize(-y)),'Changed direction unnoticed')
    # A pair can have identical negative intensity while the held-out fear block differs.
    ratings=np.array([[4,0,0],[0,0,4],[0,4,0]])
    matches=lambda a:[i for i in (1,2)if a[i]==a[0]]
    need(matches(ratings.sum(axis=1))==[1,2] and matches(ratings[:,2])==[2],'Matching fixture')
    need(checks.edge.fixture() is True and checks.opens.fixture() and checks.fixture(),'Constructed gates')
    return dict(scalar_invariance=True,reversal_detected=True,matched_set_change=True,
                identical_mask_zero=True,check_type='known answers only')

def collect(head):
    old=earlier()
    voice=read(STAGE/'DERIVE-1_CONTROLS.json');audit=read(STAGE/'AUDIT_CONTROLS.json')
    need(not any(voice[k]['pass_gate']for k in ('VIVAE','EmoGator')) and
         not audit['controls']['pass_gate'] and not audit['coding_gate'],'Reconsider earlier holds')
    path=b.path('_handoffs/repo-requests/DC-20261228-R49/READY.json')
    need(sha(path)=='058b48b09cc5028453ff424953a188e56f884faae7f0e4ff2c9a80b6179dc571','Check new arrivals')
    summary=read(path)
    need(set(summary['duplicate_submissions'])=={'openesm-'+x for x in F['forms'][DUPE]['sources']},'Duplicates')
    notes=read(checks.opens.b.path(checks.opens.META+'READY.json'))['findings']
    need(notes['MultiPICo']['cross_session_person_certification']=='unavailable' and
         notes['Daunay']['repeat_participant_and_cross_role_certification']=='unavailable','Recheck eligibility')
    control=checks.review4()
    receipt=LOCAL.parent/'r3-to-r4/DONE.json'
    need(read(receipt)['gate']==control and not read(receipt)['release'],'Control ledger')
    measured={k:measure(k) for k in ('edge','dices')if k in control and control[k]['passed']}
    return dict(examples=examples(),controls=control,verified=measured,prior=sha(STAGE/'REPLIES.json'),
           intake=sha(path),ghost=ghost(head),history=sha(PREV),family=old['holm'],
           arms={VOTES:['dices','multi'],VOICE:['daunay'],EDGE:['edge']},gate=sha(receipt))
def report(k,r):
    title,q,scope,conditions,limit=FORMATS[k]
    if k==GHOST:scope+=' Revision '+r['ghost']+'.'
    rows=[];results=[]
    for key in r['arms'].get(k,[]):
        tag=LABELS[key]
        if key not in r['controls']:
            rows.append(f'{tag} did not pass its predecessor.');continue
        ctrl=r['controls'][key]
        if ctrl['counts']is None:
            rows.append(f'{tag} lacked independent support.');continue
        counts=', '.join(map(str,ctrl['counts']))
        result='passed' if ctrl['passed'] else 'held'
        rows.append(f"{tag} {result} with {counts} calls per 200 panels. The middle dose requires {ctrl['minimum']}.")
        if key in r['verified']:
            v=r['verified'][key]['row']
            unit='strict minus reconstructed early pace, prior-game SD' if key=='edge' else 'signed excess unsafe rating relative to other raters, on a zero to one scale'
            results.append(f"{tag} averaged {v['estimate']:+.8g} ({unit}). The whole-cluster 95% interval was [{v['lower']:+.8g}, {v['upper']:+.8g}] across {v['n']:,} published keys, with inactive keys at zero.")
    if rows:rows.insert(0,'Counts follow the two nulls and .15, .25, .40 SD plants. Limits are ten per null and eighteen together, with monotone recovery.')
    controls='\n\n'.join([conditions,*rows])
    evidence='\n\n'.join(results) if results else 'Withheld. No human estimate or sampling interval was admitted.'
    parity=('The two readers agreed on signs, means and 2,000-draw interval endpoints within 0.00000001. Both disclosure selectors agreed.'
            if results else 'The source and control checks were replayed. No human estimate qualified for a second reading.')
    return f"""# Week 19 · {title}

## 1. Question and claim

{q} This is a descriptive extension outside the protected family.

## 2. Source, sample and form

{scope} Any release covers the whole source universe only.

## 3. Synthetic calibration and rivals

{controls}

## 4. Estimate and interval

{evidence}

## 5. Independent check

{parity} [Record](../../../results/phase_2_4_stage_15/WEEK19/OPENERS.json) · [Measurement plan](../../design/stage-15/week19/OPENERS.md) · [Clock rule](../../design/stage-15/week19/CLOCK_EDGE.md)

## 6. What changes in ToMpathy

No parameter changes or transfer of person-level information.

## 7. Hard limit

{limit}
"""
def validate(path):
    s=path.read_text('utf8')
    sections=re.findall(r'^##\s+([0-9])\.',s,re.M)
    if path.name=='W19-WASH-1-hold.md' and not sections:
        sections=re.findall(r'^([0-9])\.\s+\S',s,re.M)
    need(sections==list('1234567'),'Incomplete report '+path.name)
    for dest in re.findall(r'\]\(([^)]+)\)',s):
        if dest.startswith(('http://','https://','#')):continue
        link=(path.parent/dest.split('#')[0]).resolve()
        need(link.is_relative_to(REPO) and link.is_file() and 'private' not in link.parts,'Broken evidence link '+dest)
    need(not any(t in s.lower() for t in ('file://', '_handoffs/', 'private/workstation'))
         and '\\' not in s, 'Private path')
    return sha(path)
def replay():
    initial=earlier()
    checksums=dict(initial['reports'])
    for k,src,builder in [('W19-R1-DEEP-1000-CONTROLS','DEEP',deep.report),(grids.UNIT,'CLOCK_GRIDS',grids.report),
                          (checks.cmv.frame.UNIT,'REPLIES',checks.report3)]:
        path=PUB/(k+'.md')
        data=read(STAGE/(src+'.json'))
        need(builder(data)==path.read_text('utf8'),'Regeneration drift')
        checksums[path.name]=validate(path)
    p=STAGE/'OPENERS.json';r=read(p)
    for k in FORMATS:
        q=PUB/(k+'.md')
        need(q.read_text('utf8')==report(k,r),'Opener drift')
        checksums[q.name]=validate(q)
    for k,v in checksums.items():need(validate(PUB/k)==v,'Release drift')
    tables=dict(initial['inputs'])
    for k in ('DEEP','CLOCK_GRIDS','REPLIES','OPENERS','HOLM'):tables[k+'.json']=sha(STAGE/(k+'.json'))
    return dict(units=list(R['roster']),reports=checksums,tables=tables,
                eligible_family_denominator=5,remote_verified=False,control_review=sha(PREV))
def overview(d):
    return f"""# W19-R4 · Final replication inventory

## 1. Question and claim

Which registered companions and additions met their design and reporting requirements? This inventory adds no confirmatory position.

## 2. Source, sample and form

All {len(d['units'])} roster entries are accounted for. The index binds {len(d['reports'])} preceding reports and {len(d['tables'])} numerical or gate records. No participant record, media file or individual result is included.

## 3. Synthetic calibration and rivals

See the [source-specific control decisions](../../../results/phase_2_4_stage_15/WEEK19/OPENERS.json) and [extended controls](W19-R1-DEEP-1000-CONTROLS.md). Earlier control and disclosure failures remain in force.

## 4. Estimate and interval

This is an inventory. Physiological, behavioral and simulation quantities are not averaged across designs.

## 5. Independent check

The primary replay, rebuilt reserve reports, numerical hashes, section counts and links were checked together. [Inventory](../../../results/phase_2_4_stage_15/WEEK19/PARITY.json) · [Verification code](../../../runners/drive/cards/week19_fourth.py).

## 6. What changes in ToMpathy

No transfer or engine change follows from a check of this inventory.

## 7. Hard limit

Local verification is separate from remote filing. The limitations on each individual source remain binding.
"""
def publish(head):
    record=collect(head)
    path=STAGE/'OPENERS.json'
    install(path,json.dumps(record,sort_keys=True,indent=2,allow_nan=False)+'\n')
    for k in FORMATS:install(PUB/(k+'.md'),report(k,read(path)))
    data=replay()
    need(set(data['units'])==set(F['forms']) and len(data['units'])==40,'Coverage')
    x,y=checks.write('PARITY',R4,data,overview)
    need(read(STAGE/'PARITY.json')==replay() and y==validate(PUB/(R4+'.md')),'Full parity')
    need(set(p.name for p in PUB.glob('W19-*.md'))==set(data['reports'])|{R4+'.md'},'Extra report')
    return x,y
