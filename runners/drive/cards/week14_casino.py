"""Fixed early dialogue reference.
DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2, 3 and 5, CONTROLS section 1.
Gates, null/alternative/direction: under the null issue counts add no gain over the prior.
Under the alternative explicit mentions lower held loss. Failure direction: exposing private issue sheets or future turns makes loss too low.
Verdict bands per arm, exhaustive: invalidate missing roles or an unlawful prefix. All covered estimates remain descriptions.
"""
from pathlib import Path
import re
import numpy as np
from sklearn.linear_model import LogisticRegression
from .week14 import read,require,rng,DESIGN,report
from .week14_common import interval
from . import week11_bindings_clock as c
def source():return c.root()/'open/casino/raw/original/casino.json'
def inputs(u):
    p=source()
    return {p:'4f2c4560a0070906ed018c3f0766e35f8f8f31b36274ebf35b608621915744ab',Path(c.__file__):None,DESIGN/'OPPORTUNITIES.md':None,
            p.parents[2]/'REPORTING_R48.md':None,p.parents[2]/'LICENCE_CC-BY-4.0.txt':None}
issues=['food','water','firewood']
def counts(chat,who):
    text=' '.join(a['text'].lower() for a in chat[:4] if a['id']==who)
    return [len(re.findall(r'\b'+k+r'\b',text)) for k in issues]
def fixture(u):
    a=[dict(id='A',text='water')]*4
    require(counts(a+[dict(id='A',text='food')],'A')==[0,4,0] and counts(a,'B')==[0]*3,'Future turn')
    require(counts([dict(id='A',text='food')]+a,'A')==[1,3,0],'Visible edit')
    return dict(turns=4,denied=True)
def run(u,d):
    data=read(source())
    require(len(data)==1030 and len({s['dialogue_id'] for s in data})==1030,'Changed dialogues')
    x=[];y=[]
    for s in data:
        require(len(s['participant_info'])==2,'Missing role')
        for who,r in sorted(s['participant_info'].items()):
            x.append(counts(s['chat_logs'],who))
            y.append(issues.index(r['value2issue']['High'].lower()))
    x=np.asarray(x);y=np.asarray(y)
    fold=np.repeat(rng(u).permutation(len(data))%5,2)
    loss=np.empty((len(y),3))
    for i in range(5):
        tr=fold!=i;test=~tr
        p=(np.bincount(y[tr],minlength=3)+1)/(tr.sum()+3)
        pred=LogisticRegression(max_iter=500).fit(x[tr],y[tr]).predict_proba(x[test])
        raw=(x[test]+1)/(x[test].sum(1,keepdims=True)+3)
        for j,probs in enumerate([np.broadcast_to(p,pred.shape),raw,pred]):
            loss[test,j]=-np.log(probs[np.arange(test.sum()),y[test]])
    dif=(loss[:,0]-loss[:,2]).reshape(-1,2).mean(1)
    label='Calibrated mention gain'
    rows=[[label,float(dif.mean()),'nats per role'],['Dialogues',len(data),'dialogues'],['Role records',len(x),'roles'],['No early issue mentions',int(sum(x.sum(1)==0)),'roles']]
    for j,k in enumerate(('Prior','Raw counts','Calibrated counts')):rows.append([k+' loss',float(loss[:,j].mean()),'nats per role'])
    return report('How much does a negotiator reveal in the first four records?', 'Chawla et al., CaSiNo, CC BY 4.0. Original full corpus only, both roles per dialogue.',
        'Count literal food, water and firewood mentions in the role’s own turns through record four. Preserve silence. Predict the role’s high priority from the other side of the table. Compare prior, add-one counts and multinomial logistic calibration in five dialogue folds. Bootstrap 2,000 dialogue means.',rows,
        'Task priority is an assigned role attribute. Repeated people cannot be excluded. No personal transfer, trade benefit, strategy or causal inference.',sizes={label:len(data)},intervals={label:interval(dif,u)})
