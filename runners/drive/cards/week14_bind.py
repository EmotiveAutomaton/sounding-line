from .week14 import REPO,report,require
from fractions import Fraction as F
from itertools import product
import math

NAMES='W11-T91-bind W11-T91-rank-0057 W11-ANG1-bind W11-RGE1-bind W11-AQ10-bind W12-X21-bind W11-T31-bind ATL3 W11-T52-0039 W11-T52-0072 W13-GAME-clock W13-GAME-paths W13-CW-contract W12-CW-bind W13-LOOK-next W13-LOOK-equivalence W13-CHECK-transfer W11-UBST-bind'.split()
def inputs(u):
    return {REPO/'docs/exchange/r48'/(n+'.md'):None for n in NAMES}
def value(q):
    errors=[sum((q if y==z else 1-q)/2 for y,z in product(range(2),repeat=2) if rule[z]!=y) for rule in product(range(2),repeat=2)]
    return F(1,2)-min(errors)-F(1,20)
def overlay(s=.11,p=.35):
    a=0.
    def prob(g):
        return 1/(1+math.exp(g*a+5*s-1.5))
    start=prob(1)
    for _ in range(120):a+=.12*(1-prob(1))*(s+p)
    return start,prob(1),prob(0)
def fair():
    a=b=c=F(0)
    for bits in product((0,1),repeat=9):
        e=F(sum(bits[:4]),4)
        r=F(sum(bits[4:8]),4)
        x=F(sum(bits[4:6]),2)
        z=F(sum(bits[6:8]),2)
        y=bits[8]
        a+=(y-r)*(e-r)
        b+=(y-x)*(e-z)
        c+=(y-z)*(e-x)
    return [float(t/512) for t in (a,b,c)]
def revise(history,actor,act):
    if actor!='writer':return history
    if act=='undo':return history[:-1] or history
    return history+(act,) if act in ('decline','accept') and act!=history[-1] else history
def fixture(u):
    require([value(F(n,100)) for n in (50,65,90)]==[F(-1,20),F(1,10),F(7,20)],'Cue fee')
    h=('decline',)
    for phrasing in ('accept',' accept '):
        require(revise(h,'requester',phrasing.strip())==h and revise(revise(h,'writer',phrasing.strip()),'writer','undo')==h,'Permission')
    require(revise(h,'writer','accept')!=h and revise(h,'writer','decline')==h,'Change')
    require(fair()==[.0625,0.,0.],'Mechanical bias')
    require(abs(overlay()[1]-.043133410)<1e-8 and abs(overlay(0)[1]-.495355089)<1e-8 and len(set(overlay(0,0)))==1,'Practice')
    return dict(rules=4,worlds=512,permission=True)
def run(u,d):
    if u=='BIND':
        anchors=[p for p in inputs(u) if p.is_file() and p.stat().st_size>200]
        require(len(anchors)==18,'Anchor missing')
        return report('Does the cue have informational value without authority to revise?', 'Eighteen prior public reports and two equally likely invented futures.','Enumerate four actions conditional on a single binary cue. Charge .05 once. Refuse outside revision and verify writer undo.',
            [['Prior reports checked',len(anchors),'reports'],['Pre-cue accuracy',.5,'probability']]+[[f'Net gain at {n} percent',float(value(F(n,100))),'loss per decision'] for n in (50,65,90)],'A fixture cannot measure later endorsement. A report alone does not grant access to its original rows.')
    rows=[[n,v,'mean product'] for n,v in zip(['Shared recent estimate','Split recent estimate','Reverse split'],fair())]
    for tag,s,p in [('full',.11,.35),('equal cost',0,.35),('no practice',.11,0),('neither',0,0)]:
        rows.extend([[tag+' '+n,v,'probability'] for n,v in zip(('initial','end','gated'),overlay(s,p))])
    return report('Can apparent return arise with no behavioral change?', 'All 512 histories of nine independent fair choices and four invented practice settings.','Enumerate four early and four recent choices and one later choice. Exchange two disjoint recent halves. Separately gate the new contribution after 120 steps.',rows,'The gated value is forced to its initial probability. The split removes shared noise only under independence.')
