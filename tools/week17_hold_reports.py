"""Verify the two calibration refusals and independent control-only receipts."""
import csv
import hashlib
import io
from tools import r48_reports as rr
from tools.week11_reports import field,save
from runners.stage14.common import REPO
from runners.drive.cards import week17 as w, week17_gate as gates, week17_check_holm as holm
from runners.drive.cards.week15 import require,digest
from runners.stage14.common import filehash,read
from tools.week17_reports import proof

HELD = {'PERSON-1','WASH-1'}


def confirm(lead,control,data):
    require(lead in HELD and not control['passed'] and control['reasons'], 'No refusal')
    a,b = data
    require(a['rows']==b['rows'] and a['rows'], 'Different controls')
    p,q = a['primary'],b['primary']
    require(all(x['status']=='held' and not x['requirements'] and
                x['people']==x['groups']==0 for x in (p,q)), 'Unexpected endpoint')
    require(holm.pair(lead,p,q)==2000, 'Original Holm slot required')
    if lead=='PERSON-1':
        require(a['rows']==[dict(test=lead,reason=r) for r in control['reasons']]
                and p['membership']==digest(control) and p['fold_hash']==control['receipt'],
                'Control identity')
    else:
        from runners.drive.cards.week17_wash_1 import refusal
        summary,panels = refusal()
        require(summary==p and panels==a['rows'] and len(panels)==5, 'Changed WASH controls')
    return a['rows']


def verify(lead):
    require(lead in HELD,'Only the two registered holds')
    verdict = gates.barrier()[lead]
    keys = [lead,'CHECK17-'+lead]
    folders = [gates.authenticated(k)[0] for k in keys]
    ids = {read(d/'RESERVATION.json')['block'] for d in folders}
    require(len(ids)==1,'Mismatched blocks')
    folder = w.STATE/'blocks'/ids.pop()
    plan = read(folder/'PLAN.json')
    done = read(folder/'BLOCK_DONE.json')
    require((plan.get('hold_only') or plan.get('control_only')) and
            done['states']=={'W17-'+k:'complete' for k in keys} and
            done['block']==folder.name and done['plan']==filehash(folder/'PLAN.json'),
            'Require two completed refusal records')
    reviews = [proof(k) for k in keys]
    rows = confirm(lead,verdict,[v for _,v in reviews])
    return rows,reviews


def projection(lead,k,rows,verified,terminal):
    independent = k.startswith('CHECK17-')
    if lead=='PERSON-1':
        label = 'aspect prediction after controlling for broad traits'
        basis = 'Recovery fell short in transfer, diary and joint checks. The same hold applies under the uneven diary design.'
        rule = 'The method needs at least 165 detections per 200 planted panels at 0.22 SD in each required component.'
    else:
        label = 'the next decision following feedback'
        basis = 'At least one false-call count exceeded its registered limit. Withhold the human comparison.'
        rule = 'Allow at most ten false calls per 200 panels under the pupil rival. Check the other null, pooled count and recovery separately.'
    topic = 'trait aspects' if lead=='PERSON-1' else 'feedback'
    question = (f'Does the second check confirm the hold on {topic}?' if independent
                else f'Did calibration permit the test of {topic}?')
    q = 'Unmet calibration requirements'
    table=[field(q,len(verified['reasons']),1,kind='control',unit='bank')]
    if lead=='PERSON-1':
        for reason in verified['reasons']:
            table.append(field(reason+' · unmet',1,1,kind='control',unit='check'))
    else:
        for world,dose,n,count in rows:
            table.append(field(world+' · calls',count,n,kind='control',unit='panels'))
    target=w.PUB/(k+'.json')
    spec=dict(week=17,question=question,short=question,record=target.relative_to(REPO).as_posix(),
        prediction=rule,source='Completed Week 17 synthetic calibration controls. No participant outcomes were scored.',
        sample='Each world has 200 simulated panels. The paired checks use the same bank.',
        method='The target is '+label+'. '+('Reconstruct the refusal in the independent module and compare its identifiers and decision with the primary record.'
                if independent else 'Recount decisions from the complete bank and check the admission limits before any human comparison.'),
        verdict='Independent hold verified' if independent else 'Held by calibration',
        basis=basis+' The pair agrees. Retain this position in the six-test Holm correction with no estimated effect.',
        limit='A failed control describes the measurement procedure. It cannot settle the question about human behavior.',
        headline=q,status='Simulation only',withheld='No human contrasts, identifiers or individual observations are included.',
        **{'class':'P'})
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(table)
    body=buf.getvalue().encode('utf8')
    receipt=dict(scope='synthetic',**terminal,lead=lead,solver='independent' if independent else 'primary',
                 decision=dict(passed=False,status='held',reasons=verified['reasons']),
                 control=verified['receipt'],holm_positions=6,table_sha256=hashlib.sha256(body).hexdigest())
    return target,spec,body,receipt


def prepare(lead):
    rows,reviews=verify(lead)
    decision=gates.audit(lead)
    specs=read(rr.SPECS)
    staged=[]
    for k,(receipt,_) in zip([lead,'CHECK17-'+lead],reviews):
        target,spec,body,record=projection(lead,k,rows,decision,receipt)
        unit='W17-'+k
        path=rr.OUT/(unit+'.csv')
        require(not path.exists() or path.read_bytes()==body,'Table changed')
        require(not target.exists() or read(target)==record,'Aggregate changed')
        require(unit not in specs or specs[unit]==spec,'Report changed')
        staged.append((target,path,body,record))
        specs[unit]=spec
    for target,path,body,record in staged:
        if not path.exists():
            path.write_bytes(body)
        save(target,record)
    save(rr.SPECS,specs)
