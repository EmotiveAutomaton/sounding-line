"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_gate import *
from . import week20_choice as choice, week20_timer as timer
FILES=choice.FILES+timer.FILES+['week20_choice.py','week20_timer.py',
    '../../../docs/design/stage-15/week20/RESERVE_LOCAL.md',
    '../../../results/phase_2_4_stage_15/WEEK20/R50_VERIFIED.json']
PEAK=3
HUMAN=False
def fixture():
    return bool(timer.fixture() and choice.fixture() and
        all(choice.decision([50,40,840,925,994],1000,185).values()) and
        not all(choice.decision([100,81,1900,1901,1902],2000,185).values()))
def review(args):
    k,parent=args
    need(k in ('rt','c1','urai') and parent==('rt01' if k=='rt' else 'choice-'+k),'Scope')
    primary={'rt':'rt-primary','c1':'actual-c1-repair1','urai':'actual-urai'}[k]
    evidence=completed(primary)
    need(evidence['source']==k and evidence['passes_form'] and evidence['draws']==2000
            and evidence['candidate']==sha(LOCAL/primary/'CANDIDATE.json'),'Earlier position')
    engine=timer if k=='rt' else choice
    prior=completed(parent)
    need(prior['eligible'] and prior['source']==k and prior['panels']==200,'Qualification')
    params=engine.review(args)
    params['primary_terminal']=sha(LOCAL/primary/'BLOCK_DONE.json')
    params['bank']=sha(LOCAL/parent/'BLOCK_DONE.json')
    if k!='rt':
        companion='distant-'+k
        v=completed(companion)
        need(v['source']==k and v['panels']==200,'Companion bank')
        params['companion']=sha(LOCAL/companion/'BLOCK_DONE.json')
        if v['eligible']:
            held=completed('mask-'+k)
            need(held['passes_form']and held['draws']==2000,'Unfinished companion')
            params['masked']=sha(LOCAL/('mask-'+k)/'BLOCK_DONE.json')
    return params
def execute(d,rec):
    k,parent=rec['args']
    v=(timer if k=='rt' else choice).execute(d,rec)
    need(v['panels']==2000 and v['chunks'][:20]==completed(parent)['chunks'],'Prefix')
    return v
